# Où on en est

> [Accueil](../README.md) › [Produit](README.fr.md)

Mis à jour le **10 décembre 2026**. La version détaillée et à jour, en
anglais, est [Where we are](../roadmap/status.md) ; tout ce qui a été fait,
date par date, est dans [l'historique](../roadmap/history.md). Les mots
de l'app sont expliqués dans le [glossaire](../glossary.md).

## En résumé

- **Des versions de test** existent : la dernière, `v0.0.4`, publiée le
  4 décembre 2026 (une image disque pour macOS et une AppImage pour
  Linux) ; l'app installée s'y est mise à jour toute seule. Alexandre
  utilise la version candidate `0.0.5-rc.1`, installée sur son Mac.
- Les **phases 0, 1 et 2** de la [feuille de route](../roadmap/README.md)
  sont faites : l'éditeur de blocs, les pages et sous-pages,
  l'enregistrement chiffré, l'annulation, les bases de données (tableau,
  galerie, board, tris, filtres, dates, bases dans une page), les médias
  et les équations.
- La **phase 3**, la v0 utilisée tous les jours, est en cours. Déjà faits :
  la recherche dans le contenu (⌘K), les sauvegardes automatiques et les
  exports, la résistance aux plantages, l'import depuis Notion, le
  squelette des whiteboards, « Collapse to page », le glisser-déposer
  entre l'arbre et le document ouvert, le registre des raccourcis, les
  gestes du trackpad (balayer à deux doigts pour revenir ou avancer, sur
  macOS) et les retours haptiques ([ADR 0034](../adr/0034-trackpad-gestures-and-haptic-feedback.md)).

Depuis le 10 décembre : on renomme une vue depuis son onglet, on réordonne
les options d'un multi-select ou d'un status en les glissant, et la
propriété « Date » a le même panneau que les dates des pages, rappels
compris. Les workspaces de la 0.0.6 sont mis à niveau à l'ouverture, après
une sauvegarde ([ADR 0055](../adr/0055-reminders-on-date-properties.md)).

On importe aussi un **coffre Obsidian** (dossier ou `.zip`) : notes,
dossiers, liens, fichiers, tableaux Kanban (en bases de données), dates
des tâches et canvas (en whiteboards). « Import… » dans les Paramètres, ou
`/import`, ouvre une fenêtre avec un onglet par application
([ADR 0057](../adr/0057-importing-a-folder-of-markdown-notes.md)). À
reprendre quand les whiteboards auront du texte et des flèches.

Il y a aussi des **onglets** (⌘T et une page « New tab », ⌘+clic, glisser
pour réordonner, retrouvés au redémarrage), sur `proto`, pas encore dans une
version ([ADR 0056](../adr/0056-tabs.md)).

## Ce qui reste pour la v0

1. **Les favoris** dans la barre latérale (gardés par le cœur).
2. **Les tâches** : en pause (décidé : une tâche est une page). Les
   rappels sont faits sur la branche `feat/date-reminders` (menu de date,
   `@remind`, notifications macOS,
   [ADR 0054](../adr/0054-date-panel-and-reminders.md)), à essayer dans
   l'app installée ; rien ne sonne encore sous Linux.
3. **Livrer la v0** : une app macOS signée et notariée (ce qui permettra
   Touch ID), le build Linux vérifié sur une vraie machine, un journal des
   changements, et les formats d'enregistrement figés. À partir de la
   première version, un workspace plus ancien est mis à niveau à
   l'ouverture, après une sauvegarde et en une seule transaction
   ([ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)) ;
   chaque version, dès `v0.1.0`, laisse un « golden workspace » que
   toutes les suivantes doivent ouvrir à l'identique, et le script de
   release refuse une version qui l'a oublié (fait) ;
   l'app se met à jour toute seule, depuis un flux signé qui ne contient
   que les versions officielles, des numéros simples comme `0.0.4`
   ([ADR 0038](../adr/0038-updating-the-app.md), un seul canal depuis
   l'[ADR 0043](../adr/0043-official-versions-and-local-release-candidates.md),
   le 4 décembre) (fait, le 3 décembre ;
   les clés de signature officielles sont créées et la clé secrète est
   dans GitHub ; une carte « Atelier 0.2.0 is ready » propose aussi
   « Restart to update » hors des réglages, et « Update Atelier », sur
   l'écran du workspace plus récent et le bandeau lecture seule, passe
   par le Updater).
   La mise à niveau est discrète (un court écran « Getting your workspace
   ready… », une ligne dans les paramètres) ; une app plus ancienne
   n'écrit jamais dans un workspace plus récent : elle l'ouvre en
   lecture seule quand elle sait encore le lire, avec un bandeau
   « Update Atelier », sans poignées, boutons ni menus de
   modification (fait, le 3 décembre), sinon un écran propose de mettre Atelier à jour ou de
   restaurer la sauvegarde d'avant la mise à jour (fait) ; les versions de développement utilisent leur propre
   dossier « Atelier Dev » ; à partir de la 2.0, des « passerelles »
   livrées avec l'app font passer les très vieux workspaces
   ([ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md)).
   Ensuite, un gel : une branche `release/v0.1`, des versions candidates
   (`-rc.1`, `-rc.2`…), construites et installées sur le Mac d'Alexandre
   par `scripts/install-candidate.sh` sans être publiées (elles se mettent
   à jour toutes seules vers la version officielle), qui ne reçoivent que les corrections de régressions,
   de pertes de données et de plantages, et une semaine d'usage quotidien
   avant la version ([ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md)).

Sortis de la v0 et passés en « gros plus » : les métadonnées des pages
(le mode sombre est arrivé avec le système visuel de l'ADR 0044), Windows, les whiteboards complets (traits, tuiles), l'onglet
« Link » des couvertures, le balayage à deux doigts sous Linux.

## Retours de test du prototype

Retours d'Alexandre du 25 octobre 2026 :

| Retour | Statut |
|---|---|
| `---` ne crée pas de séparateur (reste trois tirets) | ✅ Corrigé : taper `---` crée un séparateur (test `typing_three_dashes_creates_a_divider`) |
| `>` doit créer un toggle, comme Notion | ✅ Fait par Alexandre (`" ` pour la citation, `| ` pour le callout) |
| Le toggle ne se déplie pas | ✅ Fait le 19 novembre 2026 : les blocs s'imbriquent, le toggle se plie et se déplie ([ADR 0004](../adr/0004-pages-and-block-tree.md)) |
| L'icône du callout doit être modifiable | ✅ Décidé : propriétés par bloc, à concevoir |
| Rendu du texte moins net que Zed | ✅ Corrigé (31 octobre 2026) : GPUI vient du code de Zed ([ADR 0006](../adr/0006-gpui-from-zed-repository.md)) ; San Francisco sur macOS, Inter sur Linux (23 novembre 2026) |
| Raccourcis et paramètres dans un fichier de config | Revu le 22 novembre 2026 : un écran Settings (✅ fait), la liste des raccourcis (✅ 30 novembre 2026), et un import/export des paramètres plus tard ([§6.9](features/settings.fr.md)) |
| Pas de sélection au clavier sur plusieurs lignes (⇧↑, ⇧↓) | ✅ Jugé suffisant le 30 novembre 2026 : ⇧↑ et ⇧↓ sélectionnent des blocs entiers, un de plus à chaque appui ([ADR 0010](../adr/0010-block-selection.md)) |
| Les autres fonctions marchent | ✅ |
