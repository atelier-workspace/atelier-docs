# ADR 0043: Official versions, local release candidates, one update channel

- **Status**: accepted (2026-12-04)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0036](0036-release-cycle-open-window-and-freeze.md)
  (release candidates are built and installed on Alexandre's computer,
  not tagged and published), [ADR 0038](0038-updating-the-app.md) (one
  channel instead of two) and
  [ADR 0039](0039-several-versions-of-atelier-and-one-workspace.md) (a
  third kind of build, the local release candidate; no channel to switch).
- **Revised by**: [ADR 0111](0111-releases-through-a-pull-request.md)
  (`scripts/release.sh` starts a release, GitHub publishes it).
- **Builds on**: [ADR 0037](0037-data-migrations-from-the-first-release.md)
  (the before-upgrade backup).
- **Implementation**: built on 2026-12-04. `atelier-desktop`:
  `src/build_kind.rs` (the three kinds and `APP_VERSION`), one feed in
  `src/updates/`, `scripts/release.sh` and the release workflow (plain
  `vX.Y.Z` tags), `scripts/install-candidate.sh`.
  - Tried on 2026-12-04 by Alexandre: the installed 0.0.2 (on "Release
    candidates") found `v0.0.4` through `candidates.json`, downloaded and
    installed it; then `install-candidate.sh 0.0.5-rc.1` replaced it with
    the candidate, which keeps its updates on.

## Context

On 2026-12-04, Alexandre's installed Atelier `v0.0.2-alpha`, set to the
"Release candidates" channel, found `v0.0.3-alpha`, downloaded it and
refused it: "the update was refused (it is version 0.0.3, not
0.0.3-alpha)". The cause:

- `scripts/release.sh` strips the suffix for `Cargo.toml`: the tag
  `v0.0.3-alpha` builds an app whose version (`CFBundleShortVersionString`,
  `CARGO_PKG_VERSION`) is `0.0.3`;
- the release workflow writes the tag's full version, `0.0.3-alpha`, in
  the feed;
- the updater checks that the download's version equals the feed's, and
  rightly refuses a mismatch.

Behind the bug, the model was hard to follow: two channels, versions
whose name and content differ, pre-releases published to everyone for a
candidate that only Alexandre uses (ADR 0036: a candidate becomes the
release after a week of his daily use). And a release candidate tag
published a full GitHub Release, signed feeds included, for one user.

## Options

1. **Fix the mismatch only**: put the full version (with its suffix) in
   `Cargo.toml` at each tag. Keeps two channels, a pre-release per
   candidate, a `Cargo.toml` commit per candidate.
2. **One channel, official versions are plain numbers, candidates built
   and installed locally** (chosen).
3. **No candidates at all**: release straight from `proto`. Loses the
   freeze of ADR 0036.

## Decision

### Official versions are plain numbers

- An official release is `X.Y.Z` (`0.0.4`, `0.1.0`), never with a
  suffix. `Cargo.toml` (core and desktop) says exactly that version, and
  the tag is `vX.Y.Z`.
- `scripts/release.sh` refuses a version with a suffix, and checks that
  both `Cargo.toml` equal the version exactly (no more stripping).
- The release workflow runs only for `vX.Y.Z` tags, and checks the same.
  A tag with a suffix (`v0.0.5-rc.1`) **starts nothing**: no build, no
  GitHub Release, no feed (decided with Alexandre: a GitHub pre-release
  without feeds, to download by hand, was the other option).

### One update channel

- The app follows **official releases only**: one feed, `stable.json`.
  Settings › Updates loses the channel choice; the preferences file
  forgets `update_channel` (an old "candidates" value is read and
  ignored, and not written again).
- **Moving over**: apps already installed (`0.0.2`, `0.0.3` set to
  "Release candidates") still read `candidates.json`. Until `v0.1.0`, the
  workflow writes `candidates.json` too, **with the same content as
  `stable.json`**, signed as "atelier feed candidates". After that, it is
  removed from the `update-feeds` release.

### Release candidates are built and installed locally

A new script, `scripts/install-candidate.sh <X.Y.Z-rc.N>`:

1. checks the version has a suffix, and that both `Cargo.toml` say its
   number (`0.0.5` for `0.0.5-rc.1`): the number is raised (and
   committed) once, when the freeze starts;
2. checks the three repositories have nothing uncommitted, so a candidate
   is always exactly a commit;
3. builds the bundle with `ATELIER_CANDIDATE_VERSION=<X.Y.Z-rc.N>` set,
   on macOS `Atelier.app` with that version in its `Info.plist`, on Linux
   the AppImage;
4. signs it **ad hoc, exactly like the release workflow**:
   `ATELIER_SIGNING_IDENTITY` is ignored;
5. replaces the installed app: it refuses while Atelier runs, moves
   `/Applications/Atelier.app` to the Bin (it can be put back), then
   copies the new one in. On Linux, the AppImage given with
   `--appimage <path>` is replaced the same way.

