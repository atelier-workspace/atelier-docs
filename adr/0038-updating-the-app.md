# ADR 0038: Updating the app, and one HTTP client

- **Status**: accepted (2026-11-30). The two new dependencies (`ureq`,
  `minisign-verify`) approved by Alexandre on 2026-12-02.
- **Revised by**: [ADR 0039](0039-several-versions-of-atelier-and-one-workspace.md)
  (the updater is off outside an official build, made by
  `scripts/release.sh`), [ADR 0043](0043-official-versions-and-local-release-candidates.md) (one channel: official releases
  only).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0036](0036-release-cycle-open-window-and-freeze.md)
  (release branches, `-rc.N` tags),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (the first
  launch of a new version upgrades the workspace).
- **Answers**: the open question of the [settings page](../product/features/settings.fr.md)
  ("built-in update, or through a package manager?").
- **Implementation**: built (see below). `atelier-desktop`: `src/network/`
  (the HTTP client), `src/updates/` (the updater), the Settings rows;
  the release workflow (signing, notarising, the feeds).
  - Added on 2026-12-03, with Alexandre: **after an update, a
    notification card** in the window's corner: "Atelier was updated",
    "0.1.0 → 0.2.0", and a "What's new" button that opens the release
    notes (the GitHub Release of that tag until the website has its
    page). It goes after 30 seconds, unless the pointer came on it: then
    it stays until closed. The app knows it was updated by comparing its
    version with the last one that ran on this device
    (`last-version.txt` in its data folder, a plain file: editing it can
    only bring the card back or hide it), not through the updater: a disk
    image downloaded by hand, Homebrew or Flathub give the same card.
    Nothing on the first launch, the same version, or an older one.
    Built on 2026-12-03: `atelier-desktop/src/last_version.rs` and
    `src/editor/notification_card.rs`.
  - Built on 2026-12-03: `src/network/` (the `ureq` client; the GPUI
    `HttpClient` adapter for images comes later), `src/updates/` (`feed`,
    `signature`, `install`, `check`, the `Updater`), Settings › Updates
    (`src/editor/updates_settings.rs`), the feeds in the release workflow
    (the release `update-feeds`), `scripts/serve-test-update.sh` and the
    `--update-feed` option to try it all without a release. New direct
    dependencies approved on 2026-12-03: `serde`/`serde_json` (the feed)
    and `libc` (`renamex_np`), all already built for GPUI.
  - Changed during implementation (2026-12-03, with Alexandre):
    - **the feed gives the workspace format** of the version (the core's
      `SCHEMA_VERSION`), not "whether it upgrades": the app compares it
      with its own, so the warning is right even when versions are skipped;
    - **every signature says what it signs** in its trusted comment
      ("atelier feed stable", "atelier 0.2.0 macos-aarch64"), checked by
      the app: a signed file can't be passed off as another one;
    - **a download is a path on the feed's server**, never another
      address;
    - **the bundles are swapped in one step** (`renamex_np` with
      `RENAME_SWAP`, macOS): two renames would leave a moment without an
      app, and then no app to tidy up at the next launch. The update is
      unpacked and checked next to the app (`.Atelier-update.app`), so the
      swap never crosses disks;
    - **no Apple team id yet**: the app is signed ad hoc until the Apple
      Developer account; `codesign --verify` still runs, the team ids
      compare as "none", and minisign is what protects;
    - development builds trust a **test key**
      (`tests/fixtures/updates/test-key`, `scripts/test-minisign.py`),
      only with `--update-feed`; official builds trust only the official
      keys.
    - 2026-12-03: the official key pair and its spare, made by Alexandre
      with `minisign -G` (the spare protected by a password, both secrets
      kept offline); their public halves are in
      `src/updates/signature.rs`. A fixture signed by the real `minisign`
      tool checks that the app reads the workflow's signatures.
    - 2026-12-03: the secret key is in the repository's
      `MINISIGN_SECRET_KEY` secret: the next release publishes its feeds.
    - 2026-12-03: the notice outside Settings is a **notification card**
      ("Atelier 0.2.0 is ready", "It is installed when you quit.", with
      a line when older versions won't change the workspace after it, and
      "Restart to update"), shown once per update, like the card after
      an update (`src/editor/notification_card.rs`).
    - 2026-12-04: "Update Atelier", on the newer-workspace screen and the
      read-only bar, goes through the updater, then "Restart to update"
      (ADR 0039); the download page when the updater can't.
    - Left: the Linux path tried on a real AppImage.

