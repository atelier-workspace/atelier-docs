# Atelier : spécifications du projet

> **Atelier** est le nom définitif du projet (décidé le 25 octobre 2026). Il
> s'appelait « Brain2 » avant.
>
> Ce document rassemble **tout ce qu'on a décidé ensemble**, en français, pour
> qu'Alexandre puisse s'y référer à tout moment. Les documents techniques
> détaillés restent en anglais : [ROADMAP.md](ROADMAP.md),
> [ARCHITECTURE.md](ARCHITECTURE.md), [GUIDE.md](GUIDE.md).
>
> Dernière mise à jour : 25 octobre 2026.

**Légende**

| Signe | Sens |
|---|---|
| ✅ | Décidé |
| 🔍 | À valider (on teste ou on en discute) |
| ❓ | Question ouverte |
| 🔥 | À implémenter en premier |
| ➕ | Ajouté par Claude, **à valider par Alexandre** |

---

## 1. L'idée en une phrase

Un outil de **pages et de bases de données à la Notion**, avec la **finition
de Craft**, **libre**, **natif**, qui **fonctionne entièrement en local**, et
qui **appartient à ses utilisateurs**.

## 2. Pour qui

- ✅ **Des individus**, pas des entreprises. C'est ce qui nous distingue
  d'AppFlowy, jugé trop « business first ».
