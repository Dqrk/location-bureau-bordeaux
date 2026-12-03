# -*- coding: utf-8 -*-
"""Rendu des pages, fichiers annexes (sitemap, robots, llms.txt, .htaccess, 404) et garde-fous."""
import os, re, json, shutil, html, sys, hashlib, base64
from .config import *
from .medias import *
from .medias import ETAT
from .contenu.pages import PAGES, ARTICLES, jsonld_org
from .contenu.donnees import FAQ, TEMOIGNAGES, LOGOS

# Script commun, en ligne en bas de page (un seul fichier, pas de requête en plus)
SCRIPT_TETE = 'document.documentElement.classList.add("js")'
STYLE_NOSCRIPT = ".is-preload .heros h1::before,.is-preload .heros h1::after,.is-preload .bandeau h1::before,.is-preload .bandeau h1::after{width:100%}.slide img[data-src]{display:none}"
def empreinte(t): return base64.b64encode(hashlib.sha256(t.encode()).digest()).decode()
SCRIPT = open(os.path.join(SRC, "src", "js", "site.js"), encoding="utf-8").read().strip()

# ---------------------------------------------------------------- garde-fous
JETONS = re.compile(r"\{(?:u|v|faq|photo|temoignages|slider):[^}]*\}|\{(?:logos|articles|plan|plan_acces|promesse|fiche_google|horaires|cta|cta_interne|formto|tel|tel_intl|email|nom|adresse|cp|ville|date_fr)\}")
def controler(dist):
    """Arrête le build si une page contient un jeton non remplacé, un « [à compléter] », un lien interne vers une page absente
    ou une balise title / description hors des longueurs utiles."""
    import glob
    erreurs = []
    for f in sorted(glob.glob(os.path.join(dist, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(f, dist); doc = open(f, encoding="utf-8").read()
        for m in JETONS.finditer(doc): erreurs.append(f"{rel} : jeton non remplacé {m.group(0)}")
        if "[à compléter]" in doc: erreurs.append(f"{rel} : champ « [à compléter] »")
        if rel != "404.html":
            t = html.unescape(re.search(r"<title>(.*?)</title>", doc).group(1)); d = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', doc).group(1))
            if len(t) > 60: erreurs.append(f"{rel} : title de {len(t)} caractères (> 60)")
            if len(d) > 155: erreurs.append(f"{rel} : description de {len(d)} caractères (> 155)")
        for href in re.findall(r'href="(/[^"#?]*)', doc):
            if href.startswith("/assets/") or href == "/favicon.ico": cible = os.path.join(dist, href.lstrip("/"))
            else: cible = os.path.join(dist, href.strip("/"), "index.html") if href != "/" else os.path.join(dist, "index.html")
            if not os.path.exists(cible): erreurs.append(f"{rel} : lien interne cassé {href}")
    if erreurs:
        print("\n".join("ERREUR " + e for e in erreurs)); sys.exit(1)

# ---------------------------------------------------------------- finitions du HTML
BALISES_SVG = r"svg|path|rect|circle|ellipse|line|polyline|polygon|g|text|title|defs|clipPath"
def typographie(texte):
    """Espaces insécables à la française dans un nœud de texte."""
    texte = re.sub(r" ([?!;»])", "\u202f\\1", texte)
    texte = texte.replace(" :", "\u00a0:")
    texte = texte.replace("« ", "«\u202f")
    texte = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u202f", texte)  # 1 234 567 : chaque groupe de trois chiffres
    texte = re.sub(r"(\d) (€|%|m²|min\b|h\b|HT\b|places\b|personnes\b|postes?\b)", "\\1\u00a0\\2", texte)
    return texte
def finitions(doc):
    # Attributs des icônes SVG entre guillemets doubles, comme le reste du document
    doc = re.sub(r"<(?:%s)\b[^>]*>" % BALISES_SVG, lambda m: re.sub(r"='([^']*)'", r'="\1"', m.group(0)), doc)
    # Liens vers un nouvel onglet : prévenir les lecteurs d'écran
    doc = re.sub(r'(<a [^>]*target="_blank"[^>]*>)(.*?)(</a>)', lambda m: m.group(0) if "nouvel onglet" in m.group(2) else m.group(1) + m.group(2) + '<span class="visually-hidden"> (nouvel onglet)</span>' + m.group(3), doc, flags=re.S)
    # Tableaux : défilement horizontal sur petit écran plutôt que des cellules empilées (garde la sémantique)
    # Le conteneur défilant est atteignable au clavier et nommé d'après la légende du tableau (WCAG 2.1.1)
    def envelopper(m):
        cap = re.search(r"<caption[^>]*>(.*?)</caption>", m.group(0), re.S)
        nom = html.escape(re.sub(r"<[^>]+>", "", cap.group(1)).strip(), quote=True) if cap else "Tableau"
        return f'<section class="table-scroll" tabindex="0" aria-label="{nom}">' + m.group(0) + "</section>"
    doc = re.sub(r"<table\b.*?</table>", envelopper, doc, flags=re.S)
    # Typographie : uniquement dans les nœuds de texte, hors script, style et données structurées
    morceaux = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", doc, flags=re.S)
    return "".join(m if (i % 2) else typographie(m) for i, m in enumerate(morceaux))

# ---------------------------------------------------------------- rendu
def faq_html(cle):
    items = [f for f in FAQ if cle in f[0].split()]
    if cle in ("accueil", "bureaux", "coworking"): items = items[:4]
    out = []
    for i, (_, q, r) in enumerate(items):
        out.append(f'<div class="faq-item"><h3><button type="button" aria-expanded="true" aria-controls="faq-{cle}-{i}">{q}</button></h3><div class="reponse" id="faq-{cle}-{i}"><p>{r}</p></div></div>')
    return "".join(out), items

def temoignage(t, classe=""):
    nom, soc, txt = t
    ini = "".join(x[0] for x in nom.split()[:2])
    return f'<figure class="temoignage{classe}"><blockquote><p>{txt}</p></blockquote><figcaption><span class="avatar" aria-hidden="true">{ini}</span><span><strong>{nom}</strong><span>{soc}</span></span></figcaption></figure>'
def temoignage_phare():
    return temoignage(TEMOIGNAGES[1], " temoignage-phare")
def temoignages_html(n):
    out = []
    for nom, soc, txt in TEMOIGNAGES[:n]:
        ini = "".join(p[0] for p in nom.split()[:2])
        out.append(f'<figure class="temoignage"><blockquote><p>{txt}</p></blockquote><figcaption><span class="avatar" aria-hidden="true">{ini}</span><span><strong>{nom}</strong><span>{soc}</span></span></figcaption></figure>')
    return "".join(out)

def date_fr(iso):
    y, m, d = iso.split("-")
    mois = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"][int(m)-1]
    return f"{int(d)} {mois} {y}"

class Dates:
    """Date de dernière modification par page (sitemap lastmod, dateModified des articles), tenue dans
    generateur/dates.json : une page ne change de date que si son contenu change (SEO-07).
    Le fichier est mis à jour par le build de prod ; il se commite avec le contenu."""
    FICHIER = os.path.join(SRC, "generateur", "dates.json")
    def __init__(self, mode):
        self.mode = mode
        self.etat = json.load(open(self.FICHIER, encoding="utf-8")) if os.path.exists(self.FICHIER) else {}
    def date(self, slug, empreinte, base):
        connu = self.etat.get(slug or "accueil")
        if connu and connu["empreinte"] == empreinte:
            return max(connu["date"], base)
        nouvelle = max(base, __import__("datetime").date.today().isoformat()) if connu else base
        if self.mode == "prod":
            self.etat[slug or "accueil"] = {"empreinte": empreinte, "date": nouvelle}
        return nouvelle
    def enregistrer(self):
        if self.mode == "prod":
            json.dump(self.etat, open(self.FICHIER, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)

# Plan d'accès à pastilles : un seul dessin des accès, sur les pages Lieu et Contact (DESIGN-18)
PLAN_ACCES = ('<ul class="plan-acces" aria-label="Comment venir">'
    f'<li class="ici"><span class="pastille" aria-hidden="true"></span><span><strong>{ADRESSE}</strong>quartier des Chartrons, proche de tous commerces</span></li>'
    '<li><span class="pastille" aria-hidden="true">B</span><span><strong>Tram B, arrêt Chartrons</strong>à quelques minutes à pied</span></li>'
    '<li><span class="pastille" aria-hidden="true">C</span><span><strong>Tram C, arrêt Camille Godard</strong>à quelques minutes à pied ; une vingtaine de minutes depuis la gare Saint-Jean</span></li>'
    '<li><span class="pastille pastille-carree" aria-hidden="true">Bus</span><span><strong>Bus 4 et 15, arrêt Picard</strong>à proximité</span></li>'
    '<li><span class="pastille pastille-carree" aria-hidden="true">P</span><span><strong>Parking couvert</strong>dans l\'immeuble, sur abonnement</span></li></ul>')

def rendre(mode):
    """mode = 'preview' (liens relatifs slug.html) ou 'prod' (liens /slug/)."""
    dist = os.path.join(SRC, "dist", mode)
    if os.path.exists(dist): shutil.rmtree(dist)
    os.makedirs(os.path.join(dist, "assets"))
    # Les sources CSS sont découpées par rôle dans src/css/ et concaténées en une seule feuille (une seule requête)
    shutil.copytree(os.path.join(SRC, "src", "img"), os.path.join(dist, "assets", "img"))
    css_dir = os.path.join(SRC, "src", "css")
    css = "\n".join(open(os.path.join(css_dir, f), encoding="utf-8").read() for f in sorted(os.listdir(css_dir)) if f.endswith(".css"))
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S); css = re.sub(r"\n\s*\n", "\n", css)
    if mode == "preview": css = css.replace('url("/assets/fonts/', 'url("fonts/')
    cles_hero = sorted(set(HERO_PHOTO.values()) | {PHOTOS[a["h1"]][0] for a in ARTICLES if a["h1"] in PHOTOS} | {"openspace", "lounge"})
    # Haut de page : photo 1600 en grand écran ; en mobile, recadrage portrait (DESIGN-52), en AVIF quand le navigateur le lit
    portrait = {c: os.path.exists(os.path.join(SRC, "src", "img", "photos", f"{c}-portrait.webp")) for c in cles_hero}
    css += "\n" + "\n".join(f".hero-{c}{{--hero-img:url(img/photos/{c}-1600.webp);--hero-img-m:url(img/photos/{c}-{'portrait' if portrait[c] else '1000'}.webp)}}" for c in cles_hero)
    css += "\n@supports (background-image:image-set(url(\"x.avif\") type(\"image/avif\"))){" + "".join(
        f'.hero-{c}{{--hero-img-m:image-set(url(img/photos/{c}-portrait.avif) type("image/avif"),url(img/photos/{c}-portrait.webp) type("image/webp"))}}' for c in cles_hero if avif(c, "portrait")) + "}"
    CSS_NOM = "style." + hashlib.md5(css.encode()).hexdigest()[:8] + ".css"
    JS_NOM = "site." + hashlib.md5(SCRIPT.encode()).hexdigest()[:8] + ".js"
    open(os.path.join(dist, "assets", JS_NOM), "w", encoding="utf-8").write(SCRIPT + "\n")
    open(os.path.join(dist, "assets", CSS_NOM), "w", encoding="utf-8").write(css)
    shutil.copytree(os.path.join(SRC, "src", "fonts"), os.path.join(dist, "assets", "fonts"))

    CSP = csp([empreinte(SCRIPT_TETE)], [empreinte(STYLE_NOSCRIPT)])
    if mode == "prod":
        # Configuration Netlify de la préprod, générée depuis la même source que le .htaccess (en-têtes, CSP, redirections)
        netlify = os.path.join(SRC, "dist", "netlify"); os.makedirs(netlify, exist_ok=True)
        open(os.path.join(netlify, "_headers"), "w", encoding="utf-8").write(
            "/*\n  X-Robots-Tag: noindex, nofollow\n" + "".join(f"  {k}: {v}\n" for k, v in ENTETES) + f"  Content-Security-Policy: {CSP}\n"
            "/assets/*.css\n  Cache-Control: public, max-age=31536000, immutable\n/assets/*.js\n  Cache-Control: public, max-age=31536000, immutable\n"
            "/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/assets/img/*\n  Cache-Control: public, max-age=604800\n")
        open(os.path.join(netlify, "_redirects"), "w", encoding="utf-8").write(
            "".join(f"/{motif.replace('/?.*', '/*').replace('/?', '').replace('.*', '*').replace('[0-9]+', ':n').replace(chr(92), '')}  {cible}  301\n" for motif, cible in REDIRECTIONS))
    def u(slug):
        if mode == "preview": return (slug + ".html") if slug else "index.html"
        return "/" + (slug + "/" if slug else "")
    def abs_url(p): return DOMAINE + "/" + p
    A = "assets/" if mode == "preview" else "/assets/"
    ETAT.prefixe = A + "img/photos/"
    ETAT.compteur = 1  # les cartes d'articles, construites une fois pour toutes les pages, ne sont jamais prioritaires
    def canon(slug): return DOMAINE + "/" + (slug + "/" if slug else "")

    toutes = PAGES + [dict(a, nav=None, est_article=True) for a in ARTICLES]
    nav_pages = [p for p in PAGES if p.get("nav")]

    PRINCIPAL = [("location-bureaux-bordeaux", "Bureaux"), ("coworking-bordeaux-chartrons", "Coworking"), ("salles-de-reunion-bordeaux", "Salles de réunion"), ("tarifs", "Tarifs"), ("chartrons-business-center", "Le lieu")]
    SECONDAIRE = [("services", "Services inclus"), ("temoignages", "Témoignages"), ("faq", "FAQ"), ("guide", "Guide"), ("contact", "Contact")]
    def nav_html(cur):
        li = []
        for sl, lab in PRINCIPAL:
            cur_attr = ' aria-current="page"' if sl == cur else ""
            li.append(f'<li><a href="{u(sl)}"{cur_attr}>{lab}</a></li>')
        sec = "".join(f'<li><a href="{u(sl)}"{" aria-current=\"page\"" if sl == cur else ""}>{lab}</a></li>' for sl, lab in SECONDAIRE)
        return "".join(li) + f'<li class="nav-secondaire"><ul>{sec}</ul></li><li class="nav-mobile-cta"><a class="tel-cta" href="tel:{TEL_INTL}">{ICONES["telico"]}<span>{TEL}</span></a><a class="btn" href="{'#formulaire' if cur == 'contact' else u("contact") + '?besoin=visite'}">Demander une visite</a></li>'

    def fil(p):
        items = [("Accueil", u(""))]
        if p.get("est_article"): items.append(("Guide", u("guide")))
        items.append((p.get("nav") or re.split(r" : |(?<=\?) ", p["h1"])[0], None))  # libellé court : le fil tient sur une ligne en mobile
        lis = []
        for i, (lab, href) in enumerate(items):
            lis.append(f'<li><a href="{href}">{lab}</a></li>' if href else f'<li><span aria-current="page">{lab}</span></li>')
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i+1, "name": lab, "item": canon(p["slug"]) if href is None else (canon("") if lab == "Accueil" else canon("guide"))} for i, (lab, href) in enumerate(items)]}
        return f'<nav class="fil" aria-label="Fil d\'Ariane"><ol>{"".join(lis)}</ol></nav>', ld

    plan_html = "<ul>" + "".join(f'<li><a href="{u(p["slug"])}">{p["h1"]}</a></li>' for p in PAGES if not p.get("noindex")) + "</ul><h2>Guide</h2><ul>" + "".join(f'<li><a href="{u(a["slug"])}">{a["h1"]}</a></li>' for a in ARTICLES) + "</ul>"
    def carte_article(a):
        cle, alt = PHOTOS.get(a["h1"], ("openspace", ""))
        img = photo(cle, alt, sizes="(max-width: 620px) calc(100vw - 40px), (max-width: 960px) 45vw, 360px")
        return (f'<article class="carte carte-photo"><div class="carte-visuel">{img}</div><span class="meta-carte"><time datetime="{a["date"]}">{date_fr(a["date"])}</time> · {a["temps"]} de lecture</span>'
                f'<h3><a class="carte-lien" href="{u(a["slug"])}">{a["h1"]}</a></h3><p>{a["description"]}</p><span class="lien" aria-hidden="true">Lire l\'article</span></article>')
    articles_html = "".join(carte_article(a) for a in ARTICLES)
    cta_html = f'<section class="section"><div class="conteneur"><div class="cta"><div><h2>Venir voir l\'open space</h2><p>La visite dure 30 minutes, du lundi au vendredi, sur rendez-vous. {PROMESSE}</p></div><p class="actions-visite"><a class="btn" href="{u("contact")}?besoin=visite">Demander une visite</a><span>ou <a href="tel:{TEL_INTL}">{TEL}</a></span></p></div></div></section>'

    cta_interne = cta_html.replace('<section class="section"><div class="conteneur">', '', 1).replace('</div></section>', '', 1)
    sitemap = []
    dates = Dates(mode)
    for p in toutes:
        slug = p["slug"]; corps = p["corps"]; ETAT.compteur = 1
        cta_page = cta_html
        if p.get("cta"):  # appel propre à la page (ex. salles de réunion pour les non-résidents)
            titre, texte, libelle, besoin = p["cta"]
            cta_page = (f'<section class="section"><div class="conteneur"><div class="cta"><div><h2>{titre}</h2><p>{texte} {PROMESSE}</p></div>'
                        f'<p class="actions-visite"><a class="btn" href="{u("contact")}?besoin={besoin}">{libelle}</a><span>ou <a href="tel:{TEL_INTL}">{TEL}</a></span></p></div></div></section>')
        faq_items = []
        # substitutions
        def sub_u(m): return u(m.group(1))
        corps = re.sub(r"\{u:([a-z0-9-]*)\}", sub_u, corps)
        def sub_v(m): return visuel(m.group(1), int(m.group(2)), plein=bool(m.group(3)))
        corps = re.sub(r"\{v:([^:}]+):(\d)(:plein)?\}", sub_v, corps)
        def sub_faq(m):
            h, items = faq_html(m.group(1)); faq_items.extend(items); return h
        corps = re.sub(r'<div class="en-tete-section(?: centre)?"><span class="etiquette">Questions fréquentes</span><h2>(.*?)</h2></div>\s*<div class="faq">(\{faq:[a-z]+\})</div>',
                       lambda m: f'<div class="faq-bloc"><div class="faq-intro"><h2>{m.group(1)}</h2><p>Une autre question ? Appelez le <a href="tel:{TEL_INTL}">{TEL}</a> ou consultez <a href="{{u:faq}}">toutes les questions</a>.</p></div><div class="faq">{m.group(2)}</div></div>', corps)
        corps = re.sub(r"\{u:([a-z0-9-]*)\}", sub_u, corps)
        corps = re.sub(r"\{faq:([a-z]+)\}", sub_faq, corps)
        corps = re.sub(r"\{photo:([a-z0-9-]+):([^}]+)\}", lambda m: photo(m.group(1), m.group(2), sizes="(max-width: 620px) 100vw, (max-width: 960px) 50vw, 370px"), corps)
        corps = corps.replace("{temoignages_page}", temoignage_phare() + '<div class="grille grille-3">' + "".join(temoignage(t) for i, t in enumerate(TEMOIGNAGES) if i != 1) + "</div>")
        corps = re.sub(r"\{temoignages:(\d)\}", lambda m: temoignages_html(int(m.group(1))), corps)
        corps = re.sub(r"\{slider:([a-z]+)\}", lambda m: slider_html(m.group(1)), corps)
        corps = corps.replace("{logos}", "".join(f"<li>{l}</li>" for l in LOGOS))
        corps = corps.replace("{articles}", articles_html).replace("{plan}", plan_html).replace("{cta}", cta_page).replace("{cta_interne}", cta_interne)
        for k, v in ICONES.items(): corps = corps.replace("{" + k + "}", v).replace("{" + k + "_ico}", v)
        corps = corps.replace("{formto}", FORMTO_ENDPOINT).replace("{promesse}", PROMESSE).replace("{fiche_google}", FICHE_GOOGLE).replace("{horaires}", HORAIRES).replace("{plan_acces}", PLAN_ACCES).replace("{tel}", TEL).replace("{tel_intl}", TEL_INTL).replace("{email}", EMAIL).replace("{nom}", NOM).replace("{adresse}", ADRESSE).replace("{cp}", CP).replace("{ville}", VILLE).replace("{date_fr}", date_fr(DATE_MAJ))

        # Empreinte du contenu propre à la page (hors chemins d'images) : sert aux dates de modification
        empreinte_contenu = hashlib.sha256((p["h1"] + (p.get("chapo") or "") + re.sub(r'(?:/)?assets/[^"\s]*', "", corps)).encode()).hexdigest()[:16]
        date_modif = dates.date(slug, empreinte_contenu, p.get("maj", p.get("date", DATE_MAJ)))
        fil_html, fil_ld = fil(p)
        cle_hero = HERO_PHOTO.get(slug) or (PHOTOS[p["h1"]][0] if p["h1"] in PHOTOS else "openspace")
        img_hero = f"{A}img/photos/{cle_hero}"
        style_hero = f' hero-{cle_hero}'
        preload_hero = ((f'<link rel="preload" as="image" href="{img_hero}-portrait.avif" type="image/avif" media="(max-width: 860px)" fetchpriority="high">' if avif(cle_hero, "portrait")
                         else f'<link rel="preload" as="image" href="{img_hero}-1000.webp" media="(max-width: 860px)" fetchpriority="high">')
                        + f'<link rel="preload" as="image" href="{img_hero}-1600.webp" media="(min-width: 861px)" fetchpriority="high">')
        og_image = abs_url(f"assets/img/og/{cle_hero}.jpg")
        og_alt = next((alt for cle, alt in PHOTOS.values() if cle == cle_hero), "Open space du " + NOM)
        ld = [jsonld_org(abs_url), {"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAINE + "/#site", "url": DOMAINE + "/", "name": NOM, "inLanguage": "fr-FR", "alternateName": "Chartrons Business Center", "publisher": {"@id": DOMAINE + "/#organisation"}}] if slug == "" else [fil_ld]
        if faq_items and slug == "faq":
            ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for _, q, r in faq_items]})
        if p.get("est_article"):
            ld.append({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "description": p["description"], "datePublished": p["date"], "dateModified": date_modif, "image": og_image, "inLanguage": "fr-FR", "mainEntityOfPage": canon(slug), "author": {"@type": "Organization", "name": NOM, "@id": DOMAINE + "/#organisation"}, "publisher": {"@type": "Organization", "name": NOM, "@id": DOMAINE + "/#organisation", "logo": DOMAINE + "/assets/img/logo.png"}})
        if slug in ("location-bureaux-bordeaux", "coworking-bordeaux-chartrons", "salles-de-reunion-bordeaux"):
            nom_service = {"location-bureaux-bordeaux": "Location de bureaux équipés", "coworking-bordeaux-chartrons": "Coworking", "salles-de-reunion-bordeaux": "Location de salles de réunion"}[slug]
            ld.append({"@context": "https://schema.org", "@type": "Service", "name": nom_service, "serviceType": nom_service, "provider": {"@type": "CoworkingSpace", "name": NOM, "@id": DOMAINE + "/#organisation"}, "areaServed": {"@type": "City", "name": "Bordeaux"}, "url": canon(slug), "description": p["description"], "offers": jsonld_org(abs_url)["makesOffer"][:2] if slug != "salles-de-reunion-bordeaux" else {"@type": "Offer", "name": "Salles de réunion de 2 à 10 personnes et cabines d'appel", "description": "Incluses pour les résidents, réservation en ligne ; sur devis pour les entreprises extérieures"}})
        ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<\\/")}</script>' for x in ld)

        if slug == "":
            entete_page = f"""
<section class="heros{style_hero}"><div class="conteneur">
  <h1>{p["h1"]}</h1><p class="intro">{p["chapo"]}</p>
  <div class="btn-groupe"><a class="btn" href="{u("contact")}?besoin=visite">Demander une visite</a><a class="btn btn-secondaire" href="{u("tarifs")}">Voir les tarifs</a></div>
  <ul class="points-cles"><li><strong>700 m²</strong><span>d'open space</span></li><li><strong>350 € HT</strong><span>par mois, 1er poste</span></li><li><strong>6 salles</strong><span>et 3 cabines d'appel</span></li><li><strong>Tram B et C</strong><span>à quelques minutes</span></li></ul>
</div><a class="suite" href="#suite" aria-label="Aller à la suite de la page"></a></section><div id="suite"></div>"""
        elif p.get("est_article"):
            entete_page = f"""<header class="bandeau{style_hero}"><div class="conteneur">{fil_html}<h1>{p["h1"]}</h1><p class="intro">{p["chapo"]}</p><p class="meta">Publié le <time datetime="{p["date"]}">{date_fr(p["date"])}</time> · {p["temps"]} de lecture · par l'équipe du {NOM}</p></div></header>"""
            cle_a, alt_a = PHOTOS.get(p["h1"], ("openspace", "Open space du " + NOM))
            img_article = '<figure class="photo-article">' + photo(cle_a, alt_a, sizes="(max-width: 960px) calc(100vw - 40px), 768px") + '</figure>'
            autres = "".join('<li><a href="%s">%s<span>%s de lecture</span></a></li>' % (u(a["slug"]), a["h1"], a["temps"]) for a in ARTICLES if a["slug"] != slug)
            corps = f'<section class="section"><div class="conteneur mise-en-page"><article class="prose">{img_article}{corps}</article><aside class="aside" aria-label="Pour aller plus loin"><div class="aside-bloc"><h2 class="aside-titre">Nos espaces</h2><ul class="aside-liens"><li><a href="{u("location-bureaux-bordeaux")}">Bureaux équipés<span>dès 350 € HT par mois</span></a></li><li><a href="{u("coworking-bordeaux-chartrons")}">Coworking<span>indépendants et petites équipes</span></a></li><li><a href="{u("salles-de-reunion-bordeaux")}">Salles de réunion<span>six salles et trois cabines, en ligne</span></a></li><li><a href="{u("tarifs")}">Tarifs<span>tout compris, sans frais de dossier</span></a></li></ul></div><div class="aside-bloc"><h2 class="aside-titre">Autres articles</h2><ol class="aside-articles">{autres}</ol><a class="lien-fleche" href="{u("guide")}">Tout le guide</a></div><div class="aside-visite"><p>Envie de voir l\'open space&nbsp;?</p><a class="btn" href="{u("contact")}?besoin=visite">Demander une visite</a></div></aside></div></section>{cta_page}'
        else:
            chapo = f'<p class="intro">{p["chapo"]}</p>' if p["chapo"] else ""
            actions = "".join(f'<a class="btn{" btn-secondaire" if i else ""}" href="{u("contact") + "?besoin=" + b if b else u(c)}">{lab}</a>' for i, (lab, b, c) in enumerate(p.get("actions", [])))
            actions = f'<div class="btn-groupe btn-centre">{actions}</div>' if actions else ""
            compact = " compact" if p.get("compact") else ""
            entete_page = f"""<header class="bandeau{compact}{style_hero}"><div class="conteneur">{fil_html}<h1>{p["h1"]}</h1>{chapo}{actions}</div></header>"""

        doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>{SCRIPT_TETE}</script>
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["description"])}">
{"" if p.get("noindex") else f'<link rel="canonical" href="{canon(slug)}">'}
<meta name="robots" content="{"noindex, follow" if p.get("noindex") else "index, follow, max-image-preview:large, max-snippet:-1"}">
<meta property="og:type" content="{'article' if p.get('est_article') else 'website'}">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="{NOM}">
<meta property="og:title" content="{html.escape(p["title"])}">
<meta property="og:description" content="{html.escape(p["description"])}">
<meta property="og:url" content="{canon(slug)}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#111111">
<link rel="icon" href="{'' if mode=='preview' else '/'}favicon.ico" sizes="48x48">
<link rel="icon" href="{A}icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{A}apple-touch-icon.png">
<link rel="preload" href="{A}fonts/fraunces-latin-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/instrument-sans-latin-400-700.woff2" as="font" type="font/woff2" crossorigin>
{preload_hero}
<noscript><style>{STYLE_NOSCRIPT}</style></noscript>
<link rel="stylesheet" href="{A}{CSS_NOM}">
{ld_html}
</head>
<body class="is-preload">
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="entete"><div class="conteneur">
  <a class="logo" href="{u("")}"><img class="logo-img" src="{A}img/logo.webp" width="200" height="64" alt="Coworking Bordeaux Chartrons, location de bureaux"></a>
  <div class="entete-actions">
    <a class="tel-cta" href="tel:{TEL_INTL}">{ICONES["telico"]}<span><small>Appelez&#8209;nous</small>{TEL}</span></a>
    <a class="btn btn-cta" href="{'#formulaire' if slug == 'contact' else u("contact") + '?besoin=visite'}">Demander une visite</a>
    <a class="tel-mobile" href="tel:{TEL_INTL}" aria-label="Appeler le {TEL}">{ICONES["telico"]}</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu-principal"><span class="burger" aria-hidden="true"></span>Menu</button>
  </div>
  <nav class="nav" id="menu-principal" aria-label="Navigation principale"><ul>{nav_html(slug)}</ul></nav>
