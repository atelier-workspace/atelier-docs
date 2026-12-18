# ADR 0088: The sync's icon and its panel

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0083](0083-sync-on-the-local-network.md) §8,
  [ADR 0087](0087-the-workspace-s-list-of-devices.md),
  [sync](../architecture/sync.md).
- **Revises**: [ADR 0087](0087-the-workspace-s-list-of-devices.md) (the
  line at the sidebar's foot becomes an icon with a panel).
- **Implementation**: done (2026-12-18).

## Context

The first real sync, between a Mac and a Linux computer, worked. Using
it showed four things:

1. A device that left the network (the Mac moved to another Wi-Fi)
   showed as connected for a long time, on both sides.
2. Settings › Sync said "… belongs to another workspace": another
   Atelier nearby, on another workspace. That is the usual case, not a
   problem, but it read like one.
3. The "Off" choice of Settings › Sync was pushed out of the panel by
   its long description.
4. The sidebar's line said where the sync stood, but not while it
   worked, nor what went where.

## Decision

- **A lost device shows within about 12 seconds.** Connections send a
  heartbeat every 3 seconds and end after 12 seconds of silence (iroh's
  default: 30). Devices found but not connected are tried again every
  10 seconds (was 20). Meanwhile the icon says "Looking for your other
  devices…".
- **A device of another workspace is not shown** in Settings: only in
  the log. A refusal is shown when the user can act on it (a newer or
  older Atelier) or it explains a device left out (removed).
- **A choice row's text wraps**, so its choices stay in the panel.
- **An icon in the sidebar's footer**, next to Settings, with four
  states (Lucide's cloud icons):
  - *Synced* (`cloud-check`): connected to a device, nothing on its way;
  - *Syncing* (`cloud-sync`): changes or a file on their way, and for
    0.8 s after, since most take a few milliseconds;
  - *Looking* (`cloud`, faded): no other device around;
  - *Issue* (`cloud-exclamation-point`, red): sync couldn't start, this
    device was removed, or a device needs another version of Atelier.

  Its tooltip says it in words. Nothing shows when sync is off.
- **Its panel**: where the sync stands and "Local network"; this device;
  each other device with "Synced", "Syncing…" or "Seen 2 hours ago";
  the last twelve transfers (documents by title, files by size), with
  their direction and a tick once through; "Sync settings…".
- **What it needs below the app:**
  - `atelier-sync` tells `Transferring` and `Transferred`, with which
    device, which way, and what (the documents, or an asset and its
    size);
  - the core keeps when each device was last connected, on this device
    only (`meta` rows `seen/<device>`, never synced:
    `Workspace::sync_device_seen`, `SyncDevice::last_seen`).

## Consequences

- The transfers listed are those of this session: a list kept across
  restarts (the last 30 days) needs a table of its own, left for later.
- An image or a file is listed by its size: its name isn't known where
  the transfer is seen.
- A device on a slow or busy network that misses heartbeats for 12
  seconds is let go, and connects again at the next try.
