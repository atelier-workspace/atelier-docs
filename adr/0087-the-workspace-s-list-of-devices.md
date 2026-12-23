# ADR 0087: The workspace's list of devices

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0083](0083-sync-on-the-local-network.md) §8
  (what the user sees), [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md),
  [sync](../architecture/sync.md).
- **Revises**: [ADR 0083](0083-sync-on-the-local-network.md) (where the
  paired devices are kept: `sync_peers` held only version vectors).
- **Implementation**: done (2026-12-18).
- **Revised by**: [ADR 0088](0088-the-sync-icon-and-its-panel.md) (the
  line at the sidebar's foot becomes an icon with a panel), [ADR 0110](0110-one-atelier-across-devices.md).

## Context

Until now any device that proved it holds the workspace key synced, and
Settings › Sync named devices by a short id ("989dbe5f95"). ADR 0083 §8
asks for this device's name, the other devices, "Remove this device",
and a discreet state near the sidebar.

Three questions were open (answered by Alexandre, 2026-12-18):

1. **Where the list lives.** Each device keeps its own list, or the
   list is part of the workspace and syncs.
2. **How a device is named.** The computer's name, editable or not.
3. **The state near the sidebar.** A line with words, an icon only, or
   nothing yet.

## Options

1. **A list on each device** (a table of its own, never synced).
   Simple, but removing a device on the Mac doesn't stop it syncing
   with the Linux: the removed device still gets everything through
   another one.
2. **A list in the workspace's own Loro document**, synced like its
   name and favourites. A removal reaches every device; a name given on
   one device shows on all.

## Decision

Option 2.

- **The list** is a Loro map `devices` in the workspace's document. Each
  device has two keys, `<id>/name` and `<id>/removed`, so a name changed
  on one device and a removal on another both stay. A device's id is the
  public half of its sync secret (`SyncDeviceId`, 32 bytes, the id it
  proves itself with). A removal can't be undone: the device would have
  to join again with a new secret.
- **Naming.** The first time it syncs, a device names itself with the
  computer's name (macOS: its Computer Name; Linux: the host name;
  Windows: `COMPUTERNAME`), unless it already has one. Settings › Sync
  renames it; the name syncs.
- **Removing.** "Remove", then "Remove for good" in Settings › Sync. The
  device is marked removed in the workspace and let go at once. Every
  device that knows it refuses it from then on: after the proof, a
  device asks the app whether the other was removed; if so, it sends
  `SyncMessage::Removed` (packet format 4, protocol `atelier/sync/4`)
  and waits, two seconds at most, for the other to hang up. The removed
  device stops syncing, marks itself removed in its own copy (so it
  doesn't start again), and says so. It keeps what it had: cutting it
  off for good needs a new key, still left for later (ADR 0083 §8).
- **The state near the sidebar**: one line at the sidebar's foot, a dot
  and a few words: "Synced with MacBook", "No other device around",
  "Sync stopped", "Removed from this workspace". A click opens Settings
  on its Sync section. Nothing shows when sync is off or the workspace
  doesn't sync. "Syncing…" is left out: on a local network an exchange
  takes well under a second.

## Consequences

- The list is kept in the workspace's copy only, not in the index:
  should that copy be rebuilt from the index (a damaged copy), it
  starts from the changes of the save that rebuilds it, and gets the
  rest back from the other devices.
- A device that hasn't synced since this version has no name: the list
  shows it once it syncs.
- Older Atelier versions don't speak `atelier/sync/4`: devices must be
  updated together (as for every protocol change before the first
  release).
- The computer's name is read from the system: no new dependency.
