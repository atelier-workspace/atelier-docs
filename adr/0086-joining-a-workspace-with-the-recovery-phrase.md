# ADR 0086: Joining a workspace with the recovery phrase

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Revised by**: [ADR 0109](0109-several-workspaces-on-a-device.md)
  (a joined copy is a new device),
  [ADR 0105](0105-pairing-a-device-on-the-local-network.md) (joining
  without the phrase), [ADR 0110](0110-one-atelier-across-devices.md).
- **Builds on**: [ADR 0083](0083-sync-on-the-local-network.md) §7
  (joining, first version), [ADR 0085](0085-sync-packets-and-exchange-as-built.md),
  [sync](../architecture/sync.md).
- **Revises**: [ADR 0085](0085-sync-packets-and-exchange-as-built.md)
  (how the sync keys are derived, and the first message of a
  connection).
- **Implementation**: done (2026-12-18).

## Context

ADR 0083 §7 lets a new computer join a workspace with its 24 words. As
built by ADR 0085, the sync keys were derived from the workspace key
*with the workspace's id as salt*. A computer that has only the phrase
doesn't know the id: it couldn't even prove that it holds the key.

An empty workspace also gets the welcome pages when it opens. A joined
workspace is empty until its pages arrive: welcome pages made there
would go to every device of the workspace.

## Options

1. **A handshake of its own for joining**, with a key derived without the
   id, then the usual handshake. A second path to write, test and keep
   safe.
2. **Sync keys from the workspace key alone.** The id adds no safety:
   each workspace has a key of its own, drawn at random. The joining
   device then speaks the same handshake as the others, and learns the id
   from the first message a device of the workspace sends.

## Decisions

1. **Option 2.** The sync keys come from the workspace key alone (HKDF
   with a fixed salt). The labels become `atelier/sync/packets/2` and
   `atelier/sync/proof/2`, the packet format 2 and the protocol
   `atelier/sync/2`: a device built before this change is not connected
   to.
2. **The first message is `About(workspace id)`.** Right after the
   proof, a device of the workspace says which workspace it holds, then
   sends its versions. A device holding another workspace under the same
   key is refused.
3. **Joining has two steps, each with its own sync service.**
   - *Searching*: with only the phrase, a service (`SyncRole::Joining`,
     a device secret drawn for the search only) looks for the devices of
     the workspace on the network. It exchanges nothing: it waits for the
     first `About`, then hangs up.
   - *Receiving*: the workspace is made, empty, under that id
     (`JoiningWorkspace::create`), and syncs like any device with its own
     secret, kept in the keychain.
4. **A joined workspace waits for its pages.** It is marked so in its
   database (`meta`: `waiting_for_pages`), until the first documents
   arrive. Meanwhile it never gets the welcome pages, and the app shows
   the join window, even after a restart, instead of the editor.
5. **Only into an empty folder.** A folder with pages (a database saved
   before encryption) can't join: its pages would be mixed into the
   others'.
6. **Where the app offers it**: on the first screen of the onboarding
   ("Already use Atelier on another computer? Join its workspace"), then
   the phrase screen, then the join window. "Back" gives the folder a new
   phrase again. Joining from Settings, with several workspaces, comes
   later.

## Consequences

- Any 24 valid words give a key: a mistyped but valid phrase finds no
  device, and the join window says to check the words when nothing is
  found. Nothing else can tell, since nobody keeps the phrase.
- Anyone with the phrase can join, as anyone with it can open a backup:
  the phrase stays the one secret to keep.
- The paired-device list (names, "Remove this device") is still to
  build: any device that proves the key syncs.
