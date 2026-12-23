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

**Where the code is (layout 23).** The core's `crdt` module writes a
document into a Loro document and reads it back: a page merged by block,
a database by property and by view, a row of a database by property
value, a whiteboard by element and by stroke, the workspace's own
document by document in a movable tree. The store writes that **Loro copy
next to `page_content`**, in the same transaction, at each save: a
snapshot, then one row of changes per save (a few hundred bytes for a
typed sentence), folded into the snapshot after 64 rows. The last eight
copies written stay open in memory between saves; a save that fails
closes them, so none is ahead of the database. Upgrading to layout 19
wrote the copy of every page and database, to layout 20 of every
whiteboard, to layout 21 the workspace's own copy; layout 22 started
again the copies of databases and rows in their final shape; layout 23
added the draw each copy is written with (see "A copy started again"
below). **The app still reads `page_content`**: the tests check that
the copy always gives back the saved document, and a later step makes the
app read the copy and removes `page_content`. Until then:

- a copy that can't be opened is started again from the document at its
  next save, rather than failing the save;
- local-only documents (ADR 0081) and undo as changes are not done.

**This device's peer id** (ADR 0083 §3). Each device writes a
workspace's copies with its own Loro peer id (`DevicePeerId`), XORed
with a number drawn per copy (ADR 0084), one per
workspace, kept in the keychain next to the workspace key
(`KeyVault::device_peer_id`, entry `peer-id-<workspace id>`), never in
`workspace.db`: a backup or a copied folder opened on another device
gets another id there. The app gives it to the workspace as the editor
opens (`Workspace::use_this_device_peer_id`), before the first save.
Until then, when the keychain doesn't answer (an unsigned build), and
for the layout upgrades, which write each copy once, the copies are
written with an id drawn for this opening: as safe, it only makes a
document's list of writers a little longer. The iroh key pair and the
device's name come with `atelier-sync`.

**Rule for sync: a device never sends a change it has not saved
first.** Loro numbers each device's changes with a counter. After a
crash, a change that was sent but not saved would be written again under
the same peer id and counter with other content, and the devices that
received the first one would silently keep it and drop the second.
Sending only what the database holds makes a counter never mean two
things.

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
out of a board does: an arrow held by an element or a stroke taken out
elsewhere goes, unless it has a label: its end is then freed at the
centre of where its holder last was, and it goes only if it lost both
([ADR 0095](../adr/0095-what-holds-an-arrow.md)). An element taken out
keeps its value; for a stroke, its last place is written in a map of its
own (`stroke_last_places`) when it is erased. Scenes forget what is gone
and an empty scene goes; a document placed on two devices keeps its first card.

**The workspace's own document.** Saved under the nil id in the
copies' tables, written last in each save. A Loro movable tree holds one
node per document, under its parent, in its place among its siblings:
two devices moving documents into each other can't make a loop (Loro
refuses one of the moves, the same everywhere), and a document moved
into one deleted for good elsewhere goes with it. Each node holds the
document's id and one value per field: kind, title, icon, cover, date in
the Bin. A document in the Bin keeps its node where it was; the orders
leave it out. Beside the tree: the favourites (a movable list), the
workspace's name and **its settings, which are synced** (they belong to
the workspace, not to a device; device preferences live outside it).
Decided while writing it:

- **The workspace's copy is the one that counts** for a document's
  title, parent, icon, cover and Bin date, which its own copy holds too:
  each Loro document keeps its own clock, so two devices renaming the
  same page at once could leave two winners. When the app reads the
  copies, it gives a document the title its node holds; every device
  makes the same repair, without writing it.
- Reading repairs what a merge can leave: a favourite whose document
  was deleted elsewhere, or added on two devices, is listed once; a
  document with two nodes is read from one. Two nodes happen only when
  two devices each wrote the same workspace before they first synced:
  **pairing must make the new device take the other's copies** rather
  than merge two histories of the same documents.
- A parent or a document the copy doesn't hold (a damaged index) never
  fails a save: the document goes to the top, and the check reports it.

