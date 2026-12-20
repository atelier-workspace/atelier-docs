> [Home](../../README.md) › [Research](../README.md)

> Archived on 2026-12-20 from the throwaway spike `atelier-ipad-spike`, whose folder was then removed. Its code, screenshots and measure logs are gone; the numbers below are what is kept. Decision: [ADR 0093](../../adr/0093-the-ipad-app.md).

# Spike: Swift + Rust (UniFFI) for Atelier on iPad

- **Date**: 2026-12-18
- **Question**: does a native Swift UI over `atelier-core` through UniFFI
  hit intrinsic technical limits for an iPad whiteboard drawn with the
  Apple Pencil?
- **Short answer**: no blocking limit. The core builds for iOS without a
  single change, SQLCipher works, strokes go into Atelier's own format and
  survive a relaunch. Four things must shape the real design: the
  workspace is not `Send` (one core thread), the `keyring` crate doesn't
  work on iOS (the Keychain comes from Swift), UniFFI records are far too
  slow for bulk data (use bytes), and PencilKit does not fit our stroke
  format (use our own canvas).
- **Environment**: Mac on Apple silicon, Xcode 27.3, iPadOS 27.2
  simulator (iPad Pro 13-inch (M5)), Rust 1.99.1, UniFFI 0.33.0. The core
  is `proto` at `2d39623` (0.1.0), through a separate worktree
  (`vendor/atelier-core`, detached): the core's own working tree was not
  touched. **Nothing was run on a real iPad**: every Pencil-specific
  result below is either measured in the simulator (no Pencil) or read
  from the APIs, and says which.

## What was built

```text
atelier-ipad-spike/
├── atelier-ffi/          the UniFFI crate (Rust, ~1,100 lines with tests)
├── tools/uniffi-bindgen/ the bindings generator, a crate of its own
├── app/Sources/          the SwiftUI + UIKit app (~1,000 lines)
├── app/Support/          Info.plist, simulator entitlements
├── scripts/              build-rust.sh, build-app.sh, build-xcframework.sh
├── app/AtelierSpike.xcodeproj  hand-written Xcode project (added for the real iPad)
├── measures/             raw logs of every build and benchmark
└── vendor/atelier-core   git worktree of the core's proto (ignored)
```

