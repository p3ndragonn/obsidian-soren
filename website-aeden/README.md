# Aeden V3.0

Portail RPG illustré, tableau de bord, atlas, fiches, inventaire, Arche, bestiaire, journal, recherche et favoris locaux. Données canoniques non modifiées. Le site est construit depuis le vault. L'index JSON est intégré au document HTML, les ressources JS et CSS sont nommées par empreinte, ce qui évite les incompatibilités de cache. Les erreurs sont visibles au lieu d'une page vide. Les tests Chromium sur ordinateur et mobile bloquent la publication si la navigation échoue.

Les fiches réservées au Fondateur restent hors du site ; le dépôt GitHub est public. Les objets sont un catalogue ; les registres restent la référence pour les quantités. Les favoris sont locaux au navigateur.

Pour développer : pip install markdown-it-py==3.0.0 playwright==1.56.0 ; python -m playwright install chromium ; python website-aeden/build.py ; python website-aeden/test_build.py ; python website-aeden/test_browser.py ; python -m http.server 8000 --directory website-aeden/dist.

Navigation V2.1 : menu SYSTÈME unique, tuiles illustrées sur l'accueil, accès aux rubriques documentaires dans les modules concernés et par la recherche. Le test des favoris attend désormais la fin de la navigation asynchrone.

V2.2 : jauge EP non mesurée, cartes condensées, filtres visibles, emplacements d’équipement de référence, codex visuel et chronologie. Les portraits manquants utilisent des monogrammes, sans générer de nouveaux visuels. Les rangs du bestiaire réservés ne sont pas publiés.

V2.3 : codex à sélection unique, dossier juridique et financier Arche, terminal du bestiaire. Le référentiel séparé du Fondateur contient uniquement les profils d’espèces du bestiaire déjà présents dans le dépôt public ; il est signalé comme contenant des spoilers, sans authentification. Les autres dossiers réservés restent exclus. Les documents canoniques ne sont pas modifiés.

V2.4 : inventaire à onglets ; équipement de référence et état porté distincts, stocks datés, biens Arche séparés, catalogue documentaire et finances. Les quantités confirmées sont extraites uniquement lorsque le dernier bilan les indique explicitement. Les données non structurées restent consultables dans les registres, aucune quantité courante déduite des valeurs initiales.

V2.5 : terminal d’inventaire à sélection unique, catégories et recherche, fiche intégrale et illustration ; thème bleu nuit et or commun avec le bestiaire. Les données initiales restent explicitement historiques.

V2.6 : moteur de fiches commun à toutes les pages et panneaux. Les nœuds HTML d'origine sont conservés dans l'ordre, les extraits graphiques sont séparés et datés, les illustrations ne sont plus supprimées dans les fiches intégrées. Le mode Fondateur affiche le texte intégral des profils d'espèces de son périmètre déjà public ; aucune autre section réservée n'est ajoutée. Le test Chromium audite toutes les fiches publiées pour vérifier l'identité du texte et la conservation des liens, images, tableaux et titres.

V3.0 : affichage essentiel par défaut, fiche intégrale dépliable et audit de conservation. Atlas interactif utilisant la table canonique 360 × 420 des 24 cités, filtres par royaume et capitales, sélection, zoom/déplacement et cartes originales indépendantes. Pas de géoréférencement supposé. Inspirations : World Anvil (cartes et articles), Guild Wars 2 (points d'intérêt), The Witcher 3 (codex modulaire).
