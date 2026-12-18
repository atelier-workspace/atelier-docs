# ADR 0085: The sync packets and the exchange, as built

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0083](0083-sync-on-the-local-network.md) (sync on
  the local network), [ADR 0084](0084-a-writer-of-its-own-for-each-copy.md),
  [sync](../architecture/sync.md).
- **Revises**: [ADR 0083](0083-sync-on-the-local-network.md) §4 (the
  packet's header), §5 (the proof is an HMAC, not a signature) and §6
  (what is sent after a save).
- **Revised by**: [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (the sync keys no longer use the workspace's id; the `About` message).
- **Implementation**: done (2026-12-18), but for the app's side.

## Context

Building the packets and the exchange showed three places where ADR 0083
can be simpler, or was not precise enough.

## Decisions

1. **The proof is an HMAC.** ADR 0083 §5 had each device *sign* with a
   key derived from the workspace key. Both devices hold the same key: a
   signature (a private key to sign, a public one to check) adds nothing
   an HMAC-SHA256 doesn't give, with one less algorithm. The proof covers
   the prover's id, the verifier's id (each with its length) and the
   challenge the verifier drew: it can't be sent back, passed on to a
   third device, or used for another connection.
2. **A packet carries a message, not one document.** ADR 0083 §4 put a
   document id and the sender in the header. The core already exchanges
   batches (`SyncVersions`, `SyncChanges`), and the connection already
   says who the sender is. The header is `ATSY`, the packet format and
   the sender's layout; the whole message is sealed, authenticated with
   the header.
3. **After a save, the device says so** (`SyncMessage::ChangesSaved`):
   the other answers with its versions and gets what it lacks. Sending
   one's own versions only asks for what *one* lacks: the first build did
   that, and the other device never got the new changes.
4. **Until joining exists, any device that proves the workspace is synced
   with**: the list of paired devices (`sync_peers`) comes with joining.
   A device that fails the proof is not tried again until the app
   restarts.

## Consequences

- One less dependency than a signature would need; the proof's keys
  come from the same derivation as the packets'.
- A packet can be up to a whole workspace (a frame is refused past
  256 MB): fine for the local network, to revisit for a cloud folder.
