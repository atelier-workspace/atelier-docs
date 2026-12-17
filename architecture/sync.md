# Sync

> [Home](../README.md) › [Architecture](README.md)

> **Not built yet** ([v1](../roadmap/v1.md)); the CRDT is Loro ([ADR 0082](../adr/0082-storing-documents-in-loro.md)). Today each
> device saves whole documents in its own encrypted database
> ([how the core works](core.md)); the change log and the CRDT come with
> sync.

## Principle

- **The app is complete without any sync.**
- **Everything is encrypted on the device.** Transports only move encrypted,
  opaque packets.
- **Each device only writes to its own log** of changes (CRDT). No file
  conflicts; merging happens inside the app.
- **Regular snapshots** compact the log.
- **Transports are interchangeable adapters, and can be combined.** Receiving
  the same packet twice is harmless.
- **A new device joins by pairing**: a QR code from a device already set up,
  or the recovery phrase.

## Planned transports

| # | Transport | For whom | Limits |
|---|---|---|---|
| 1 | **Cloud folder** (iCloud Drive, Google Drive, Dropbox, OneDrive, Syncthing) | Everyone | No iCloud on Linux. On mobile, go through the APIs (CloudKit, Drive). |
| 2 | **S3 / WebDAV storage** (B2, R2, Scaleway, Nextcloud, NAS) | Tech-savvy users | Manual setup (access keys). |
| 3 | **Home mailbox**: a single binary on a Raspberry Pi, NAS or VPS | Self-hosters | Has to be installed. Remote access by exposing it or through Tailscale. |
| 4 | **Peer-to-peer on the local network** (mDNS discovery) | Everyone, automatic | Devices must be on at the same time. iOS limits background work. |
| 5 | **⭐ Peer-to-peer over the Internet** (iroh: direct connection through home routers, encrypted relay as a last resort, self-hostable relay) | Everyone | Devices must be on at the same time. Relies on a public or personal relay. |
| (6) | Manual exchange: an encrypted file via AirDrop or USB stick | Backup, migration | Manual. |
| (7) | Mailbox hosted by the project, **optional and paid** (like Obsidian Sync) | Funding the project | To decide later. The architecture allows it for free. |

**Build order** ([ADR 0081](../adr/0081-sync-first-choices.md)): local
only → **peer-to-peer on the local network** → **cloud folder** (Dropbox,
Google Drive, Proton Drive, iCloud Drive, Syncthing) → S3/WebDAV →
mailbox → peer-to-peer over the Internet.

## Decided before the prototype

From [ADR 0081](../adr/0081-sync-first-choices.md):

- **Merging by block.** Two devices changing different blocks of a page
  keep both changes; changing the same block at the same time keeps one
  whole version of it, the same everywhere. No merging letter by letter
  for now. The **page history stays local** and is the safety net: a
  merge that replaces a change of this device archives the page first.
- **Local-only content.** A block, a page, a database or a whiteboard can
  keep its content on one device. The setting is synced; the content is
  not.

## The storage

[ADR 0082](../adr/0082-storing-documents-in-loro.md): **Loro**
(chosen over Automerge with a prototype), one Loro document per Atelier
document plus one for the workspace's tree; the core's `Page` stays the
editor's model and saving turns its differences into Loro changes.
Everything is per workspace. Local-only documents keep their title on
their device; their favourites are not synced. A reminder handled on one
device rings nowhere else, and a device that was off syncs before ringing
what it missed.

**Where the code is (layout 20).** The core's `crdt` module writes a
document into a Loro document and reads it back: a page merged by block,
a whiteboard by element and by stroke. The store writes that **Loro copy
next to `page_content`**, in the same transaction, at each save: a
snapshot, then one row of changes per save (a few hundred bytes for a
typed sentence), folded into the snapshot after 64 rows. The last eight
copies written stay open in memory between saves; a save that fails
closes them, so none is ahead of the database. Upgrading to layout 19
wrote the copy of every page and database, to layout 20 of every
whiteboard. **The app still reads `page_content`**: the tests check that
the copy always gives back the saved document, and a later step makes the
app read the copy and removes `page_content`. Until then:

- a copy that can't be opened is started again from the document at its
  next save, rather than failing the save;
- the Loro peer id is drawn at random at each opening of the workspace;
  the per-device id kept in the keychain (ADR 0083) comes with sync;
- the workspace's document and undo as changes are not done.

**A whiteboard in Loro.** A movable list of element ids, in the order of
the model (the order of the board's sub-documents in the sidebar), one
value per element, one per stroke, and the board's own fields (title,
icon, scenes…) as one value. What covers what stays each element's and
stroke's `layer`, inside its value, rather than the order of the list
that ADR 0082 had in mind: the model already keeps it there, and two
devices bringing cards to the front both keep theirs. Strokes have no
order: they are read back by layer, start time and id. A save compares
only the tiles that changed. A stroke erased on one device and changed
on another: the later change wins (strokes have no list that a deletion
would leave). Reading repairs what a merge can leave, as taking elements
out of a board does: an arrow held by an element taken out elsewhere is
freed at the centre of where that element last was (its value is kept),
or goes if it lost both; scenes forget what is gone and an empty scene
goes; a document placed on two devices keeps its first card.

**Proving the copy on real use.** When the app quits, once hidden, it
compares saved documents with their copy for 300 ms
(`Workspace::check_sync_copies`), starting each time at a document drawn
at random, and writes in its log the documents whose copy differs and in
what (blocks, elements, order, strokes, property values, fields, missing,
unreadable), never their text. The app reads the copy only once these checks have
stayed silent through daily use.

## The first transport: the local network

[ADR 0083](../adr/0083-sync-on-the-local-network.md): **iroh** with no
relay, devices found by mDNS. The network lives in `atelier-sync`, a
second crate of the `atelier-core` repository; the core crate makes and
applies the packets, encrypted with a key derived from the workspace key.
A device joins with the recovery phrase (a code or a QR code later, with
the iPad); paired devices sync automatically on the same network, and
Settings › Sync turns it off. This device's iroh key and Loro peer id are
kept in the keychain, per workspace, never in `workspace.db`.

## Limits to accept and document

- **Mobile needs an always-available transport** (cloud folder, S3 or
  mailbox). Peer-to-peer alone is not enough.
- **Some metadata leaks**: the storage service sees how many files are
  written, when, and how big they are.
- **Losing every device + the recovery phrase = losing your data.** Key backup
  needs a very carefully designed flow.

## Engine and transports

```rust
/// A transport moves opaque packets. It knows nothing about their content.
trait Transport {
    async fn push(&self, packets: &[Packet]) -> Result<()>;
    async fn pull(&self, since: &Cursor) -> Result<(Vec<Packet>, Cursor)>;
}
```

- **The sync engine** compares cursors ("how far I am with each device"),
  pushes missing packets, applies received ones to the CRDT, then updates the
  index.
- **Several transports can run at the same time.** Applying a packet is
  idempotent, so duplicates are harmless.
- **Mailbox** (`atelier-mailbox` repository): a single binary offering `push` and `pull`
  over HTTP or QUIC, storing to disk, holding no decryption key. It can also
  act as an iroh relay.
- **Pairing**: the new device scans a QR code, an encrypted channel is set up,
  and the workspace key + the list of transports are sent over it.