</div></header>
<main id="contenu">
{entete_page}
{corps}
</main>
<footer class="pied"><div class="conteneur">
  <div class="pied-haut">
    <section class="trouver" aria-labelledby="pied-trouver">
      <p class="pied-titre" id="pied-trouver">Nous trouver</p>
      <address><span class="lieu">{NOM}</span>{ADRESSE}<br>{CP} {VILLE}, quartier des Chartrons</address>
      <dl>
        <dt>Téléphone</dt><dd><a href="tel:{TEL_INTL}">{TEL}</a></dd>
        <dt>E-mail</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
        <dt>Accueil</dt><dd>{HORAIRES}</dd>
        <dt>Visites</dt><dd>sur rendez-vous</dd>
      </dl>
      <p class="liens"><a href="https://www.google.com/maps/dir/?api=1&amp;destination=9+rue+Andr%C3%A9+Darbon+33300+Bordeaux" target="_blank" rel="noopener">Itinéraire sur Google Maps</a><a href="{FICHE_GOOGLE}" target="_blank" rel="noopener">Avis sur Google</a><a href="{u("chartrons-business-center")}#acces">Accès en tram, bus et voiture</a></p>
    </section>
    <nav class="pied-nav" aria-label="Pied de page">
    <div><p class="titre-pied">Nos espaces</p><ul><li><a href="{u("location-bureaux-bordeaux")}">Bureaux équipés</a></li><li><a href="{u("coworking-bordeaux-chartrons")}">Coworking</a></li><li><a href="{u("salles-de-reunion-bordeaux")}">Salles de réunion</a></li><li><a href="{u("tarifs")}">Tarifs</a></li></ul></div>
    <div><p class="titre-pied">Le centre</p><ul><li><a href="{u("chartrons-business-center")}">Le lieu</a></li><li><a href="{u("services")}">Services inclus</a></li><li><a href="{u("temoignages")}">Témoignages</a></li><li><a href="{u("faq")}">Questions fréquentes</a></li></ul></div>
    <div><p class="titre-pied">Informations</p><ul><li><a href="{u("contact")}">Contact et visite</a></li><li><a href="{u("guide")}">Le guide</a></li><li><a href="{u("plan-du-site")}">Plan du site</a></li></ul></div>
  </nav>
  </div>
  <div class="pied-bas"><p>© {DATE_MAJ[:4]} {NOM}, un espace <a href="https://www.shared-values.fr/" rel="noopener">Shared Values</a>.</p><ul><li><a href="{u("mentions-legales")}">Mentions légales</a></li><li><a href="{u("politique-de-confidentialite")}">Confidentialité</a></li></ul></div>
