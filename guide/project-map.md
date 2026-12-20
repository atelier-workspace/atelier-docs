# Map of the project

> [Home](../README.md) › [Guide](README.md)

Atelier is split into several git repositories, cloned side by side in one
folder ([ADR 0002](../adr/0002-multiple-repositories.md)):

```
Atelier/                    a plain folder (not a repository)
├── CLAUDE.md               one line: imports atelier-docs/CLAUDE.md
│
├── atelier-core/           the logic and the data, no user interface
│   ├── Cargo.toml          name, version, dependencies
│   ├── Cargo.lock          exact versions of every dependency (generated)
│   ├── src/                one module per object: block/, page/, database/,
│   │                       whiteboard/, workspace/, storage/, crypto/,
│   │                       search/, export/, import/…
│   ├── atelier-ffi/        the iPad's door to the core (UniFFI, ADR 0093);
│   │                       on branch feat/ipad-ffi, not merged yet
│   ├── tests/              integration, property and crash tests
│   ├── benches/            speed measurements (criterion)
│   └── scripts/check.sh    every check to run before a commit
│
├── atelier-desktop/        the app people run
│   ├── Cargo.toml          depends on GPUI and on ../atelier-core
│   ├── src/                main.rs, editor/ (the window), commands/,
│   │                       theme/, startup.rs…
│   ├── assets/             fonts, icons, the app's icon
│   ├── examples/           small prototypes (motion, whiteboard, fonts)
│   └── scripts/            check.sh, run.sh, bundle and release scripts
│
├── atelier-ipad/           the iPad app: Swift (SwiftUI shell, UIKit board,
│   │                       PencilKit ink) over the core, not a Rust crate
│   ├── app/Sources/        Core/ (CoreClient), Board/, Ink/, Shell/
│   └── scripts/            import the core's iOS build, build, install
│
└── atelier-docs/           this documentation
    ├── README.md           home: map of the documentation
    ├── glossary.md         the words of the app
    ├── product/            product spec (French)
    ├── roadmap/            where we are, history, phases
    ├── architecture/       how it is built, with diagrams
    ├── guide/              this guide
    ├── research/           studies of other projects
    ├── adr/                one decision per file
    ├── scripts/check.sh    checks the links
    └── CLAUDE.md           shared working rules
```

Every module, file by file, is listed in
[code layout](../architecture/code-layout.md). Each code repository also
has a `target/` folder: build output, ignored by git, safe to delete.

The split between `atelier-core` and `atelier-desktop` is the most
important idea of the project:

- **The core is the brain.** It knows what a document is, how editing
  works, how to save and search. It has no window, no GPU, no mouse. It
  can be tested on its own, and the future mobile apps will reuse it
  unchanged ([how the core works](../architecture/core.md)).
- **The desktop app is the shell.** It turns keyboard and mouse events
  into calls to the core, and draws the result
  ([desktop interface](../architecture/desktop-interface.md)).
