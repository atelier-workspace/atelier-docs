# Atelier — Documentation

Atelier is a free alternative to Notion: native, local-first, encrypted,
built for individuals. This repository holds the project's documentation.

| Document | What's inside |
|---|---|
| [SPECS.fr.md](SPECS.fr.md) | Product spec, in French: every decision in one place |
| [ROADMAP.md](ROADMAP.md) | Vision, features, schedule |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Technical design |
| [GUIDE.md](GUIDE.md) | Developer guide: start here if you are new to Rust |
| [adr/](adr/) | Architecture Decision Records |
| [CLAUDE.md](CLAUDE.md) | How we work together (shared by every repository) |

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
