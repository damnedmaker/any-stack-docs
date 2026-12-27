# RAGFlow, Onyx, LightRAG and any-rag

Checked on 2026-12-27, against version 1.1.0 of RAGFlow, 6.0.1 of Onyx and 1.5.8 of LightRAG. Ours is [any-rag](../projects/any-rag.md), version 0.28.3.

All four let a model look things up in your documents. The other three are larger systems that read many formats and write answers. any-rag is a small search service: it reads Markdown and returns passages with their source.

## Who should pick which

**Pick RAGFlow** when your documents are PDFs, scans, office files or tables, and the quality of reading them matters most.

**Pick Onyx** when your knowledge sits in many services such as Confluence, Slack or Google Drive, and people should ask questions in a chat.

**Pick LightRAG** when you want a knowledge graph of people, things and relations, extracted from the text by a model.

**Pick any-rag** when all of these are true:

- your knowledge is Markdown, or you can turn it into Markdown
- the reader is mostly an agent that writes its own answer
- you want to start with one program and one file on a laptop
- you want links between documents that people and agents set on purpose

## Side by side

| Point | RAGFlow 1.1.0 | Onyx 6.0.1 | LightRAG 1.5.8 | any-rag |
|---|---|---|---|---|
| What goes in | [Word, PowerPoint, Excel, images, PDFs, scans, web pages and more, with OCR and layout analysis](https://github.com/infiniflow/ragflow/blob/v1.1.0/README.md) | [Dozens of connectors to other services, and files](https://github.com/onyx-dot-app/onyx/tree/v6.0.1/backend/onyx/connectors) | [Several parsers: MinerU, Docling and its own, with images, tables and formulas](https://github.com/HKUDS/LightRAG/blob/v1.5.8/README.md) | [Markdown only, no connectors](https://github.com/szymonrychu/any-rag/blob/main/docs/limits.md) |
| Written answers | [Yes, with citations and multi-step retrieval](https://github.com/infiniflow/ragflow/blob/v1.1.0/README.md) | [Yes: chat, agents and deep research](https://github.com/onyx-dot-app/onyx/blob/v6.0.1/README.md) | [Yes, written by a query model](https://github.com/HKUDS/LightRAG/blob/v1.5.8/README.md) | [No: passages with citations](https://github.com/szymonrychu/any-rag/blob/main/docs/limits.md) |
| MCP for agents | [Yes, retrieval tools](https://github.com/infiniflow/ragflow/blob/v1.1.0/README.md) | [Yes, with the access rights of the person](https://github.com/onyx-dot-app/onyx/blob/v6.0.1/README.md) | [Documented in the release candidate 1.5.9rc2](https://github.com/HKUDS/LightRAG/blob/v1.5.9rc2/docs/MCPServer.md), a local adapter | [Yes: search, read, store and link](https://github.com/szymonrychu/any-rag/blob/main/docs/quickstart/mcp-stdio.md) |
| What you run | [Docker Compose with Elasticsearch, MySQL, MinIO and more by default](https://github.com/infiniflow/ragflow/blob/v1.1.0/docker/README.md); [4 CPU cores, 16 GB RAM and 50 GB disk recommended to start](https://github.com/infiniflow/ragflow/blob/v1.1.0/README.md) | [Standard: with background workers, Redis and MinIO. Lite: under 1 GB of memory, but it cannot index documents](https://github.com/onyx-dot-app/onyx/blob/v6.0.1/README.md) | [One server with local files for tests; PostgreSQL recommended for large production data](https://github.com/HKUDS/LightRAG/blob/v1.5.8/README.md) | [One program with SQLite, or Postgres for a team](https://github.com/szymonrychu/any-rag/blob/main/docs/running/README.md) |
| License | [Apache-2.0](https://github.com/infiniflow/ragflow/blob/v1.1.0/LICENSE) | [MIT, except the `ee` directories, which have an enterprise license](https://github.com/onyx-dot-app/onyx/blob/v6.0.1/LICENSE) | [MIT](https://github.com/HKUDS/LightRAG/blob/v1.5.8/LICENSE) | [Apache-2.0](https://github.com/szymonrychu/any-rag/blob/main/LICENSE) |

## Two ways to connect documents

LightRAG builds its graph for you: a language model reads [every chunk of text](https://github.com/HKUDS/LightRAG/blob/v1.5.8/README.md) and extracts entities and relations. You write no links, and you pay one model call per chunk.

In any-rag a link is a [statement someone made](https://github.com/szymonrychu/any-rag/blob/main/docs/concepts.md#what-connects-documents): this document builds on that one, or contradicts it. No language model is needed to index; a small embedding model runs inside the program. The price: no typed links are found for you. The web UI can draw similar documents as neighbours, but does not say how they relate.

## What any-rag does not do

- It reads no PDF, office file or image, and does no OCR.
- It pulls nothing from other services.
- It has a web page for search, but no chat.
- Its built-in model is small. For a large collection you need an [embedding service](https://github.com/szymonrychu/any-rag/blob/main/docs/guides/embedders.md).

We make no claim about search quality against the others. We have measured only our own, [on a small set](https://github.com/szymonrychu/any-rag/blob/main/docs/eval/README.md).

## Corrections

If something is wrong or out of date, [open an issue](https://github.com/szymonrychu/any-stack-docs/issues).
