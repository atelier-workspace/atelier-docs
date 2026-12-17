# Linux: to do

> [Home](../README.md) › [Roadmap](README.md)

Proposals waiting for a decision, gathered on 2026-12-17 after the app
failed to start on Fedora 44. They belong to the v1's first focus,
"finishing what exists" ([v1](v1.md)): the Linux build checked on real
machines.

## What happened

On Fedora 44 (in a VM), the AppImage stopped at once:

```text
./Atelier-0.0.8-linux-x86_64.AppImage: error while loading shared libraries:
libcrypto.so.4: cannot open shared object file: No such file or directory
```

That AppImage was **not the release's**: it was a local candidate, built
on the development machine (a rolling distribution) by
`scripts/install-candidate.sh`. A build links against the libraries of the
system it is built on:

| | Local candidate | Release AppImage (CI, Ubuntu 22.04) |
|---|---|---|
| OpenSSL it asks for | `libcrypto.so.4` (OpenSSL 4) | `libcrypto.so.3` (OpenSSL 3) |
| Newest glibc it needs | 2.44 | 2.35 |

Fedora 44 has OpenSSL 3 and an older glibc, so the local candidate cannot
run there, even with OpenSSL fixed. The release AppImage should start; to
check in the VM.

**Rule of thumb until the items below are done: only the CI's AppImage
goes to other machines.** A local candidate only runs on the machine that
built it (or one at least as recent).

## To do

- [ ] **Check that the release AppImage starts on Fedora 44.**
- [ ] **Build OpenSSL into the app.** Today the app needs the system's
      `libcrypto`: SQLCipher (`rusqlite` with `bundled-sqlcipher`) uses
      OpenSSL on Linux. The day a distribution ships only OpenSSL 4
      (`libcrypto.so.4`), even the release AppImage breaks.
  - Proposal: `rusqlite`'s `bundled-sqlcipher-vendored-openssl` feature
    in `atelier-core`. OpenSSL is compiled into the binary; no system
    `libcrypto` is needed any more.
  - New dependency (needs approval): `openssl-src`, Apache-2.0 (like
    OpenSSL 3 and later).
  - Cost: a longer first build; the build needs `perl` (already on the
    CI's Ubuntu runners).
  - Rejected alternative: shipping `libcrypto.so.3` inside the AppImage.
    More fragile: the library search path must be set at launch.
  - Core change, so committed in `atelier-core` first.
- [ ] **A check of the bundled binary's libraries, in
      `scripts/bundle-linux.sh`** (the failing test of the fix above). It
      reads the libraries the binary asks for (`readelf -d`, the `NEEDED`
      lines) and refuses:
  - any library outside an allowed list (`libxcb`, `libxkbcommon`,
    `libxkbcommon-x11`, `libgcc_s`, `libm`, `libc`, the loader…);
  - a glibc newer than 2.35 (the CI's Ubuntu 22.04).

  Today it would fail on `libcrypto`, and, for a local build, on the
  glibc.
- [ ] **Portable local candidates (maybe).** Build the Linux candidate of
      `install-candidate.sh` in an Ubuntu 22.04 container, so it can go to
      other machines too. Needs a container tool on the development
      machine.
- [ ] **Test the app in VMs, across distributions and desktops.** One VM at
      a time (the development machine has 14 GB of memory). Proposed tool:
      `quickemu`/`quickget` (downloads the images and starts a VM in one
      command, so it can be scripted); GNOME Boxes works too, by hand.

  | Distribution | Desktop / session | Why |
  |---|---|---|
  | Ubuntu 22.04 | GNOME, X11 | the oldest glibc we aim for |
  | Ubuntu 24.04 | GNOME, Wayland | the most common |
  | Fedora 44 | GNOME, Wayland | the first failure |
  | Fedora 44 KDE | Plasma 6, Wayland | KDE |
  | Linux Mint 22 | Cinnamon, X11 | plain X11, beginners |
  | Debian 13 | Xfce, X11 | light, conservative |
  | openSUSE Tumbleweed | KDE | rolling, not Arch-based |

  In each one:
  - [ ] the window opens;
  - [ ] a workspace can be created (this tests the Secret Service
        keychain);
  - [ ] typing works;
  - [ ] quitting and opening the app again finds the workspace.
- [ ] **No Vulkan: a clear message instead of a crash.** GPUI draws with
      Vulkan; a VM without 3D acceleration often has none. Probably the
      next failure in the VMs: check what happens, and make the app say
      what is missing.

## Also noticed

- The GitHub organisation was renamed `atelier-workspace`; the local
  clones' `origin` still names `Atelier-BrainHelper` (it works through
  GitHub's redirect). Update with `git remote set-url`.
