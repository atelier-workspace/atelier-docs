# Ce qu'Atelier n'a pas (encore)

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

Liste établie le 28 novembre 2026, en comparant les exports Notion de test
(une page et une base « placeholder » qui couvrent presque tous les types de
blocs et de propriétés) avec ce qui existe ou est prévu dans Atelier. Elle
sert à **décider**, pas à promettre : chaque ligne attend ton choix.

Légende de la colonne « Statut » :

- **Prévu** : déjà dans nos docs, mais sans date ;
- **Absent** : ni fait ni prévu.

Légende de la colonne « Ma suggestion » : **Oui** (à ajouter à la feuille
de route), **Plus tard** (utile, mais pas pour la bêta), **Non** (hors de
l'esprit d'Atelier, ou trop coûteux pour ce qu'il apporte).

## Blocs

| Fonctionnalité | Ce que c'est | Statut | Ma suggestion |
|---|---|---|---|
| Tableau simple | Un petit tableau de cellules de texte, sans base de données | ✅ Fait (15 décembre 2026, [blocs](blocks.fr.md)) | Oui (décidé le 28 novembre 2026) |
| Colonnes | Mettre des blocs côte à côte | Prévu | Oui |
| Titres dépliables | Un titre qui se replie comme un toggle | ✅ Fait (29 novembre 2026, [blocs](blocks.fr.md)) | Oui : peu coûteux, on a déjà le toggle |
| Bloc d'équation | Une formule sur sa propre ligne | Prévu | Oui |
| Table des matières | Bloc listant les titres de la page, cliquables | Prévu ([gros plus](big-pluses.fr.md)) | Oui |
| Vidéo, audio | Lecteur dans la page | Prévu | Plus tard : aujourd'hui un fichier joint suffit |
| Signet (lien avec aperçu) | Titre, description et image d'un site | Prévu | Plus tard : demande d'aller sur le réseau |
| Langage et coloration du code | Choisir le langage d'un bloc de code | Prévu | Oui : l'import Notion nous donne déjà le langage |
| Légende d'image | Une ligne de texte sous une image | Prévu | Oui |
| **Onglets** | Un bloc à onglets, chaque onglet contient des blocs | Absent | Plus tard |
| **Bloc synchronisé** | Le même contenu affiché dans plusieurs pages, modifié partout à la fois | Absent | Plus tard : très puissant, mais complexe avec la synchro |
| **Bouton** | Un bouton qui insère des blocs ou modifie une base | Absent | Non pour l'instant |
| **Fil d'Ariane en bloc** | Le chemin de la page, dans le contenu | Absent | Non : on l'a déjà en haut de la page |
| **Aperçu PDF** | Un PDF lisible dans la page | Absent | Plus tard |
| **Couleur de fond d'un bloc** | Fond jaune, gris… sur une to-do, une citation, un callout | Prévu (« surlignage du bloc ») | Oui : Notion l'exporte, on le perd à l'import aujourd'hui |
| **Lien vers un bloc** | Un lien qui ouvre une page à un bloc précis | Absent | Oui : utile pour la table des matières et les mentions |
| **Diagramme Mermaid** | Un bloc dont le texte est du Mermaid, dessiné en diagramme (flux, séquences, classes…) | Absent (écarté le 17 décembre 2026) | Plus tard : pas un essentiel. Piste notée : la crate `mermaid-rs-renderer` (Rust pur, MIT, sortie SVG) pour dessiner comme les équations ; à essayer sur de vrais diagrammes avant de choisir. Un diagramme Mermaid importé reste un bloc de code |
| **Notes de réunion (IA)** | Transcription et résumé automatiques | Absent | Non (l'IA est en v2, et cloisonnée) |

## Pages

| Fonctionnalité | Ce que c'est | Statut | Ma suggestion |
|---|---|---|---|
| **Commentaires** | Commenter un bout de texte ou une page, avec des fils de discussion | Absent | Plus tard : utile seul (notes en marge), indispensable avec le partage |
| **Pleine largeur, petit texte** | Réglages d'affichage par page | Absent | Oui : peu coûteux |
| **Police par page** | Sans, Serif, Mono pour toute la page | Absent (on l'a par bloc) | Oui : réutilise la police par bloc |
| **Verrouiller une page** | Empêcher les modifications par erreur | Absent | Oui |
| Modèles de pages | Créer une page à partir d'un modèle | Prévu ([gros plus](big-pluses.fr.md)) | Oui |
| Favoris, pages récentes | Dans la barre latérale | Favoris faits ([ADR 0061](../../adr/0061-favourite-documents.md)) ; pages récentes prévues | Oui |
| Export PDF | Une page en PDF | Absent (seuls Markdown et HTML sont prévus) | Plus tard |
| **Publier sur le web** | Une page publique en ligne | Prévu sous forme d'export HTML | Non pour un site hébergé : contraire au local-first |

## Bases de données

| Fonctionnalité | Ce que c'est | Statut | Ma suggestion |
|---|---|---|---|
| Relation, rollup, formule | Relier des bases, calculer des valeurs | Prévu (« plus tard ») | Oui : l'import en a besoin pour ne pas figer les valeurs |
| Fichiers | Une propriété qui contient des fichiers | Prévu (« plus tard ») | Oui : on a maintenant les fichiers chiffrés |
| **Sources de données** | Une base contient une ou plusieurs sources ; les vues, partout dans le workspace, pointent vers une source au lieu de copier la base | Absent | **Oui (décidé le 28 novembre 2026)**, à concevoir dans un ADR avant l'import |
| Vues liées | Une vue d'une base existante, ailleurs dans une page | Prévu | Oui : vient avec les sources de données |
| Vues liste, calendrier, chronologie | D'autres façons d'afficher une base | Prévu | Oui |
| **Vue graphique** | Barres, camembert à partir d'une base | Absent | Plus tard |
| **Vue carte** | Les lignes placées sur une carte | Absent | Non : demande des cartes en ligne |
| **Vue formulaire** | Remplir une base par un formulaire | Absent | Non : utile surtout pour collecter des réponses d'autres personnes |
| Regrouper (dans un tableau) | Des sections par valeur | Prévu | Oui |
| Couleurs conditionnelles | Colorer une ligne selon ses valeurs | Prévu | Plus tard |
| **ID auto-incrémenté** | Un numéro unique par ligne (`PRJ-12`) | Absent | Oui : simple et très utile pour les tâches |
| **Affichage d'un nombre en barre ou en anneau** | Une jauge à la place du nombre | Absent | Plus tard |
| **Plus de monnaies** | Une quarantaine de monnaies chez Notion (nous : €, $, £, ¥, CHF) | Absent | Oui : nécessaire pour importer sans perte |
| **Formats de date et d'heure** | JJ/MM/AAAA, 24 h, relatif… | Prévu (avec la traduction) | Oui |
| **Lieu** | Une adresse, éventuellement sur une carte | Absent | Plus tard, en texte |
| **Vérification** | Marquer une page « vérifiée » jusqu'à une date | Absent | Non |
| **Bouton (propriété)** | Lance une action sur la ligne | Absent | Non pour l'instant |
| **Personne, créé par, modifié par** | Qui a fait quoi | Absent | Plus tard, avec la synchro entre appareils (l'auteur est déjà prévu) |
| **Modèles de base** | Une ligne neuve pré-remplie | Absent | Oui : avec les modèles de pages |
| **Sous-éléments, dépendances** | Tâches parentes, « bloqué par » | Absent | Plus tard : passe par les relations |
| Calculs en pied de colonne | Somme, moyenne, nombre de lignes | Non prévu (dit le 17 novembre 2026) | À revoir : souvent demandé |
| **Automatisations** | « Quand le statut passe à Done, alors… » | Absent | Non pour l'instant |

## Workspace et partage

| Fonctionnalité | Ce que c'est | Statut | Ma suggestion |
|---|---|---|---|
| Import Notion | Pages et bases | Prévu (B8), avancé à la v0.0.1 | En cours de conception |
| Import Obsidian, Anytype, AppFlowy, Craft | Depuis les autres apps | Prévu (Obsidian, Craft) | Oui, avec le même lecteur commun |
| **Partage et droits** | Inviter des gens, lecture ou écriture | Absent | Plus tard, après la synchro |
| **Boîte de réception** | Les notifications : mentions, commentaires, rappels | Absent (les rappels sont prévus) | Plus tard, avec les rappels |
| **API et intégrations** | Des apps externes lisent et écrivent | Absent (les plugins sont en v2) | Non pour l'instant |
| **Statistiques de page** | Qui a vu la page, combien de fois | Absent | Non |

## Ce que les autres apps ont et que Notion n'a pas

| App | Fonctionnalité | Statut chez nous | Ma suggestion |
|---|---|---|---|
| Obsidian, Logseq | **Vue en graphe** des liens entre pages | Absent | Plus tard : on a déjà les rétroliens |
| Obsidian, Logseq, Craft | **Note du jour** (une page par jour, créée toute seule) | Absent | Oui : simple, et va bien avec les rappels |
| Craft | **Cards** : un lien de page affiché en carte | Prévu (lien de page configurable) | Oui |
| Anytype, Capacities | **Types d'objets** : toute page peut avoir un type (Livre, Personne) avec ses propriétés, sans être dans une base | Absent | À discuter : proche de nos bases, mais plus souple |
| Obsidian | **Fichiers Markdown sur le disque** au lieu d'une base de données | Non : choix contraire au chiffrement local | Non |
