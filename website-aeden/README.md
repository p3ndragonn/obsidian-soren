# Aeden — Site V1.1

Interface RPG en lecture seule. Les fichiers canoniques restent dans `Mes aventures RPG/Aeden`. Les vues Système, personnages, inventaire, Arche Industries, bestiaire et journal sont construites depuis les documents et les JSON de référence. Les profils réservés au Fondateur ne sont pas publiés par le générateur ; le dépôt lui-même reste public. Les images déjà disponibles restent visibles. Les cartes d'inventaire sont un catalogue, pas un relevé quantitatif : consulter le registre actualisé pour les possessions et le port réel.

## Test local

```sh
python -m pip install markdown-it-py==3.0.0
python website-aeden/build.py
python website-aeden/test_build.py
node --check website-aeden/app.js
python -m http.server 8000 --directory website-aeden/dist
```

Ouvrir http://localhost:8000. Ne pas éditer dist. GitHub Actions reconstruit, vérifie et publie le site sur main à chaque modification d'Aeden ou du site.
