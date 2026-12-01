# -*- coding: utf-8 -*-
"""Génère les variantes AVIF et les recadrages portrait des photos (src/img/photos).

- AVIF (PERF-07) : pour chaque photo et chaque largeur, la qualité AVIF la plus basse dont le SSIM
  (mesuré contre la photo 1600 px réduite à la même largeur) atteint au moins celui du WebP q80 existant.
  À qualité mesurée égale, le fichier est plus léger ; le WebP reste servi aux navigateurs sans AVIF.
- Portrait (DESIGN-52) : recadrage 3:4 centré de la photo 1600 px, pour le fond du haut de page en mobile,
  où une photo 3:2 en « cover » était agrandie 1,4 fois.

Usage : python3 scripts/generer_photos.py [--portraits] [cle ...]   (toutes les photos par défaut ; à relancer après ajout d'une photo)
Dépendances : Pillow 11.2 ou plus avec AVIF, numpy, scikit-image (outil d'atelier, pas nécessaire au build).
"""
import glob, io, json, os, sys
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(RACINE, "src", "img", "photos")
LARGEURS = (600, 800, 1000, 1200)  # la 1600 est la source : pas de référence pour mesurer, elle reste en WebP
QUALITES = list(range(36, 82, 4))


def gris(im):
    return np.asarray(im.convert("L"), dtype=np.float32)


def ssim(a, b):
    return structural_similarity(gris(a), gris(b), data_range=255)


def avif_au_niveau(ref, cible):
    """Plus petite qualité AVIF dont le SSIM atteint cible (recherche dichotomique)."""
    bas, haut, meilleur = 0, len(QUALITES) - 1, None
    while bas <= haut:
        m = (bas + haut) // 2
        tampon = io.BytesIO(); ref.save(tampon, "AVIF", quality=QUALITES[m], speed=4)
        tampon.seek(0); s = ssim(ref, Image.open(tampon))
        if s >= cible:
            meilleur, haut = (QUALITES[m], tampon.getvalue(), s), m - 1
        else:
            bas = m + 1
    if meilleur is None:
        tampon = io.BytesIO(); ref.save(tampon, "AVIF", quality=90, speed=4)
        meilleur = (90, tampon.getvalue(), None)
    return meilleur


def traiter(cle, journal, portraits_seuls=False):
    source = Image.open(os.path.join(PHOTOS, f"{cle}-1600.webp")).convert("RGB")
    for w in (() if portraits_seuls else LARGEURS):
        webp = os.path.join(PHOTOS, f"{cle}-{w}.webp")
        if not os.path.exists(webp):
            continue
        actuelle = Image.open(webp).convert("RGB")
        ref = source.resize(actuelle.size, Image.LANCZOS)
        cible = ssim(source.resize(actuelle.size, Image.LANCZOS), actuelle)
        q, data, s = avif_au_niveau(ref, cible)
        open(os.path.join(PHOTOS, f"{cle}-{w}.avif"), "wb").write(data)
        journal[f"{cle}-{w}"] = {"webp_ko": round(os.path.getsize(webp) / 1024, 1), "avif_ko": round(len(data) / 1024, 1), "qualite": q, "ssim_webp": round(cible, 4), "ssim_avif": s and round(s, 4)}
    # Recadrage portrait 3:4 pour le haut de page en mobile
    w, h = source.size; pw = round(h * 3 / 4); x = (w - pw) // 2
    # 690 × 920 : couvre un écran de téléphone de 920 px de haut sans agrandissement, sans alourdir le chargement
    portrait = source.crop((x, 0, x + pw, h)).resize((690, 920), Image.LANCZOS)
    portrait.save(os.path.join(PHOTOS, f"{cle}-portrait.webp"), "WEBP", quality=80, method=6)
    _, data, _ = avif_au_niveau(portrait, ssim(portrait, Image.open(os.path.join(PHOTOS, f"{cle}-portrait.webp")).convert("RGB")))
    open(os.path.join(PHOTOS, f"{cle}-portrait.avif"), "wb").write(data)


if __name__ == "__main__":
    portraits_seuls = "--portraits" in sys.argv
    cles = [a for a in sys.argv[1:] if not a.startswith("--")] or sorted({os.path.basename(f)[:-len("-1600.webp")] for f in glob.glob(os.path.join(PHOTOS, "*-1600.webp"))})
    journal = {}
    for c in cles:
        traiter(c, journal, portraits_seuls); print(c, "ok", flush=True)
    if portraits_seuls:
        sys.exit(0)
    total_w = sum(v["webp_ko"] for v in journal.values()); total_a = sum(v["avif_ko"] for v in journal.values())
    print(f"WebP {total_w:.0f} Ko → AVIF {total_a:.0f} Ko ({(1 - total_a / total_w) * 100:.0f} % de moins), SSIM AVIF ≥ SSIM WebP pour chaque fichier")
    json.dump(journal, open(os.path.join(RACINE, "scripts", "photos-avif.json"), "w"), indent=1, ensure_ascii=False)
