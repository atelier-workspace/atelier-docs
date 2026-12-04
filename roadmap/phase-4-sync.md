# Phase 4: Sync

> [Home](../README.md) › [Roadmap](README.md)

| Step | Details |
|---|---|
| Change log (CRDT) | Moved here from phase 0: Loro or Automerge, chosen with a prototype; each editing operation becomes a CRDT operation ([sync](../architecture/sync.md)). |
| Pairing | QR code between devices + recovery phrase. |
| Folder transport | Per-device logs in a folder (iCloud, Drive, Syncthing). |
| S3 / WebDAV transport | Same format, another adapter. |
| Mailbox | Single `atelier-mailbox` binary (Raspberry Pi, Docker, VPS). |
| P2P LAN then Internet | mDNS, then iroh with a public or personal relay. |
| **Milestone** | **My Mac and my Linux PC stay in sync, encrypted, with no required third-party service.** |
