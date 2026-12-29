# Amazon Neptune Generative AI Samples

Sample code, notebooks and workshops that show how to use [Amazon Neptune](https://aws.amazon.com/neptune/) in generative AI applications. The samples cover knowledge graph RAG (GraphRAG), natural language querying, agent memory, the Model Context Protocol (MCP), ontologies and agent guardrails. Most of them use [Amazon Bedrock](https://aws.amazon.com/bedrock/) for models and either Neptune Database or Neptune Analytics for the graph.

## Find a sample

| I want to... | Start here |
| --- | --- |
| Give an AI agent memory that persists across conversations | [Agent memory](./solutions/agent-memory/README.md) (Mem0, Cognee and Graphiti on Neptune) |
| Ask questions of a graph in plain English | [Natural language querying](./natural_language_querying/README.md) (LangChain to openCypher or Gremlin) |
| Let an agent query my Neptune graph through MCP | [Neptune MCP notebooks](./neptune-mcp-servers/README.md#notebooks) (Strands Agents with the Neptune MCP server) |
| Build a knowledge graph from documents for RAG | [GraphRAG Toolkit samples](./solutions/graphrag-toolkit/) and the [LlamaIndex blog series](<./blogs/Knowledge_Graph_Enhanced_RAG_(GraphRAG)_using_Amazon_Neptune_and_LlamaIndex/README.md>) |
| See a complete application | [SBOM chatbot](./solutions/sbom-chatbot/README.md), a Streamlit app that combines natural language queries and GraphRAG |
| Work through hands-on exercises | [Workshops](./workshops/README.md) |
| Keep an AI agent within guardrails, or explain its decisions | [DAT433 agent guardrail](./workshops/dat433-build-a-knowledge-graph-based-agent-guardrail-with-amazon-neptune/) and [DAT408 explainable agents](./workshops/dat408-explainable-ai-agent-observability/README.md) |
| Use an ontology as a semantic layer | [Ontology semantic layer workshop](./workshops/Ontology_Semantic_Layer_KGC/README.md) |

## Repository contents

| Folder | What it contains |
| --- | --- |
| [`solutions`](./solutions/README.md) | Applications you can run in your own account: agent memory, the SBOM chatbots and the GraphRAG Toolkit samples |
| [`workshops`](./workshops/README.md) | Hands-on workshops with exercises, including material from AWS re:Invent sessions |
| [`natural_language_querying`](./natural_language_querying/README.md) | Notebooks for text to openCypher and text to Gremlin |
| [`neptune-mcp-servers`](./neptune-mcp-servers/README.md) | Strands Agents notebooks for the Neptune MCP server, plus two deprecated sample servers with migration notes |
| [`blogs`](./blogs/README.md) | Code that accompanies AWS blog posts |
| [`presentations`](./presentations/README.md) | Slides and demos from conference talks |

## Before you begin

- An AWS account and credentials that can use the services each sample lists.
- An Amazon Neptune [Database cluster](https://docs.aws.amazon.com/neptune/latest/userguide/get-started.html) or [Neptune Analytics graph](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/what-is-neptune-analytics.html). Each sample says which one it needs.
- Access to the Amazon Bedrock models the sample uses. You enable model access in your account and Region.
- Python and [uv](https://docs.astral.sh/uv/) for the Python samples. The supported Python version differs by sample, so check each sample's README.

Every sample folder has its own README with exact setup steps. Running the samples creates AWS resources that incur charges. Delete them when you finish.

## Choosing a Neptune option

| Option | Use it for |
| --- | --- |
| [Neptune Database](https://docs.aws.amazon.com/neptune/latest/userguide/intro.html) | Transactional graph applications with Gremlin, openCypher or SPARQL |
| [Neptune Analytics](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/what-is-neptune-analytics.html) | Graph algorithms, vector search and in-memory analytics with openCypher |
| [Neptune Analytics graph sessions](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/graph-sessions.html) | Intermittent or per-user workloads, where compute runs only while the graph is in use. See the [agent memory README](./solutions/agent-memory/README.md#using-neptune-graph-sessions) for what we learned running memory frameworks on them |

## Related projects

- [GraphRAG Toolkit](https://github.com/awslabs/graphrag-toolkit) for building graph-based RAG applications
- [Amazon Neptune MCP server](https://github.com/awslabs/mcp/tree/main/src/amazon-neptune-mcp-server) for connecting agents to Neptune
- [Neptune Memory](https://github.com/aws/neptune-memory) for persistent agent memory on Neptune Analytics
- [graph-notebook](https://github.com/aws/graph-notebook) and [Graph Explorer](https://github.com/aws/graph-explorer) for querying and visualizing graphs

## Contributing

We welcome community contributions. See [CONTRIBUTING](CONTRIBUTING.md) for more information.

## Reporting issues

File a [GitHub issue](https://github.com/aws-samples/amazon-neptune-generative-ai-samples/issues) for any problem you find in these samples. We prioritize issues based on resource availability. You are also welcome to submit a pull request with a fix.

## Security

See [CONTRIBUTING](CONTRIBUTING.md#security-issue-notifications) for information on reporting security issues.

## License

This library is licensed under the MIT-0 License. See the [LICENSE](LICENSE) file.