## Context

`v0.0.1-alpha` (2026-11-29) ships a macOS disk image signed ad hoc and a
Linux AppImage, built by the GitHub workflow that `scripts/release.sh`
starts. Getting a newer version means downloading it again by hand.
Atelier will ship often (a release candidate per fix during a freeze),
and Alexandre uses each candidate every day for a week: updating must
take no effort.

The app also needs HTTP for other things: images shown from a web
address, link previews and embeds later. GPUI already has a place for
an HTTP client (its `HttpClient` trait, given with
`Application::with_http_client`; `img("https://…")` loads through it),
but ships none.

## Options

### macOS

1. **Sparkle 2** (MIT): the standard updater of Mac apps, with a signed
   feed (EdDSA) and partial updates. It is an Objective-C framework to
   embed in the bundle and call through `unsafe` bindings, and it
   brings its own windows, which don't follow Atelier's look.
2. **Velopack** (MIT, written in Rust): installers and updates for
   every system, but its packaging tool needs the .NET SDK.
3. `cargo-packager-updater` (MIT or Apache-2.0): Tauri's updater as a
   crate; tied to the `cargo-packager` bundles, which we don't use.
4. **Our own small updater** (chosen), like Zed's: a signed feed, a
   download, two signature checks, the app replaced when it quits. A
   few hundred lines that we understand and test, in our own interface.
5. **Homebrew only**, or a manual download: fine for some people, but
   an app that doesn't update itself stays old.

### Linux

1. **The same updater for the AppImage** (chosen): an AppImage is one
   file; the updater replaces it.
2. AppImageUpdate (zsync): downloads only the changed parts, but is a
   separate tool to install or embed.
3. **Flatpak (Flathub)**: updated by the system; later, with our
   updater turned off.
4. Distribution packages (.deb, .rpm, AUR): one per distribution, for
   few users. Not now.

### The HTTP client

1. **`ureq` 3** (chosen; MIT or Apache-2.0): a simple HTTP client that
   blocks the thread it runs on, with TLS in pure Rust (`rustls`),
   proxies and gzip. Runs on GPUI's background threads, so no second
   async runtime.
2. `reqwest` (MIT or Apache-2.0): the most used async client, but it
   needs a Tokio runtime next to GPUI's own executor (Zed keeps a fork
   and a runtime thread for it). Heavier for what we need.
3. `isahc` (MIT): built on libcurl, a C library to build and ship.
4. Written by hand over the standard library: no TLS, so no.

## Decision

### One HTTP client for the app

- `atelier-desktop/src/network/` holds the only HTTP client: `ureq`,
  behind GPUI's `HttpClient` trait, given to GPUI at launch. Images from
  web addresses, the updater and later the link previews all go through
  it: one place for the timeouts, the proxy, the certificates and the
  user agent (`Atelier/0.2.0`).
- The views never call it directly; they ask the network module or GPUI.
  The core stays offline until sync (phase 4), which will decide whether
  the core gets its own transport.

### The updater

- **A feed per channel**: a small JSON file at a fixed HTTPS address,
  published by the release workflow, with the version, the date, a link
  to the release notes, whether it upgrades the workspace (ADR 0037),
  and for each system and processor the download's address and size.
  The feed has a detached **minisign signature** (ed25519).
- **Two channels**: **Stable** (`vX.Y.Z` tags) and **Release
  candidates** (`vX.Y.Z-rc.N` tags, then the release they lead to).
  Stable by default; Alexandre and testers pick the candidates in
  Settings.
