# Aeden V2.0

Portail RPG illustré, tableau de bord, atlas, fiches, inventaire, Arche, bestiaire, journal, recherche et favoris locaux. Données canoniques non modifiées. Le site est construit depuis le vault. L'index JSON est intégré au document HTML, les ressources JS et CSS sont nommées par empreinte, ce qui évite les incompatibilités de cache. Les erreurs sont visibles au lieu d'une page vide. Les tests Chromium sur ordinateur et mobile bloquent la publication si la navigation échoue.

Les fiches réservées au Fondateur restent hors du site ; le dépôt GitHub est public. Les objets sont un catalogue ; les registres restent la référence pour les quantités. Les favoris sont locaux au navigateur.

Pour développer : pip install markdown-it-py==3.0.0 playwright==1.56.0 ; python -m playwright install chromium ; python website-aeden/build.py ; python website-aeden/test_build.py ; python website-aeden/test_browser.py ; python -m http.server 8000 --directory website-aeden/dist.
