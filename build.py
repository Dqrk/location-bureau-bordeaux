# -*- coding: utf-8 -*-
"""Générateur statique du site location-bureau-bordeaux.fr.
Deux sorties : dist/preview (liens relatifs .html, pour prévisualisation)
et dist/prod (URLs propres /slug/, fichiers slug/index.html, pour l'hébergement).

Le code vit dans generateur/ : config.py (coordonnées), medias.py (photos, icônes, carrousels),
contenu/ (pages, articles, FAQ, témoignages) et rendu.py (gabarit, fichiers annexes, garde-fous)."""
from generateur.rendu import rendre

if __name__ == "__main__":
    rendre("preview"); rendre("prod")
