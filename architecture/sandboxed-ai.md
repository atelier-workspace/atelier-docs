# Per-page sandboxed AI (v2)

> [Home](../README.md) › [Architecture](README.md)

> Moved to v2 on 2026-10-25: useful, but not an essential. The design below
> is kept for when we get there.

## Goal

Users plug in **any model they want**, quickly:

- **locally**: Ollama, llama.cpp, LM Studio, MLX;
- **with an API key**: Anthropic, OpenAI, Mistral…

And they have the **guarantee** that the model only reaches the page they are
working on, not their whole workspace.

## Principles

1. **The sandbox is enforced by the app, not requested from the model.** The
   model *never* receives data outside its scope. We don't rely on a prompt
   saying "don't look elsewhere".
2. **The default scope is the current page** (without its sub-pages). The user
   can widen it explicitly: add a page, a subtree, a database. The scope is
   always visible.
3. **The agent's tools are limited to the scope**: read the page, search
   *within the scope*, propose changes. No global search, no network, no file
   system.
4. **The agent proposes, the user decides.** Changes arrive as suggestions
   (a diff) to accept or reject.
5. **Transparency**: a clear "🔒 local" or "☁️ sent to <provider>" badge, and a
   log of what was sent to the model.
6. **API keys live in the system keychain** (macOS Keychain, Linux Secret
   Service), never in the synced workspace.
7. **(Exploratory) A sandboxed MCP server**: the app exposes an MCP server
   limited to the allowed pages. External agents (Claude Desktop, etc.) can
   then work on a page without seeing the rest.

## The security principle

**The model has no access: it has a `Scope`.** Every piece of data sent to the
model goes through the scope, and the app checks every read. Even a
"malicious" model, or one hit by a prompt injection, cannot read beyond it,
because that data is simply never handed to it.

```mermaid
sequenceDiagram
    actor U as User
    participant P as AI panel (page X)
    participant S as Scope (page X)
    participant T as Sandboxed tools
    participant L as Model (local or API)

    U->>P: "Summarize this page"
    P->>S: initial context
    S-->>P: content of page X only
    P->>L: prompt + context + available tools
    L->>T: search_in_scope("budget")
    T->>S: page X ∈ scope? → yes
    T-->>L: results limited to page X
    L->>T: read_page(page Y)
    T->>S: page Y ∈ scope? → no
    T-->>L: refused (out of scope)
    L-->>P: answer + propose_edit (diff)
    P->>U: suggestion to accept / reject
```

## Components (core `ai` module, v2)

```rust
struct Scope {
    pages: BTreeSet<PageId>,       // current page by default
    include_subpages: bool,        // explicit widening
    databases: BTreeSet<DatabaseId>,
}

trait Provider {                   // Ollama, llama.cpp, Anthropic, OpenAI, Mistral…
    fn is_local(&self) -> bool;    // drives the 🔒 local / ☁️ cloud badge
    async fn chat(&self, req: ChatRequest) -> Result<ChatStream>;
}
```

- **Tools exposed to the model**: `read_page`, `search_in_scope`, `list_scope`,
  `propose_edit`. No network, file or global search tool.
- **`propose_edit`** changes nothing: it produces a suggestion that the user
  approves. Once accepted, it becomes a normal CRDT operation, present in the
  history.
- **Send log**: the history of every piece of content sent to the model can
  be viewed from the page.
- **API keys**: in the OS keychain, never in the synced workspace.
- **MCP server (exploratory)**: exposes the same tools, with a `Scope` chosen
  by the user when connecting.
