# Technologies to explore

> [Home](../README.md) › [Roadmap](README.md)

| Area | Candidates | To validate |
|---|---|---|
| Core | **Rust** | — |
| Desktop UI | **GPUI** (Zed) · alternatives: GTK4 + libadwaita (Linux), SwiftUI/AppKit (Mac), Slint, Iced, Xilem | Block editor, IME, accessibility, spellcheck |
| Mobile UI (v2) | Native Swift / Kotlin on top of the core through **UniFFI** | — |
| CRDT / history | **Loro** · Automerge · Yrs | Performance on big pages, rich text, moving blocks |
| Local storage | **SQLCipher** (encrypted SQLite), decided in ADR 0003 | Builds on all 3 OSes, cost on the perf budget |
| Encryption | XChaCha20-Poly1305, Argon2id, BIP-39 phrase (RustCrypto, `age`) | Key management and rotation |
| Search | **SQLite FTS5** (in the encrypted DB) · Tantivy if needed | Speed on large workspaces |
| P2P | **iroh** (QUIC, hole punching, relays) · mDNS | Reliability behind home routers, battery use |
| Object storage | `object_store` (S3), WebDAV client | — |
| AI | OpenAI / Anthropic / Ollama-compatible HTTP clients, MCP protocol | Streaming, sandboxed tool calling |
| Spellcheck | Hunspell / nuspell, or the OS's native spellcheckers | Integration with the chosen UI |
| Stylus (big plus / v2) | Rnote as a reference, PencilKit on iPad | Shared vector format |
