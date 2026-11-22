# Où on en est

> [Accueil](../README.md) › [Produit](README.fr.md)

**Phase 0 : prototypes techniques**, en cours.

Ce qui existe :

- un **mini-éditeur de blocs** qui tourne sur Mac : texte, titres 1 à 4,
  listes, to-do, toggles, citations, callouts, séparateurs, menu `/`,
  raccourcis Markdown, accents et emoji ;
- des **pages et sous-pages** (30 octobre 2026) : barre latérale avec
  l'arbre des pages, `/page`, blocs-pages cliquables, flèches ← → (⌘[ ⌘]) et
  fil d'Ariane. Les pages vivent en mémoire tant que l'app est ouverte
  (pas encore d'enregistrement) ;
- **annuler / rétablir** (30 octobre 2026) : ⌘Z et ⌘⇧Z, mot par mot pour la
  frappe, y compris la création de pages ; ⌥⌫ et ⌘⌫ ; raccourcis adaptés au
  clavier AZERTY ;
- **grosses pages fluides** (31 octobre 2026) : seuls les blocs visibles sont
  dessinés. Une page de 50 000 blocs s'ouvre en 0,2 s (au lieu de 3,7 s) et
  occupe 164 Mo (au lieu de 2,6 Go) ; le défilement rapide ne saccade pas.
  Test de charge : `cargo run --release -- --stress` ;
- **enregistrement sur le disque** (17 novembre 2026) : l'app rouvre ton
  workspace au lancement et enregistre toute seule (1 s après la dernière
  frappe, en changeant de page, en quittant). Une seule copie de l'app peut
  ouvrir un workspace ;
- **chiffrement** (17 novembre 2026) : le workspace est chiffré sur le
  disque, sa clé est dans le Trousseau, et une phrase de récupération de 24
  mots permet de l'ouvrir ailleurs (la clé est calculée à partir d'elle).
  Si un fichier du dossier manque ou ne correspond pas, un écran clair
  explique quoi faire, et rien n'est effacé. Touch ID viendra avec l'app
  signée ;
- **supprimer une page** (30 octobre 2026) : « … » au survol d'une page dans
  la barre latérale, puis « Move to trash » : la page et ses sous-pages
  vont à la corbeille (20 novembre 2026), d'où on peut les restaurer ;
- le **cœur** (dépôt `atelier-core`), organisé en un fichier par objet
  (`block/`, `page/`…), avec une soixantaine de tests, qui ont déjà trouvé et
  corrigé deux bugs ;
- la documentation (feuille de route, architecture, guide pour débuter en Rust).

Ce qui est décidé pour la suite (25 octobre 2026) :

1. **ralentir**, et reprendre le projet pas à pas pour qu'Alexandre comprenne
   et valide chaque partie du code ;
2. ✅ **éclater le projet en plusieurs dépôts** (`core`, `desktop`, `docs`,
   fait le 25 octobre 2026) ;
3. ✅ passer les textes de l'interface **en anglais** et renommer le projet en
   **Atelier** dans le code (fait) ;
4. **réorganiser le cœur en un fichier par objet**, ensemble, une étape à la
   fois.

## Retours de test du prototype

Retours d'Alexandre du 25 octobre 2026 :

| Retour | Statut |
|---|---|
| `---` ne crée pas de séparateur (reste trois tirets) | 🐛 Bug : le raccourci n'est vérifié qu'après un espace. À corriger, en commençant par un test qui échoue |
| `>` doit créer un toggle, comme Notion | ✅ Fait par Alexandre (`" ` pour la citation, `| ` pour le callout) |
| Le toggle ne se déplie pas | Attendu : il faut d'abord l'imbrication des blocs. ✅ Décidé : un **arbre** (chaque bloc peut avoir des enfants, comme Notion), le curseur désigne un bloc par son identifiant. Ordre : **les pages d'abord, l'imbrication ensuite** ([ADR 0004](../adr/0004-pages-and-block-tree.md)) |
| L'icône du callout doit être modifiable | ✅ Décidé : propriétés par bloc, à concevoir |
| Rendu du texte moins net que Zed | ✅ Corrigé (31 octobre 2026) : bug de la police système dans GPUI 0.2.2. GPUI vient maintenant du code de Zed ([ADR 0006](../adr/0006-gpui-from-zed-repository.md)) et l'app utilise la police libre Inter |
| Raccourcis et paramètres dans un fichier de config | Revu le 22 novembre 2026 : un écran Settings (✅ commencé), et un import/export des paramètres en JSON ou TOML à la place d'un fichier édité à la main ([§6.9](features/settings.fr.md)) |
| Pas de sélection au clavier sur plusieurs lignes (⇧↑, ⇧↓) | À faire : sélection sur plusieurs lignes et plusieurs blocs |
| Les autres fonctions marchent | ✅ |
