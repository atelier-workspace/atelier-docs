# ADR 0104: Several workspaces on a device

- **Status**: accepted (2026-12-22)
- **Revised by**: [ADR 0106](0106-one-atelier-across-devices.md).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0003](0003-encrypted-local-database.md) (the workspace
  folder and its keys), [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (joining), [ADR 0099](0099-sync-on-the-ipad.md) (the iPad keeps several).
- **Revises**: [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (a joined copy is a new device).
- **Implementation**: branch `feat/workspaces` of `atelier-core`
  (`storage/library.rs`, `atelier-ffi/src/library.rs`), the iPad's
  screens (branch `feat/settings` of `atelier-ipad`) and the desktop's
  (branch `feat/pairing` of `atelier-desktop`: `workspaces.rs`,
  `editor/workspace_switcher.rs`, `pairing_join.rs`).

## Context

The iPad keeps several workspaces, but everything about them was written in
Swift: the desktop, which already stores each workspace in a folder of its
own, only ever opens the oldest one. Two bugs came with it: a device removed
from a workspace stayed removed after joining it again, and the iPad could
join twice the same workspace, two copies sharing one set of keys.

## Decision

### 1. The core lists and removes workspaces

It reads what a folder holds without opening the workspace, lists the
folders under a root, and takes a workspace off a device (its folder, then
its keys). Making and joining one are what they were. Only the open
workspace syncs.

### 2. No list of names in clear

A name is read from the encrypted database with the key the device keeps.
It is unknown while the workspace is open (the app has it then) or without
its key.

| Option | Why not |
|---|---|
| A file listing the names | A name can say a lot, and it would be readable without any key |
| A file per folder, encrypted | A second copy to keep true |
| **Read it in the database** | **Chosen**: nothing new on disk |

### 3. One copy of a workspace per device

The keys file says, without the database, whether a recovery phrase opens a
folder. Joining asks first, and refuses a workspace already there.

### 4. A copy joined again is a new device

Joining draws a new sync secret in place of one an earlier copy left in the
keychain. The old entry of the list of devices stays until someone removes
it.

## Consequences

- A key vault must now be able to forget a workspace's keys.
- Removing a workspace never touches the other devices. From the iPad it
  also deletes its local backups; the desktop keeps them.
- The desktop shows one workspace at a time: switching, adding and removing
  restart the app.
- Removing a device from a workspace stops its sync, but does not take its
  key back: a lost device keeps what it has. Real revocation would need a
  new workspace key.
