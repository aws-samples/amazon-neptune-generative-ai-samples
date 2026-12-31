import json
import logging
import os
import typing
from typing import Any, Iterable, Literal

import boto3
from dotenv import load_dotenv
from pydantic import BaseModel

from graphiti_core import Graphiti
from graphiti_core.cross_encoder.client import CrossEncoderClient
from graphiti_core.driver.neptune_driver import NeptuneDriver
from graphiti_core.embedder.client import EmbedderClient
from graphiti_core.llm_client.client import LLMClient
from graphiti_core.llm_client.config import DEFAULT_MAX_TOKENS, LLMConfig, ModelSize
from graphiti_core.llm_client.errors import RateLimitError
from graphiti_core.utils.maintenance.graph_data_operations import clear_data

load_dotenv()

BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-6")
BEDROCK_EMBEDDING_MODEL_ID = os.getenv(
    "BEDROCK_EMBEDDING_MODEL_ID", "amazon.titan-embed-text-v2:0"
)

logger = logging.getLogger(__name__)


def _parse_endpoint(endpoint: str) -> str:
    """Strip protocol prefixes from endpoint strings for consistent handling.

    Accepts: hostname, https://hostname, neptune-db://hostname
    Returns: just the hostname
    """
    if not endpoint:
        return endpoint
    for prefix in ("neptune-db://", "neptune-graph://", "https://"):
        if endpoint.startswith(prefix):
            return endpoint[len(prefix):]
    return endpoint


# --- Monkey-patch NeptuneDriver at the class level ---
# Neptune Database's execute_open_cypher_query rejects queries with parameters
# that are not referenced in the query string OR have None values.
# graphiti_core's _sanitize_parameters can inline datetime values (removing $param)
# without removing the param from the dict. It also conditionally builds query clauses
# but unconditionally passes all params.
# This patch strips unreferenced and None-valued params after sanitization.
import re as _re

_original_execute_query = NeptuneDriver.execute_query


async def _patched_execute_query(self, cypher_query_, **kwargs):
    params = dict(kwargs)
    # Handle nested 'params' dict: search_utils.py passes params=filter_params as a kwarg,
    # which creates {'params': {'group_ids': [...]}, 'search_vector': [...], ...}.
    # Flatten by merging the nested 'params' dict into the top level.
    if 'params' in params and isinstance(params['params'], dict):
        nested = params.pop('params')
        params.update(nested)

    cypher_query_ = str(self._sanitize_parameters(cypher_query_, params))
    if params:
        referenced = set(_re.findall(r'\$(\w+)', cypher_query_))
        params = {k: v for k, v in params.items() if k in referenced and v is not None}
    try:
        result = self.client.query(cypher_query_, params=params)
    except Exception as e:
        logger.error('Query: %s', cypher_query_)
        logger.error('Parameters: %s', params)
        logger.error('Error executing query: %s', e)
        raise e
    return result, None, None


NeptuneDriver.execute_query = _patched_execute_query


class LiteLLMClient(LLMClient):
    """LLM client for Graphiti that uses litellm to call Amazon Bedrock.

    litellm handles the Bedrock auth (SigV4) natively via boto3 — no tokens or
    OpenAI-compatible endpoints needed.  Model IDs use litellm's 'bedrock/' prefix.
    """

    StructuredOutputMode = Literal['json_schema', 'json_object']

    def __init__(
        self,
        config: LLMConfig | None = None,
        max_tokens: int = 16384,
        structured_output_mode: StructuredOutputMode = 'json_schema',
    ):
        if config is None:
            config = LLMConfig()
        super().__init__(config)
        self.max_tokens = max_tokens
        self.structured_output_mode = structured_output_mode

    async def _generate_response(
        self,
        messages: list,
        response_model: type[BaseModel] | None = None,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        model_size: ModelSize = ModelSize.medium,
        *,
        model: str | None = None,
    ) -> dict[str, Any]:
        import litellm

        litellm_messages = []
        for m in messages:
            m.content = self._clean_input(m.content)
            if m.role == 'user':
                litellm_messages.append({'role': 'user', 'content': m.content})
            elif m.role == 'system':
                litellm_messages.append({'role': 'system', 'content': m.content})

        # Use bedrock/ prefix for litellm routing
        model = model or self.model
        model = f"bedrock/{model}" if not model.startswith("bedrock/") else model

        kwargs: dict[str, Any] = {
            'model': model,
            'messages': litellm_messages,
            'temperature': self.temperature,
            'max_tokens': max_tokens,
        }

        # Request JSON output
        if response_model is not None:
            # graphiti-core's base generate_response already appends the schema to the prompt.
            if self.structured_output_mode == 'json_schema':
                # Bedrock structured output. With json_object the model sometimes echoed the
                # schema back as its answer (for example for community descriptions).
                kwargs['response_format'] = {
                    'type': 'json_schema',
                    'json_schema': {
                        'name': response_model.__name__,
                        'schema': response_model.model_json_schema(),
                        'strict': True,
                    },
                }
            else:
                kwargs['response_format'] = {'type': 'json_object'}

        try:
            response = await litellm.acompletion(**kwargs)
            result = response.choices[0].message.content or ''
            if not result:
                from graphiti_core.llm_client.errors import EmptyResponseError
                raise EmptyResponseError('LLM returned an empty response')
            # Strip markdown code fences if present
            stripped = result.strip()
            if stripped.startswith('```'):
                import re
                stripped = re.sub(r'^```[a-zA-Z0-9_-]*[ \t]*\r?\n?', '', stripped)
                stripped = re.sub(r'\r?\n?```[ \t]*$', '', stripped)
                stripped = stripped.strip()
            return json.loads(stripped)
        except Exception as e:
            if 'rate' in str(e).lower():
                raise RateLimitError from e
            logger.error(f'Error in generating LLM response: {e}')
            raise


