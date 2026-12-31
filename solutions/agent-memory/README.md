# Agent Memory

A platform for building AI agents with persistent memory using Amazon Neptune, Amazon Bedrock, and graph-based memory frameworks.

## Overview

This project provides a **generic memory-enabled agent platform** that can be configured for any use case. Agents remember user preferences, past interactions, and context across conversations using graph databases.

The platform ships with example agent configurations (like a travel assistant) to demonstrate the capabilities, but the core memory layer is domain-agnostic — you can build any kind of memory-powered agent on top of it.

## Features

- **Configurable agent personas** — Swap agent behavior via config (default generic assistant, travel planner, or your own)
- **Multi-user memory management** — Separate memory contexts per user (see [User isolation](#user-isolation) for what each framework guarantees)
- **Multiple memory frameworks** — Mem0, Cognee, and Graphiti with Neptune backends
- **100% AWS-native** — All LLM, embedding, graph, and vector operations use AWS services (Bedrock, Neptune, OpenSearch). No third-party API keys required.
- **Multiple interfaces** — Streamlit web UI, Python API, kiro-cli, or Claude Code

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- AWS account with access to:
  - Amazon Bedrock (Claude Sonnet 4.6 + Titan Embed V2)
  - Amazon Neptune (Database and/or Analytics, depending on framework). Neptune Analytics can be a provisioned graph or a [Graph Session](#using-neptune-graph-sessions)
  - Amazon OpenSearch Serverless (for Graphiti only)
- AWS credentials configured (env vars, `~/.aws/credentials`, or IAM role)

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/aws-samples/amazon-neptune-generative-ai-samples.git
cd amazon-neptune-generative-ai-samples/solutions/agent-memory
```

### 2. Install dependencies

```bash
uv venv
uv sync
```

### 3. Configure environment

Copy the example environment file and fill in your infrastructure endpoints:

```bash
cp .env.example .env
```

Edit `.env` with your values. At minimum you need:

```bash
AWS_REGION = us-east-1

# For Mem0 (the default memory framework):
MEM0_NEPTUNE_ENDPOINT = neptune-graph://<your-graph-id>
```

For Cognee:
```bash
COGNEE_ENDPOINT = neptune-graph://<your-graph-id>
ENABLE_BACKEND_ACCESS_CONTROL = false
COGNEE_SKIP_CONNECTION_TEST = true
```

For Graphiti:
```bash
GRAPHITI_NEPTUNE_ENDPOINT = neptune-db://<your-cluster-endpoint>   # or neptune-graph://<your-graph-id>
GRAPHITI_AOSS_ENDPOINT = <your-opensearch-collection-endpoint>
```

See `.env.example` for the full list of configuration options including Cognee and Graphiti endpoints.

### AWS Authentication

All frameworks use Amazon Bedrock and Neptune, which require AWS credentials. Cognee supports multiple authentication methods (see [Cognee AWS Bedrock docs](https://docs.cognee.ai/integrations/aws-bedrock-integration)):

| Method | Setup | Best For |
|--------|-------|----------|
| **Credentials file** (recommended) | `~/.aws/credentials` with a default profile | Local development |
| **Environment variables** | Set `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN` | CI/CD, containers |
| **IAM instance role** | No configuration needed | EC2, ECS, Lambda |
| **AWS Profile** | Set `AWS_PROFILE` env var | Multiple accounts |

**Important for kiro-cli/MCP usage:** If you use `~/.aws/credentials`, do **not** include `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / `AWS_SESSION_TOKEN` in the MCP server's `env` configuration — specifying them (even empty) will override the credentials file. The MCP subprocess inherits access to `~/.aws/credentials` automatically.

### 4. (Optional) Load sample data

To pre-populate all three frameworks with example conversation data for comparison:

```bash
uv run python load_all_frameworks.py
```

## Usage

The platform supports multiple agent configurations and memory backends. Set environment variables to choose:

| Variable | Options | Default |
|----------|---------|---------|
| `AGENT_CONFIG` | `default`, `travel_assistant`, or custom | `default` |
| `MEMORY_FRAMEWORK` | `mem0`, `cognee`, `graphiti` | `mem0` |

```bash
# Default generic assistant with Mem0 backend
uv run streamlit run app.py

# Travel assistant with Cognee backend
AGENT_CONFIG=travel_assistant MEMORY_FRAMEWORK=cognee uv run streamlit run app.py
```

You only need to configure the endpoints for the backend you're using (see `.env.example`).

### Option A: Streamlit Web App

```bash
uv run streamlit run app.py
```

Navigate to the displayed URL, select a user from the sidebar, and start chatting. The agent remembers context across messages.

### Option B: Python Script / CLI

The memory agent is a standalone Strands agent:

```python
from tools.memory_tool import memory_agent

memory_agent.state.set('user_id', 'Alice')
response = memory_agent("What do you remember about me?")
print(response)
```

### Option C: kiro-cli

A kiro-cli agent config is included at `.kiro/agents/memory-assistant.json`. When you run kiro-cli from this directory, the agent is automatically available:

```bash
cd solutions/agent-memory
kiro-cli chat
```

Then swap to the memory assistant:
```
/agent memory-assistant
```

The agent has `search_memory` and `add_memory` as MCP tools — it will ask for your user_id and use memory naturally throughout the conversation.

To set it as your default agent for this workspace:
```bash
kiro-cli agent set-default memory-assistant
```

### Option D: Claude Code

An `.mcp.json` config is included that exposes the memory tools to Claude Code automatically:

```bash
cd solutions/agent-memory
claude
```

Claude will have `search_memory` and `add_memory` available as tools. See `CLAUDE.md` for usage instructions that Claude reads on startup.

### Creating a Custom Agent

To create your own agent persona, add a new file in `examples/`:

```python
# examples/my_agent.py

AGENT_NAME = "My Custom Agent"
AGENT_DESCRIPTION = "An agent that does something specific."

SYSTEM_PROMPT = """\
You are a helpful assistant specialized in...
"""

EXTRA_TOOLS = []  # Add any additional @tool functions here
USERS = ["user1", "user2"]
```

Then run with:
```bash
AGENT_CONFIG=my_agent uv run streamlit run app.py
```

## Architecture

All three memory frameworks use **Amazon Bedrock** for LLM inference — no third-party API keys needed. Authentication uses the standard AWS credential chain.

### Infrastructure Per Framework

| Framework | Graph DB | Vector DB | LLM | Embeddings |
|-----------|----------|-----------|-----|-----------|
| **Mem0** | Neptune Analytics | Neptune Analytics | Bedrock (native) | Bedrock Titan Embed V2 |
| **Cognee** | Neptune Analytics | Neptune Analytics | Bedrock (native) | Bedrock Titan Embed V2 (via litellm) |
| **Graphiti** | Neptune Database or Neptune Analytics | Neptune (embeddings are stored on the graph), plus OpenSearch Serverless for full-text indexes | Bedrock (via litellm) | Bedrock Titan Embed V2 |

### Neptune Endpoint Formats

- **Neptune Database**: `neptune-db://<cluster-endpoint>`
- **Neptune Analytics**: `neptune-graph://<graph-identifier>`

### Key Environment Variables

| Variable | Used By | Description |
|----------|---------|-------------|
| `AGENT_CONFIG` | Agent | Agent persona to load (default: `default`). See `examples/` |
| `MEMORY_FRAMEWORK` | Agent | Memory backend: `mem0`, `cognee`, or `graphiti` (default: `mem0`) |
| `AWS_REGION` | All | AWS region for Bedrock and infrastructure |
| `BEDROCK_MODEL_ID` | All | LLM model (defaults to `us.anthropic.claude-sonnet-4-6`) |
| `BEDROCK_EMBEDDING_MODEL_ID` | Graphiti | Embedding model (defaults to `amazon.titan-embed-text-v2:0`) |
| `MEM0_NEPTUNE_ENDPOINT` | Mem0 | Neptune Analytics endpoint (`neptune-graph://<id>`) |
| `COGNEE_ENDPOINT` | Cognee | Neptune Analytics endpoint (`neptune-graph://<id>`) |
| `ENABLE_BACKEND_ACCESS_CONTROL` | Cognee | Set to `false` (required for Neptune Analytics) |
| `COGNEE_SKIP_CONNECTION_TEST` | Cognee | Set to `true` (avoids Bedrock cold start timeouts) |
| `GRAPHITI_NEPTUNE_ENDPOINT` | Graphiti | Neptune Database (`neptune-db://<endpoint>`) or Neptune Analytics (`neptune-graph://<id>`) endpoint |
| `GRAPHITI_AOSS_ENDPOINT` | Graphiti | OpenSearch Serverless endpoint |

## Project Structure

```
agent-memory/
├── .kiro/agents/            # kiro-cli agent configurations
│   └── memory-assistant.json
├── .mcp.json                # Claude Code MCP server config
├── CLAUDE.md                # Claude Code project instructions
├── examples/                # Agent configurations (personas)
│   ├── default.py           # Generic memory assistant (default)
│   └── travel_assistant.py  # Travel planning demo with weather tools
├── frameworks/              # Memory framework integrations
│   ├── memory_backend.py    # Unified backend interface (search/add)
│   ├── telemetry.py         # Opts out of third-party telemetry by default
│   ├── mem0_neptune.py      # Mem0 with Neptune Analytics + Bedrock
│   ├── cognee_neptune.py    # Cognee with Neptune Analytics + Bedrock
│   └── graphiti_neptune.py  # Graphiti with Neptune + AOSS + Bedrock
├── tools/                   # Agent tools and capabilities
│   ├── memory_tool.py       # Strands memory agent (for Streamlit/Python)
│   ├── weather_agent.py     # Weather lookups via NWS API
│   ├── general_assistant.py # General knowledge fallback
│   └── flights.py           # Flight booking via Neptune MCP
├── tests/                   # Unit and integration tests
├── app.py                   # Streamlit web application
├── mcp_server.py            # MCP server (for kiro-cli/Claude Code)
├── load_all_frameworks.py   # Script to load sample data into all frameworks
├── pyproject.toml           # Project dependencies and test config
└── .env.example             # Environment variable template
```

## Running Tests

```bash
# Unit tests (no infrastructure needed)
uv run pytest tests/ -m "not integration"

# Integration tests (requires configured .env with real endpoints)
uv run pytest tests/ -m integration
```

## Memory Frameworks

### Mem0
- Combines vector similarity search with graph relationships (entity extraction + relationship edges)
- Uses Neptune Analytics as a unified graph + vector store
- Keeps each user's memories apart with a `user_id` filter (one shared graph)
- Bedrock-native for both LLM and embedding operations
- On Neptune Analytics, the `score` in Mem0 search results is a distance, so a lower value means closer. Results arrive nearest first, but a similarity threshold applied to `score` gives the wrong answer (see [mem0ai/mem0#7068](https://github.com/mem0ai/mem0/issues/7068))
- Pinned to Mem0 1.x, which retains the Neptune `graph_store`. Mem0 2.x removed it and keeps only the Neptune Analytics vector store, so do not upgrade to 2.x

### Cognee
- Builds rich semantic knowledge graphs from conversational data (typed entities + relationship edges)
- Uses Neptune Analytics as a unified graph + vector store
- LLM-powered entity/relationship extraction during ingestion
- Native Bedrock integration for LLM (Cognee 1.4+), embeddings via Bedrock Titan through litellm
- Slower ingestion but richer graph structure for complex reasoning
- Pinned to `cognee==1.6.17` plus the `cognee-community-hybrid-adapter-neptune` package. Cognee moved its Neptune
  adapters out of core after 1.6.11, and the adapter pins that exact Cognee version. `frameworks` imports the adapter's
  `register` module so the `neptune_analytics` provider is available
- **Does not separate users on Neptune Analytics.** Cognee's dataset names do not isolate users when
  `ENABLE_BACKEND_ACCESS_CONTROL=false`, which Neptune Analytics requires. A search for one user can return another
  user's text. Give each user their own graph (see [User isolation](#user-isolation)) or do not use Cognee for multi-user data

### Graphiti
- Temporal knowledge graphs with evolving entity relationships
- Uses Neptune Database or Neptune Analytics for graph storage (`neptune-db://` or `neptune-graph://` endpoint) and
  OpenSearch Serverless for full-text search indexes
- Bedrock LLM via litellm (native SigV4 auth, no tokens or OpenAI-compatible endpoints)
- Custom `BedrockEmbedder` for Titan Embed V2 (no OpenAI dependency)
- Keeps users apart with a `group_id` per user
- Search ranks with Graphiti's default reciprocal rank fusion. The sample passes a stand-in cross-encoder that raises a clear error if cross-encoder reranking is requested
- The OpenSearch indexes are created on first use. The first add on an empty collection takes about a minute

> **Notes on graphiti-core 1.x:**
> - Graphiti 1.x configures its LLM through an `LLMRuntime`. `frameworks/graphiti_neptune.py` wraps the litellm client
>   in one.
> - The project still patches the Neptune driver's `execute_query` to flatten a nested `params` argument and to drop
>   unreferenced or `None` parameters before they reach the openCypher API.
> - Vector similarity search fetches the candidate embeddings from the graph and computes cosine similarity in Python
>   (with a 0.6 cutoff), rather than using an OpenSearch vector index. This limits scalability to a few thousand
>   entities, and short or loosely worded queries can return nothing.
> - In the version tested (1.0.1) only community nodes were written to OpenSearch, so the full-text indexes stay
>   empty for entities, edges and episodes. OpenSearch is still required, because the search code queries those indexes.

## User isolation

| Framework | How users are kept apart in one graph | Isolation level |
|-----------|---------------------------------------|-----------------|
| **Mem0** | `user_id` filter on every query | Application filter. Tested: one user's search returned only that user's memories |
| **Graphiti** | `group_id` on every node and edge | Application filter. Tested: a search for another user's text returned nothing |
| **Cognee** | Dataset name | **Not isolated on Neptune Analytics.** Tested: results for either user contained both users' text |

A filter inside one graph only works if every code path applies it. For a stronger boundary, give each user their own
Neptune Analytics graph. IAM policies can then allow a user's role to reach only that graph's ARN, and Cognee's lack
of dataset isolation stops mattering. Neptune Analytics Graph Sessions make this affordable, because an idle session
costs only storage.

This project reads one endpoint per framework from the environment, so serving a graph per user needs a small user-to-graph
mapping in your application (create or look up the user's graph, then build the backend with that endpoint).
That mapping is not included. The IAM-per-graph boundary has not been tested here.

## Using Neptune Graph Sessions

[Neptune Graph Sessions](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/graph-sessions.html) are Neptune
Analytics graphs whose compute runs only while the session is working. Mem0, Cognee and Graphiti all ran against a session
in testing, with the `neptune-graph://<graph-id>` endpoint and no code change.

Create a session with boto3 1.44.0 or later (older versions, and older AWS CLI releases, do not support the compute
configuration). The vector dimension must match the embedding model (1024 for Titan Embed V2):

```python
import boto3

neptune = boto3.client("neptune-graph")
graph = neptune.create_graph(
    graphName="agent-memory-alice",
    computeConfiguration={"graphSession": {"minMemory": 4}},
    vectorSearchConfiguration={"dimension": 1024},
    publicConnectivity=False,  # True lets you connect from a laptop; use a private endpoint in production
    deletionProtection=False,
)
print(f"neptune-graph://{graph['id']}")
```

Things to know:
- **Idle behavior.** A session stops after 15 minutes with no traffic and resumes on the next query. In testing, the
  first query after an idle stop took about 7 to 9 seconds. `GetGraph` keeps reporting `AVAILABLE` while compute is
  stopped. Keep client read timeouts above 10 seconds, or retry the first query.
- **Do not call `StopGraph`.** After an explicit stop, queries fail with `ServiceUnavailableException` instead of
  resuming, and only `StartGraph` (about 30 seconds) recovers the session. Let the automatic idle stop do the work.
- **Cost.** Compute is billed per s-NCU-hour while running (about $0.062 per hour in us-east-1 in December 2026, so
  about $0.25 per hour for a 4 s-NCU session) plus storage. Check current pricing.
- **No snapshots.** `CreateGraphSnapshot` is not supported on sessions. To back one up, convert it with `UpdateGraph`
  (`computeConfiguration` with `provisionedGraph`), take a snapshot, and restore it with `RestoreGraphFromSnapshot` and
  `graphSession`. The conversion takes a few minutes and the graph bills at the provisioned rate while it is provisioned.
- **Limits.** Defaults are 25 sessions and 10 active sessions per Region, and no read replicas. Sessions are available in a subset of Regions.
- **Graphiti.** It still needs an OpenSearch Serverless collection even on a session.

## Telemetry

Several of the libraries this project uses can send anonymous usage data to third parties. This project turns that
off by default. `frameworks/telemetry.py` sets the following environment variables before any of the libraries are
imported, and `.streamlit/config.toml` turns off Streamlit's usage statistics:

| Library | Variable | Value set |
|---------|----------|-----------|
| Cognee | `TELEMETRY_DISABLED` | `1` |
| dlt (used by Cognee) | `RUNTIME__DLTHUB_TELEMETRY` | `false` |
| Mem0 | `MEM0_TELEMETRY` | `False` |
| Graphiti | `GRAPHITI_TELEMETRY_ENABLED` | `false` |
| Hugging Face Hub and transformers | `HF_HUB_DISABLE_TELEMETRY` | `1` |
| Streamlit | `STREAMLIT_BROWSER_GATHER_USAGE_STATS` | `false` |
| Cross-tool convention | `DO_NOT_TRACK` | `1` |

A variable that you have already set is left alone, so you can opt back in to any of them. Importing `frameworks`
applies the opt-outs. If you write code that imports `mem0`, `cognee` or `graphiti_core` without importing `frameworks`
first, set these variables yourself. Without the opt-out, Cognee posts usage events to a Cognee-operated endpoint, and Mem0 and
Graphiti send events to PostHog.

## License

This project is part of the AWS Samples repository and follows the MIT-0 license.
