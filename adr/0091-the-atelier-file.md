# ADR 0091: The Atelier file, to move documents between workspaces

- **Status**: accepted (2026-12-18)
- **Revised by**: [ADR 0108](0108-a-font-for-the-text-of-an-arrow.md) (every
  file made since 0.1.0 is read).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0032](0032-never-lose-anything.md) (exports),
  [ADR 0024](0024-importing-from-notion.md) (importing, the import's own
  undo step), [ADR 0062](0062-the-import-report-as-a-page.md) (the
  report), [ADR 0009](0009-no-migrations-before-first-release.md) and
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (saved
  formats and their upgrades).

## Context

Atelier exports to Markdown and HTML for other apps and for reading
(ADR 0032, ADR 0090). Both lose what only Atelier knows: fonts and
styles of blocks, open toggles, views with their filters and sorts,
whiteboards with their arrows, strokes and scenes, the framing of
covers. Nothing brings a page, a branch of pages or a whole workspace
back into Atelier as it was: to give a template to someone, to move
documents from one workspace to another, or to keep a copy that Atelier
reads back exactly.

The sync (ADR 0081 to 0088) keeps the same workspace on several devices;
it doesn't move documents between two different workspaces.

## Options

### What the file holds

1. **Our own Markdown export, read back by the notes importer**
   (ADR 0057). Nothing new to write, but everything listed above is
   lost on the way back.
2. **The documents as JSON** (`serde_json`, which the core already
   uses), next to their images and files. Readable in a text editor.
   But it is a second way of writing every type of the model: each
   change of the saved format must then be followed in the JSON too, and
   its upgrades written twice.
3. **The documents as Atelier saves them** (chosen): the same bytes as in
   the workspace's database (`encode_page`, `encode_whiteboard`,
   `encode_strokes`, `encode_property_values`, each starting with its
   format version), next to a readable `manifest.json`. One way of
   writing the model, already tested, exact to the last field.
4. **A small workspace in the file** (a database of its own): the
   workspace's upgrades would come for free, but it carries a key, the
   history, the sync's copies and tables that mean nothing out of a
   workspace.

### Ids

Imported as they are, the ids would clash when the same file is imported
twice, or into the workspace it came from. **New ids** for every
document and image of the file, and every place that names them
rewritten.

## Decision

### The file

A `.atelier` file is a zip:

```text
manifest.json            what the file holds (below)
documents/<id>.page      a page or a database, as saved (page format)
documents/<id>.values    a page's property values (property values format)
documents/<id>.board     a whiteboard (whiteboard format)
documents/<id>.strokes   its strokes, all in one (strokes format)
assets/<id>              images and files, as they are
```

`manifest.json`:

```json
{
  "format": "atelier-documents",
  "written_by": "0.0.11",
  "versions": { "page": 18, "whiteboard": 3, "property_values": 3, "strokes": 1 },
  "roots": ["…"],
  "documents": [
    { "id": "…", "kind": "page", "title": "Trip to Kyoto", "parent": null }
  ],
  "assets": [ { "id": "…", "image": true, "bytes": 48213 } ]
}
```

The manifest lets a person (or a test) see what the file holds without
Atelier; the documents themselves are binary.

### Exporting

- **Atelier** is a third format in the export window, beside Markdown
  and HTML, for the same choices: a page with everything under it, the
  selection, or the whole workspace. The Bin is left out.
- The file is **not encrypted**, like every export: the window says so.
- Not in the file: page history, favourites, settings, devices, backups.
  A mention, a view block or a card that names a document left out of
  the file keeps its id (see "Importing").
- Written by the same `ExportJob`, a little at a time, into a hidden
  file renamed at the end.

### Importing

- A fifth source of the import window, **Atelier**, opening a
  `.atelier` file, imported at the top level or under a page like every
  import, as **one undo step** of the import (`Actor::Import`).
- **Versions**: a file whose versions are the app's is read with the
  workspace's own decoders. An older one is refused before the first
  release, with a message naming the version that wrote it ("This file
  was made by Atelier 0.0.10; export it again with this version"). A
  newer one is refused: "made by a newer Atelier". After the first
  release, every upgrade step of ADR 0037 that converts encoded
  documents exposes its conversion on the bytes of one document, so the
  import runs the same steps.
- **New ids**: each document and image or file of the file gets a new
  id. Every place that names them is rewritten: a sub-page block, a
  mention, a view block, a whiteboard preview and a link to a scene, a
  card, an image or file block, a cover, a database's rows. Block,
  element, scene, property, view and option ids stay: they only mean
  something inside their own document (a link to a scene names its
  whiteboard, which gets a new id, and the scene, which keeps its own).
- **Links to documents outside the file**: kept when that document
  exists in the workspace (a file imported back into the workspace it
  came from keeps its links). Otherwise they are removed the way a
  document deleted for good removes them: a mention goes (its text
  stays), a whiteboard link goes; the report says how many. A sub-page
  block or a card of a document left out of the file (one in the Bin)
  goes too. A view block of a database that isn't there is kept: it
  already shows "database not found", like any view block whose
  database is gone.
- Images and files are added as new assets, even if the workspace
  already holds the same bytes.
- Each document is checked with its rules before anything reaches the
  workspace; a document that fails is left out and reported, the rest
  is imported.
- Importing the same file twice gives two copies.

### Tests

- A round trip of the golden content of ADR 0037: export to a file,
  import it into an empty workspace, and every document is the same but
  for its ids; no id of the source is left in what was imported.
- Importing twice, importing into the workspace of origin (links
  kept), a link to a document left out, a damaged document, an older and
  a newer version.
- From the first release, a `.atelier` file per release is kept in
  `tests/fixtures/` and must still import, like the golden workspaces.

## Consequences

- An exact copy of documents, readable only by Atelier; Markdown and
  HTML stay the exports for other apps and for reading.
- No new dependency: `zip` and `serde_json` are already in the core.
- The page, whiteboard, property values and strokes formats become a
  file format too: changing them now also changes what `.atelier` files
  hold, which the version check guards.
- After the first release, a step of ADR 0037 that converts documents
  must work on one document's bytes as well as in the database.
- Later: opening a `.atelier` file from Finder (the app declares the
  extension), sharing a page as a template.