class BedrockEmbedder(EmbedderClient):
    """Embedder that uses Amazon Bedrock's Titan Text Embeddings model via InvokeModel.

    Uses the standard AWS credential chain — no API key needed.
    """

    def __init__(self, model_id: str = None, region: str = None, dimensions: int = 1024):
        session = boto3.Session()
        self.region = region or session.region_name or "us-east-1"
        self.model_id = model_id or BEDROCK_EMBEDDING_MODEL_ID
        self.dimensions = dimensions
        self.client = session.client("bedrock-runtime", region_name=self.region)

    async def create(
        self, input_data: str | list[str] | Iterable[int] | Iterable[Iterable[int]]
    ) -> list[float]:
        """Generate embeddings for a single text input."""
        if isinstance(input_data, list):
            # If given a list, embed the first item (Graphiti calls create per-item)
            text = input_data[0] if input_data else ""
        else:
            text = str(input_data)

        # Titan rejects empty input. Graphiti can embed an empty name, for example for a
        # community whose summary came back empty, so send a single space instead.
        if not text.strip():
            text = " "

        body = json.dumps({
            "inputText": text,
            "dimensions": self.dimensions,
            "normalize": True,
        })

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=body,
            contentType="application/json",
            accept="application/json",
        )
        result = json.loads(response["body"].read())
        return result["embedding"]

    async def create_batch(self, input_data_list: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        embeddings = []
        for text in input_data_list:
            embedding = await self.create(text)
            embeddings.append(embedding)
        return embeddings


class NoCrossEncoder(CrossEncoderClient):
    """Stands in for the cross-encoder that Graphiti asks for.

    Graphiti builds a default cross-encoder from an OpenAI client when none is given, which
    needs an OpenAI key. Searches in this sample rank with reciprocal rank fusion, the
    default, so no model is called. Asking for the cross-encoder reranker raises an error
    that explains the options.
    """

    async def rank(self, query: str, passages: list[str]) -> list[tuple[str, float]]:
        raise NotImplementedError(
            "This sample has no cross-encoder reranker configured. Use the default reranker "
            "(reciprocal rank fusion), or pass a CrossEncoderClient to Graphiti."
        )


class GraphitiDemo:
    """Wrapper over Graphiti for graph-based memory using Amazon Neptune
    with Amazon Bedrock as the LLM and embedding provider.

    Required environment variables:
        GRAPHITI_NEPTUNE_ENDPOINT - Neptune Database endpoint
        GRAPHITI_AOSS_ENDPOINT - OpenSearch Serverless endpoint for vector search
        AWS_REGION (or boto3 default region) - AWS region for Bedrock calls

    Optional environment variables:
        BEDROCK_MODEL_ID - LLM model (defaults to Claude Sonnet 4)
        BEDROCK_EMBEDDING_MODEL_ID - Embedding model (defaults to Titan Embed V2)
        GRAPHITI_NEPTUNE_PORT - Neptune port (defaults to 8182)

    Authentication uses the standard AWS credential chain (no API keys needed).
    """

    def __init__(self, group_id: str):
        neptune_uri = os.environ.get("GRAPHITI_NEPTUNE_ENDPOINT", "")
        aoss_host = _parse_endpoint(os.environ.get("GRAPHITI_AOSS_ENDPOINT", ""))

        if not neptune_uri:
            raise ValueError("GRAPHITI_NEPTUNE_ENDPOINT must be set")

        if not aoss_host:
            raise ValueError("GRAPHITI_AOSS_ENDPOINT must be set")

        # Set up Neptune graph driver
        self.driver = NeptuneDriver(
            host=neptune_uri,
            port=int(os.environ.get("GRAPHITI_NEPTUNE_PORT", 8182)),
            aoss_host=aoss_host,
        )
        # Increase AOSS timeout to handle serverless cold starts (default is 10s)
        self.driver.aoss_client.transport.kwargs['timeout'] = 30
        # Workaround: graphiti_core expects _database on all drivers
        # but NeptuneDriver doesn't set it. Default to empty string.
        if not hasattr(self.driver, '_database'):
            self.driver._database = ""

        # Configure Graphiti to use Bedrock via litellm (no token/mantle needed)
        llm_config = LLMConfig(
            api_key="unused",  # litellm uses boto3 credential chain
            model=BEDROCK_MODEL_ID,
            small_model=BEDROCK_MODEL_ID,
        )
        llm_client = LiteLLMClient(
            config=llm_config,
            structured_output_mode="json_schema",
        )

        # Use Bedrock Titan for embeddings
        session = boto3.Session()
        region = session.region_name or "us-east-1"
        embedder = BedrockEmbedder(region=region)

        # graphiti-core 1.x takes an LLMRuntime instead of an llm_client.
        from graphiti_core.llm_client import LLMRuntime, LLMTransport

        transport = LLMTransport(llm_client, models=[BEDROCK_MODEL_ID])
        llm_runtime = LLMRuntime(model=transport.model(BEDROCK_MODEL_ID))

        self.client = Graphiti(
            graph_driver=self.driver,
            llm_runtime=llm_runtime,
            embedder=embedder,
            cross_encoder=NoCrossEncoder(),
        )
        self.group_id = group_id

    async def reset(self):
        await self.driver.delete_aoss_indices()
        await clear_data(self.driver)
        await self.client.build_indices_and_constraints()
