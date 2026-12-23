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

Atelier was called "Brain2" until 2026-10-25. It is an early alpha: test
releases since 2026-11-29, the last one `v0.0.9` (2026-12-14).

## Made by a human, with Claude's help

Atelier is developed with the help of Claude, Anthropic's AI, on the
technical side (the Rust code): to get the most out of the technology and
keep development moving. The concept and the design stay human-made as far
as possible.

Alexandre, who designs the project and its architecture, is always glad to
talk about the app: its direction, its problems and what comes next.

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
| [Roadmap](roadmap/README.md) | Where we are, the history, the versions (v0, v1, v2) | English |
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

All in the [atelier-workspace](https://github.com/atelier-workspace)
GitHub organization:

| Repository | Content |
|---|---|
| [atelier-core](https://github.com/atelier-workspace/atelier-core) | The Rust library: the data, the editing rules, storage, search; no UI |
| [atelier-desktop](https://github.com/atelier-workspace/atelier-desktop) | The desktop app (macOS, Linux) |
| [atelier-ipad](https://github.com/atelier-workspace/atelier-ipad) | The iPad app, a prototype (a private repository for now) |
| [atelier-docs](https://github.com/atelier-workspace/atelier-docs) | This documentation |
| [atelier-website](https://github.com/atelier-workspace/atelier-website) | The public website, served by GitHub Pages ([ADR 0040](adr/0040-public-website.md)) |

## Setting up a workspace

Clone the repositories side by side in one folder, switch them to the
working branch `proto`, and add a `CLAUDE.md` at the top that imports the
shared rules:

```bash
mkdir Atelier && cd Atelier
git clone git@github.com:atelier-workspace/atelier-core.git
git clone git@github.com:atelier-workspace/atelier-desktop.git
git clone git@github.com:atelier-workspace/atelier-docs.git
git clone git@github.com:atelier-workspace/atelier-website.git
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

## Licence

This documentation is licensed under
[Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/)
(`CC-BY-SA-4.0`, full text in [LICENSE](LICENSE)): reuse and adapt it, as
long as you credit Atelier and share your version under the same licence.

The scripts in `scripts/` are under the licence of Atelier's code, the
[GNU Affero General Public License v3.0 or later](https://www.gnu.org/licenses/agpl-3.0.html).
