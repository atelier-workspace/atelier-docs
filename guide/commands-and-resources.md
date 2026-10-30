# Everyday commands and learning resources

> [Home](../README.md) › [Guide](README.md)

```bash
scripts/check.sh                     # format, lint, test: run before committing
cargo run                            # build and launch the app (in desktop/)
cargo test                           # run every test of the repository
cargo test split                     # only tests whose name contains "split" (in core/)
cargo fmt                            # format the code
cargo clippy --all-targets -- -D warnings               # lint (style and bugs)
cargo doc --no-deps --open                              # browse our API docs
```

`cargo doc` turns every `///` comment into a website: it's the best way to
explore the code.

## Learning resources

1. [The Rust Book](https://doc.rust-lang.org/book/): read chapters 1 to 10 first.
2. [Rust by Example](https://doc.rust-lang.org/rust-by-example/): short runnable examples.
3. [Rustlings](https://github.com/rust-lang/rustlings): small exercises to fix.
4. [GPUI examples](https://github.com/zed-industries/zed/tree/main/crates/gpui/examples):
   how the UI framework is used.