**A database in Loro.** Its properties (column order, then one value
each), its views (tab order, then one value each) and its settings
(locked, made in a page) apart; a row keeps each property value apart,
with the edit order the next one gets. A property renamed on one device
and a view sorted on another both stay. **A database's rows are not in
its copy: the workspace's tree holds their order**, as it holds titles,
and reading a database gives it the rows its node lists. Reading repairs
what a merge can leave, as the database's own edits would: views forget
a property deleted elsewhere (sorts, filters, hidden and ordered
columns, widths, board grouping) and options gone from their filters;
the title property comes back first; a database whose two views were
each deleted on a device gets a table view whose id is the database's,
the same everywhere; a row's next edit order is above every value it
holds.

**Proving the copy on real use.** When the app quits, once hidden, it
compares the workspace's copy with the saved index, then saved
documents with their copy, for 300 ms in all
(`Workspace::check_sync_copies`), starting each time at a document drawn
at random, and writes in its log what differs and in what (documents,
blocks, elements, order, strokes, property values, favourites, fields,
missing, unreadable), never their text. The app reads the copy only once these checks have
stayed silent through daily use.

**Exchanging changes** (`workspace::sync_exchange`, no transport yet).
Two devices catch up in three moves, all in the core's public API:

1. each tells the other its `SyncVersions` (`Workspace::sync_versions`):
   for each document, which changes it holds (a Loro version vector).
   They are read from the saved bytes' headers, without opening any copy:
   12 ms for 2,000 documents;
2. each sends the `SyncChanges` the other lacks
   (`Workspace::changes_for`): it saves first, then opens only the copies
   the other lacks something of; the workspace's own document goes first;
3. each merges what it received (`Workspace::receive_changes`).

Receiving saves first, then, **in one transaction**, merges the changes
into the copies and saves again every document they changed, read back
from its merged copy: the saved documents never lag behind their copies,
and `page_content` stays what the app reads. Saved again: the documents
whose copy changed, those whose node changed (place, title, icon, Bin
date), new ones, the databases whose rows changed; those the tree no
longer holds are deleted. The workspace then reads its index again, reads
again the documents it had open, and repairs what holds between
documents: a mention or a link of a document that is gone, a page block
or a card of a document now elsewhere (it goes), or of one now here (it
is added at the end). The repairs are saved like any edit, so the other
device gets them at the next exchange. Measured on 2,000 pages: a whole
workspace received in 150 ms, one edit in 9 ms.

Decided while writing it, most of them found by a test that makes two
devices do anything in any order and checks they end up the same:

- **Undo forgets** the steps that would put back a document another
  device changed, and the steps before them (undoing them would skip
  it). Undo as changes (ADR 0082 §6) will do better.
- **A device may receive changes built on a copy it deleted since it
  told its version** (the two devices keep working during an exchange).
  It doesn't save them: its next version no longer names the document,
  and the other device then sends it whole.
- **A document the tree lists without its copy here is not saved yet**,
  nor anything under it: starting a copy for it would number this
  device's changes from zero again. It comes with the next exchange.
  Meanwhile its parent's page block goes, and comes back at the end.
- **A document in the Bin whose parent is deleted for good goes to the
  top level** at once (it came back there anyway): the tree holds no
  document under one that is gone.
- **An id two devices put in the same list at once** (a block moved into
  the same page) is read once, in its first place, and the next save
  removes the other.

**A copy started again** ([ADR 0084](../adr/0084-a-writer-of-its-own-for-each-copy.md)).
Loro numbers each peer id's changes from zero, so a copy started again
(its document deleted for good then brought back, or unreadable) must not
be written under a peer id already used in it. Each copy is written under
this device's peer id XOR a number drawn for it
(`crdt_snapshots.writer_draw`, layout 23); a copy started again draws a
new one. The copy of a document deleted for good stays in memory until
the workspace closes, so an undo brings it back with its history: a
history started again would lose every value to the other devices' old
ones.

## The first transport: the local network

