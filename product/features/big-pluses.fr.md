# Les « gros plus »

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

1. Table des matières, en bloc
2. Table des matières, en panneau latéral dans les pages
3. Synchro entre appareils, sans serveur et chiffrée de bout en bout ([§9](../storage-and-sync.fr.md))
4. Correcteur orthographique
5. Onglets multiples
6. Import depuis Notion, Obsidian et Craft. Notion avancé à la v0.0.1,
   depuis l'export du workspace entier (Settings, à la racine) ou d'une ou
   plusieurs pages (menu « … » d'une page, sous cette page). ✅ Utilisable
   dans l'app le 29 novembre 2026 : progression en bas de la barre
   latérale, annulation avec confirmation, rapport des conversions
   (29 novembre 2026, [ADR 0024](../../adr/0024-importing-from-notion.md))
7. Partage d'une page en lecture seule (d'abord par export HTML)
8. Synchro avec un calendrier externe
9. Bloc d'écriture manuscrite (Apple Pencil, tablette graphique, écran tactile)
10. **Suggestions de raccourcis** : quand on fait à la souris une action
    possible au clavier, l'app propose discrètement le raccourci (désactivable
    dans les paramètres). Le registre des commandes
    ([ADR 0033](../../adr/0033-command-registry-and-keyboard-layouts.md))
    donne déjà le libellé de chaque raccourci
11. ➕ Modèles de pages (templates)
12. ✅ **Convertir l'écriture manuscrite en texte** (30 octobre 2026) : copier
    ou transformer le texte d'un bloc manuscrit ou d'un whiteboard en texte
    tapé. Comment (reconnaissance d'écriture locale, fournie par le système ou
    embarquée) : à voir plus tard
13. **Compresser les images dans l'app** (noté le 24 novembre 2026) : un
    petit menu sur une cover ou une image propose de la réduire (taille,
    qualité, format), en s'appuyant sur les outils du système (`sips` sur
    macOS, comme pour le HEIC) plutôt que sur une bibliothèque embarquée.
    Aujourd'hui une image est gardée telle quelle, sans limite de résolution,
    jusqu'à 20 Mo
14. **Lire les photos HEIC partout** (noté le 24 novembre 2026) : sur macOS,
    une photo HEIC (iPhone) est convertie en JPEG par `sips`, l'outil fourni
    avec le système. Sous Linux et Windows, elle est refusée avec un message.
    Piste : appeler `heif-convert` (paquet `libheif-examples`) quand il est
    installé, et sinon dire quoi installer. Une bibliothèque embarquée
    (`libheif-rs`) marcherait partout, mais c'est une dépendance native en
    LGPL, avec un codec soumis à brevets : trop lourd pour l'instant

15. **Métadonnées des pages** (sorties de la V0 le 29 novembre 2026) :
    description, dates de création et de dernière modification, auteur.
    Alexandre les ajoute d'abord dans ses prototypes d'interface
    ([§6.1](documents.fr.md))
16. **Mode sombre** (sorti de la V0 le 29 novembre 2026) : fait le
    4 décembre 2026 avec le nouveau système visuel ([ADR 0044](../../adr/0044-a-flat-visual-system-with-tints-and-dark-mode.md)),
    réglage « Appearance » : System, Light ou Dark ([§6.8](settings.fr.md))
17. **Version Windows** (retirée des plateformes visées le 29 novembre
    2026) : GPUI et SQLCipher tournent sous Windows, mais l'app n'y est ni
    testée ni empaquetée. Il faudra alors une icône `.ico` et le coffre de
    clés de Windows
18. **Balayer à deux doigts sous Linux** (noté le 30 novembre 2026,
    [ADR 0034](../../adr/0034-trackpad-gestures-and-haptic-feedback.md)) :
    sous Wayland, le système dit quand les doigts quittent le pavé
    (`axis_stop`), mais GPUI ne le transmet pas encore. Une petite
    modification à proposer à Zed suffirait : le code d'Atelier marcherait
    alors tel quel. Les boutons de souris marchent déjà sous Linux.

> Déplacés dans les essentielles car tu les avais déjà prévus ailleurs :
> l'historique des pages ([§6.7](history-and-safety.fr.md)) et les tags
> ([§6.1](documents.fr.md)). Le mode sombre y était aussi, il est revenu
> ici le 29 novembre 2026.
