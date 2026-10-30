# Atelier — Documentation

A pages-and-databases tool **like Notion**, with **Craft's polish**, that
**belongs to its users**:

- **100% open source.**
- **Native**: no Electron, no webview. Instant startup, low memory use.
- **Local-first**: complete without an account or a server; sync is optional.
- **Encrypted**: everything is encrypted on the device, including during sync.
- **For individuals**, not companies. Sharing stays occasional.
- **Pages and whiteboards**: linear writing on a computer, mind maps with a
  stylus on a tablet, on the same data.
- **Ships in English first**; translations come later.

Atelier was called "Brain2" until 2026-10-25.

## Map of the documentation

Like a Notion or Obsidian workspace: each folder is a section, each section
starts with its index page, and every page links back up at the top.

| Section | What's inside | Language |
|---|---|---|
| [Product](product/README.fr.md) | Vision, features, design, decisions, open questions: the product spec | French |
| [Roadmap](roadmap/README.md) | Phases, schedule, landscape, technologies to explore | English |
| [Architecture](architecture/README.md) | Technical design: code layout, data model, storage, sync | English |
| [Guide](guide/README.md) | Developer guide: start here if you are new to Rust | English |
| [Research](research/README.md) | Studies of other projects and libraries | English |
| [ADRs](adr/) | Architecture Decision Records, one decision per file | English |
| [CLAUDE.md](CLAUDE.md) | How we work together (shared by every repository) | English |

The product spec is written in French for Alexandre, our product owner; the
technical docs are in English, like the code.

## The repositories

All in the [Atelier-BrainHelper](https://github.com/Atelier-BrainHelper)
GitHub organization:

| Repository | Content |
|---|---|
| [atelier-core](https://github.com/Atelier-BrainHelper/atelier-core) | The Rust library: data model and editing rules, no UI |
| [atelier-desktop](https://github.com/Atelier-BrainHelper/atelier-desktop) | The desktop app (macOS, Linux, Windows) |
| [atelier-docs](https://github.com/Atelier-BrainHelper/atelier-docs) | This documentation |

## Setting up a workspace

Clone the repositories side by side in one folder, and add a `CLAUDE.md` at
the top that imports the shared rules:

```bash
mkdir Atelier && cd Atelier
git clone git@github.com:Atelier-BrainHelper/atelier-core.git core
git clone git@github.com:Atelier-BrainHelper/atelier-desktop.git desktop
git clone git@github.com:Atelier-BrainHelper/atelier-docs.git docs
echo "@docs/CLAUDE.md" > CLAUDE.md
```

See [ADR 0002](adr/0002-multiple-repositories.md) for the reasons behind this
layout.
