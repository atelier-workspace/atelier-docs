# Technologies to explore

> [Home](../README.md) › [Research](README.md)

| Area | Candidates | To validate |
|---|---|---|
| Core | **Rust** | — |
| Desktop UI | **GPUI** (Zed), chosen 2026-10-31 ([ADR 0006](../adr/0006-gpui-from-zed-repository.md)) · fallback if its support fades: native SwiftUI/AppKit (Mac) and GTK4 (Linux) apps | Spellcheck, accessibility of the editor (AccessKit) |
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
