# Glossary

> [Home](README.md)

The words of Atelier, as the app, the docs and the code use them. The
"Français" column gives the word to use in the French pages (`*.fr.md`).
Words the user sees are in British English ("Bin", "colour",
"favourite"); code names keep their own spelling (`move_to_trash`).
Rust words (trait, borrow…) are in the [Rust glossary](guide/rust-glossary.md).

## Documents and what they hold

| Term | Meaning | In the code | Français |
|---|---|---|---|
| **Atelier** (common noun) | A person's workspaces and the devices that sync them: the level above a workspace, and what is synced. Written in lower case ("your atelier"), unlike Atelier, the app. [ADR 0110](adr/0110-one-atelier-across-devices.md). | `Atelier`, `AtelierSync` | atelier |
| **Keyring** | The small encrypted, synced record of an atelier: its workspaces with their keys, and its devices ([ADR 0110](adr/0110-one-atelier-across-devices.md)). | `Atelier::keyring` | trousseau |
| **Offload** | To free the space a workspace takes on this device: it stays on the others, and "Download" brings it back. Never "remove", which is for a device, nor "delete", which is everywhere. | `Atelier::offload` | libérer (« Offload ») |
| **Workspace** | Everything one user has: one encrypted folder on disk, with its tree of documents and its settings. | `Workspace` | workspace |
| **Document** | Anything that has a title and a place in the tree: a **page**, a **database** or a **whiteboard**. "Document" covers all three; say "page" only for a page. | `DocumentId`, `DocumentKind` | document |
| **Page** | A document made of blocks, written from top to bottom. | `Page`, `DocumentKind::Page` | page |
| **Database** | A document showing pages (its rows) through views. It holds a data source and its own views. | `Database`, `DocumentKind::Database` | base de données |
| **Whiteboard** | A document that is an infinite canvas holding elements and strokes. Not a page: it has no blocks. | `Whiteboard`, `DocumentKind::Whiteboard` | whiteboard |
| **Thoughts** | A database of draft whiteboards where every idea lands first: no title or place asked when noting it, sorted later (dragged to another board, moved to a database, or sent to the Bin). On the iPad it is offered from the corner of a whiteboard ([ADR 0093](adr/0093-the-ipad-app.md)). | the sample workspace's "Thoughts" database | Thoughts |
| **Sub-document** (sub-page, sub-database, sub-whiteboard) | A document whose parent is another document. | `DocumentInfo::parent` | sous-document (sous-page…) |
| **Top level** | The documents with no parent, listed first in the sidebar. | | premier niveau |
| **Tree** | All the documents and their parents, as the sidebar shows them. | the index | arbre |
| **Index** | The light list of every document (title, kind, parent, icon, mentions…) the workspace keeps in memory, so a document's content is read only when it is opened. | `DocumentInfo` | index |
| **Block** | One piece of a page: a paragraph, a heading, a list item, a to-do, an image… Blocks nest in blocks. | `Block`, `BlockKind` | bloc |
| **Page block** | The block that lists a sub-document inside its parent page and opens it when clicked. Deleting it moves the sub-document to the Bin. | `BlockKind::Page` | bloc-page |
| **View block** | A block showing a database in a page, through views of its own. The database lives elsewhere: deleting the block never touches it. | `BlockKind::DatabaseView` | bloc de vue |
| **Whiteboard preview** | A block showing a whiteboard, or one of its scenes, in a frame of a page. The board lives elsewhere: deleting the block never touches it; it counts as a mention of the board. | `BlockKind::WhiteboardEmbed`, `EmbedFrame` | aperçu de whiteboard |
| **Simple table** | A grid of plain text cells, in a page (`/table`) or on a whiteboard, with an optional header row. It has no properties and no rows that open: a database does that. | `TextTable`, `BlockKind::Table` | tableau simple |
| **Card** | A sub-document placed on a whiteboard, at a spot of the canvas. The card is what makes the document a child of the whiteboard. On a database's gallery or board, a row shown as a card is also called a card. | `ElementKind::Document`, `DocumentCard` | carte |
| **Element** | Anything placed on a whiteboard except what is drawn by hand: a card, a link, a shape, a text, a section, an arrow, a table, an image or a file. | `WhiteboardElement`, `ElementKind` | élément |
| **Link** (on a whiteboard) | An element showing a document that lives elsewhere. Removing it never touches the document. | `ElementKind::Link` | lien |
| **Section** | A titled frame on a whiteboard, always under the rest. What lies inside moves with it. | `ElementKind::Section` | section |
| **Arrow**, **line** | What joins two elements, strokes or points of a whiteboard, with an optional label. Its ends follow what holds them. Several can join two holders, but not by the same two connection points ([ADR 0097](adr/0097-several-arrows-between-two-holders.md)). Without a label, it goes when one of its holders goes ([ADR 0095](adr/0095-what-holds-an-arrow.md)). | `Connector` | flèche, ligne |
| **Stroke** | One line drawn by hand with the pen, the pencil or the highlighter. Strokes are saved by **tile**, a square of the canvas. | `Stroke`, `Tile` | trait, tuile |
| **Scene** | A named group of things on a whiteboard, invisible on it. A click in the list of scenes, or on a link to it in a page (written from the `@` menu), frames them. | `Scene`, `TextStyle::Scene` | scène |
| **Holder** | The element or the stroke an arrow's end is held by. Sections and arrows hold none. | `ConnectorEnd::Attached`, `Whiteboard::can_hold_arrow` | support |
| **Connection point** | The middle of a side of a holder, where an arrow holds: a dot on the desktop. | `ElementSide`, `Whiteboard::anchor_of` | point d'accroche |
| **Sibling** | The element a click on a connection point makes: the same kind, form, size and colours, without the text, joined by an arrow. | `Whiteboard::add_sibling` | voisin |
| **Sticky note** | A shape drawn as a piece of coloured paper, with a text. | `ShapeForm::StickyNote` | post-it |
| **Tablet mode** | The whiteboards of a computer set for a pen and a touch screen: a bar of pens, lines that follow the pressure, fingers that move the board. Remembered on each device. | `BoardOptions::tablet_mode`, `tablet_input` | mode tablette |
| **Lasso** | The tool that selects what is wholly inside the line it draws. | `BoardTool::Lasso`, `Whiteboard::inside_lasso` | lasso |
| **Auto snap** | The end of an arrow released near a dot of an element or a stroke holds on it. Can be turned off on each device. | `arrows_snap`, `Whiteboard::anchors_near` | aimantation (« Auto snap ») |
| **Linked pages** | The documents joined to the open page by an arrow of a whiteboard, listed under its last block. | `Workspace::linked_pages` | pages liées (« Linked pages ») |
| **Board centre** | The middle of the part of a whiteboard holding the most cards, marked by a small cross. The zoom menu's button brings the view back to it, so nobody gets lost on the canvas. It moves as the cards move. | `Whiteboard::centre` | centre du board |
| **Mention** | A link to a document written in the text (`@Page`). | `TextStyle::Mention` | mention |
| **Backlinks** | The pages that mention the open page, listed under its last block. | `Workspace::backlinks` | rétroliens (« Backlinks ») |
| **Icon**, **cover** | A document's emoji or symbol; a page's image or pattern above its title. | `PageIcon`, `PageCover` | icône, couverture |
| **Toast** | A short message at the bottom of the window saying what was just done, which leaves by itself. Errors go to the notice bar. | `Toast` | toast |
| **URL block** | A web address on its own line, drawn as a link; a click opens it. Reached by "Turn into" on a linked image only, which gives its address back (a pasted address becomes a link in the text). | `BlockKind::Url` | bloc URL |
| **Linked image** | An image shown from a web address: the block keeps the address, a light copy for offline, and on request the full-size copy. | `BlockKind::LinkedImage` | image liée |
| **Asset** | An image or file kept, encrypted, inside the workspace's database. | `AssetId`, table `assets` | fichier joint |