- **Checks**: one 30 s after launch, then every 6 hours, and "Check
  now". Nothing is sent but the request itself, with the user agent:
  no id, no statistics.
- **Never backwards**: a feed that offers the running version or an
  older one is ignored, even signed, so an old feed can't be replayed.
- **The download** goes into `<app data>/updates/`, and is checked twice
  before anything is replaced:
  1. its **minisign signature** against the public keys built into the
     app (two: the current one and a spare kept offline, so the key can
     be changed without stranding users);
  2. on macOS, **Apple's signature**: `codesign --verify --deep
     --strict`, and the same team id as the running app.
- **Installing**:
  - **macOS**: the update is a `.zip` of `Atelier.app`, unpacked with
    `ditto` (it keeps the signature). When the app quits, once the
    workspace is closed, the old bundle is renamed aside, the new one
    moved into its place, the old one deleted. "Restart to update"
    (Settings, and a small notice) does it now and relaunches.
  - **Linux**: the new AppImage is written next to the running one
    (`$APPIMAGE`), made executable, and renamed over it when the app
    quits.
  - If the app can't write where it lives (run from the disk image, a
    folder the user can't write to), it says so and offers the download
    page instead.
- **Automatic by default**: checking, downloading and installing at the
  next quit. One setting, **"Update automatically"**, turns it off; then
  the app sends no request at all, and Settings still has "Check now".
  The onboarding (the first launch, to design) will show this choice.
- **The updater is off** when the app runs outside a bundle (`cargo
  run`), and in builds made for a package manager (Homebrew, Flathub):
  a build option turns it off and Settings says "Updated by
  Homebrew/Flathub".

### Packages, later

- A **Homebrew cask** that points to the same `.zip`, declared
  `auto_updates true` so Homebrew doesn't fight the updater.
- **Flathub**, with the updater turned off.
- No distribution packages for now.

### The release cycle and migrations

- The release workflow, on a tag: builds, signs and notarises the macOS
  app, makes the `.zip` and the AppImage, signs them with minisign (the
  secret key lives in the repository's GitHub secrets, with a copy kept
  offline by Alexandre), publishes the release, then updates the feed:
  the candidates' feed for an `-rc.N` tag, both feeds for a release.
- **An update replaces the app only.** The data is upgraded by the
  first launch of the new version (ADR 0037): a backup, then one
  transaction. If that upgrade fails, nothing changed, and the previous
  version (still on the releases page) opens the workspace.
- A patch release never upgrades a workspace (no format change during a
  freeze, ADR 0036). The feed says when a release does, and the update
  notice says so before installing.

### Dependencies (approved on 2026-12-02)

| Crate | What for | Licence | Notes |
|---|---|---|---|
| `ureq` 3.5 | The app's HTTP client | MIT or Apache-2.0 | `rustls` for TLS; pure Rust |
| `minisign-verify` 0.3 | Checking the feed's and the downloads' signatures | MIT | No dependency of its own; verifies only (signing is done by the `minisign` tool in the workflow) |

Unpacking uses `ditto` (macOS) and nothing on Linux (the AppImage is one
file): no archive crate.

## Consequences

- The release workflow gets the Apple Developer account (signing and
  notarising, needed anyway for Touch ID) and a minisign key pair.
  Losing the minisign secret key and its spare means existing installs
  can't be updated any more: users would download the app again.
- Settings gets an "Updates" group: the version, "Update automatically",
  the channel, "Check now", "Restart to update", the release notes.
- `src/network/` makes image addresses work in GPUI's `img`; the
  architecture's golden rule is refined: views never fetch from the
  network themselves, they go through the app's network module.
- Tests: the feed parsing and the "never backwards" rule; a feed or a
  download with a wrong signature is refused; replacing a bundle in a
  temporary folder (a crash between the two renames leaves either the
  old or the new app, and the next launch tidies up); the network
  module with a local test server.