- `atelier-ffi` exports, through the core's **public API only**:
  `AtelierBoard.open(folder, secrets)` (open or make a workspace in the
  app's sandbox, then open or make a whiteboard "iPad spike"),
  `addStroke`, `addPackedStroke`, `addBuiltStroke` (three ways to send a
  stroke, for the measures), `strokes()`, `strokesPacked()`, plus
  `StrokeBuilder` and `noop*` functions for timing. Records `PenSample`
  and `DrawnStroke` are converted to the core's `Stroke`/`StrokePoint`
  (ADR 0068) on the Rust side: Swift never sees sixteenths of a unit or
  pressures in 0–65535.
- The app has two canvases behind a segmented control, both saving
  through the core: a **custom UIKit canvas** fed by `UITouch` (precise
  location, coalesced and predicted touches, estimated-properties
  updates, hover, `UIPencilInteraction` double tap and squeeze; Core
  Graphics rendering, one-finger pan and pinch zoom), and **PencilKit**
  (`PKCanvasView` + `PKToolPicker`; every new `PKStroke` is converted to
  Atelier's format, the drawing is rebuilt from the core's strokes when the
  board opens; `PKDrawing` is never saved).
- No Xcode project: `swiftc` compiles the sources and the generated
  bindings, links the static library, and the script assembles and signs
  the `.app`. It was enough for a spike and avoided a new tool (XcodeGen
  was not needed).

## What works (verified)

| Check | Result |
|---|---|
| `atelier-core` builds for `aarch64-apple-ios-sim` and `aarch64-apple-ios` | Yes, **no change to the core**. One feature flag added from `atelier-ffi` (see Keychain) |
| `rusqlite` + `bundled-sqlcipher` on iOS | Builds with CommonCrypto (no OpenSSL); encrypted workspace created, written and reopened in the simulator |
| `loro` | Builds; only exercised through opening a workspace (sync not tested) |
| Workspace in the app sandbox | `Application Support/Workspace`; the folder lock (`flock`) works |
| Key in the iOS Keychain | Yes, through a Swift `SecretStore` called back by the core (UniFFI foreign trait) |
| Strokes survive a relaunch | Yes: drawn by finger, by PencilKit, and by the user in the simulator panel, all back after `simctl terminate` + relaunch |
| Swift 6 strict concurrency | The generated bindings and the app type-check with `-swift-version 6`, no warning |
| Rust tests on the Mac | 6 pass (`cargo test -p atelier-ffi`): conversions, persistence through reopening, a workspace without its key is locked |
| One-finger pan, pinch zoom, finger drawing in the simulator | Yes (screenshots taken during the spike) |

## Measures

Simulator on an Apple-silicon Mac: absolute numbers are faster than an
iPad will be; the **ratios** are what matter. Raw logs in `measures/`.

### Crossing the boundary

| What | Time |
|---|---|
| Empty call Swift → Rust | 2–6 ns |
| Call carrying one `PenSample` record | 140–220 ns |
| One stroke of 200 points as a `Vec<PenSample>` | 13.5 µs (67 ns per point) |
| `StrokeBuilder.addPoint` (one call per point) | 150–220 ns per point |

### Saving one 200-point stroke (each in a new tile, 100 strokes)

| Way | Total | Core edit | Core save (SQLCipher) | Boundary + thread hop |
|---|---|---|---|---|
| Records | 0.34 ms | 0.002 ms | 0.31 ms | **0.026 ms** |
| Packed bytes | 0.38 ms | 0.004 ms | 0.34 ms | 0.031 ms |
| One call per point | 0.40 ms | 0.003 ms | 0.35 ms | 0.045 ms |

**Per stroke vs per point**: the FFI is under 10 % of saving a stroke in
every case; sending points one by one while the pen moves costs
~0.15–0.2 ms more per 200-point stroke, nothing a user feels. Packing
the points in bytes gains nothing on the way **in**.

A first run, with all strokes in the same tile, saved ever more slowly
(each save rewrites the whole tile, ADR 0068): not an FFI matter, but
dense handwriting in one 1,024-unit tile will feel it. To watch on a
real iPad.

### Reading a full board back (20,300 strokes of ~60 points, 1.2 M points)

| What | Time |
|---|---|
| Opening the workspace and the board (core) | 66–74 ms |
| Converting every stroke to records, Rust side only | 6.6 ms |
| **`strokes()` through UniFFI records** | **1,654–2,174 ms** |
| `strokesPacked()` as bytes (30.6 MB) | 27 ms |
| Decoding those bytes into the same Swift structs | 6.8 ms |

**UniFFI's generated decoding of nested records is ~50× slower than bytes
for bulk data** (about 1.3 µs per point, with an `Option<f32>` tag and
bounds checks per field). This is the one measured limit that changes
the design: bulk data must cross as bytes (or better, not cross at all:
see the recommendation).

### Opening and creating

| What | Time |
|---|---|
| Creating a workspace (Argon2id key hardening + SQLCipher + Keychain) | 134–204 ms |
| Reopening a small workspace (Keychain read + SQLCipher) | 14–88 ms |

### Build and size

| What | Value |
|---|---|
| First build for the simulator (core + FFI + host proc-macros), cold | 4 min 04 s |
| Bindings generator (host, once) | 1 min 04 s |
| First build for a real iPad (host tools already built) | 1 min 25 s |
| Rebuilding after a change in `atelier-ffi` | 4.7 s |
| Compiling and bundling the Swift app (`swiftc -O -wmo`) | ~7 s |
| `libatelier_ffi.a` on disk | 110 MB (irrelevant: the linker keeps what is used) |
| App binary for a real iPad, stripped | **7.6 MB** |
| …of which Rust code | 4.9 MB |
| …of which SQLCipher (C) | 1.7 MB |
| …of which Swift app + generated bindings | 0.19 MB |

The size is fine for an App Store app (it compresses further).

## Intrinsic limits found, and what they mean

### 1. The core's `Workspace` is not `Send` → one core thread

`Workspace` holds `Box<dyn PageStore>` with no `Send` bound; UniFFI
objects must be `Send + Sync` because Swift may call them from any
thread. The spike gives the workspace **a thread of its own**: every
method sends a job and waits (`board.rs`). This costs ~25 µs per call
(measured above) and has a real benefit: SQLite never runs on the main
thread. Swift calls go through one serial queue, and the UI never waits
for a save (the stroke is drawn from Swift's own copy the moment the pen
lifts).

It is a limit of today's core, not of Swift + Rust. Two ways forward:
keep the core thread (recommended: it is what a UI should do anyway), and
expose it to Swift as `async` functions (UniFFI supports them) instead of
blocking calls; or add `Send` to `PageStore` in the core so a `Mutex`
would do. Callbacks from the core thread into Swift (the Keychain) work,
and the generated protocol is `Sendable`.

### 2. `keyring` does not work on iOS → the Keychain from Swift

- `keyring` 4.2 depends on `apple-native-keyring-store` **without** its
  `protected` feature, which refuses to compile on iOS
  (`compile_error!("The protected feature is required on iOS")`).
  `atelier-ffi` turns the feature on for its own build (Cargo unifies
  features), without touching the core.
- Even compiled, `keyring`'s v1 API sets **no default store on iOS**:
  `SystemKeyVault` fails at run time ("No default store has been set").
- What works: a 30-line `SecretStore` protocol implemented in Swift
  (Security framework, generic passwords under service `Atelier`, the
  same entry names as the desktop, `AfterFirstUnlockThisDeviceOnly`) and
  adapted to the core's `KeyVault` trait in `atelier-ffi/src/vault.rs`.
  The core is unchanged.
- The Keychain refuses an app without an application identifier
  (`-34018`). In the simulator, the entitlements must be in a
  `__TEXT,__entitlements` section of the binary, as Xcode does: put in an
  ad hoc signature, they make the simulator refuse to launch the app
  (exit 78). A signed device build gets them from its provisioning
  profile.

### 3. UniFFI records are slow for bulk data → bytes, or keep it in Rust

See the measures: 1.6–2.2 s against 34 ms for a full board. Small calls
are cheap (nanoseconds), so the API should be **coarse-grained for
commands, bytes for bulk**. The better answer for strokes is not to send
points to Swift at all: the desktop already makes a stroke's triangles
once (ADR 0068, `atelier-desktop/src/editor/whiteboard_strokes.rs`). If
that tessellation moved into the core (it is UI-free geometry), the iPad
would receive ready vertex buffers for Metal, and the two apps would draw
a stroke **identically**.

### 4. PencilKit doesn't fit Atelier's *current* stroke format

*Added after the spike*: most of the losses below come from today's
format (ADR 0068: ten named colours, pen or highlighter, one width), not
from PencilKit. `PKStroke` exposes its whole model publicly (ink type and
colour, control points with size, opacity, force, angles and times,
transform, eraser mask, random seed, id): extending Atelier's format to
keep all of it, and letting PencilKit draw on the iPad, is a real option
(see the follow-up discussion); the cost moves to the other apps, which
must draw these inks themselves.

What the spike showed (screenshots and accessibility tree):

- **PencilKit's path points are spline control points, not samples.**
  Atelier's raw samples handed to PencilKit become a different curve
  (a zigzag drawn on the custom canvas is shown as a smooth wave), and a
  PencilKit stroke gives back its fitted control points, not the
  coalesced samples with their real times. Handwriting recognition later
  wants the samples (ADR 0068).
- **What is lost from PencilKit to Atelier**: the ink type (pen,
  monoline, pencil, crayon, fountain pen, reed, watercolour → only pen
  or highlighter), any colour outside the ten named colours (the core
  keeps an `OptionColor` per stroke; the spike takes the closest one),
  the per-point size (the core keeps one width), and **whether a finger
  or a Pencil drew**: PencilKit records a force for a finger too.
- **The eraser, the lasso and PencilKit's undo** change strokes. *Corrected
  after the spike:* since iPadOS 27, `PKStroke` is `Identifiable` with a
  **settable `UUID` id**, so each PencilKit stroke can carry its Atelier
  `ElementId` (a UUID too) and edits map back to the core by id. Before
  iPadOS 27 only diffing would work. The spike's converter didn't use it.
- **Rendering differs**: the same stroke from the core looks paler and
  thinner in PencilKit than in the custom canvas, so a stroke would not
  look the same on the iPad and the desktop.
- In the iPadOS 27.2 simulator, a `PKCanvasView` with an opaque white
  background didn't show its ink at all (strokes were there, invisible);
  transparent with white behind works.

The **custom canvas maps one to one** to the format: `preciseLocation`
→ place, `timestamp` → time, `force / maximumPossibleForce` → pressure,
`altitudeAngle` / `azimuthAngle(in:)` → tilt; coalesced touches give the
Pencil's full rate, predicted touches are drawn ahead and thrown away,
estimated force and angles are corrected when they arrive. The cost is
ours to pay: a renderer (smoothing, pressure-width, Metal for latency)
and the tools UI. iPadOS 18 lets `PKToolPicker` carry custom items: using
Apple's picker UI over our own canvas is worth a test.

### 5. The simulator can't judge the Pencil

- No Pencil input: no pressure, tilt, hover, 240 Hz coalesced samples,
  double tap or squeeze. The simulator's mouse is a finger
  (`UITouch.type == .direct`); the spike has a "Finger draws" switch for
  it. Hover (`UIHoverGestureRecognizer.zOffset`), double tap and squeeze
  (`UIPencilInteraction`) are wired in but **untested**.
- Latency can't be felt in the simulator. Drawing never waits for the
  core, so the FFI is out of the latency path; what remains is the
  renderer (Core Graphics here, Metal in a product).
- Timings come from a Mac CPU; an iPad's will be slower, the ratios
  should hold.

## Not limits, but gaps in the format for a tablet (core decisions)

- Colours: ten named colours per stroke (fine for the desktop's palette;
  PencilKit-style free colours would need a format change).
- The Apple Pencil Pro gives a **barrel roll angle**; the format has no
  place for it (only altitude and azimuth).
- Finger vs Pencil is implied by "no pressure"; that is enough today.
- The eraser takes whole strokes; ADR 0068 left cutting strokes "for the
  tablet".

## Recommendation

### The real `atelier-ffi` crate (in the core's Cargo workspace)

1. **Public API of the core only**, UniFFI proc-macros, no UDL. The core
   keeps no UniFFI dependency (as in this spike).
2. **One core thread** owning the `Workspace`, exposed as UniFFI `async`
   methods so Swift awaits instead of blocking a queue. Commands are
   coarse ("add this stroke", "move these elements"), never per field.
3. **Bulk data as bytes** with a versioned layout, or better, **render
   geometry made by the core** (move stroke tessellation from the
   desktop into the core) so both apps draw the same thing.
4. **Key vault from Swift** (`SecretStore` callback), or a `KeyVault` in
   `atelier-ffi` over `security-framework` directly; don't rely on
   `keyring` on iOS. Keep the `protected` feature trick, or ask the core
   to depend on `keyring` only for desktop targets.
5. Bindings generated in **library mode** by a separate tool crate, so
   the core isn't built twice.
6. Ship an **XCFramework** (device + simulator slices) and the generated
   Swift in a local Swift package consumed by the iPad app.

### The `atelier-ipad` repository

1. SwiftUI for the shell, **UIKit for the canvas**: a custom view fed by
   `UITouch` with a **Metal** renderer, not PencilKit.
2. An Xcode project (committed, or generated by XcodeGen/Tuist: decide
   in its ADR) plus a script that builds the Rust slices; CI on macOS.
3. Test on a **real iPad with a Pencil (Pro for squeeze and roll)**
   early: latency, hover, double tap/squeeze, Scribble (not tried here)
   and the per-tile save cost with dense handwriting.

### ADR

The spike confirms the plan. Note: **ADR 0087 is already taken**
("the workspace's list of devices"); the next free number is **0093**.

## New dependencies (spike only, none added to the real repositories)

| Crate | Why | License |
|---|---|---|
| `uniffi` 0.33 (`uniffi_core`, `uniffi_macros`, `uniffi_internal_macros`) | The FFI layer and the Swift bindings | MPL-2.0 |
| `uniffi_bindgen` 0.33 + `askama`, `goblin`, `cargo_metadata`, `clap`… | The generator, host tool only, never in the app | MPL-2.0 (generator), MIT / Apache-2.0 (others) |
| `apple-native-keyring-store` (already in the core) with its `protected` feature, pulling `security-framework` (already in the core) | Lets `keyring` compile on iOS | MIT OR Apache-2.0 |
| `tempfile` (already a dev-dependency of the core) | Tests only | MIT OR Apache-2.0 |

No other tool was installed: Xcode 27.3 was already in `/Applications`
(only `xcode-select` pointed at the Command Line Tools; the scripts set
`DEVELOPER_DIR`). The Rust targets `aarch64-apple-ios` and
`aarch64-apple-ios-sim` were added with `rustup`.

## How to run it again

```bash
cd atelier-ipad-spike
git -C ../atelier-core worktree add --detach "$PWD/vendor/atelier-core" proto  # if vendor/ is missing
scripts/build-rust.sh                      # simulator slice + Swift bindings
TARGETS="aarch64-apple-ios-sim aarch64-apple-ios" scripts/build-rust.sh
scripts/build-app.sh                       # build/simulator/AtelierSpike.app
cargo test -p atelier-ffi                  # Rust tests on the Mac
```

On a real iPad, through Xcode (signing with a free Apple account; steps
in French in `TESTING-ON-IPAD.fr.md`):

```bash
scripts/build-xcframework.sh               # both slices + bindings → build/AtelierFFI.xcframework
open app/AtelierSpike.xcodeproj            # pick a team and a bundle id, then Run
```

The project's Run action uses the Release configuration. Without Xcode,
install and launch with `xcrun simctl install` / `launch`; the
launch argument `-bench` runs the measures and prints `BENCH` lines,
`-drawTestStroke` adds a stroke once the board is open.
