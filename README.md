# location-bureau-bordeaux.fr

Refonte du site du Chartrons Business Center (coworking et bureaux, 9 rue André Darbon, Bordeaux).

## Organisation

- `build.py` : point d'entrée. `python3 build.py` régénère `dist/prod` (URL propres, `.htaccess`) et `dist/preview` (liens relatifs). Python 3.12 ou plus et Pillow (`pip install -r requirements.txt`).
- `generateur/` : le générateur.
  - `config.py` : coordonnées, promesse de délai, redirections de l'ancien site, en-têtes de sécurité et CSP (source unique pour la prod et la préprod).
  - `medias.py` : photos (AVIF et WebP), icônes, carrousels.
  - `contenu/pages.py` et `contenu/donnees.py` : textes des pages, articles, FAQ, témoignages.
  - `rendu.py` : gabarit commun, fichiers annexes (sitemap, robots, llms.txt, `.htaccess`, config Netlify) et garde-fous.
  - `dates.json` : date de dernière modification de chaque page, tenue par le build.
- `src/` : CSS (quatre fichiers concaténés), JavaScript, polices, photos.
- `tests/` : tests du générateur (`python3 -m unittest discover -s tests`) et tests navigateur (`node tests/navigateur.js`, après `python3 tests/serveur.py 8772`).
- `scripts/` : préprod (`maj_preprod.py`), mise en production (`deployer_prod.sh`), vérification d'un site en ligne (`verifier_site.py`), photos (`generer_photos.py`).

Le build s'arrête en erreur sur un jeton non remplacé, un « [à compléter] », un lien interne cassé ou un title / une description trop longs.

## Préprod

Push sur `main` : la CI contrôle, Netlify construit et publie (`netlify.toml`). Rien à générer ni à commiter à la main.

## Production

Voir [docs/exploitation.md](docs/exploitation.md) : déploiement avec retour arrière, supervision, demandes de contact, photos.
