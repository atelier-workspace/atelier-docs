# Architecture Decision Records

> [Home](../README.md)

One file per decision: its context, the options, what we chose and why.
An ADR is an archive: once accepted, its reasoning is not rewritten. When
a later decision changes it, its header says so ("Revised by ADR NNNN"),
and the newer ADR says what it revises. Words are defined in the
[glossary](../glossary.md).

The index is grouped by theme; within a theme, oldest first. The numbers
never change: code, commits and docs cite them. A new ADR takes the next
number, goes in its theme's table, and uses the same headings: Status,
Deciders, Builds on or Revises, Implementation, then Context, Options,
Decision, Consequences.

Themes: [Project, process and releases](#project-process-and-releases) · [Storage, safety and saving](#storage-safety-and-saving) · [Pages and the editor](#pages-and-the-editor) · [Dates and reminders](#dates-and-reminders) · [Databases](#databases) · [Whiteboards](#whiteboards) · [Navigation, search and the window](#navigation-search-and-the-window) · [Look](#look) · [Import](#import).

## Project, process and releases

| # | Decision | Date | Status |
|---|---|---|---|
| 0001 | [One repository, with a strictly separated core](0001-single-repository.md) | 2026-10-18 | superseded by [0002](0002-multiple-repositories.md) |
| 0002 | [Several repositories in one GitHub organization](0002-multiple-repositories.md) | 2026-10-25 | accepted |
| 0006 | [GPUI from Zed's repository, pinned to one commit](0006-gpui-from-zed-repository.md) | 2026-10-31 | accepted; revised on 2026-11-23 (fonts) |
| 0009 | [No data migrations before the first release](0009-no-migrations-before-first-release.md) | 2026-11-19 | accepted; revised by [0037](0037-data-migrations-from-the-first-release.md) |
| 0036 | [The release cycle, an open window then a freeze](0036-release-cycle-open-window-and-freeze.md) | 2026-11-30 | accepted; revised by [0043](0043-official-versions-and-local-release-candidates.md), [0092](0092-0-1-0-without-a-freeze.md), [0111](0111-releases-through-a-pull-request.md) |
| 0037 | [Data migrations from the first release](0037-data-migrations-from-the-first-release.md) | 2026-11-30 | accepted; revised by [0039](0039-several-versions-of-atelier-and-one-workspace.md), [0092](0092-0-1-0-without-a-freeze.md), [0111](0111-releases-through-a-pull-request.md) |
| 0038 | [Updating the app, and one HTTP client](0038-updating-the-app.md) | 2026-11-30 | accepted; revised by [0039](0039-several-versions-of-atelier-and-one-workspace.md), [0043](0043-official-versions-and-local-release-candidates.md) |
| 0039 | [Several versions of Atelier and one workspace](0039-several-versions-of-atelier-and-one-workspace.md) | 2026-12-03 | accepted; revised by [0043](0043-official-versions-and-local-release-candidates.md) |
| 0040 | [A public website, in its own repository](0040-public-website.md) | 2026-12-03 | accepted |
| 0043 | [Official versions, local release candidates, one update channel](0043-official-versions-and-local-release-candidates.md) | 2026-12-04 | accepted; revised by [0111](0111-releases-through-a-pull-request.md) |
| 0050 | [Release notes](0050-release-notes.md) | 2026-12-05 | accepted |
| 0058 | [The roadmap in three versions, and no tasks](0058-the-roadmap-in-three-versions.md) | 2026-12-10 | accepted |
| 0066 | [Installing from a terminal](0066-installing-from-a-terminal.md) | 2026-12-14 | accepted |
| 0092 | [0.1.0 is released from `proto`, without a freeze](0092-0-1-0-without-a-freeze.md) | 2026-12-18 | accepted |
| 0111 | [Releases go through a pull request](0111-releases-through-a-pull-request.md) | 2026-12-23 | accepted, not built yet |

## Storage, safety and saving

| # | Decision | Date | Status |
|---|---|---|---|
| 0003 | [One encrypted local database per workspace](0003-encrypted-local-database.md) | 2026-10-25 | accepted; revised by [0017](0017-page-icons-and-covers.md), [0027](0027-searching-content.md), [0032](0032-never-lose-anything.md) |
| 0007 | [Saving pages automatically to the encrypted database, and its keys](0007-saving-pages.md) | 2026-11-17 | accepted; revised by [0009](0009-no-migrations-before-first-release.md), [0017](0017-page-icons-and-covers.md), [0022](0022-tidying-up-when-the-app-quits.md), [0025](0025-whiteboard-skeleton.md), [0026](0026-crash-safety.md), [0032](0032-never-lose-anything.md), [0037](0037-data-migrations-from-the-first-release.md), [0065](0065-first-launch-onboarding.md), [0068](0068-strokes-on-a-whiteboard.md) |
| 0020 | [A log file, and what a crash leaves behind](0020-app-log.md) | 2026-11-27 | accepted |
| 0021 | [Reading images off the interface's thread](0021-reading-images-off-the-interface-thread.md) | 2026-11-28 | accepted |
| 0022 | [Tidying the workspace up when the app quits](0022-tidying-up-when-the-app-quits.md) | 2026-11-28 | accepted |
| 0026 | [Crash safety](0026-crash-safety.md) | 2026-11-29 | accepted |
| 0032 | [Never lose anything: backups and exports](0032-never-lose-anything.md) | 2026-11-29 | accepted; revised by [0064](0064-exporting-databases-for-obsidian-bases.md), [0090](0090-the-look-of-the-html-export.md) |
| 0041 | [Repairing a page as it opens](0041-repairing-a-page-as-it-opens.md) | 2026-12-03 | accepted |
| 0079 | [Page history](0079-page-history.md) | 2026-12-17 | accepted |
| 0081 | [Sync's first choices: merging by block, local-only content, the local network first](0081-sync-first-choices.md) | 2026-12-17 | accepted |
| 0082 | [Storing documents in Loro, for sync](0082-storing-documents-in-loro.md) | 2026-12-17 | accepted; revised by [0083](0083-sync-on-the-local-network.md) |
| 0083 | [Sync on the local network, the first transport](0083-sync-on-the-local-network.md) | 2026-12-17 | accepted; revised by [0084](0084-a-writer-of-its-own-for-each-copy.md), [0085](0085-sync-packets-and-exchange-as-built.md), [0087](0087-the-workspace-s-list-of-devices.md), [0099](0099-sync-on-the-ipad.md), [0110](0110-one-atelier-across-devices.md) |
| 0084 | [A writer of its own for each copy](0084-a-writer-of-its-own-for-each-copy.md) | 2026-12-18 | accepted |
| 0085 | [The sync packets and the exchange, as built](0085-sync-packets-and-exchange-as-built.md) | 2026-12-18 | accepted; revised by [0086](0086-joining-a-workspace-with-the-recovery-phrase.md) |
| 0086 | [Joining a workspace with the recovery phrase](0086-joining-a-workspace-with-the-recovery-phrase.md) | 2026-12-18 | accepted; revised by [0109](0109-several-workspaces-on-a-device.md), [0105](0105-pairing-a-device-on-the-local-network.md), [0110](0110-one-atelier-across-devices.md) |
| 0087 | [The workspace's list of devices](0087-the-workspace-s-list-of-devices.md) | 2026-12-18 | accepted; revised by [0088](0088-the-sync-icon-and-its-panel.md), [0110](0110-one-atelier-across-devices.md) |
| 0088 | [The sync's icon and its panel](0088-the-sync-icon-and-its-panel.md) | 2026-12-18 | accepted |
| 0064 | [Exporting databases for Obsidian's Bases](0064-exporting-databases-for-obsidian-bases.md) | 2026-12-14 | accepted |
| 0090 | [The look of the HTML export](0090-the-look-of-the-html-export.md) | 2026-12-18 | accepted |
| 0091 | [The Atelier file, to move documents between workspaces](0091-the-atelier-file.md) | 2026-12-18 | accepted; revised by [0108](0108-a-font-for-the-text-of-an-arrow.md) |
| 0109 | [Several workspaces on a device](0109-several-workspaces-on-a-device.md) | 2026-12-22 | accepted; revised by [0110](0110-one-atelier-across-devices.md) |
| 0105 | [Pairing a device on the local network](0105-pairing-a-device-on-the-local-network.md) | 2026-12-22 | accepted; revised by [0110](0110-one-atelier-across-devices.md) |
| 0110 | [One atelier across devices, above its workspaces](0110-one-atelier-across-devices.md) | 2026-12-23 | accepted |
| 0065 | [The onboarding of a new workspace](0065-first-launch-onboarding.md) | 2026-12-14 | accepted |

## Pages and the editor

| # | Decision | Date | Status |
|---|---|---|---|
| 0004 | [Pages in a workspace, and blocks as a tree](0004-pages-and-block-tree.md) | 2026-10-25 | accepted; revised by [0025](0025-whiteboard-skeleton.md), [0023](0023-data-sources-and-view-blocks.md) |
| 0005 | [Undo and redo with page snapshots](0005-undo-with-page-snapshots.md) | 2026-10-30 | accepted; revised by [0011](0011-trash.md), [0025](0025-whiteboard-skeleton.md), [0063](0063-who-made-a-change.md) |
| 0010 | [Selecting, moving and dragging whole blocks](0010-block-selection.md) | 2026-11-19 | accepted; extended by [0031](0031-selecting-cards-on-a-whiteboard.md) |
| 0011 | [The trash](0011-trash.md) | 2026-11-20 | accepted (the app says "Bin"); extended by [0025](0025-whiteboard-skeleton.md) |
| 0012 | [Block menu, copying blocks, Markdown and code blocks](0012-block-menu-clipboard-code.md) | 2026-11-20 | accepted; extended by [0028](0028-collapse-to-page.md), [0030](0030-block-menu-from-the-keyboard.md) |
| 0013 | [Text styles, mentions and backlinks](0013-text-styles-mentions.md) | 2026-11-20 | accepted; revised by [0019](0019-rendering-equations.md), [0057](0057-importing-a-folder-of-markdown-notes.md) |
| 0017 | [Page icons and covers](0017-page-icons-and-covers.md) | 2026-11-23 | accepted; revised by [0022](0022-tidying-up-when-the-app-quits.md) |
| 0019 | [Rendering equations with latex-rust, as SVG](0019-rendering-equations.md) | 2026-11-27 | accepted |
| 0028 | ["Collapse to page"](0028-collapse-to-page.md) | 2026-11-29 | accepted |
| 0030 | [The block menu from the keyboard](0030-block-menu-from-the-keyboard.md) | 2026-11-29 | accepted |
| 0049 | [Scroll anchors](0049-scroll-anchors.md) | 2026-12-05 | accepted |
| 0063 | [Who made a change: an actor on every undo step](0063-who-made-a-change.md) | 2026-12-14 | accepted |
| 0074 | [Simple tables in a page](0074-simple-tables-in-a-page.md) | 2026-12-15 | accepted |

## Dates and reminders

| # | Decision | Date | Status |
|---|---|---|---|
| 0014 | [Dates and reminders](0014-dates-and-reminders.md) | 2026-11-22 | accepted; revised by [0054](0054-date-panel-and-reminders.md), [0058](0058-the-roadmap-in-three-versions.md) |
| 0054 | [The date panel, end dates and reminders](0054-date-panel-and-reminders.md) | 2026-12-08 | accepted; revised by [0055](0055-reminders-on-date-properties.md) |
| 0055 | [Reminders on Date properties, and the first workspace upgrade](0055-reminders-on-date-properties.md) | 2026-12-10 | accepted |

## Databases

| # | Decision | Date | Status |
|---|---|---|---|
| 0008 | [Databases](0008-databases.md) | 2026-11-17 | accepted; revised by [0009](0009-no-migrations-before-first-release.md), [0023](0023-data-sources-and-view-blocks.md), [0047](0047-moving-rows-in-a-sorted-view.md) |
| 0023 | [Data sources and view blocks](0023-data-sources-and-view-blocks.md) | 2026-11-29 | accepted |
| 0047 | [Moving rows in a sorted view](0047-moving-rows-in-a-sorted-view.md) | 2026-12-05 | accepted |
| 0051 | [The view settings, in page format 15](0051-view-settings-in-page-format-15.md) | 2026-12-05 | accepted |
| 0052 | [Locking a database](0052-locking-a-database.md) | 2026-12-06 | accepted |
| 0053 | [Pasting rows into another database](0053-pasting-rows-into-another-database.md) | 2026-12-06 | accepted |

## Whiteboards

| # | Decision | Date | Status |
|---|---|---|---|
| 0025 | [A whiteboard skeleton before the v0](0025-whiteboard-skeleton.md) | 2026-11-29 | accepted; extended by [0067](0067-elements-on-a-whiteboard.md), [0068](0068-strokes-on-a-whiteboard.md) |
| 0031 | [Selecting cards on a whiteboard with a rectangle](0031-selecting-cards-on-a-whiteboard.md) | 2026-11-29 | accepted; extended by [0067](0067-elements-on-a-whiteboard.md) |
| 0067 | [Elements on a whiteboard](0067-elements-on-a-whiteboard.md) | 2026-12-14 | accepted; extended by [0069](0069-scenes-in-pages-and-arrows-that-snap.md); revised by [0095](0095-what-holds-an-arrow.md) |
| 0068 | [Strokes on a whiteboard](0068-strokes-on-a-whiteboard.md) | 2026-12-14 | accepted; revised by [0093](0093-the-ipad-app.md) |
| 0069 | [Scenes in pages, fonts and arrows that snap](0069-scenes-in-pages-and-arrows-that-snap.md) | 2026-12-14 | accepted; revised by [0075](0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md), [0108](0108-a-font-for-the-text-of-an-arrow.md) |
| 0070 | [What floats over a whiteboard](0070-what-floats-over-a-whiteboard.md) | 2026-12-14 | accepted |
| 0071 | [The options of the whiteboards, and a floating side panel](0071-whiteboard-options-and-floating-panel.md) | 2026-12-14 | accepted |
| 0072 | [A flat sidebar over a whiteboard, with a ground when needed](0072-flat-sidebar-over-a-whiteboard.md) | 2026-12-14 | accepted; revised by [0075](0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md) |
| 0073 | [What goes at the end of an arrow, and boxes that follow their text](0073-the-end-of-an-arrow-and-texts-that-fit.md) | 2026-12-14 | accepted |
| 0075 | [A sidebar in pills over a whiteboard, scenes in the `@` menu](0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md) | 2026-12-15 | accepted; revised by [0076](0076-sidebar-pills-cut-out-of-the-whiteboard.md) |
| 0076 | [Sidebar pills cut out of the whiteboard, in place](0076-sidebar-pills-cut-out-of-the-whiteboard.md) | 2026-12-15 | accepted; revised by [0077](0077-the-capsule-follows-the-tabs.md) |
| 0077 | [The capsule follows the tabs, pills with room and matching corners](0077-the-capsule-follows-the-tabs.md) | 2026-12-15 | accepted |
| 0078 | [Whiteboard previews in pages](0078-whiteboard-previews-in-pages.md) | 2026-12-15 | accepted |
| 0080 | [Images shown from a web address](0080-linked-images.md) | 2026-12-17 | accepted |
| 0089 | [Moving around a whiteboard with a mouse and the keyboard](0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md) | 2026-12-18 | accepted; revised on 2026-12-18 (the wheel's zoom) |
| 0093 | [The iPad app, native Swift over the core, PencilKit for ink](0093-the-ipad-app.md) | 2026-12-19 | accepted; revised by [0099](0099-sync-on-the-ipad.md) |
| 0094 | [Refining strokes on the iPad: arrows, lines and waves](0094-refining-strokes-on-the-ipad.md) | 2026-12-20 | accepted |
| 0095 | [What holds an arrow, and what becomes of it](0095-what-holds-an-arrow.md) | 2026-12-22 | accepted; revised by [0096](0096-one-arrow-between-two-holders.md), [0097](0097-several-arrows-between-two-holders.md) |
| 0096 | [One arrow between two holders](0096-one-arrow-between-two-holders.md) | 2026-12-22 | accepted; revised by [0097](0097-several-arrows-between-two-holders.md) |
| 0097 | [Several arrows between two holders, by other points](0097-several-arrows-between-two-holders.md) | 2026-12-22 | accepted |
| 0098 | [The size of a shape that changes form, and resizing with a finger](0098-resizing-shapes-on-the-ipad.md) | 2026-12-22 | accepted |
| 0099 | [Sync on the iPad, and devices found by the app](0099-sync-on-the-ipad.md) | 2026-12-22 | accepted |
| 0100 | [Reading pages on the iPad](0100-reading-pages-on-the-ipad.md) | 2026-12-22 | accepted |
| 0101 | [A shorter whiteboard toolbar, and sticky notes on the desktop](0101-a-shorter-whiteboard-toolbar.md) | 2026-12-22 | accepted |
| 0102 | [A click on a dot makes a sibling](0102-a-sibling-from-a-dot.md) | 2026-12-22 | accepted |
| 0103 | [A tablet mode for the desktop's whiteboards](0103-a-tablet-mode-for-the-desktop-whiteboards.md) | 2026-12-22 | accepted; revised by [0104](0104-grain-and-chisel-tip-inks.md) |
| 0104 | [Grain for the pencil, a chisel tip for the highlighter](0104-grain-and-chisel-tip-inks.md) | 2026-12-22 | accepted |
| 0107 | [Pictures of a whiteboard, and its menus on the iPad](0107-pictures-of-a-board-and-its-menus-on-the-ipad.md) | 2026-12-22 | accepted |
| 0108 | [A font for the text of an arrow](0108-a-font-for-the-text-of-an-arrow.md) | 2026-12-23 | accepted |

## Navigation, search and the window

| # | Decision | Date | Status |
|---|---|---|---|
| 0015 | [A sidebar that hides, floats and pins](0015-sidebar-hidden-floating-pinned.md) | 2026-11-23 | accepted; extended by [0029](0029-dragging-documents-to-and-from-the-tree.md), revised by [0042](0042-the-window-on-the-dot-grid.md) |
| 0018 | [A first search palette, and the workspace's name](0018-search-palette-and-workspace-name.md) | 2026-11-25 | accepted; revised by [0027](0027-searching-content.md), [0033](0033-command-registry-and-keyboard-layouts.md), [0042](0042-the-window-on-the-dot-grid.md), [0061](0061-favourite-documents.md) |
| 0027 | [Searching the pages' content (omnisearch)](0027-searching-content.md) | 2026-11-29 | accepted |
| 0029 | [Dragging documents to and from the sidebar's tree](0029-dragging-documents-to-and-from-the-tree.md) | 2026-11-29 | accepted |
| 0033 | [The command registry and keyboard layouts](0033-command-registry-and-keyboard-layouts.md) | 2026-11-30 | accepted; revised by [0089](0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md) |
| 0034 | [Trackpad gestures and haptic feedback](0034-trackpad-gestures-and-haptic-feedback.md) | 2026-11-30 | accepted; revised by [0035](0035-a-softer-swipe.md), [0089](0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md) |
| 0035 | [A softer swipe, armed then released](0035-a-softer-swipe.md) | 2026-11-30 | accepted |
| 0042 | [The window on the dot grid](0042-the-window-on-the-dot-grid.md) | 2026-12-04 | accepted; revised by [0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md), [0056](0056-tabs.md), [0061](0061-favourite-documents.md) |
| 0048 | [Two panes in one editor](0048-two-panes-in-one-editor.md) | 2026-12-05 | accepted |
| 0056 | [Tabs](0056-tabs.md) | 2026-12-10 | accepted |
| 0061 | [Favourite documents](0061-favourite-documents.md) | 2026-12-10 | accepted |

## Look

| # | Decision | Date | Status |
|---|---|---|---|
| 0016 | [Device preferences for the app's look](0016-device-preferences.md) | 2026-11-23 | accepted; revised by [0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md), [0046](0046-the-system-tint-follows-the-accent-colour.md) |
| 0044 | [A flat visual system, with tints and a dark mode](0044-a-flat-visual-system-with-tints-and-dark-mode.md) | 2026-12-04 | accepted; revised by [0045](0045-secondary-text-reads-at-body-text-contrast.md), [0046](0046-the-system-tint-follows-the-accent-colour.md) |
| 0045 | [Secondary text reads at body-text contrast](0045-secondary-text-reads-at-body-text-contrast.md) | 2026-12-04 | accepted |
| 0046 | [The "System" tint follows the system's accent colour](0046-the-system-tint-follows-the-accent-colour.md) | 2026-12-05 | accepted |
| 0106 | [A changed copy of `font-kit`, for whole letters on macOS](0106-a-changed-copy-of-font-kit.md) | 2026-12-22 | accepted |

## Import

| # | Decision | Date | Status |
|---|---|---|---|
| 0024 | [Importing from Notion](0024-importing-from-notion.md) | 2026-11-29 | accepted; revised by [0057](0057-importing-a-folder-of-markdown-notes.md), [0074](0074-simple-tables-in-a-page.md) |
| 0057 | [Importing a folder of Markdown notes (Obsidian)](0057-importing-a-folder-of-markdown-notes.md) | 2026-12-10 | accepted; revised by [0074](0074-simple-tables-in-a-page.md) |
| 0059 | [Importing a workspace backup (AppFlowy)](0059-importing-a-workspace-backup.md) | 2026-12-10 | accepted; revised by [0074](0074-simple-tables-in-a-page.md) |
| 0060 | [Importing a bundle of objects (Anytype)](0060-importing-a-bundle-of-objects.md) | 2026-12-10 | accepted; revised by [0074](0074-simple-tables-in-a-page.md) |
| 0062 | [The import report is a page](0062-the-import-report-as-a-page.md) | 2026-12-11 | accepted |