</div></footer>
<div class="barre-mobile" hidden><a class="tel-barre" href="tel:{TEL_INTL}">{ICONES["telico"]}Appeler</a><a class="btn" href="{'#formulaire' if slug == 'contact' else u("contact") + '?besoin=visite'}">Demander une visite</a></div>
<script src="{A}{JS_NOM}"></script>
</body>
</html>
"""
        doc = finitions(doc)
        if slug == "404":  # servie par le serveur à n'importe quelle adresse : liens absolus en prod
            chemin = os.path.join(dist, "404.html")
        elif mode == "preview":
            chemin = os.path.join(dist, (slug or "index") + ".html")
        else:
            d = os.path.join(dist, slug) if slug else dist
            os.makedirs(d, exist_ok=True); chemin = os.path.join(d, "index.html")
        open(chemin, "w", encoding="utf-8").write(doc)
        if p.get("noindex"): continue
        prio = "1.0" if slug == "" else ("0.9" if slug in ("location-bureaux-bordeaux", "coworking-bordeaux-chartrons", "salles-de-reunion-bordeaux", "tarifs") else ("0.3" if slug in ("mentions-legales", "politique-de-confidentialite", "plan-du-site") else "0.7"))
        sitemap.append((canon(slug), prio, date_modif))

    # assets
    from PIL import Image
    shutil.copy(os.path.join(SRC, "src", "favicon", "favicon.ico"), os.path.join(dist, "favicon.ico"))
    for f in ("icon-192.png", "apple-touch-icon.png"): shutil.copy(os.path.join(SRC, "src", "favicon", f), os.path.join(dist, "assets", f))
    # Images de partage 1200 x 630 (JPEG, lu par tous les réseaux), une par photo de hero
    os.makedirs(os.path.join(dist, "assets", "img", "og"), exist_ok=True)
    for c in cles_hero:
        im = Image.open(os.path.join(SRC, "src", "img", "photos", f"{c}-1600.webp")).convert("RGB")
        w, h = im.size; nh = int(w * 630 / 1200); haut = max(0, (h - nh) // 2)
        im.crop((0, haut, w, haut + nh)).resize((1200, 630), Image.LANCZOS).save(os.path.join(dist, "assets", "img", "og", f"{c}.jpg"), quality=82, optimize=True, progressive=True)
    controler(dist)
    dates.enregistrer()

    if mode == "prod":
        open(os.path.join(dist, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{l}</loc><lastmod>{d}</lastmod></url>\n" for l, pr, d in sitemap) + "</urlset>\n")
        open(os.path.join(dist, "robots.txt"), "w", encoding="utf-8").write(f"""# Robots classiques
