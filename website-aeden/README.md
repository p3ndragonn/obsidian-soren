# Aeden V2.2

Portail RPG illustré, tableau de bord, atlas, fiches, inventaire, Arche, bestiaire, journal, recherche et favoris locaux. Données canoniques non modifiées. Le site est construit depuis le vault. L'index JSON est intégré au document HTML, les ressources JS et CSS sont nommées par empreinte, ce qui évite les incompatibilités de cache. Les erreurs sont visibles au lieu d'une page vide. Les tests Chromium sur ordinateur et mobile bloquent la publication si la navigation échoue.

Les fiches réservées au Fondateur restent hors du site ; le dépôt GitHub est public. Les objets sont un catalogue ; les registres restent la référence pour les quantités. Les favoris sont locaux au navigateur.

Pour développer : pip install markdown-it-py==3.0.0 playwright==1.56.0 ; python -m playwright install chromium ; python website-aeden/build.py ; python website-aeden/test_build.py ; python website-aeden/test_browser.py ; python -m http.server 8000 --directory website-aeden/dist.

Navigation V2.1 : menu SYSTÈME unique, tuiles illustrées sur l'accueil, accès aux rubriques documentaires dans les modules concernés et par la recherche. Le test des favoris attend désormais la fin de la navigation asynchrone.

V2.2 : jauge EP non mesurée, cartes condensées, filtres visibles, emplacements d’équipement de référence, codex visuel et chronologie. Les portraits manquants utilisent des monogrammes, sans générer de nouveaux visuels. Les rangs du bestiaire réservés ne sont pas publiés.
