# ADR 0105: Pairing a device on the local network

- **Status**: accepted (2026-12-22)
- **Revised by**: [ADR 0110](0110-one-atelier-across-devices.md).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0083](0083-sync-on-the-local-network.md) (devices,
  discovery, the encrypted connection),
  [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (joining), [ADR 0099](0099-sync-on-the-ipad.md) (devices found by the
  app).
- **Revises**: [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (the recovery phrase is no longer the only way to join).
- **Implementation**: branch `feat/workspaces` of `atelier-core`
  (`src/crypto/pairing.rs`, `atelier-sync/src/pairing.rs`,
  `pairing_search.rs`, `atelier-ffi/src/pairing.rs`), the desktop's
  "Allow / Refuse" window (branch `feat/pairing` of `atelier-desktop`)
  and the iPad's onboarding and settings (branch `feat/settings` of
  `atelier-ipad`).

## Context

Joining a workspace meant typing 24 words on the new device. Alexandre
wants a new device to see the Atelier devices around it and to ask one of
them, which accepts with a click.

## Decision

### 1. A protocol of its own, `atelier/pair/1`

A device that syncs answers it on the same encrypted connections. A new
device browses the network, without announcing itself, asks each device its
name, and asks the one the user picks. The member's app shows the request
and allows or refuses it; allowed, the new device receives the workspace's
id and key, then syncs as usual.

### 2. Six digits, compared by the user

The network proves who holds which device id, not which device the user is
looking at: a third device could pose as "MacBook". Both devices therefore
show a code made from their two ids and a number drawn by each. The new
device commits to its number (sends its hash) before it learns the other's,
so neither side can pick a number to force a code: a device in the middle
has one blind chance in a million per attempt.

Both users' sides confirm: "Allow" on the member, "the codes match" on the
new device before it creates anything.

| Option | Why not |
|---|---|
| No code, "Allow" only | A neighbour could receive the key, or give a workspace of theirs |
| A code typed on the other device | Needs a password-authenticated key exchange, and a new dependency |
| A QR code | A dependency, and a camera on one side |
| **Compare six digits** | **Chosen** |

### 3. What a stranger on the network learns

The name of a device that syncs. Not the workspace's name, and nothing of
its content. Messages are small, waited for a limited time, and one request
is handled at a time.

### 4. A removed device can ask again

The same exchange, on a device that still holds the workspace: it keeps its
copy and takes a new identity.

## Consequences

- The recovery phrase stays the only way back when no other device is
  around. A paired device never sees it.
- The key now travels between devices, inside the encrypted connection,
  once a user allowed it.
- A device on the network can make requests appear one after another on a
  member. There is no limit yet beyond one at a time.
- Removing a device still does not revoke the key (ADR 0109).