User-agent: *
Allow: /

# Robots des moteurs de réponse IA : accès autorisé volontairement (visibilité GEO)
User-agent: GPTBot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: ClaudeBot
User-agent: Claude-User
User-agent: Claude-SearchBot
User-agent: anthropic-ai
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: Bingbot
Allow: /

Sitemap: {DOMAINE}/sitemap.xml
""")
        open(os.path.join(dist, "llms.txt"), "w", encoding="utf-8").write(f"""# {NOM}

> Location de bureaux équipés, coworking, flex office à la demande et salles de réunion dans un open space de 700 m² au 9 rue André Darbon, quartier des Chartrons, à Bordeaux (France). Premier poste 350 € HT par mois, postes supplémentaires 300 € HT par mois, parking couvert 130 € HT par mois. Téléphone {TEL}.

## Faits clés
- Adresse : {ADRESSE}, {CP} {VILLE}, quartier des Chartrons, proche de tous commerces.
- Espace : open space de 700 m² au dernier étage d'un immeuble d'architecte, vitré sur toute sa longueur.
- Prix 2026 : premier poste 350 € HT par mois, postes suivants 300 € HT par mois, sans frais de dossier ; TVA de 20 % en sus.
- Inclus : bureau 160 × 80 cm, fauteuil ergonomique, fibre et Wi-Fi, scan vers e-mail, espace détente (café à volonté, panière de fruits), local vélos.
- Salles : six salles de réunion (une grande salle d'une dizaine de places, trois salles de 4 à 6 personnes, deux salles de 2 à 4 personnes) et trois cabines d'appel individuelles, réservables en ligne et incluses pour les résidents.
- Options : parking couvert 130 € HT par mois, téléphonie IP 10 ou 20 € HT par mois, impressions 0,04 € HT (noir) et 0,12 € HT (couleur) la page.
- Flex office : poste en open space à la demi-journée ou à la journée, sans engagement, tarif sur demande.
- Accès : tram B (arrêt Chartrons), tram C (arrêt Camille Godard), bus 4 et 15 (arrêt Picard).
- Visites du lundi au vendredi sur rendez-vous ; contact {TEL}, {EMAIL}.
- Exploitant : Shared Values.

## Pages principales
""" + "".join(f"- [{p['h1']}]({canon(p['slug'])}) : {p['description']}\n" for p in PAGES if p["slug"] not in ("mentions-legales", "politique-de-confidentialite", "plan-du-site") and not p.get("noindex")) + "\n## Guide\n" + "".join(f"- [{a['h1']}]({canon(a['slug'])}) : {a['description']}\n" for a in ARTICLES))
        open(os.path.join(dist, ".htaccess"), "w", encoding="utf-8").write("""# URLs propres, redirections, cache, compression et en-têtes de sécurité (serveur Apache de production)\n# Fichier généré par build.py : ne pas modifier à la main.
Options -Indexes
AddDefaultCharset UTF-8
DirectoryIndex index.html

RewriteEngine On
# Anciennes URL du site WordPress : redirection directe vers la nouvelle page en HTTPS et www (un seul saut)
""" + "".join(f"RewriteRule ^{motif}$ {DOMAINE}{cible} [R=301,L]\n" for motif, cible in REDIRECTIONS) + """RewriteCond %{QUERY_STRING} (^|&)(p|page_id|cat)=[0-9]+ [NC]
RewriteRule ^$ """ + DOMAINE + """/? [R=301,L]
# Forcer HTTPS et le www
RewriteCond %{HTTPS} off [OR]
RewriteCond %{HTTP_HOST} !^www\\. [NC]
RewriteRule ^ https://www.location-bureau-bordeaux.fr%{REQUEST_URI} [L,R=301]
# Pas de doublon en /index.html
RewriteCond %{THE_REQUEST} \\s/+(.*/)?index\\.html[\\s?]
RewriteRule ^(.*/)?index\\.html$ /$1 [R=301,L]
# Ajouter la barre finale aux dossiers
RewriteCond %{REQUEST_FILENAME} -d
RewriteRule ^(.*[^/])$ /$1/ [R=301,L]

ErrorDocument 404 /404.html

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css text/plain text/xml application/xml application/javascript application/json application/ld+json image/svg+xml
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
  ExpiresByType text/javascript "access plus 1 year"
  ExpiresByType image/svg+xml "access plus 1 year"
  # Photos et icônes : noms non versionnés, cache d'une semaine pour qu'un remplacement soit vu
  ExpiresByType image/webp "access plus 1 week"
  ExpiresByType image/avif "access plus 1 week"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType image/jpeg "access plus 1 week"
  ExpiresByType image/png "access plus 1 week"
  ExpiresByType image/x-icon "access plus 1 week"
  ExpiresByType text/html "access plus 1 hour"
</IfModule>
<IfModule mod_headers.c>
""" + "".join(f'  Header always set {k} "{v}"\n' for k, v in ENTETES) + f'  Header always set Content-Security-Policy "{CSP}"\n' + """  Header always set Strict-Transport-Security "max-age=31536000"
  <FilesMatch "\\.(css|js|woff2)$">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </FilesMatch>
</IfModule>
""")
    print(mode, len(toutes), "pages")
