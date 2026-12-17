# ADR 0081: Sync's first choices: merging by block, local-only content, the local network first

- **Status**: accepted (2026-12-17)
- **Deciders**: Alexandre, Claude
- **Builds on**: [sync](../architecture/sync.md),
  [ADR 0004](0004-pages-and-block-tree.md) (blocks with stable ids),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (upgrades),
  [ADR 0063](0063-who-made-a-change.md) (who made a change),
  [ADR 0079](0079-page-history.md) (page history).
- **Revises**: the build order of transports in
  [sync](../architecture/sync.md) (it put the cloud folder first and
  peer to peer last).
- **Implementation**: a throwaway prototype comparing Loro and Automerge,
  outside the repositories (`sync-prototype/`, next to them), started on
  2026-12-17. Its results and the shape of the storage will be a later ADR.

## Context

Sync is the v1's second focus. Before the prototype that picks the CRDT
library (Loro or Automerge), three choices change what the prototype must
measure: how finely two devices' changes are merged, whether some content
can stay on one device, and which way of carrying changes comes first.

## Decisions

### 1. Merging by block, by default

- The smallest thing sync merges is **a block** (and, the same way, a
  database row's value of one property, an element of a whiteboard).
  When two devices change **different blocks** of the same page, both
  changes are kept. When they change **the same block** at the same time,
  one whole version of that block wins, the same one on every device.
- Moves, insertions and deletions of blocks are merged one by one: adding
  a block on one device and another block on the other keeps both.
- Merging inside a block's text, letter by letter, is not done for now.
  The CRDT chosen should not rule it out later.
- **The safety net is the local page history**
  ([ADR 0079](0079-page-history.md)): it stays local to each device and is
  not replaced by sync. **When a merge replaces a block that holds a
  change of this device not seen by the other one, the page is archived
  as a version first**, so the lost text can always be found again in
  this device's history.

### 2. Content that stays on one device ("local only")

- A **block**, a **page**, a **database** or a **whiteboard** can be set
  to not sync its content.
- **The setting itself is synced**, not the content: the other devices
  know the block or document exists, where it is, and that its content is
  kept on another device, and show it as such.
- Left for the storage ADR, after the prototype: whether a local-only
  document's title and icon are synced; whether its sub-documents follow
  its setting; what happens to the content when the setting is turned off
  again (the device that has it sends it).
- The prototype checks that no byte of a local-only content leaves the
  device.

### 3. The local network first, then a cloud folder

Build order of the transports:

1. **Peer to peer on the local network**: devices of the same workspace
   find each other on the same network and exchange their changes
   directly, with no server. Both have to be on at the same time.
2. **A cloud folder**: a folder kept in step by Dropbox, Google Drive,
   Proton Drive, iCloud Drive or Syncthing, through their own apps. Atelier
   only writes its encrypted packets into it.
3. Then, as before: S3 or WebDAV, a personal mailbox, peer to peer over
   the Internet.

The v1 asks for at least two methods: the first two are these.

## Options considered

### Merging

- **By letter** (a text CRDT in each block): no typed letter is ever
  lost, but the text model and its marks (styles, mentions) must become a
  CRDT; heavier, and the hardest part to get right.
- **By block** (chosen): simple, close to how the editor already thinks
  (blocks with stable ids); a concurrent edit of the same block keeps one
  side, and the history keeps the other.
- **By document** (the last device to save wins the whole page): loses too
  much.

### First transport

- **Cloud folder first** (the previous order): works on every computer
  with a cloud app, also when the devices are never on together; but each
  cloud app syncs with its own delays and behaviours.
- **Local network first** (chosen): no third party at all, immediate, and
  it tests the engine on two live devices; it needs both devices on at the
  same time, which a cloud folder will then cover.

## Consequences

- The prototype models a page as a list of block ids plus one value per
  block, a database row as one value per property, a whiteboard as one
  value per element; it measures size and speed on our documents and
  checks that concurrent changes converge.
- The merge must tell the page history when it replaces a local change:
  a new hook between sync and [ADR 0079](0079-page-history.md).
- The "local only" setting needs a word in the
  [glossary](../glossary.md) and a place in the interface (the block menu
  and the document menu), to design with the storage ADR.
- Peer to peer on the local network needs discovery (mDNS) and a direct
  encrypted connection: a dependency to choose (iroh does both); the
  network code stays out of the core.
- On the iPad (v2), the local network alone is not enough (iOS stops apps
  in the background): the cloud folder covers it.
