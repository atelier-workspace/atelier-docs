# Everyday commands and learning resources

> [Home](../README.md) › [Guide](README.md)

```bash
scripts/check.sh                     # format, lint, test: run before committing
cargo run                            # build and launch the app (in atelier-desktop/)
scripts/run.sh                       # same, signed so the Keychain stops asking (in atelier-desktop/, macOS)
cargo test                           # run every test of the repository
cargo test split                     # only tests whose name contains "split" (in atelier-core/)
cargo fmt                            # format the code
cargo clippy --all-targets -- -D warnings               # lint (style and bugs)
cargo doc --no-deps --open                              # browse our API docs
```

`cargo doc` turns every `///` comment into a website: it's the best way to
explore the code.

## The Keychain asks for the password at every rebuild (macOS)

The app keeps each workspace's key in the macOS Keychain. `cargo build` gives
the app a new signature at every rebuild, and the Keychain remembers
"Always Allow" for one signature only: after each rebuild, it asks for the
Mac's password again, once per key. `scripts/run.sh` builds the app, signs it
with the same certificate every time, then runs it, so "Always Allow" holds
after a rebuild.

It takes the "Apple Development" certificate Xcode made for the iPad app, if
there is one. The first launch signed this way asks one last time for each
key: choose "Always Allow". Signing may also ask once for `codesign` to use
the certificate's key: "Always Allow" too.

Without such a certificate, once per Mac:

1. Keychain Access › Certificate Assistant › Create a Certificate, type
   "Code Signing" (any name).
2. In `~/.zshrc`: `export ATELIER_SIGNING_IDENTITY="<the certificate's name>"`,
   then open a new terminal. This name always wins over the one found.

Test workspaces can avoid the Keychain entirely with `--insecure-dev-keys`.

## Learning resources

1. [The Rust Book](https://doc.rust-lang.org/book/): read chapters 1 to 10 first.
2. [Rust by Example](https://doc.rust-lang.org/rust-by-example/): short runnable examples.
3. [Rustlings](https://github.com/rust-lang/rustlings): small exercises to fix.
4. [GPUI examples](https://github.com/zed-industries/zed/tree/main/crates/gpui/examples):
   how the UI framework is used.