[ADR 0083](../adr/0083-sync-on-the-local-network.md): **iroh** with no
relay, devices found by mDNS. The network lives in `atelier-sync`, a
second crate of the `atelier-core` repository; the core crate makes and
applies the packets, encrypted with a key derived from the workspace key.
A device joins with the recovery phrase (a code or a QR code later, with
the iPad); paired devices sync automatically on the same network, and
Settings › Sync turns it off. This device's iroh key and Loro peer id are
kept in the keychain, per workspace, never in `workspace.db`.

**What is built** ([ADR 0085](../adr/0085-sync-packets-and-exchange-as-built.md),
[ADR 0086](../adr/0086-joining-a-workspace-with-the-recovery-phrase.md),
[ADR 0110](../adr/0110-one-atelier-across-devices.md)):

- **The atelier** (core `storage/atelier.rs`, `workspace/keyring.rs`). What
  syncs is a person's atelier: its **keyring**, then each workspace. The
  keyring is a workspace without documents, in the `atelier` folder: it
  holds each workspace's key, name and date of deletion, which devices hold
  it, the list of devices and the recovery phrase. `open_atelier` opens it
  with the one key the keychain has; `Atelier` makes, opens, offloads,
  deletes and puts back workspaces.
- **The sync of an atelier** (`atelier-sync/src/atelier_sync.rs`).
  `AtelierSync` answers the service for the keyring and hands the open
  workspace's requests to the app; the other workspaces are exchanged on a
  thread of their own (`background.rs`), so that a download never holds the
  interface. One connection per device carries them all: the keyring on its
  first stream, then a stream for each workspace both hold, sealed with that
  workspace's own keys. A workspace the keyring lists is downloaded by
  itself, unless it was offloaded here.
- **Offloading**. `AtelierSync::offload` asks the connected devices, until
  one says it holds every change and asset (`MayIForget`, `Keeps`); only
  then does the folder go. Two devices offloading the same workspace never
  count on each other.
- **A new recovery phrase** (§10). `Atelier::change_phrase` copies the
  keyring under the new key, then swaps the folders: stopped at any moment,
  the next opening finds one or the other. The keyring keeps the former
  keys, each with the devices of that time. In the proof, a device proves
  the key it uses, then each former one: when one device's key is a former
  one of the other's, it is given the new key (`SyncMessage::NewKey`, sealed
  with the former key) if it was listed then and not removed, and nothing
  else. The app takes it (`Atelier::take_new_key`) and starts its sync
  again.
- **The keys** (core, `crypto/sync_keys.rs`). `SyncKeys` derives two keys
  from the workspace key alone with HKDF-SHA256, each for one use: one seals
  the packets (XChaCha20-Poly1305, a random 24-byte nonce per packet),
  one proves the workspace (HMAC-SHA256). `Workspace::sync_keys` gives
  them; any device opened with the recovery phrase gets the same, and so
  does a device that only has the phrase (`SyncConfig::for_joining`).
- **The packets** (core, `workspace/sync_packet.rs`). A `SyncMessage`
  (`About`, `Versions`, `Changes`, `ChangesSaved`, `WantAssets` or
  `Asset`) is sealed behind a header in
  clear: `ATSY`, the packet format, the sender's layout. The header is
  authenticated with the message, and the layout is compared only once
  the packet is opened: a device at another layout is refused
  (`NewerLayout`, `OlderLayout`), one of another workspace too
  (`NotThisWorkspace`).
