# Aeden — Site V1

Site statique indépendant des fichiers RPG. Source canonique : `Mes aventures RPG/Aeden`.

## Développement local

Depuis la racine du dépôt :

```sh
python -m pip install markdown-it-py==3.0.0
python website-aeden/build.py
python -m http.server 8000 --directory website-aeden/dist
```

Ouvrir http://localhost:8000. Ne pas modifier dist : il est reconstruit à chaque publication. Le tableau de bord lit statut.json, sans valeurs copiées manuellement. Les documents réservés par section ou métadonnée sont exclus de cette interface, mais ne deviennent pas privés dans le dépôt public. Les images de la galerie proviennent de 08 — Illustrations. Les liens Obsidian sont résolus si la cible est unique et incluse. Les données JSON autres que statut.json restent hors de cette première version.

## Publication

Dans Settings > Pages, choisir GitHub Actions comme source, puis lancer le workflow Aeden Pages. Les modifications de Aeden et de website-aeden sur main déclenchent une reconstruction. Le site est en lecture seule.