## Databases

| Term | Meaning | In the code | Français |
|---|---|---|---|
| **Data source** | The data behind a database: its properties and the order of its rows. | `DataSource` | source de données |
| **Row** | A page that belongs to a database. It can be opened and written in like any page. | | ligne |
| **Property** | A column of a database (text, number, select, status, date…). A page's **values** are its answers to those properties. | `Property`, `PropertyValue` | propriété, valeur |
| **View** | One way of showing a database: its layout, its shown properties, sorts and filters. | `View` | vue |
| **Rows shown** | How many rows a view block shows at a time (10, 25, 50 or 100), a setting of each view; "Load more" under the block (under each column of a board) shows as many again. | `RowLimit` | lignes affichées |
| **Card size** | How big a gallery's cards are: small, medium (the default) or large, a setting of each view. It sets the narrowest a card gets (160, 240 or 360 px) and the height of its cover band. | `CardSize` | taille des cartes |
| **Locked** | A database setting: its properties and views, in every view that shows it, can't be changed until it is unlocked. Pages can still be added and removed and edited in themselves. | `Database::is_locked`, `Workspace::set_database_locked` | verrouillée |
| **Layout** | A view's shape: **table**, **gallery** (a grid of cards) or **board** (cards in columns, one per option). | `ViewLayout` | disposition : tableau, galerie, board |
| **Push** | Copying a view block's view back to its database, as a new view. | | « Push » |

"Board" always means a database layout; the canvas document is always a
**whiteboard**.

