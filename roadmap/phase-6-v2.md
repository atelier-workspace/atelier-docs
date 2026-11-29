# Phase 6: v2

> [Home](../README.md) › [Roadmap](README.md)

Mobile companion, per-page sandboxed AI, handwriting block and whiteboard,
plugins, web clipper, Zen Browser extension.

## Per-page sandboxed AI

| Step | Details |
|---|---|
| Providers | Common interface. Ollama / llama.cpp locally, then Anthropic, OpenAI, Mistral APIs. Keys in the keychain. |
| Scope | `Scope` object (current page by default, explicit widening), shown in the UI. |
| Sandboxed tools | `read_page`, `search_in_scope`, `propose_edit`. Every call is checked against the scope. |
| UX | Side panel per page, suggestions as diffs, local / cloud badge, send log. |
| MCP (exploratory) | Local MCP server exposing only the allowed pages. |
| **Milestone** | **I work on a page with a local model, and it can't see anything else.** |
