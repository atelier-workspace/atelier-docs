# ADR 0066: Installing from a terminal

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0038](0038-updating-the-app.md) (the updater, and
  what a release publishes), [ADR 0040](0040-public-website.md) (the
  website), [ADR 0043](0043-official-versions-and-local-release-candidates.md)
  (official releases).
- **Implementation**: built on 2026-12-14. `atelier-website`:
  `src/install.sh`, `scripts/build.py`, `scripts/set-release.py`,
  `scripts/test-install.py`, the download section.

## Context

There is no Apple Developer account yet: releases are signed ad hoc and
not notarised. A browser marks what it downloads as quarantined, and
macOS then refuses to open the app until it is allowed in System Settings
› Privacy & Security ("Open Anyway"; since macOS 15, right-click › Open no
longer does it). A file downloaded by `curl` gets no quarantine mark.

The release's files are public: a script can download them without a
token.

## Options

For the version the script installs:

1. **The website's version, written into the script when the site is
   built** (chosen), with the checksum of each file.
2. **The latest release, found when the script runs** (GitHub's API, the
   `releases/latest` address or the updater's feed). Always up to date,
   but more to parse in shell, and the checksum would come from the same
   place as the file it checks.

For checking the download, on a Mac with nothing added:

1. **SHA-256, recorded in the website's repository** (chosen): `shasum` is
   on every Mac, `sha256sum` or `shasum` on Linux.
2. **The minisign signature** the updater checks: `minisign` isn't on a
   new Mac, and the system's own tools can't check such a signature.
   Asking to install it first would lose the point of one command.
3. **A second signature made with `ssh-keygen -Y sign`**, which every Mac
   can check, its public key written in the script. It proves who made the
   file, at the price of another secret key to make, keep and use in the
   release workflow. It can be added later.

## Decision

- `curl -fsSL https://atelier-workspace.github.io/atelier-website/install.sh | sh`,
  shown on the website next to the downloads, and in the app's README.
- **The script lives in `atelier-website`** (`src/install.sh`) and is
  served at the site's root. It is plain POSIX `sh`, everything in a
  function called on the last line, so a download cut short runs nothing.
  It uses HTTPS only, redirects included.
- **`src/release.json` also holds the SHA-256** of the macOS `.zip` and of
  the AppImage. `set-release.py` reads them from the release's
  `SHA256SUMS.txt`; they come with the pull request that each release
  opens, and are published when a person merges it. The build refuses a
  release without them.
- **macOS** (Apple silicon): the updater's `.zip`, unpacked with `ditto`,
  checked (`codesign --verify`, its version), into `/Applications`, or
  `~/Applications` for an account that can't write there. It replaces an
  Atelier of the same or an older version, keeping the old one until the
  new one is in place. It leaves a newer one, refuses to replace a running
  one or another app of the same name, and refuses `sudo` (an app owned by
  root couldn't update itself).
- **Linux** (x86-64): the AppImage as `~/Applications/Atelier.AppImage`,
  made executable. No menu entry.
- `ATELIER_INSTALL_DIR` chooses another folder.
- The workspace is never touched. After that, the updater takes over, with
  its minisign check.

## Consequences

- The command installs the version the website shows: between a release
  and the merge of the site's pull request, it installs the previous one,
  which then updates itself.
- A file replaced in a release after its checksum was recorded is refused.
  Someone who controls the website's repository can change both the script
  and the checksums: this check does not protect against that, and no
  check inside the script could.
- The names of the release's files are now used by the site's build and by
  `set-release.py`: renaming them means changing both.
- Skipping the quarantine mark also skips macOS's own check of the
  download. Notarising the app, once there is an Apple Developer account,
  brings it back for both ways of installing.
- The script's tests run with stand-ins for `curl` and the system's
  answers; the macOS ones only run on a Mac, not in the website's CI,
  which runs on Linux.
