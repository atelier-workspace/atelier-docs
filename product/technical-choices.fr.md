# Choix techniques et organisation

> [Accueil](../README.md) › [Produit](README.fr.md)

## Les choix techniques

| Sujet | Choix | Statut |
|---|---|---|
| Langage du cœur | **Rust** | ✅ |
| Interface desktop | **GPUI** (le framework de l'éditeur Zed), depuis son code source, figé sur une version ; police San Francisco sur macOS et **Inter** sur Linux ; une seule app identique sur macOS et Linux (Windows plus tard, en « gros plus ») | ✅ validé le 31 octobre 2026, [ADR 0006](../adr/0006-gpui-from-zed-repository.md) |
| Interface mobile | Swift et Kotlin natifs, branchés sur le cœur Rust | ✅ principe, v2 |
| Fusion des modifications (CRDT) | **Loro** (ou Automerge) | 🔍 à tester avec la synchro (phase 4) ; aujourd'hui chaque document est enregistré en entier |
| Stockage local | SQLite chiffré (SQLCipher), une base par workspace ; enregistrement automatique 1 s après la dernière frappe | ✅ ADR 0003, ADR 0007 |
| Chiffrement | Une clé par workspace (SQLCipher), calculée à partir de la phrase de récupération de 24 mots (Argon2id) ; une copie dans le Trousseau (Touch ID / mot de passe), des passkeys plus tard | ✅ ADR 0007 |
| Recherche | Index plein texte SQLite (FTS5) dans la base chiffrée, Tantivy si besoin | ✅ ADR 0003, fait le 29 novembre 2026 ([ADR 0027](../adr/0027-searching-content.md)) |
| Pair-à-pair | iroh | 🔍 |

## L'organisation du code

- ✅ **Plusieurs dépôts git** (décidé le 25 octobre 2026), sur le modèle de
  l'organisation GitHub de Zen Browser. Notre organisation :
  [Atelier-BrainHelper](https://github.com/Atelier-BrainHelper), avec `atelier-core` (la logique), `atelier-desktop` (l'app),
  `atelier-docs` (la documentation), puis plus tard les apps mobiles. Voir
  l'[ADR 0002](../adr/0002-multiple-repositories.md), qui remplace
  l'[ADR 0001](../adr/0001-single-repository.md).
- ✅ **Le cœur** contient toute la logique, sans aucune interface, et se teste
  tout seul. Il est organisé **en un fichier par objet** (page, bloc, types de
  blocs…), plus des fichiers pour la logique commune, les interactions entre
  objets, l'API exposée aux apps, puis le stockage et la synchro.
- ✅ **Les applications** affichent et appellent le cœur, uniquement par son
  API (des commandes).
- ✅ **Branches** : `proto` pour le travail au quotidien, `main` uniquement pour
  les versions publiées.
- ✅ **Nos conversations sont en français.** Tout ce qui est écrit dans le code
  est en anglais (code, commentaires, docs techniques, messages de commit).
  Exception : les documents de référence pour Alexandre, comme celui-ci.
- ✅ **Tests très poussés à tous les niveaux** (unitaires, d'intégration, par
  propriétés, d'interface, de performance).
- ✅ Les règles de travail détaillées sont dans [CLAUDE.md](../CLAUDE.md).