`Cargo.toml` never carries the suffix: the full version only exists in
the build, through the environment variable. Nothing to commit or undo
on `proto` or the release branch for each candidate.

No tag is needed: the About section shows the full version, and the
candidate is the commit the script built (the script prints it).

### Three kinds of build

| | Official | Local release candidate | Development |
|---|---|---|---|
| Made by | the release workflow (`ATELIER_OFFICIAL_BUILD`) | `install-candidate.sh` (`ATELIER_CANDIDATE_VERSION`) | `cargo run`, `run.sh`, the tests |
| Version shown | `0.0.5` | `0.0.5-rc.1` | `0.0.5` · development build |
| Data, log, keychain | "Atelier" | "Atelier" | "Atelier Dev" |
| Updater | on | on | off (except `--update-feed`) |
| Keys trusted | official | official | test key, with `--update-feed` |
| `--simulate-…` options | refused | refused | allowed |

- The desktop app reads its version from **one constant** (the candidate
  version when set, else `CARGO_PKG_VERSION`), used everywhere it says or
  compares its version: Settings › About, the updater, the notification
  cards, the newer-workspace screen and read-only bar, the user agent,
  the log, `last-version.txt`.
- Settings › About says "Atelier 0.0.5-rc.1 · release candidate".
- The core is not told about candidates: a workspace touched by a
  candidate records `0.0.5` (`written_by_version`, `created_by_version`).
  It is the version whose format it has, which is what those rows are for.

### A candidate updates itself to the official release

Semantic versioning orders `0.0.5-rc.1` < `0.0.5-rc.2` < `0.0.5` (the
updater already compares this way). When `v0.0.5` is published, the
installed candidate finds it in `stable.json` and installs it through
the normal updater. Until then, Settings › Updates says "You keep Atelier
0.0.5-rc.1 until 0.0.5 or newer comes out."

Example, a freeze for 0.0.5:

| Day | What happens | Installed app |
|---|---|---|
| 1 | Freeze: `release/v0.0.5` cut, `Cargo.toml` set to 0.0.5 and committed; `install-candidate.sh 0.0.5-rc.1` | 0.0.5-rc.1 |
| 3 | A crash is fixed on the branch; `install-candidate.sh 0.0.5-rc.2` | 0.0.5-rc.2 |
| 10 | A week with no new fix: `release.sh 0.0.5`, the workflow publishes | 0.0.5-rc.2 |
| 10 | The updater sees 0.0.5 > 0.0.5-rc.2, downloads, installs at quit | 0.0.5 |

Everyone else goes from 0.0.4 straight to 0.0.5 and never sees a
candidate.

### Signatures

- **minisign is unchanged**: the feed and each download are signed by
  the workflow and checked by the app with the official keys.
- **The download's version** must still equal the feed's: for official
  releases both are now the same plain number.
- **Apple's signature**: the updater requires the update to have the
  same team as the running app. A local candidate and an official build
  are both ad hoc: both have no team (`None` = `None`), so the check
  passes. A test checks it with two ad hoc bundles.
- **Later, with an Apple Developer ID**: the same certificate signs both,
  in the workflow (a secret) and on Alexandre's Mac (his keychain), so
  the teams stay equal. Not built now.
- **The keychain asks once per candidate**: an ad hoc signature changes
  with each build, so macOS asks for the login password the first time a
  new candidate reads the workspace key; "Always Allow" answers it until
  the next build. Official updates, ad hoc too, do the same.

### Formats and the real workspace

A candidate uses the real workspace. If it raised the saved format, its
first launch would upgrade it (with the before-upgrade backup, ADR
0037), and an older official app would then show the newer-workspace
screen. During a freeze, formats don't change (ADR 0036), so a candidate
only meets this when it is the first candidate after an open window that
changed a format: the official release that follows has the same format,
and installs over it.

## Consequences

- `atelier-desktop`, in steps:
  1. the build kinds and the one version constant (`startup.rs`), About;
  2. one channel: Settings, preferences, the updater (`Channel` removed);
  3. the test that two ad hoc bundles pass the team check;
  4. `release.sh` (no suffix, exact version) and the release workflow
     (plain tags, `stable.json` and the moving-over `candidates.json`);
  5. `scripts/install-candidate.sh`, and `bundle-macos.sh` /
     `bundle-linux.sh` taking the candidate version.
- `atelier-docs`: "Revised by" lines in ADRs 0036, 0038 and 0039, the
  ADR index, `CLAUDE.md` (Git workflow: candidates installed locally),
  `roadmap/status.md`, `product/status.fr.md`.
- `atelier-desktop/DEVELOPING.md`: the scripts table and "Your
  workspace" (a candidate uses the real one).
- The next official release is `0.0.4`. Alexandre's installed 0.0.2 (on
  "Release candidates") reads `candidates.json`, finds `0.0.4`, and the
  download says `0.0.4`: it is accepted.
