# -*- coding: utf-8 -*-
"""Tests du générateur : fonctions de finition et contrôle du site construit.

Lancer : python3 -m unittest discover -s tests -v   (après python3 build.py)
"""
import glob, html, json, os, re, sys, tempfile, unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from generateur.rendu import typographie, date_fr, controler, finitions  # noqa: E402
from generateur.contenu.pages import PAGES, ARTICLES  # noqa: E402

PROD = os.path.join(RACINE, "dist", "prod")
NBSP, NNBSP = " ", " "


def pages_prod():
    return sorted(glob.glob(os.path.join(PROD, "**", "*.html"), recursive=True))


class Typographie(unittest.TestCase):
    def test_ponctuation_haute(self):
        self.assertEqual(typographie("Pourquoi ?"), "Pourquoi" + NNBSP + "?")
        self.assertEqual(typographie("Prix : 350 €"), "Prix" + NBSP + ": 350" + NBSP + "€")

    def test_grands_nombres(self):
        self.assertEqual(typographie("1 234 567"), "1" + NNBSP + "234" + NNBSP + "567")
        self.assertEqual(typographie("12 326 px"), "12" + NNBSP + "326 px")

    def test_unites(self):
        self.assertEqual(typographie("700 m²"), "700" + NBSP + "m²")
        self.assertEqual(typographie("6 places"), "6" + NBSP + "places")

    def test_guillemets(self):
        self.assertEqual(typographie("« oui »"), "«" + NNBSP + "oui" + NNBSP + "»")

    def test_date_fr(self):
        self.assertEqual(date_fr("2026-11-04"), "4 novembre 2026")

    def test_finitions_ne_touchent_pas_les_scripts(self):
        doc = '<p>Prix : 3 €</p><script type="application/ld+json">{"a": "b : c"}</script>'
        out = finitions(doc)
        self.assertIn('{"a": "b : c"}', out)
        self.assertIn("Prix" + NBSP + ":", out)

    def test_finitions_nouvel_onglet(self):
        out = finitions('<a href="https://x.fr" target="_blank" rel="noopener">X</a>')
        self.assertIn("(nouvel onglet)", out)


class GardeFous(unittest.TestCase):
    def test_controler_detecte_lien_casse_et_jeton(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
                '<title>T</title><meta name="description" content="D"><a href="/absente/">x</a> {u:tarifs}')
            with self.assertRaises(SystemExit):
                controler(d)


@unittest.skipUnless(os.path.isdir(PROD), "lancer python3 build.py avant")
class SiteConstruit(unittest.TestCase):
    def test_nombre_de_pages(self):
        attendu = len(PAGES) + len(ARTICLES)  # 404 comprise
        self.assertEqual(len(pages_prod()), attendu)

    def test_un_h1_et_un_title_unique_par_page(self):
        titres = {}
        for f in pages_prod():
            doc = open(f, encoding="utf-8").read()
            self.assertEqual(len(re.findall(r"<h1\b", doc)), 1, f)
            t = re.search(r"<title>(.*?)</title>", doc).group(1)
            self.assertNotIn(t, titres, f"title en double : {f} et {titres.get(t)}")
            titres[t] = f

    def test_jsonld_valide(self):
        for f in pages_prod():
            doc = open(f, encoding="utf-8").read()
            for bloc in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
                json.loads(bloc.replace("<\\/", "</"))

    def test_noindex_hors_sitemap(self):
        sitemap = open(os.path.join(PROD, "sitemap.xml"), encoding="utf-8").read()
        for p in PAGES:
            if p.get("noindex"):
                chemin = os.path.join(PROD, "404.html") if p["slug"] == "404" else os.path.join(PROD, p["slug"], "index.html")
                doc = open(chemin, encoding="utf-8").read()
                self.assertIn('content="noindex, follow"', doc)
                self.assertNotIn("/" + p["slug"] + "/<", sitemap)

    def test_pas_de_tiret_cadratin_ni_kaizen(self):
        for f in pages_prod():
            texte = html.unescape(re.sub(r"<script\b.*?</script>|<[^>]+>", " ", open(f, encoding="utf-8").read(), flags=re.S))
            self.assertNotIn("—", texte, f)
            self.assertNotIn("Kaizen", texte, f)

    def test_images_dimensionnees_et_decrites(self):
        for f in pages_prod():
            for img in re.findall(r"<img\b[^>]*>", open(f, encoding="utf-8").read()):
                self.assertRegex(img, r'\balt="', f)
                self.assertRegex(img, r'\bwidth="\d+"', f)

    def test_dates_de_modification(self):
        sitemap = open(os.path.join(PROD, "sitemap.xml"), encoding="utf-8").read()
        for d in re.findall(r"<lastmod>(.*?)</lastmod>", sitemap):
            self.assertRegex(d, r"^20\d\d-\d\d-\d\d$")

    def test_photos_avif_avec_repli_webp(self):
        doc = open(os.path.join(PROD, "index.html"), encoding="utf-8").read()
        for pic in re.findall(r"<picture>.*?</picture>", doc, re.S):
            self.assertIn('type="image/avif"', pic)
            self.assertRegex(pic, r'<img [^>]*\.webp')

    def test_htaccess_redirections(self):
        h = open(os.path.join(PROD, ".htaccess"), encoding="utf-8").read()
        for ancienne in ("coworking", "services-proposes", "le-cadre"):
            self.assertIn("RewriteRule ^%s/?$" % ancienne, h)
        self.assertIn("Content-Security-Policy", h)


if __name__ == "__main__":
    unittest.main()
