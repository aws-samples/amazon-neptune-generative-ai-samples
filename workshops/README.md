# Workshops
This folder contains code, notebooks and text that support workshops made available to customers:

## `Building Generative AI applications` - [Building Generative AI applications using knowledge graphs in Amazon Neptune](./Building_Generative_AI_applications/README.md)

In this workshop, attendees will leverage generative AI technologies and knowledge graphs to build applications on Amazon Neptune that use Software Bill Of Materials (SBOM) data to query an existing graph using natural language questions and construct a knowledge graph to enhance RAG applications (GraphRAG). By the end of this workshop we will have all the pieces needed to build a chatbot application demonstrating these techniques using LlamaIndex, Amazon Bedrock, and Amazon Neptune.

## `Ontology_Semantic_Layer_KGC` - [Ontology as a Semantic Layer for Agentic AI Applications](./Ontology_Semantic_Layer_KGC/README.md)

A hands-on workshop that shows how an ontology-based semantic layer gives AI applications structure, reasoning and explainability, using Amazon Neptune and Amazon Bedrock.

## `dat433-build-a-knowledge-graph-based-agent-guardrail-with-amazon-neptune` - [Build a knowledge graph-based agent guardrail with Amazon Neptune](./dat433-build-a-knowledge-graph-based-agent-guardrail-with-amazon-neptune/README.md)

The workshop from AWS re:Invent session DAT433, packaged to deploy in your own account. You add a hook in front of an agent's tools that runs before every tool call, then teach it rules that walk a supplier knowledge graph in Amazon Neptune (including an ownership rule written in openCypher). You then test the guard and deploy it to Amazon Bedrock AgentCore Runtime.

## `dat408-explainable-ai-agent-observability` - [Explainable AI agents: decision evidence with DynamoDB and Neptune](./dat408-explainable-ai-agent-observability/README.md)

The code from AWS re:Invent builders' session DAT408, packaged to run in your own account. It deploys an AI underwriting agent on Amazon Bedrock AgentCore Runtime that records what it read and said in Amazon DynamoDB. A stream projects each decision into an Amazon Neptune Analytics graph, and four notebooks walk through the design decisions behind decision evidence an auditor can read.