## Safety

| Term | Meaning | In the code | Français |
|---|---|---|---|
| **Bin** | Where deleted documents wait until restored or deleted for good. "Move to Bin", "Empty Bin". | `move_to_trash`, `empty_trash` | corbeille (« Bin ») |
| **Undo step** | What one Cmd+Z takes back. | `EditKind`, `history.rs` | étape d'annulation |
| **Actor** | Who made a change: the user, an import, or a named agent. Every undo step has one ([ADR 0063](adr/0063-who-made-a-change.md)). | `Actor` | acteur |
| **Version** (of a page) | A complete copy of a page as it was saved at some moment, with its time and its actor, kept so the page can be looked at and restored. Can be **named**. Never "revision" or "snapshot" in the app ([ADR 0079](adr/0079-page-history.md)). | `VersionSummary`, `page_versions` | version |
| **Page history** | The panel listing a page's versions by day, with a read-only preview and "Restore". | `OpenPageHistory` | historique de la page |
| **Saving** | Writing the changed documents to the database, alone: a second after the last change (five at most while typing), and when quitting. | `Workspace::save_changes` | enregistrement |
| **Backup** | An encrypted copy of the whole workspace, made automatically every day, that the recovery phrase opens anywhere. | `BackupFolder` | sauvegarde |
| **Export** | A copy of documents as Markdown, CSV or HTML, **not encrypted**, to read them elsewhere. | `ExportJob` | export |
| **Import** | Reading another app's export into the workspace. | `ImportJob` | import |
| **Import window** | The window of "Import…" and `/import`: a tab per app, each with an area to drop its export on. | `ImportDialog` | fenêtre d'import |
| **Import reader** | The part of an import that reads one export format; every format has its own, and one writer is shared. | `ImportReader` | lecteur d'import |
| **Upgrade** (of a workspace) | Converting a workspace saved by an older release to the current version, once, when it opens: a backup first, then one transaction. Never "update", which is for the app. | `storage/migrations/` | mise à niveau |
| **Before-upgrade backup** | The backup made just before an upgrade, never pruned by the app: the way back if a newer workspace must be opened by an older app. | `BackupKind::BeforeUpgrade` | sauvegarde d'avant mise à niveau |
| **Update** (of the app) | Replacing the app with a newer version, downloaded and checked by the app itself. The data is untouched; the new version upgrades it when it opens. | `src/updates/` (desktop) | mise à jour |
| **Read-only** (workspace) | A newer workspace opened by an older app that can still read it: shown, never edited or written, with a banner offering to update Atelier. | `readable_from_layout` | lecture seule |
| **Bridge** | A small program shipped inside the app, made of the upgrade code of the last release of an older major version, that brings an old workspace up to that release before the app's own steps. | `atelier-bridge-1`… | passerelle |
| **Official build** | A build made by the release workflow: the only one that uses the data folder "Atelier" and has the updater. Every other build uses "Atelier Dev". | `OFFICIAL_BUILD` | version officielle |
| **Update channel** | Which releases the updater offers: **Stable**, or **Release candidates** (each `-rc.N`, then the release). | | canal de mise à jour |
| **Recovery phrase** | The 24 words that open the atelier, with all its workspaces, on any device: the atelier key is computed from them. They can be changed ([ADR 0110](adr/0110-one-atelier-across-devices.md) §10). | `RecoveryPhrase` | phrase de récupération |
| **Atelier key** | The key that opens the keyring; kept in the system keychain. A new recovery phrase makes a new one. | `Atelier`, `KeyVault` | clé de l'atelier |
| **Workspace key** | The key that encrypts one workspace; kept in the keyring. | `WorkspaceKey`, `KeyVault` | clé du workspace |
| **Sync** | Keeping a workspace the same on several devices: each device sends its changes, encrypted, and merges the others' block by block ([ADR 0081](adr/0081-sync-first-choices.md)). Not built yet. | | synchronisation (synchro) |
| **Local only** | A block or document whose content stays on the device that has it: sync carries the setting, never the content. Working name, to confirm with the interface. | | local uniquement |

## The interface

