# Atelier — Documentation

A pages-and-databases tool **like Notion**, with **Craft's polish**, that
**belongs to its users**:

- **100% open source.**
- **Native**: no Electron, no webview. Instant startup, low memory use.
- **Local-first**: complete without an account or a server; sync is optional.
- **Encrypted**: everything is encrypted on the device, including during sync.
- **For individuals**, not companies. Sharing stays occasional.
- **Pages, databases and whiteboards**: linear writing on a computer, mind
  maps with a stylus on a tablet, on the same data.
- **macOS and Linux** first; Windows is a "big plus" for later.
- **Ships in English first** (British English); translations come later.

Atelier was called "Brain2" until 2026-10-25. It is a prototype: the
first test release, `v0.0.1-alpha`, came out on 2026-11-29.

## Where to start

| You want to… | Read |
|---|---|
| Pick the work up again | [Where we are](roadmap/status.md), then [the history](roadmap/history.md) |
| Know what Atelier will do | [The product spec](product/README.fr.md) (French) |
| Understand how it is built | [Architecture](architecture/README.md): diagrams of the core, the desktop app, saving and crashes |
| Learn Rust on this project | [The developer guide](guide/README.md), from the top |
| Know why something is the way it is | [The decisions (ADRs)](adr/README.md) |
| Check what a word means | [The glossary](glossary.md) |

## Map of the documentation

Each folder is a section; each section starts with its index page, and
every page links back up at the top.

| Section | What's inside | Language |
|---|---|---|
| [Product](product/README.fr.md) | Vision, features, design, decisions, open questions: the product spec | French |
| [Roadmap](roadmap/README.md) | Where we are, the history, the phases | English |
| [Architecture](architecture/README.md) | How the core and the app work, data model, storage, sync, performance | English |
| [Guide](guide/README.md) | Developer guide: start here if you are new to Rust | English |
| [Research](research/README.md) | Studies of other projects and libraries | English |
| [ADRs](adr/README.md) | Architecture Decision Records, one decision per file | English |
| [Glossary](glossary.md) | The app's words, with their French equivalent | English and French |
| [CLAUDE.md](CLAUDE.md) | How we work together (shared by every repository) | English |

The product spec is written in French for Alexandre, our product owner; the
technical docs are in English, like the code. When a decision changes, the
French and English pages change together.

## The repositories

All in the [Atelier-BrainHelper](https://github.com/Atelier-BrainHelper)
GitHub organization:

| Repository | Content |
|---|---|
| [atelier-core](https://github.com/Atelier-BrainHelper/atelier-core) | The Rust library: the data, the editing rules, storage, search; no UI |
| [atelier-desktop](https://github.com/Atelier-BrainHelper/atelier-desktop) | The desktop app (macOS, Linux) |
| [atelier-docs](https://github.com/Atelier-BrainHelper/atelier-docs) | This documentation |
| [atelier-website](https://github.com/Atelier-BrainHelper/atelier-website) | The public website, served by GitHub Pages ([ADR 0040](adr/0040-public-website.md)) |

## Setting up a workspace

Clone the repositories side by side in one folder, switch them to the
working branch `proto`, and add a `CLAUDE.md` at the top that imports the
shared rules:

```bash
mkdir Atelier && cd Atelier
git clone git@github.com:Atelier-BrainHelper/atelier-core.git
git clone git@github.com:Atelier-BrainHelper/atelier-desktop.git
git clone git@github.com:Atelier-BrainHelper/atelier-docs.git
git clone git@github.com:Atelier-BrainHelper/atelier-website.git
for repository in atelier-core atelier-desktop atelier-docs atelier-website; do git -C $repository switch proto; done
echo "@atelier-docs/CLAUDE.md" > CLAUDE.md
```

Then build and run the app from `atelier-desktop` (see its README). See
[ADR 0002](adr/0002-multiple-repositories.md) for the reasons behind this
layout.

## Checking the docs

```bash
scripts/check.sh    # every relative link and anchor points somewhere
```

It runs before every commit in this repository, like `scripts/check.sh` in
the code repositories.
