# -*- coding: utf-8 -*-
"""Vérifie un site en ligne : pages du sitemap, redirections, en-têtes, compression et cache.

Sert après chaque mise en production (scripts/deployer_prod.sh l'appelle) et toutes les heures
dans la supervision GitHub Actions (.github/workflows/supervision.yml).

Usage : python3 scripts/verifier_site.py https://www.location-bureau-bordeaux.fr [--rapide]
        --rapide : accueil, contact et en-têtes seulement (supervision)
Code de sortie 1 au premier problème, avec la liste complète des anomalies.
"""
import gzip, re, sys, time, urllib.error, urllib.request

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from generateur.config import REDIRECTIONS  # noqa: E402

AGENT = "Mozilla/5.0 (verification location-bureau-bordeaux)"


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def requete(url, suivre=True, entetes=None):
    ouvreur = urllib.request.build_opener() if suivre else urllib.request.build_opener(SansRedirection)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "gzip", **(entetes or {})})
    debut = time.time()
    try:
        r = ouvreur.open(req, timeout=20)
        corps = r.read()
        return r.status, dict(r.headers), corps, time.time() - debut
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read(), time.time() - debut


def texte(entetes, corps):
    if entetes.get("Content-Encoding") == "gzip":
        corps = gzip.decompress(corps)
    return corps.decode("utf-8", "replace")


def verifier(base, rapide=False):
    base = base.rstrip("/")
    pb = []
    statut, h, corps, duree = requete(base + "/")
    if statut != 200:
        return [f"accueil : statut {statut}"]
    if duree > 3:
        pb.append(f"accueil : réponse en {duree:.1f} s")
    for nom in ("Content-Security-Policy", "Strict-Transport-Security", "X-Content-Type-Options", "Referrer-Policy"):
        if nom not in h:
            pb.append(f"en-tête absent : {nom}")
    if h.get("Content-Encoding") != "gzip":
        pb.append("HTML non compressé (gzip attendu)")
    html = texte(h, corps)
    if 'name="robots" content="noindex' in html and "netlify" not in base:
        pb.append("la prod porte une balise noindex")
    css = re.search(r'href="(/assets/style\.[0-9a-f]+\.css)"', html)
    if css:
        s, hc, _, _ = requete(base + css.group(1))
        if s != 200:
            pb.append(f"CSS : statut {s}")
        elif "immutable" not in hc.get("Cache-Control", "") and "max-age=31536000" not in hc.get("Cache-Control", ""):
            pb.append(f"CSS : cache long absent ({hc.get('Cache-Control')})")
    s, _, _, _ = requete(base + "/contact/")
    if s != 200:
        pb.append(f"/contact/ : statut {s}")
    if rapide:
        return pb

    s, h, corps, _ = requete(base + "/sitemap.xml")
    urls = re.findall(r"<loc>(.*?)</loc>", texte(h, corps)) if s == 200 else []
    if not urls:
        pb.append("sitemap.xml absent ou vide")
    for u in urls:
        u = base + re.sub(r"^https?://[^/]+", "", u)
        s, _, _, _ = requete(u)
        if s != 200:
            pb.append(f"{u} : statut {s}")
    s, _, _, _ = requete(base + "/page-qui-n-existe-pas/")
    if s != 404:
        pb.append(f"page inexistante : statut {s} (404 attendu)")
    for motif, cible in REDIRECTIONS:
        chemin = re.sub(r"/\?.*$|/\?$|\\", "", motif).replace(".*", "x").replace("[0-9]+", "2")
        s, h, _, _ = requete(base + "/" + chemin, suivre=False)
        loc = h.get("Location", "")
        if s != 301 or not loc.endswith(cible):
            pb.append(f"redirection /{chemin} : {s} vers {loc or 'rien'} ({cible} attendu)")
    if base.startswith("https://"):
        s, h, _, _ = requete("http://" + base[8:] + "/", suivre=False)
        if s != 301:
            pb.append(f"http:// ne redirige pas vers https:// (statut {s})")
    return pb


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    anomalies = verifier(sys.argv[1], "--rapide" in sys.argv)
    for a in anomalies:
        print("ANOMALIE", a)
    print(f"{sys.argv[1]} : {'OK' if not anomalies else str(len(anomalies)) + ' anomalie(s)'}")
    sys.exit(1 if anomalies else 0)