| Term | Meaning | In the code | Français |
|---|---|---|---|
| **Sidebar** | The panel with the tree, hidden, floating or pinned: search, then the "Favourites" and "Documents" lists. | `sidebar.rs` | barre latérale |
| **Favourite** | A document the user keeps at hand: marked with the star of the top bar, the page menu, or dropped on the "Favourites" list. A favourite in the Bin is hidden until restored ([ADR 0061](adr/0061-favourite-documents.md)). | `Workspace::favourites`, `favourites.rs` | favori |
| **Import report** | The page an import writes about what it converted or left out ([ADR 0062](adr/0062-the-import-report-as-a-page.md)). | `workspace/import_report.rs` | rapport d'import |
| **"Favourites"** / **"Documents"** | The two lists of the sidebar: the favourites in the user's order, then the tree of documents (called "Private" before ADR 0061). Each heading folds its list. | `favourites_section_open`, `documents_section_open` | « Favourites » / « Documents » |
| **Essentials** | Kept for later: a row of a few documents shown as tiles, above the lists (the empty tiles of ADR 0042, removed by ADR 0061). Not built. | | « Essentials » |
| **Top bar** | The bar above the document: back, forward, the favourite star, the path to it, its menu. | | barre du haut |
| **Omnisearch** (Cmd+K) | The palette that finds documents by title and content, and commands. | `omnisearch.rs` | recherche (Cmd+K) |
| **Command** | An action with a name and maybe a shortcut, listed in the command registry. | `commands::COMMANDS` | commande |
| **Block menu** | The menu of selected blocks (⋮⋮ handle, or Cmd+/): turn into, colour, duplicate, "Collapse to page"… | `block_menu.rs` | menu du bloc |
| **Slash menu** | The menu opened by typing `/` at the start of a block or after a space, to insert a block. | | menu `/` |
| **Collapse to page** | Putting selected blocks or cards into a new page that takes their place. | `collapsing.rs` | « Collapse to page » |
| **Paper** | The material of everything that floats: the floating sidebar and the menus. | `material.rs` | papier |
| **Tint** | The app's colour, chosen per device (Blue, Ink, Sage, Lilac, Blush, Sand, Carbon): it gives the hue of the greys, the strokes, the accent and the CTA colour ([ADR 0044](adr/0044-a-flat-visual-system-with-tints-and-dark-mode.md)). "System", the default, takes the tint nearest to the system's accent colour ([ADR 0046](adr/0046-the-system-tint-follows-the-accent-colour.md)). | `Tint`, `TintChoice` | teinte |
| **Appearance** | Light, dark, or as the system shows: the setting that picks the mode the app is drawn in. | `Appearance`, `Mode` | apparence |
| **Stroke** | The 1 px line that sets parts apart instead of a shadow, a grey pulled toward the tint. | | trait |
| **Accent** / **CTA colour** | The accent marks links, focus and selected text; the CTA colour, derived from it, fills the buttons that act. | | accent / couleur d'action |
| **Swipe** | Two fingers moving sideways on the trackpad, to go back or forward; a round **swipe arrow** shows the way at the page's edge. Past a point the swipe is **armed** (the arrow turns blue): lifting the fingers then goes there. | `navigation_gestures.rs` | balayage, flèche de balayage, armé |
| **Notice bar** | The bar at the top of the page area that says something went wrong; it stays until its ✕. | `notice.rs` | barre de message |
| **Toast** | Very short, discreet feedback that goes in a second or two, with no button: "Copied". Not built yet. | | toast |
| **Notification card** | A card in the window's corner that tells about something new, with a title, a line of text and maybe a button: "Atelier was updated · 0.1.0 → 0.2.0 · What's new". It goes after 30 seconds unless the pointer came on it, then stays until closed. Not for problems, which go in the notice bar. | `notification_card.rs` | carte de notification |
| **Onboarding** | The screens of a new workspace's first launch, in a small window, above the others until first used: welcome, appearance, import, then the recovery phrase explained, shown and checked (updates to come). It ends by opening the editor. | `onboarding.rs` | accueil au premier lancement |
| **Haptic feedback** | The small click a Force Touch trackpad plays under the finger: when a drop line moves, when an arrow snaps to a dot, when a swipe is armed. | `haptics.rs` | retour haptique |

## Project words

| Term | Meaning | Français |
|---|---|---|
| **Atelier** | The app's name, since 2026-10-25 (formerly "Brain2"). | Atelier |
| **Core** | `atelier-core`: the rules and the data, no interface. | le cœur |
| **Desktop app** | `atelier-desktop`: the app for macOS and Linux. Windows is a "big plus" for later. | l'app desktop |
| **iPad app** | `atelier-ipad`: the native Swift app for the iPad, over the core through `atelier-ffi` ([ADR 0093](adr/0093-the-ipad-app.md)). | l'app iPad |
| **v0, v1, v2** | The three versions of the [roadmap](roadmap/README.md): the app used every day ([v0](roadmap/v0.md)); finishing, sync and whiteboards ([v1](roadmap/v1.md)); the iPad ([v2](roadmap/v2.md)). | v0, v1, v2 |
| **Big pluses** | The [product spec](product/features/README.fr.md)'s list of features beyond the v0; the roadmap places some in the v1, the rest is not scheduled. | gros plus |
| **ADR** | A record of one decision, in [`adr/`](adr/README.md). | ADR |
