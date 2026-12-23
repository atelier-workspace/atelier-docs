# ADR 0083: Sync on the local network, the first transport

- **Status**: accepted (2026-12-17)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0081](0081-sync-first-choices.md) (the local
  network first), [ADR 0082](0082-storing-documents-in-loro.md) (Loro,
  per workspace), [ADR 0007](0007-saving-pages.md) (the workspace key),
  [sync](../architecture/sync.md).
- **Revises**: [ADR 0082](0082-storing-documents-in-loro.md) §9 (this
  device's Loro peer id is not kept in the workspace's `meta`: see
  "This device's identity").
- **Revised by**: [ADR 0084](0084-a-writer-of-its-own-for-each-copy.md)
  (§3: each copy is written under this device's peer id XOR a number
  drawn for it); [ADR 0085](0085-sync-packets-and-exchange-as-built.md)
  (§4, §5, §6: the packet's header, the proof as an HMAC, what follows a
  save); [ADR 0087](0087-the-workspace-s-list-of-devices.md) (§8: the
  list of devices is in the workspace's document, and syncs);
  [ADR 0099](0099-sync-on-the-ipad.md) (the mDNS library, and devices
  found by the app on the iPad), [ADR 0110](0110-one-atelier-across-devices.md).
- **Implementation**: started: this device's Loro peer id, kept in the keychain (§3, 2026-12-17); the keys, the packets and `atelier-sync` (§1, §2, §4 to §6, 2026-12-18); the desktop app's side and Settings › Sync (§8, §9, 2026-12-18).

## Context

ADR 0081 puts peer to peer on the local network first: two devices of the
same workspace, on the same network, exchange their changes directly, with
no server. ADR 0082 says what they exchange: Loro updates of each
document, chosen with version vectors. This ADR says how the devices find
each other, prove they belong to the same workspace, exchange packets, and
how a new device joins.

## Decisions

### 1. iroh, with no relay

[iroh](https://github.com/n0-computer/iroh) (`iroh` 1.7, MIT or
Apache-2.0) gives each device a key pair (Ed25519): its public key is its
address, and every connection is encrypted (QUIC with TLS) and
authenticated by these keys. Devices on the same network find each other
with `iroh-mdns-address-lookup` (0.6, MIT or Apache-2.0), which announces
them by mDNS, like a shared printer.

- **Relays are turned off** (`RelayMode::Disabled`): nothing leaves the
  local network. Peer to peer over the Internet, later, will turn on a
  relay (public or the user's own) as an option, with the same code.
- Rejected: **mDNS plus QUIC by hand** (`mdns-sd` and `quinn`): the same
  pieces, with the keys, the connection handling and later the Internet to
  write ourselves. **libp2p**: much bigger, made for open networks of
  strangers.

### 2. Where the code lives

The core keeps no network code (ADR 0081). The core gets the sync **without
the network**: the version vectors of each document, the packets since a
vector, applying a packet, encrypting and decrypting packets. A new crate,
**`atelier-sync`**, second crate of the `atelier-core` repository, holds
the network: iroh, discovery, connections, the
protocol. The desktop app (and the iPad later) uses both.

iroh needs an async runtime (tokio), and a `Workspace` stays on the
interface's thread: `atelier-sync` runs on a thread of its own and talks
with the app through channels. Packets received are applied by the app,
on the interface's thread, between two frames.

### 3. This device's identity

- Each device has, **per workspace**, an iroh key pair and a Loro peer id,
  and a name ("Alexandre's MacBook", the computer's name by default,
  editable).
- They are kept **outside `workspace.db`**: in the system keychain, next
  to the workspace key. A backup restored on another computer, or a
  workspace folder copied, must never bring the same peer id to two
  devices: Loro would mix their changes up.
- The paired devices (their public key, name, when they were last seen,
  the version vectors they have) are in `sync_peers` (ADR 0082).

### 4. Packets

- **One format for every transport**: a packet is a small header (packet
  format version, workspace layout version, document id, sender) and the
  Loro update, **encrypted with the sync key** (XChaCha20-Poly1305, the
  header authenticated with it). The sync key is derived from the workspace
  key (HKDF), so the recovery phrase alone gives it.
- The connection is already encrypted, but packets are too: the cloud
  folder (the second transport) will carry the same packets, and the
  content must never depend on the transport being safe.
- New dependencies: `chacha20poly1305` and `hkdf` (RustCrypto, MIT or
  Apache-2.0), in the core.

### 5. Finding each other and proving it

- A device with sync on announces only its public key and the service
  `_atelier-sync`. Nothing in the announcement names the workspace or the
  user.
- It connects only to **paired devices** (their keys are in `sync_peers`),
  except while joining (below).
- On each connection, both devices prove they hold the same workspace: each
  signs, with a key derived from the workspace key, the two devices' public
  keys and a fresh random number. A stranger on the same Wi-Fi can see that
  an Atelier device is there, and nothing more.

### 6. The exchange

Over one connection (protocol `atelier/sync/1`):

1. **Hello**: the layout version and the app's version. A device on a
   newer layout is not synced with: the older one shows "Update Atelier to
   sync with Alexandre's MacBook" (ADR 0037).
2. **Catching up**: each device sends, for the workspace document and each
   document, the version vector it has; the other sends the packets it
   lacks. Local-only documents are never listed.
3. **Assets**: each device asks for the images and files it lacks, by id.
4. **Live**: while connected, each save sends its packet at once. A change
   reaches the other device about a second after typing stops.

### 7. Joining a workspace

**First version: with the recovery phrase.**

1. On the new device, at first launch (or "Join a workspace…" in
   Settings): "Join a workspace on this network", then the 24 words.
2. The phrase gives the workspace key (as when opening a backup); the
   device looks for Atelier devices on the network and proves, as in §5,
   that it holds the key.
3. A device of the workspace that is on answers, tells the new one the
   workspace's id, and sends everything (catching up from nothing). Both
   add each other to `sync_peers` and show "Alexandre's iMac joined".

**Later: a short code or a QR code** shown by a device already set up, so
the 24 words are not typed. It needs a pairing protocol (PAKE) and is
easiest with a camera: it comes with the iPad (v2).

### 8. What the user sees

- **Settings › Sync**: on or off for this workspace, this device's name,
  the paired devices with when each was last seen, "Remove this device".
- A discreet state near the sidebar: synced, syncing, or "no device
  around".
- Removing a device stops exchanging with it. It keeps what it already
  has: to cut it off for good, the workspace key would have to change
  (a new recovery phrase), left for later.

### 9. The systems

- **macOS** asks once whether Atelier may "find devices on the local
  network": the app declares its Bonjour service and why it needs it. If
  the user says no, Settings › Sync says how to allow it.
- **Linux**: a firewall can block mDNS (UDP port 5353): Settings › Sync
  says so when no device is ever found.

## Answered by Alexandre (2026-12-17)

1. **Joining, first version**: with the recovery phrase only; the short
   code and the QR code come with the iPad (§7).
2. **Where `atelier-sync` lives**: a second crate in the `atelier-core`
   repository. The core crate stays network-free, and its check still
   enforces it (§2).
3. **When devices sync**: automatically, as soon as two paired devices
   are on the same network, with a switch in Settings › Sync to turn it
   off (§8).

## Consequences

- New dependencies: `iroh`, `iroh-mdns-address-lookup` (and tokio through
  them) in `atelier-sync`; `chacha20poly1305`, `hkdf` in the core.
- The keychain keeps, per workspace, this device's iroh key and Loro peer
  id; [ADR 0082](0082-storing-documents-in-loro.md) §9 is revised.
- Tests: two endpoints in one test process, on the loopback interface,
  that pair, catch up and sync live; a device without the key is refused;
  a newer layout is refused; a packet changed by one byte is refused; a
  local-only document never appears in what is sent.
- The macOS app declares its use of the local network (`Info.plist`).
- Next: the cloud folder (the second transport), which reuses the packets,
  the keys and the catching up; only the carrying changes.
