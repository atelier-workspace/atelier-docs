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
   then work on a page without seeing the rest. Its
   [rules](#rules-for-the-api-and-the-mcp-server) are written below.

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

## Rules for the API and the MCP server

*Written on 2026-12-14, nothing built.* These are design rules, decided now
so they are not redone when an agent first writes into a workspace. They come
from our own principles above and from a study of how another app does it
([Lydie in depth](../research/lydie-deep-dive.md), sections 3 and 10). When
we build the server, an ADR takes the decisions again and may change them.

### The door and who comes through it

1. **One door.** The server is a thin layer on the core's public API
   (the apps already talk to the core only through it). A tool never reaches
   the store, and there is no second implementation of any change.
2. **An agent is never the user.** Every change made through the server runs
   as `Actor::Agent { name }`
   ([ADR 0063](../adr/0063-who-made-a-change.md)), with the name of the
   connected app. The page shows whose work it is.
3. **The agent's work has its own undo.** Its steps never join the user's
   Cmd+Z stack. The changes of one connection form a *session* (it ends after
   a pause, 30 minutes to start with), and a session is reviewed and undone
   as one step, skipping what someone else changed since.
4. **Local only.** The server listens on this computer only (standard input
   and output, or `127.0.0.1`), and is started by the user. No relay, no
   cloud, nothing reachable from the network.

### What a tool may do

5. **The scope comes first.** Every tool goes through the `Scope`. What is
   out of it answers `not_found`, never "forbidden", so an agent cannot learn
   that a page exists. A page or database the user marks **private** is in no
   scope at all, whatever the user adds (to decide: it is the same idea as a
   locked database).
6. **Propose by default.** The first tools only read, or *propose* an edit
   the user accepts (principle 4). Writing directly is a switch the user turns
   on **per connection**, off by default, and it stays inside the scope.
7. **One tool, one task.** Each tool does one thing and is either a read or a
   write; destructive ones are labelled. Tools are chosen for what an agent
   wants to do ("add a row", "edit a block"), not one per internal operation.
   A first list, to refine:

   | Kind | Tools |
   |---|---|
   | Read | `list_scope`, `read_page`, `search_in_scope`, `list_backlinks`, `query_database` |
   | Propose | `propose_edit` |
   | Write (switch on) | `edit_page`, `create_page`, `add_row`, `set_value`, `move_to_bin` |

8. **Names as well as ids.** A tool accepts a page or a property by title or
   name; an ambiguous name fails and lists the candidates. Unknown input
   fields are an error with a hint, not silently ignored.
9. **Precise edits, never a whole page.** A write names the text to replace
   (`replace`, `insert_before`, `insert_after`, `append`). The text must
   match exactly once, all edits apply or none, and the write carries the
   `expected_version` of the page the agent read: if someone typed since, it
   is a conflict, not an overwrite. (This needs a revision number per
   document; the workspace's one number is not enough.)
10. **What an agent can never do**, whatever the switch: delete for good
    (empty the Bin, purge), change or show the keys, the passphrase or the
    recovery phrase, lock or unlock a database, export or back up, widen its
    own scope, touch settings or sync. Deleting means "move to the Bin",
    which can be undone.

### What comes back

11. **One error shape**: `code`, `message`, `hint`, `details`. An agent
    chooses what to do from the `code`: `invalid_input`, `not_found`,
    `forbidden` (a permission it lacks), `conflict` (stale version),
    `rate_limited` (with when to retry), `internal`. A success can carry a
    `warnings` list.
12. **Results come in parts**: a page or a database too big for one answer is
    returned by window (offset and limit), with a `has_more` flag.
13. **Every document result carries its link** (an `atelier://` address), so
    an agent can send the user to the page.

### Trust and transparency

14. **The connection is a credential.** Connecting prints a token once; only
    its hash is stored, the token itself is not kept in the workspace. Scopes
    of a token: read, write, and a **capture-only** one that can add to an
    inbox page and read nothing. The user sees a list of connected agents
    (name, scope, last activity) and revokes one at once.
15. **Everything is logged, where the user reads it.** Each call (tool, scope,
    actor, result) joins the send log of principle 5, and secrets in a call's
    input are redacted there.
16. **Tests that must exist before the first write tool**: a tool never
    returns anything out of its scope, never changes anything as `User`, an
    undo of a session puts the page back exactly, and a stale
    `expected_version` never overwrites.

### If a network API ever comes

Not planned (the sync server has its own design, [sync](sync.md)). If it
does, it follows the same rules, and adds a **date-based version** in a
header (not in the address), tokens that expire, and OAuth for apps.

