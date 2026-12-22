# ADR 0097: Sync on the iPad, and devices found by the app

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0083](0083-sync-on-the-local-network.md) (how a device
  is announced and found), [ADR 0093](0093-the-ipad-app.md) (the iPad had
  no sync).
- **Builds on**: [ADR 0085](0085-sync-packets-and-exchange-as-built.md)
  (the packets and the exchange),
  [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (joining), [ADR 0087](0087-the-workspace-s-list-of-devices.md) (the list
  of devices).
- **Implementation**: branches `feat/ipad-sync` of `atelier-core`
  (`atelier-sync/src/local_network.rs`, `names.rs`, `service.rs`;
  `atelier-ffi/src/sync.rs`, `join.rs`), `atelier-desktop` and
  `atelier-ipad` (`app/Sources/Sync/`).

## Context

A whiteboard drawn on the iPad must appear on the computer, and the other
way round. The core's sync already merges whiteboards, but three things
stood between the two:

- **iOS forbids an app its own mDNS.** Sending and hearing multicast
  packets needs an entitlement Apple gives case by case, never to a free
  account. An app may only ask the system's Bonjour.
- **The desktop's announcement could be seen by Bonjour, not resolved**:
  the service showed up, its address never came. An iPad would have known
  that a computer was there, and not where.
- **The desktop did not know what the iPad draws**: ink with a width at
  each point, sticky notes.

## Decision

### 1. The app may find the devices itself

`atelier-sync` keeps its own discovery on the desktop. With
`SyncConfig.local_network` off, it does none: the app announces what
`SyncService::announcement` says (a name and a port), and passes on what it
finds with `found` and `lost`. The iPad does it with the system's Bonjour
(`Bonjour.swift`).

A name found this way is trusted for nothing. The connection is still
encrypted, the other device must still prove it has the workspace key, and
a removed device is still refused.

### 2. The desktop announces itself with `mdns-sd`

It replaces `iroh-mdns-address-lookup` in `atelier-sync`. Its announcement
is a complete Bonjour service, which the iPad resolves. Names and service
type stay the same.

| Option | Why not |
|---|---|
| Keep the library, ask Apple for the entitlement | Not given to a free account; a delay we don't control |
| Type the computer's address on the iPad | It changes with the network |
| Call the system's Bonjour on the desktop too | Different on each system; Linux may have none |
| **`mdns-sd`** (MIT or Apache-2.0, pure Rust) | **Chosen**: one library for the three systems |

### 3. `atelier-ffi` runs the sync on the core's thread

`start_sync`, `stop_sync`, `device_found`, `device_lost`, `sync_status`, and
a listener told when the status changes and when documents were received.
The core's thread answers the network between two calls of the app.
**During a drag, the received changes wait** until the finger lifts: a merge
halfway would move what is under it.

### 4. Joining: the 24 words, with completion

`WorkspaceJoin` looks for the workspace, and opens it once a device
answered. Four letters are enough to know a word. A QR code shown by the
computer is left for later: it needs a dependency on the desktop, and shows
the phrase on a screen.

The phrase can't be found again from the key. It is therefore shown once,
when a workspace is made, on the iPad as on the computer.

### 5. A joined workspace is a second one

The sample workspace stays. Each joined workspace has a folder of its own,
and the sidebar's title switches between them. A sample workspace made
before its phrase was shown does not sync: nobody could join it.

### 6. The sync stops when the app leaves the screen

iOS suspends the app and closes its sockets. The sync stops two seconds
after, and starts again when the app comes back; both sides then exchange
what they lack.

### 7. The board is read again when the hand is off it

Changes are merged at once, but the screen waits for the end of a stroke, a
gesture or a text being typed. The ink is drawn again only if it changed.

### 8. The desktop draws the iPad's ink and notes

- A line with a width at each point becomes a ribbon; the engine's edge is
  taken off its width (ADR 0093), and its transform applied.
- See-through inks have one width: the pieces of a ribbon overlap, and
  would show.
- A sticky note is drawn as paper: its own colour, a shadow, no outline.
- Moving an element takes the ink written on it along.

## Consequences

- **A workspace opened by this version can't be opened by 0.1.0 any more**
  (layouts 24 and 25), and 0.1.0 can't sync with it. Every device must be
  updated: the app says which one.
- Both apps must be open, on the same network, for a change to go over.
- The iPad asks for the local network the first time a workspace syncs. If
  it is refused, Settings › Sync says so.
- The desktop does not draw the grain of the pencil, the crayon and
  watercolour, nor what an eraser cut out of a stroke (the iPad's eraser
  takes whole strokes, so nothing makes such a stroke today).
- Renaming and removing a device are still done on the desktop.
- Tests: two devices drawing on one whiteboard in any order end up with the
  same one (a property test in the core); two devices joining and syncing
  through `atelier-ffi` over a real connection; the system's Bonjour
  resolving the desktop's announcement (`--ignored`, on a Mac).
