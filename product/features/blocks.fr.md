# Les blocs

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

| Bloc | Priorité | Remarque |
|---|---|---|
| Texte | 🔥 | ✅ Dans le prototype |
| Titres 1 à 4 | 🔥 | ✅ Dans le prototype (`#` à `####`) |
| Liste à puces | 🔥 | ✅ Dans le prototype ; la puce change de forme (•, ◦, ▪) seulement dans une autre puce, pas dans un toggle ou sous un paragraphe |
| Liste numérotée | 🔥 | ✅ Dans le prototype |
| Liste à cocher (to-do) | 🔥 | ✅ Dans le prototype |
| Toggle (liste dépliable) | 🔥 | ✅ Se plie et se déplie (flèche ou ⌘Entrée), son état est enregistré ; Entrée dans un toggle ouvert écrit dedans |
| Callout | 🔥 | ✅ Dans le prototype, avec une icône fixe (💡) pour l'instant |
| Citation | 🔥 | ✅ Dans le prototype |
| Base de données (une vue d'une base existante, ou une nouvelle) | 🔥 | |
| Lien vers une page (`@page`) | | Plus tard, configurable comme les [cards de Craft](https://support.craft.do/en/write-and-edit/styling/cards) |
| Date | | |
| Code, avec coloration syntaxique | | ✅ Bloc de code (20 novembre 2026, ```` ``` ```` ou `/code`) : plusieurs lignes, Entrée ajoute une ligne, Entrée sur une dernière ligne vide sort du bloc, Tab met quatre espaces. Plus tard : coloration et langage |
| LaTeX (équations) | | ✅ En ligne, rendues comme des formules (27 novembre 2026, [ADR 0019](../../adr/0019-rendering-equations.md)). Plus tard : un bloc d'équation sur sa propre ligne |
| Diagramme écrit en texte (syntaxe Mermaid : diagrammes entité-relation, flux, séquences…) | | ✅ Ajouté le 30 octobre 2026, comme ceux de [l'architecture](../../architecture/data-model.md). 🔍 Mermaid est écrit en JavaScript : il faudra trouver ou écrire un moteur de rendu natif. Le bloc est mis de côté (17 décembre 2026), voir [ce qu'Atelier n'a pas](not-planned.fr.md) |
| URL | | ✅ 17 décembre 2026 : « Turn into » › URL seulement (pas dans le menu `/` : une adresse collée devient un lien dans le texte). Une ligne qui contient une adresse web, dessinée comme un lien ; un clic (ou « Open link » du menu du bloc) l'ouvre, sa carte de lien la modifie. « Turn into » sur une image liée donne un bloc URL avec son adresse |
| Image | | ✅ 27 novembre 2026 : `/image` choisit un fichier, ou on glisse des images depuis le Finder sur un bloc (elles vont dessous). Gardées chiffrées dans le workspace comme les couvertures (photo HEIC convertie). Affichées à leur largeur, au plus celle du texte, jamais recadrées. Plus tard : redimensionner, légende, coller depuis le presse-papiers. ✅ **Image depuis un lien** (17 décembre 2026, [ADR 0080](../../adr/0080-linked-images.md)) : `/image from link`, ou coller l'adresse d'une image dans un paragraphe vide. Le bloc garde l'adresse et une copie légère chiffrée (1 600 px au plus) : la copie s'affiche d'abord, l'image du web la remplace quand elle arrive, et hors ligne la copie reste. « Keep full-size copy » (menu du bloc) garde l'original ; dans Settings › Linked images, on coupe tout accès au web ou on garde tous les originaux. Sur un whiteboard, une image reste une copie. ✅ **Pastille d'options** sur les images, les images liées et les fichiers (17 décembre 2026) : alignement (gauche, centre, droite, pleine largeur), redimensionnement en tirant un bord (la hauteur suit l'image ; double-clic = taille d'origine), « Save a copy… », bouton original / copie légère, menu « … » avec une carte de détails (taille, pixels, ce qui est gardé, source : l'adresse, cliquable, ou le nom du fichier et de l'ordinateur d'où il vient) |
| Vidéo | | |
| Audio | | |
| Tableau simple | | ✅ 15 décembre 2026 ([ADR 0074](../../adr/0074-simple-tables-in-a-page.md)) : `/table` pose une grille de 3 × 3 cases de texte, avec une ligne d'en-tête. Un clic écrit dans une case ; Entrée descend, Tab avance, ⇧Entrée va à la ligne. Les barres « + » ajoutent une ligne ou une colonne ; la case en cours d'écriture a deux poignées : celle du haut sélectionne sa colonne, celle de gauche sa ligne, et ouvre ce qu'on peut leur faire (insérer, supprimer, l'en-tête pour une ligne). Un clic droit sur une case ouvre tout à la fois. 50 lignes et 50 colonnes au plus. Gardé par les exports et les imports. Plus tard : largeur des colonnes, texte mis en forme, glisser des lignes |
| Aperçu de whiteboard | | ✅ 15 décembre 2026 ([ADR 0078](../../adr/0078-whiteboard-previews-in-pages.md)) : `/` puis « Whiteboard preview » montre un board, ou l'une de ses scènes, dans un cadre qu'on aligne et qu'on redimensionne ; un clic l'ouvre d'un zoom, Retour le referme. Supprimer le bloc ne touche pas le board. Les exports écrivent un lien |
| Séparateur | | Déjà dans le prototype |
| Lien web (signet avec aperçu) | | |
| Titres dépliables 1 à 4 | | ✅ 29 novembre 2026 : `/toggle h1` à `/toggle h4`, ou « Turn into » depuis un titre (les enfants restent). Le style du titre de même niveau, avec un chevron à gauche (couleur du texte, même taille à tous les niveaux) qui plie et déplie les enfants (ou ⌘Entrée) ; l'état est enregistré. Entrée sur un titre ouvert écrit un paragraphe dedans ; sur un titre fermé, un paragraphe après ses enfants. Pas de raccourci Markdown pour l'instant ; en Markdown, écrit comme un titre |
| Colonnes multiples | | |
| Contenu web intégré | | 🔍 À étudier : pertinence, performance, confidentialité |
| Fichier | | ✅ 27 novembre 2026 : une copie chiffrée dans le workspace (50 Mo au plus). `/file` choisit un fichier, ou on le glisse depuis le Finder sur un bloc. Le bloc montre un trombone, le nom et la taille ; « Open » écrit une copie déchiffrée temporaire et l'ouvre avec l'app du système (ces copies sont effacées quand on quitte l'app, et au lancement suivant après un plantage) ; « Save a copy… » l'enregistre où l'on veut |
