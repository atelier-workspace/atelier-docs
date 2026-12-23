# Questions ouvertes

> [Accueil](../README.md) › [Produit](README.fr.md)

- ✅ ~~Raccourci Markdown du toggle~~ → **aligné sur Notion** (25 octobre
  2026) : `> ` crée un toggle, `" ` crée une citation. À implémenter.
- ✅ ~~Raccourci ⌘⌥7~~ → Toggle, comme Notion. La citation n'a pas de
  raccourci clavier (menu `/` et `" `).
- ✅ ~~Icône du callout~~ → **modifiable** (25 octobre 2026). Demande de
  stocker des propriétés par bloc : à concevoir.

- ✅ ~~Une tâche est-elle une page particulière, ou un objet à part entière ?~~
  → **une page** (29 novembre 2026), puis **pas de tâches du tout**
  (10 décembre 2026, [ADR 0058](../adr/0058-the-roadmap-in-three-versions.md)) ;
  un rappel est une notification envoyée par l'app
- ❓ Le bloc « Fichier » : lien vers un fichier local, ou copie chiffrée dans
  l'app ?
- ❓ Mises à jour de l'app : intégrées, ou via un gestionnaire de paquets ?
- ❓ Préfixe technique de nos bibliothèques Rust : « atelier » est déjà très
  utilisé sur crates.io (`atelier_core`, `atelier-ws`…). Proposition : garder
  `atelier-core` sans jamais publier sur crates.io.
- ✅ ~~Licence : AGPL ou plus permissive~~ → **AGPL** pour le code
  (`AGPL-3.0-or-later`, 4 décembre 2026) : elle protège contre les copies
  fermées. La documentation est sous **CC BY-SA 4.0** (23 décembre 2026,
  [LICENSE](../LICENSE)).
- ✅ ~~GPUI ou autre chose pour l'interface~~ → **GPUI**, depuis le code de
  Zed (31 octobre 2026, [ADR 0006](../adr/0006-gpui-from-zed-repository.md),
  [étude](../research/gpui-evaluation.md)). Une seule app identique sur tous
  les systèmes ; en secours, une app native macOS et une app Linux. Le
  prototype de whiteboard (pincement, déplacement, dessin) est fluide ; reste
  à réduire la mémoire quand des milliers de traits sont affichés.
- ✅ ~~Identifiant des documents~~ → **un identifiant commun, `DocumentId`**,
  pour les pages, les whiteboards et les bases de données (30 octobre 2026,
  ADR 0004)
- ❓ Loro ou Automerge pour la fusion des modifications
- ❓ Modèle de financement : dons, boîte aux lettres payante, rien ?
- ✅ ~~Compatibilité de l'export Markdown avec Obsidian~~ → liens Markdown
  standards avec chemins relatifs (pas de `[[wikilinks]]`), propriétés en
  front matter YAML, équations en `$…$`
  ([ADR 0032](../adr/0032-never-lose-anything.md))
- ✅ ~~Nom définitif du projet~~ → **Atelier**