- **The service** (`atelier-sync`). `SyncService` runs on a thread of
  its own (tokio), binds an iroh endpoint with relays off, announces it by
  mDNS (`atelier-sync`, with `mdns-sd`) and connects to the devices it finds; of two
  devices, the one with the smaller id dials. On a connection: a hello
  with a challenge each way, a proof each way, then `About` (the
  atelier's id), then the exchange. It
  needs the workspace on the app's thread: it asks through
  `SyncEvent::Request`, and the app answers between two frames with
  `SyncRequest::answer`. After each save, the app calls
  `SyncService::changes_saved`: the other device asks for what it lacks.
- **Tests**: two services on this computer over a real connection
  (an edit goes over both ways; another workspace's device is refused),
  and, with `--ignored`, two services that find each other by mDNS.

- **The app** (desktop, `editor/sync.rs`). The editor starts the
  service as its window opens, unless Settings › Sync is off on this
  device (`sync_on_local_network` in the preferences). This device's
  secret is in the keychain (`KeyVault::device_sync_secret`, entry
  `sync-secret-<workspace id>`). The service's events are read every
  100 ms on the interface's thread; after changes are merged, the open
  page stays open with its cursor brought back inside it
  (`Page::caret_within`), or another page opens if it was deleted. Each
  save that wrote something tells the service. Quitting stops it first.
  Settings › Sync shows the devices and why a device was refused. The network libraries log only their
  warnings. The macOS bundle declares the Bonjour service and why the
  app uses the local network.

- **Images and files** (assets). They never change, so they travel
  apart from the documents, by id. After each merge, and when a
  connection starts, a device asks for the assets its documents use and
  it lacks (`Workspace::missing_assets`, `WantAssets`); the other gives
  them (`Workspace::assets_for`), read by the service off the app's
  thread, one `Asset` packet each. The receiver keeps only an asset one
  of its documents uses and it lacks (`Workspace::receive_asset`). The
  editor draws again an image that was drawn empty while missing.
- **Joining** (`atelier-sync`, desktop `joining.rs`, `pairing_join.rs`,
  `join_screen.rs`). By pairing (ADR 0105) or with the 24 words: a service
  with `SyncRole::Joining` looks for a device of the atelier and waits for
  its `About`. A new device makes a keyring under that id and key
  (`NewAtelier::join`); one that has an atelier takes its workspaces along
  (`Atelier::join`), which the desktop does as it restarts. The workspaces
  then come by themselves; until one is here, the desktop shows where each
  is (`arrival_screen.rs`).

- **The list of devices** ([ADR 0087](../adr/0087-the-workspace-s-list-of-devices.md),
  in the keyring since ADR 0110;
  core `workspace/sync_devices.rs`, desktop `editor/sync_settings.rs`).
  A Loro map `devices` in the workspace's document, synced: each device
  by the public half of its sync secret (`SyncDeviceId`), with a name
  and whether it was removed. A device names itself with the computer's
  name the first time it syncs; Settings › Sync renames it, lists the
  others ("Connected" or "Not around") and removes one ("Remove", then
  "Remove for good"). After the proof, each device asks the app whether
  the other was removed (`SyncRequest::IsRemoved`); a removed device is
  sent `SyncMessage::Removed`, refused, stops syncing and says so. It
  keeps what it has, and can "Ask to sync again": once a device allowed it
  ([ADR 0105](../adr/0105-pairing-a-device-on-the-local-network.md)), it takes a new identity (`Workspace::rejoin_sync`)
  and both sides are merged.
- **The sync's icon and panel** ([ADR 0088](../adr/0088-the-sync-icon-and-its-panel.md);
  desktop `editor/sync_panel.rs`). An icon next to Settings in the
  sidebar's footer: synced, syncing, looking for devices, or an issue.
  Its panel lists the devices ("Seen 2 hours ago", kept on this device
  only: `Workspace::sync_device_seen`) and the last transfers, which
  `atelier-sync` tells (`SyncEvent::Transferring`, `Transferred`). A
  connection ends after 12 seconds of silence (heartbeat every 3), so
  a device that left the network shows as gone quickly.

- **The iPad** ([ADR 0099](../adr/0099-sync-on-the-ipad.md);
  `atelier-ffi/src/sync.rs` and `join.rs`, `atelier-ipad`'s
  `app/Sources/Sync/`). iOS keeps mDNS to its own Bonjour: the app
  announces the service (`SyncService::announcement`) and passes on the
  addresses it finds (`found`, `lost`). The sync runs on the core's
  thread, waits during a drag, stops when the app leaves the screen and
  starts again when it comes back. Its first launch, its settings and its
  workspaces work as the desktop's do; it goes from one workspace to another
  without starting again.

**Not built yet:** Settings › Sync's hints when no device is ever found
(ADR 0083 §9).
An asset is sent whole, in one packet: fine up to the 50 MB a file may
weigh, to revisit for the cloud folder.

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
