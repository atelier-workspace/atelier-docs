# ADR 0063: Who made a change: an actor on every undo step

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0005](0005-undo-with-page-snapshots.md) (steps now know
  who made them).
- **Builds on**: [research: Lydie in depth](../research/lydie-deep-dive.md)
  (agent sessions, undo per actor),
  [per-page sandboxed AI](../architecture/sandboxed-ai.md).
- **Implementation**: 2026-12-14. `Actor` and `Workspace::start_undo_step_as`,
  `Workspace::undo_actor` in `atelier-core/src/workspace/history.rs`; the
  import of `atelier-desktop/src/editor/import_screen.rs` starts its step as
  `Actor::Import`.

## Context

Until now an undo step had no author, because the user was the only one
changing the workspace. Three things will change that:

- the **import** already changes many documents at once, and is one step;
- the **per-page sandboxed AI** (v2) will make changes, accepted by the user,
  and an outside agent through the exploratory MCP server could make some
  directly;
- **sync** (v1) will bring changes from other devices.

The study of Lydie shows a way: every change records its author, an agent's
work has its own undo, and a session of an agent's work is reverted as one
step. We have no change log to attach an author to (a change is an edit of a
document, then a save of the whole document), so the first question is what
"author" can mean today at a small cost.

## Options considered

### A. An actor on the undo step, in memory (chosen)

Each step is started as an actor: the user, the import, or a named agent.
Nothing is saved.

- ✅ No change to the saved format (no version to raise, no migration).
- ✅ Gives the words and the hook the AI and the sync need.
- ⚠️ Forgotten when the app quits, like the undo steps themselves.

### B. A saved "last edited by" on each document

Shown as "edited by X" and usable to find what an agent touched.

- ✅ Survives a restart.
- ❌ Changes the page format (16 to 17) with an upgrade on opening (ADR 0037).
- ❌ Nothing would show or use it yet: only the user edits.

### C. A saved activity log (who, when, what)

The base of a version history and of sync.

- ✅ The complete answer.
- ❌ A feature of its own, tied to the design of sync. Not now.

## Decision

**Option A.** B and C wait for the AI or the sync, which will say what they
need.

- `Actor` has three values: `User` (the default), `Import`, and
  `Agent { name }`.
- `start_undo_step` keeps its signature and means "the user". The new
  `start_undo_step_as(actor, caret, kind)` takes the actor. So the forty
  or so places of the app that start a step do not change.
- **An action never joins the open step of another actor**, even typing in the
  same block. Each actor's work stays in steps of its own.
- Undoing or redoing a step keeps its actor: redoing is still the work of
  whoever made it.
- `undo_actor()` says who made the step Cmd+Z would take back.
- **Rules for the AI and the agents, decided now so they are not redone:**
  1. a suggestion accepted by the user is the user's change, marked as
     coming from the agent in a way to decide with the AI's design;
  2. an agent that writes directly (the outside MCP server) always acts
     through `Actor::Agent`, never as `User`;
  3. when agents write, their changes go on their own stack, not on the
     user's Cmd+Z, and a whole session of an agent's work can be undone as
     one step (to design with the AI);
  4. what is saved on disk (options B or C) is decided then.

## Consequences

- No saved format changes. No new dependency.
- The desktop app does not show the actor yet. Nothing acts on it beyond
  keeping steps apart.
- The stack is still one for the whole workspace, with 100 steps (ADR 0005).
  Separate stacks per actor come with the first agent that writes.
- The sync may replace this history with its own (see
  [sync](../architecture/sync.md)); the actor then moves to that history.