- ✅ Le partage reste ponctuel : une ou deux pages en lecture seule.
- ✅ Pas de collaboration en temps réel à plusieurs (hors périmètre pour
  l'instant).

## 3. Les principes non négociables

| Principe | Ce que ça veut dire concrètement |
|---|---|
| ✅ **100 % open source** | Tout le code est public. Licence à choisir (❓ AGPL ou plus permissive). |
| ✅ **Natif** | Pas d'Électron, pas de page web déguisée. Démarrage instantané, peu de mémoire. |
| ✅ **Local-first** | L'app est complète sans compte ni serveur. La synchro est une option en plus. |
| ✅ **Chiffré** | Tout est chiffré sur l'appareil, y compris pendant la synchro. |
| ✅ **Rien ne se perd** | Sauvegarde automatique, historique des pages, corbeille. On peut toujours revenir en arrière. |
| ✅ **La performance fait partie du design** | Une interaction qui rame est un bug d'interface. |
| ✅ **Livrée en anglais d'abord** | L'interface est en anglais ; le français et les autres langues viendront ensuite. |

## 4. Le design

✅ **Un entre-deux Notion / Craft :**

- de **Notion** : la densité, la structure, des tableaux sérieux, une
  hiérarchie sobre ;
- de **Craft** : la belle typographie, les espacements généreux dans le texte,
  le beau rendu des médias ;
- **pas** le côté « fluffy » de Craft : des animations uniquement
  fonctionnelles (moins de 150 ms environ, sans rebond ni effet décoratif) ;
- **le clavier d'abord** : chaque bouton affiche son raccourci au survol ;
- références d'inspiration : Arc, Notion, Airbnb, Craft.

Détails visuels (polices, couleurs) : voir §14.

## 5. Plateformes

1. ✅ macOS
2. ✅ Linux (Wayland, GNOME, Arch…)
3. ✅ Windows
4. ✅ Application compagnon iOS / Android, en v2

---

## 6. Les fonctionnalités essentielles

C'est la **première version utilisable**. Les éléments marqués 🔥 sont à faire
en premier.

### 6.1 Les objets de base

**Workspace** ✅
Comme dans Notion, un workspace est une couche au-dessus de tout le reste : il
regroupe des pages, des bases de données et (plus tard) des tableaux blancs.
Chaque workspace a un nom et une couleur, et ses propres tags.

**Page** ✅
Chaque page a des propriétés :

- un titre 🔥
- une description 🔥
- un emoji 🔥
- une image de couverture 🔥
- des tags, comme dans Craft. Ils servent à retrouver les pages, et sont
  propres au workspace, pas à toute l'app 🔥
- une date et heure de création 🔥
- une date et heure de dernière modification 🔥
- un auteur 🔥 (le nom d'utilisateur choisi dans les paramètres)
- son emplacement : le chemin de ses pages parentes, affiché en haut de la page
  (le « fil d'Ariane »)

> 💬 Ta question « l'emplacement, c'est la même chose que les rétroliens ? » :
> non. L'**emplacement**, c'est *où la page est rangée* (une seule réponse : sa
> page parente, puis la parente de la parente…). Les **rétroliens**, c'est
> *quelles autres pages mentionnent celle-ci* (zéro, une ou plusieurs pages,
> n'importe où dans le workspace).

**Imbrication** ✅
Une page peut contenir des pages enfants, sans limite de profondeur.

### 6.2 Les blocs

| Bloc | Priorité | Remarque |
|---|---|---|
| Texte | 🔥 | ✅ Dans le prototype |
| Titres 1 à 4 | 🔥 | ✅ Dans le prototype (`#` à `####`) |
| Liste à puces | 🔥 | ✅ Dans le prototype |
| Liste numérotée | 🔥 | ✅ Dans le prototype |
| Liste à cocher (to-do) | 🔥 | ✅ Dans le prototype |
| Toggle (liste dépliable) | 🔥 | ✅ Le bloc existe ; il pourra se plier quand les blocs pourront s'imbriquer |
| Callout | 🔥 | ✅ Dans le prototype, avec une icône fixe (💡) pour l'instant |
| Citation | 🔥 | ✅ Dans le prototype |
| Base de données (une vue d'une base existante, ou une nouvelle) | 🔥 | |
| Lien vers une page (`@page`) | | Plus tard, configurable comme les [cards de Craft](https://support.craft.do/en/write-and-edit/styling/cards) |
| Date | | |
| Code, avec coloration syntaxique | | |
| LaTeX (équations) | | |
| Image | | |
| Vidéo | | |
| Audio | | |
| Tableau simple | | |
| Séparateur | | Déjà dans le prototype |
| Lien web (signet avec aperçu) | | |
| Titres dépliables 1 à 4 | | |
| Colonnes multiples | | |
| Contenu web intégré | | 🔍 À étudier : pertinence, performance, confidentialité |
| Fichier | | 🔍 Lien vers un fichier local, ou copie chiffrée dans l'app ? À discuter |

### 6.3 Manipuler les blocs et le texte

- Annuler / rétablir (⌘Z et ⌘⇧Z)
- Couper, copier, coller un bloc ou une page
- ➕ Coller du contenu venu d'ailleurs (page web, Markdown, Notion) en le
  convertissant en blocs
- Indenter avec Tab et ⇧Tab
- « Transformer en… » (Turn into)
- Commandes `/` et `@`
- Glisser-déposer pour réordonner les blocs
- Menu contextuel (clic droit sur le bloc, ou sur la poignée à sa gauche) :
  supprimer, déplacer, dupliquer, modifier les propriétés du bloc
- Sélectionner un bloc et appuyer sur Retour arrière pour le supprimer
- Placeholders pour guider l'utilisateur (« Tapez / pour les commandes »)

**Mise en forme du texte**

- Gras, italique, souligné, barré
- Couleur du texte
- Surlignage du bloc
- Liens

### 6.4 Organisation et navigation

- ✅ **Navigation entre les pages** (25 octobre 2026) : chaque sous-page
  apparaît comme un bloc cliquable dans sa page parente ; cliquer dessus
  ouvre la page. Des petites flèches ← → en haut de la fenêtre permettent de
  revenir à la page précédente et d'avancer, **comme l'historique d'un
  navigateur** (décidé le 25 octobre 2026).
  Le fil d'Ariane (§6.1) permet de remonter à n'importe quelle page parente.
- ✅ **Créer une page** : depuis le menu `/` (« Page »), ce qui crée une
  sous-page à cet endroit et l'ouvre, comme Notion ; puis depuis la barre
  latérale.
- Barre latérale repliable, avec toutes les pages du workspace et la page
  courante mise en évidence
- ➕ Pages favorites et pages récentes dans la barre latérale
- Recherche globale (⌘K, comme Notion), en local
- Recherche dans la page (⌘F)
- Rétroliens (« quelles pages parlent de celle-ci ? »)
- Raccourcis clavier, affichés au survol de chaque bouton
- Utilisation de la barre de menus universelle de macOS

### 6.5 Bases de données

- Bases de données de pages : chaque ligne est une vraie page
- Vues tableau, grille et cartes d'abord, puis d'autres vues
- Ressources : voir §15 (aide Notion sur les bases et les vues)

### 6.6 Rappels et tâches

- Mentions de date à la Notion (`@Today`), avec notification de l'app
- S'inspirer du fonctionnement des tâches de Craft
  ([Plan and do](https://support.craft.do/en/plan-and-do))
- ❓ Une tâche est-elle une page particulière, ou un objet à part entière
  comme dans Craft ? (voir §13)

### 6.7 Ne jamais rien perdre

- ✅ **Sauvegarde automatique à chaque modification**, sans bouton
  « Enregistrer »
- ✅ **Journal des modifications de chaque page** : on voit qui a modifié quoi
  et quand, sur chaque appareil (indispensable avec la synchro)
- ✅ **Historique des versions d'une page** : on peut revenir à une version
  précédente, comme l'historique de Google Docs. Il vient « gratuitement » du
  journal des modifications (technique CRDT, voir §9)
- ➕ **Corbeille** : une page supprimée y reste 30 jours avant d'être effacée
  pour de bon, et peut être restaurée
- ➕ **Sauvegarde complète** : exporter tout un workspace dans un fichier
  (chiffré), et le réimporter
- Export Markdown et HTML d'une page ou d'un workspace
- Chiffrement de toutes les pages stockées en local (voir §8)

### 6.8 Paramètres

- Version de l'app, notes de version et mise à jour
  (❓ mise à jour intégrée, ou via un gestionnaire de paquets ?)
- Langue de l'interface
- Nom d'utilisateur (sert d'auteur des pages)
- Thème : clair, sombre ou système
- Gestion des workspaces (nom, couleur)
- Page d'accueil au lancement
- Gestion de la synchronisation
- Liste des raccourcis clavier
- Notifications (son, mode silencieux…)

### 6.9 Paramètres et raccourcis dans un fichier de configuration

✅ Décidé le 25 octobre 2026, sur le modèle de VS Code et Zed :

- tous les paramètres et **tous les raccourcis clavier** sont dans un fichier
  de configuration lisible et modifiable à la main ;
- l'écran **Paramètres** de l'app reflète ce fichier : modifier un paramètre
  dans l'app modifie le fichier, et modifier le fichier met l'app à jour ;
- on peut **ajouter et modifier des raccourcis** dans ce fichier.

Format, emplacement et rechargement à chaud : à concevoir (ADR à venir).

### 6.10 La qualité de l'app elle-même

- ➕ **Versions de l'app numérotées** (`1.4.2` : majeure, mineure, correctif)
  avec un journal des changements lisible, pour chaque dépôt
- ➕ **Format des données versionné** : quand le format change entre deux
  versions, les anciennes pages sont converties automatiquement (migrations)
- ➕ **Accessibilité** : navigation complète au clavier, compatibilité avec les
  lecteurs d'écran (VoiceOver, Orca), contrastes suffisants
- ➕ **Récupération après plantage** : aucune frappe perdue si l'app se ferme
  brutalement

## 7. Les « gros plus »

1. Table des matières, en bloc
2. Table des matières, en panneau latéral dans les pages
3. Synchro entre appareils, sans serveur et chiffrée de bout en bout (§9)
4. Correcteur orthographique
5. Onglets multiples
6. Import depuis Notion, Obsidian et Craft
7. Partage d'une page en lecture seule (d'abord par export HTML)
8. Synchro avec un calendrier externe
9. Bloc d'écriture manuscrite (Apple Pencil, tablette graphique, écran tactile)
10. **Suggestions de raccourcis** : quand on fait à la souris une action
    possible au clavier, l'app propose discrètement le raccourci (désactivable
    dans les paramètres)
11. ➕ Modèles de pages (templates)

> Déplacés dans les essentielles car tu les avais déjà prévus ailleurs :
> l'historique des pages (§6.7), le mode sombre (thème, §6.8) et les tags
> (§6.1).

## 8. Stockage local et chiffrement

✅ **Décidé le 25 octobre 2026** : voir l'[ADR 0003](adr/0003-encrypted-local-database.md).

- **Une base de données locale chiffrée par workspace** : un seul fichier
  SQLite, entièrement chiffré (SQLCipher). Sans la clé, le fichier est
  illisible ; avec la clé, l'app l'interroge normalement.
- **Deux niveaux d'information** :
  - les **métadonnées** de chaque page (titre, emoji, parent, tags, dates) :
    légères, toujours disponibles, pour afficher la barre latérale, filtrer par
    tag, trier par date ;
  - le **contenu** de chaque page (ses blocs) : chargé seulement quand on ouvre
    la page.
- **Les médias** (images, vidéos, audio) ne vont pas dans la base : ce sont des
  fichiers chiffrés rangés à côté.
- **La recherche** utilise un index plein texte rangé dans la même base, donc
  chiffré lui aussi.
- **La clé** de déchiffrement vient de la phrase de récupération et reste dans
  le trousseau du système (Trousseau macOS, Secret Service sous Linux).

## 9. La synchronisation

### Le principe

- ✅ L'app est complète **sans aucune synchro**.
- ✅ Tout est chiffré **sur l'appareil** : les moyens de transport ne
  transportent que des paquets illisibles.
- ✅ Chaque appareil écrit **dans son propre journal** de modifications. Il n'y
  a donc jamais de conflit de fichiers, et c'est l'app qui fusionne (technique
  « CRDT »). C'est ce même journal qui donne l'historique des pages (§6.7).
- ✅ Les moyens de transport sont **interchangeables et cumulables**.
- ✅ Un nouvel appareil se connecte par **QR code** ou avec la **phrase de
  récupération**.

### Les moyens de transport prévus

| Transport | Pour qui | Remarque |
|---|---|---|
| Dossier cloud (iCloud, Google Drive, Dropbox, Syncthing) | Tout le monde | Le plus simple, à faire en premier |
| Stockage S3 / WebDAV (Nextcloud, NAS, B2…) | Utilisateurs à l'aise | Quelques centimes par mois |
| « Boîte aux lettres » maison sur un Raspberry Pi | Ceux qui auto-hébergent | Un seul petit programme à lancer |
| Pair-à-pair sur le réseau local | Tout le monde, automatique | Appareils allumés en même temps |
| ⭐ **Pair-à-pair via Internet** (iroh) | Tout le monde | **Jugé très important par Alexandre** |
| Échange manuel (fichier chiffré, AirDrop, clé USB) | Secours | — |
| ❓ Boîte aux lettres hébergée par le projet, payante | Financement | À décider plus tard |

**Ordre de développement :** local seul → dossier cloud → S3/WebDAV → boîte
aux lettres → pair-à-pair (réseau local, puis Internet).

### Les limites assumées

- Sur mobile, il faut un transport toujours disponible : le pair-à-pair seul
  ne suffit pas.
- Le service de stockage voit le nombre et la taille des fichiers, pas leur
  contenu.
- **Perdre tous ses appareils et sa phrase de récupération, c'est perdre ses
  données.** Le parcours de sauvegarde des clés devra être très soigné.

## 10. Version 2

1. Tableau blanc comme type de page, avec des liens vers les pages (un Freeform)
2. Application mobile compagnon
3. Plugins, sur le modèle des extensions GNOME
4. Web clipper
5. Extension Zen Browser (comme les Easels d'Arc)
6. **IA cloisonnée par page** (§11)

## 11. L'IA cloisonnée par page (v2)

> Reléguée en v2 le 25 octobre 2026 : ce n'est pas un essentiel. On garde la
> conception ci-dessous pour le jour où on s'y mettra.

**Objectif :** brancher rapidement **le modèle qu'on veut**, avec la
**garantie** qu'il n'accède qu'à la page sur laquelle on travaille :

- **en local** : Ollama, llama.cpp, LM Studio, MLX ;
- **avec une clé API** : Anthropic, OpenAI, Mistral…

**Les règles :**

1. **C'est l'app qui impose le cloisonnement**, pas une consigne donnée au
   modèle. Les données hors périmètre ne lui sont jamais envoyées.
2. **Par défaut, le périmètre est la page en cours.** On peut l'élargir
   explicitement, et le périmètre reste toujours visible.
3. **L'IA propose, l'utilisateur décide.** Les modifications arrivent comme des
   suggestions à accepter ou refuser.
4. **Transparence** : un badge « 🔒 local » ou « ☁️ envoyé à … », et un journal
   de ce qui a été envoyé.
5. **Les clés API sont rangées dans le trousseau du système**, jamais dans les
   données synchronisées.
6. 🔍 Piste : un serveur MCP cloisonné, pour que des agents externes
   travaillent sur une page sans voir le reste.

---

## 12. Technique et organisation

### Les choix techniques

| Sujet | Choix | Statut |
|---|---|---|
| Langage du cœur | **Rust** | ✅ |
| Interface desktop | **GPUI** (le framework de l'éditeur Zed) | 🔍 en test (phase 0) |
| Interface mobile | Swift et Kotlin natifs, branchés sur le cœur Rust | ✅ principe, v2 |
| Fusion des modifications (CRDT) | **Loro** (ou Automerge) | 🔍 à tester |
| Stockage local | SQLite chiffré (SQLCipher), une base par workspace | ✅ ADR 0003 |
| Chiffrement | XChaCha20-Poly1305, phrase de récupération de 12/24 mots | 🔍 |
| Recherche | Index plein texte SQLite (FTS5), Tantivy si besoin | ✅ ADR 0003 |
| Pair-à-pair | iroh | 🔍 |

### L'organisation du code

- ✅ **Plusieurs dépôts git** (décidé le 25 octobre 2026), sur le modèle de
  l'organisation GitHub de Zen Browser. Notre organisation :
  [Atelier-BrainHelper](https://github.com/Atelier-BrainHelper), avec `core` (la logique), `desktop` (l'app),
  `docs` (la documentation), puis plus tard les apps mobiles. Voir
  l'[ADR 0002](adr/0002-multiple-repositories.md), qui remplace
  l'[ADR 0001](adr/0001-single-repository.md).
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
- ✅ Les règles de travail détaillées sont dans [CLAUDE.md](CLAUDE.md).

### Où on en est

**Phase 0 : prototypes techniques**, en cours.

Ce qui existe :

- un **mini-éditeur de blocs** qui tourne sur Mac : texte, titres 1 à 4,
  listes, to-do, toggles, citations, callouts, séparateurs, menu `/`,
  raccourcis Markdown, accents et emoji ;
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

## 13. Questions encore ouvertes

- ✅ ~~Raccourci Markdown du toggle~~ → **aligné sur Notion** (25 octobre
  2026) : `> ` crée un toggle, `" ` crée une citation. À implémenter.
- ✅ ~~Raccourci ⌘⌥7~~ → Toggle, comme Notion. La citation n'a pas de
  raccourci clavier (menu `/` et `" `).
- ✅ ~~Icône du callout~~ → **modifiable** (25 octobre 2026). Demande de
  stocker des propriétés par bloc : à concevoir.

- ❓ Une tâche est-elle une page particulière, ou un objet à part entière comme
  dans Craft ?
- ❓ Le bloc « Fichier » : lien vers un fichier local, ou copie chiffrée dans
  l'app ?
- ❓ Mises à jour de l'app : intégrées, ou via un gestionnaire de paquets ?
- ❓ Préfixe technique de nos bibliothèques Rust : « atelier » est déjà très
  utilisé sur crates.io (`atelier_core`, `atelier-ws`…). Proposition : garder
  `atelier-core` sans jamais publier sur crates.io.
- ❓ Licence : AGPL (protège contre les copies fermées) ou plus permissive
- ❓ GPUI ou autre chose pour l'interface (on tranche à la fin de la phase 0)
- ❓ Loro ou Automerge pour la fusion des modifications
- ❓ Modèle de financement : dons, boîte aux lettres payante, rien ?
- ❓ Compatibilité de l'export Markdown avec Obsidian
- ✅ ~~Nom définitif du projet~~ → **Atelier**

## 14. Retours de test du prototype

Retours d'Alexandre du 25 octobre 2026 :

| Retour | Statut |
|---|---|
| `---` ne crée pas de séparateur (reste trois tirets) | 🐛 Bug : le raccourci n'est vérifié qu'après un espace. À corriger, en commençant par un test qui échoue |
| `>` doit créer un toggle, comme Notion | ✅ Fait par Alexandre (`" ` pour la citation, `| ` pour le callout) |
| Le toggle ne se déplie pas | Attendu : il faut d'abord l'imbrication des blocs. ✅ Décidé : un **arbre** (chaque bloc peut avoir des enfants, comme Notion), le curseur désigne un bloc par son identifiant. Ordre : **les pages d'abord, l'imbrication ensuite** (ADR 0004 à écrire) |
| L'icône du callout doit être modifiable | ✅ Décidé : propriétés par bloc, à concevoir |
| Rendu du texte moins net que Zed | À étudier plus tard (anticrénelage, police, rendu en debug) |
| Raccourcis et paramètres dans un fichier de config | ✅ Décidé (§6.9), à concevoir |
| Pas de sélection au clavier sur plusieurs lignes (⇧↑, ⇧↓) | À faire : sélection sur plusieurs lignes et plusieurs blocs |
| Les autres fonctions marchent | ✅ |

## 15. Spécifications visuelles

### Polices

| Usage | Police |
|---|---|
| Monospace (code) | Lilex |
| Serif | ❓ à choisir |
| Sans serif (interface et texte) | ❓ à choisir |

### Couleurs

❓ À définir (la palette actuelle du prototype est proche de Notion :
texte gris foncé chaud sur blanc, un accent bleu).

## 16. Ressources

Comment fonctionnent les blocs et les bases de données dans Notion et Craft :

- [Notion : écrire, éditer et personnaliser](https://www.notion.com/help/category/write-edit-and-customize)
- [Notion : bases de données](https://www.notion.com/help/category/databases)
- [Notion : vues de bases de données](https://www.notion.com/help/category/database-views)
- [Craft : écrire et éditer](https://support.craft.do/en/write-and-edit)
- [Craft : cards](https://support.craft.do/en/write-and-edit/styling/cards)
- [Craft : tâches (Plan and do)](https://support.craft.do/en/plan-and-do)
