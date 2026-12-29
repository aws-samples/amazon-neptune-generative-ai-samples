# Sample Solutions
This folder contains sample solutions that use generative AI tools and techniques. You can run them in your own environment.

## `agent-memory` - Use agent memory frameworks with Amazon Neptune

This folder contains sample code that shows how to use the Cognee, Graphiti and Mem0 agent memory frameworks with Amazon Neptune, including on Neptune Analytics graph sessions. See the [agent-memory README](./agent-memory/README.md).

## `sbom-chatbot` - Analyze Software Bill Of Materials (SBOM) using Generative AI with Amazon Neptune

This folder contains a sample application built on Streamlit that shows how you can use Amazon Neptune with different Generative AI techniques to run:

- Natural Language Queries (open world) - Using Amazon Bedrock Foundation models, your natural language question will be converted into an openCypher query, which will then be run, and results returned.
- Natural Language Queries (closed world) - Using Amazon Bedrock Foundation models, your natural language question will have the key entities extracted , which are then be run using templated queries, and results returned.
- Knowledge Graph Enhanced RAG (GraphRAG) - Using Amazon Bedrock Foundation models, your natural language question will be answered using a combination of Knowledge Graph queries and Vector similarity. This data will then be sent to the LLM for summarization and results returned.

See the [sbom-chatbot README](./sbom-chatbot/README.md).

## `sbom-pgi-chatbot` - A LlamaIndex version of the SBOM chatbot

This folder contains a second version of the SBOM chatbot. It uses the same kinds of queries and the same SBOM data, and it includes the saved LlamaIndex indexes in `persist/` so the application doesn't need to rebuild them. See the [sbom-pgi-chatbot README](./sbom-pgi-chatbot/README.md).

## `graphrag-toolkit` - Use the GraphRAG toolkit to create a knowledge graph in Amazon Neptune

This folder contains sample code for building solutions with the [GraphRAG Toolkit](https://github.com/awslabs/graphrag-toolkit/tree/main).

It has two folders:

- [`batch_processing_script`](./graphrag-toolkit/batch_processing_script) - a sample script that you can run from any Python 3.11 command-line environment. It creates a knowledge graph in [Amazon Neptune](https://aws.amazon.com/neptune/) from PDF files on the file system, using the GraphRAG Toolkit.
- [`notebooks`](./graphrag-toolkit/notebooks) - sample Jupyter notebooks that show how to use the GraphRAG Toolkit with Amazon Neptune and Amazon OpenSearch Serverless.

## Neptune MCP server notebooks

The notebooks that use the Neptune MCP server for conversational graph analytics now live in [`neptune-mcp-servers/notebooks`](../neptune-mcp-servers/README.md#notebooks). They use Strands Agents with the [Amazon Neptune MCP server](https://github.com/awslabs/mcp/tree/main/src/amazon-neptune-mcp-server) to build a knowledge graph and ask natural language questions of it.
