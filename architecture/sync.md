# Sync

> [Home](../README.md) › [Architecture](README.md)

> **Not built yet** ([phase 4](../roadmap/phase-4-sync.md)). Today each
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

**Build order:** local only → cloud folder → S3/WebDAV → mailbox →
peer-to-peer (LAN, then Internet).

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
