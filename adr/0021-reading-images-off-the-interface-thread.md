# ADR 0021: Reading images off the interface's thread

- **Status**: accepted (2026-11-28)
- **Deciders**: Alexandre, Claude
- **Implementation**: `AssetReader`, `PendingAsset` and
  `Workspace::pending_asset` in the core (`workspace/assets.rs`), a reader
  for each store (`storage/sqlite.rs`, `workspace/store.rs`); the desktop
  app reads and decodes images in the background (`editor/decoded_images.rs`).

## Context

Images and files are kept in the encrypted database (ADR 0017). Only those
added and not saved yet stay in memory; the others are read again from the
database each time an app asks for them. The desktop app decodes images in
the background, but it read their bytes first, on the interface's thread.

Measured with 40 real photos (3.6 MB each, 12 Mpx): reading one from the
encrypted database takes **21 ms**, more than a whole frame (16.7 ms). SQLCipher
decrypts the database page by page, about 900 pages per photo. Every new
cover in a gallery, every image block scrolled into view, made the window
miss a frame. The benchmarks did not show it: their workspaces live in
memory, where reading costs nothing.

## Options

1. **A reader with its own connection** to the database file, usable from
   any thread. The database already uses a write-ahead log, which lets
   readers read while the workspace writes.
2. **Keep the bytes read in memory**: only the second read gets faster,
   and memory grows with every photo seen (about 1 GB for 200 photos).
3. **Store images as separate encrypted files**, outside the database:
   easy to read from any thread, but a new storage format, and against
   ADR 0017's single-file workspace.
4. **Store small copies (thumbnails) in the database** next to each image:
   a cover would read in under a millisecond. A format change too, and
   images still need reading at full size for image blocks. Kept for later
   if option 1 is not enough.

## Decision

Option 1.

- `PageStore::asset_reader` gives an `AssetReader`, which can be sent to
  another thread and cloned. A database file gives one, with a read-only
  connection opened at the first read, with the workspace's key; its clones
  share it and read in turn. A database in memory gives none: no other
  connection can see it.
- `Workspace::pending_asset(id)` is instant: it gives a `PendingAsset`, to
  `read()` on another thread. An image not saved yet is already in memory;
  with a store that has no reader, the workspace reads the image right
  away, as before.
- The desktop app reads, then decodes, in the same background task. The
  natural size of an image is read from its header, so it is only known
  once its bytes are read: an image block gets its real height a moment
  after it first appears, then the editor remembers that size for the
  session. Reading only the header first is not possible: the `assets` table
  is `WITHOUT ROWID`, so SQLite can't read part of a value.

## Consequences

- The interface no longer waits for the database to show an image.
- A second connection to the database while images are shown (read-only).
- No new dependency, and no format change.
- The benchmarks can build their workspace in an encrypted database on disk
  (`--stress-databases --on-disk`), to measure what the user lives.
