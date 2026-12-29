# Amazon Neptune MCP Server

## 🌟 Overview

A Model Context Protocol (MCP) server for [Amazon Neptune](https://aws.amazon.com/neptune/) that supports both Neptune Database and Neptune Analytics.

## Available Servers

This repo contains the following MCP servers:

### [Neptune Query Server](./neptune-query/README.md) (Deprecated)

> [!WARNING]
> This server is deprecated and no longer maintained. Use the official
> [Amazon Neptune MCP Server](https://awslabs.github.io/mcp/servers/amazon-neptune-mcp-server/)
> ([`awslabs.amazon-neptune-mcp-server`](https://pypi.org/project/awslabs.amazon-neptune-mcp-server/))
> from the [AWS Labs MCP repository](https://github.com/awslabs/mcp/tree/main/src/amazon-neptune-mcp-server),
> which provides the same capabilities. See the [migration notes](./neptune-query/README.md#migrating-to-the-official-server).

A server that allows for running queries on Amazon Neptune.

- Run openCypher/Gremlin queries on a Neptune Database
- Run openCypher queries on Neptune Analytics
- Get the schema of the graph


### [Neptune Memory Server](./neptune-memory/README.md) (Deprecated)

> [!WARNING]
> This server is deprecated and no longer maintained. Use
> [Neptune Memory](https://github.com/aws/neptune-memory) (`aws/neptune-memory`) instead.

A basic server implementation that provides a knowledge graph based persistent memory system running on Amazon Neptune.  This allows your applications to remember information about the user and interactions across chats.

## Notebooks

These notebooks use Strands Agents with the official [Amazon Neptune MCP Server](https://github.com/awslabs/mcp/tree/main/src/amazon-neptune-mcp-server) (`awslabs.amazon-neptune-mcp-server`), which they start with `uvx`:

- [Getting started using Strands Agents and Neptune MCP](./notebooks/Getting%20started%20using%20Strands%20Agents%20and%20Neptune%20MCP.ipynb) builds a knowledge graph from Neptune documentation and answers questions over it.
- [Strands Agents with Neptune MCP Exercise](./notebooks/Strands%20Agents%20with%20Neptune%20MCP%20Exercise.ipynb) uses an agent to check graph status, discover the schema and analyze graph data.

## Connecting to Neptune from a Local machine
To connect to your Neptune instance the machine that your MCP server is running on needs to have access to reach your Neptune instance.

When connecting the graph notebook to Neptune via a private endpoint, make sure you have a network setup to communicate to the VPC that Neptune runs on. If not, you can follow this [guide](https://github.com/aws/graph-notebook/tree/main/additional-databases/neptune).

If you are using Neptune Analytics this can achive this through enabling public connectivity as shown in this [guide](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/gettingStarted-connecting.html).
