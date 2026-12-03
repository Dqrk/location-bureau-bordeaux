# -*- coding: utf-8 -*-
"""Photos, illustrations, icônes et carrousels."""
import html, hashlib, os, re
from types import SimpleNamespace
from .config import *

# ---------------------------------------------------------------- visuels
def visuel(titre, variante=0, ratio="4/3", plein=False):
    """Photo du lieu si elle existe, sinon illustration SVG neutre."""
    if titre in PHOTOS:
        cle, alt = PHOTOS[titre]
        if plein: return photo(cle, alt, prioritaire=(cle == "hero"), sizes="(max-width: 1180px) calc(100vw - 40px), 1140px", plein=True)
        if ratio == "16/9": return photo(cle, alt, sizes="(max-width: 620px) calc(100vw - 40px), (max-width: 960px) 45vw, 360px")
        return photo(cle, alt, prioritaire=(cle == "hero"))
    w, h = (800, 600) if ratio == "4/3" else (800, 450)
    fonds = ["#f4f4f4", "#ececec", "#f4f4f4"]
    f = fonds[variante % 3]
    corps = {
        0: f"""<rect x='60' y='120' width='680' height='300' rx='8' fill='#fff' stroke='#111111' stroke-width='3'/>
<rect x='90' y='150' width='180' height='110' rx='6' fill='#111111' opacity='.15'/><rect x='310' y='150' width='180' height='110' rx='6' fill='#111111' opacity='.15'/><rect x='530' y='150' width='180' height='110' rx='6' fill='#111111' opacity='.15'/>
<rect x='90' y='290' width='180' height='110' rx='6' fill='#111111' opacity='.25'/><rect x='310' y='290' width='180' height='110' rx='6' fill='#111111' opacity='.25'/><rect x='530' y='290' width='180' height='110' rx='6' fill='#111111' opacity='.25'/>
<rect x='60' y='440' width='680' height='14' rx='7' fill='#ed1c24'/>""",
        1: f"""<rect x='100' y='90' width='600' height='380' rx='10' fill='#fff' stroke='#111111' stroke-width='3'/>
<ellipse cx='400' cy='280' rx='210' ry='110' fill='#111111' opacity='.15'/>
<circle cx='400' cy='150' r='22' fill='#ed1c24'/><circle cx='230' cy='230' r='22' fill='#111111' opacity='.7'/><circle cx='570' cy='230' r='22' fill='#111111' opacity='.7'/><circle cx='230' cy='340' r='22' fill='#111111' opacity='.7'/><circle cx='570' cy='340' r='22' fill='#111111' opacity='.7'/><circle cx='400' cy='410' r='22' fill='#111111'/>""",
        2: f"""<rect x='120' y='60' width='560' height='440' rx='10' fill='#fff' stroke='#111111' stroke-width='3'/>
<rect x='160' y='100' width='480' height='70' rx='6' fill='#ed1c24' opacity='.9'/><rect x='160' y='190' width='480' height='70' rx='6' fill='#111111' opacity='.6'/><rect x='160' y='280' width='480' height='70' rx='6' fill='#111111' opacity='.35'/><rect x='160' y='370' width='480' height='70' rx='6' fill='#111111' opacity='.15'/>
<path d='M120 500 L400 300 L680 500' fill='none' stroke='#ed1c24' stroke-width='3' opacity='.2'/>""",
    }[variante % 3]
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' role='img' aria-labelledby='v{hashlib.md5(titre.encode()).hexdigest()[:6]}'>"
            f"<title id='v{hashlib.md5(titre.encode()).hexdigest()[:6]}'>{html.escape(titre)}</title><rect width='{w}' height='{h}' fill='{f}'/>{corps}"
            f"<text x='400' y='{h-40}' text-anchor='middle' font-family='system-ui,sans-serif' font-size='18' fill='#555b6b'>Photo à insérer : {html.escape(titre)}</text></svg>")

PHOTOS = {
 "L'open space lumineux du Chartrons Business Center": ("hero", "Open space lumineux avec grande table partagée, arbre d'intérieur et baies vitrées au Coworking Bordeaux Chartrons"),
 "L'open space de 700 m² au troisième étage": ("openspace", "Postes de travail alignés le long des baies vitrées de l'open space, avec écrans et fauteuils ergonomiques"),
 "Poste de travail équipé dans l'open space": ("bureau", "Postes de travail équipés d'écrans sur bras articulé, face aux fenêtres, avec plantes vertes"),
 "La communauté de coworkers dans l'espace détente": ("coworking", "Espace détente avec fauteuils, canapés et cabine vitrée dans l'open space"),
 "Postes de travail en open space, vue générale": ("vue", "Vue générale de l'open space avec postes de travail, canapés et végétation"),
 "Grande salle de conférence": ("grande-salle", "Grande table de réunion avec deux personnes qui travaillent, dans un espace lumineux"),
 "Salle de réunion de 4 à 6 places": ("salle-1", "Salle de réunion vitrée avec parois jaunes donnant sur l'open space"),
 "Cabine d'appel en solo": ("salle-box", "Cabine vitrée pour les appels, avec une personne qui travaille"),
 "Salle de réunion de 2 à 4 places": ("salle-2", "Salle de réunion vitrée vue depuis l'espace détente"),
 "Salle de réunion en configuration présentation": ("presentation", "Espace de réunion avec cabine vitrée, fauteuils et table ronde"),
 "Façade de l'immeuble rue André Darbon": ("plante", "Poste de travail devant une fenêtre avec arbre d'intérieur au Coworking Bordeaux Chartrons"),
 "Le quartier des Chartrons et les Bassins à flot": ("fenetre", "Baies vitrées de l'open space avec vue sur les toits du quartier des Chartrons"),
 "Coworking ou bureau fermé à Bordeaux : lequel choisir ?": ("postes", "Rangée de postes de travail équipés face aux fenêtres"),
 "S'installer aux Chartrons : le quartier vu par une entreprise": ("fenetre", "Baies vitrées de l'open space avec vue sur les toits du quartier des Chartrons"),
 "Combien coûte un bureau à Bordeaux ? Comprendre les prix": ("cuisine-ilot", "Cuisine équipée avec îlot central dans l'espace détente"),
 "Louer une salle de réunion à Bordeaux : la check-list avant de réserver": ("salle-box", "Cabine de réunion vitrée avec une personne qui travaille"),
 "Domicilier son entreprise à Bordeaux : adresse, bureau ou siège ?": ("lounge", "Salon de l'espace détente avec fauteuils colorés et panneaux acoustiques"),
 "Télétravail et bureau partagé : organiser une équipe hybride à Bordeaux": ("detente", "Espace détente et postes de travail de l'open space, avec canapés"),
}
PHOTO_PREFIX = "assets/img/photos/"
# Photo de fond du hero, par page (les articles prennent la photo associée à leur titre dans PHOTOS)
HERO_PHOTO = {"": "hero", "location-bureaux-bordeaux": "openspace", "coworking-bordeaux-chartrons": "coworking",
              "salles-de-reunion-bordeaux": "salle-1", "services": "cuisine", "tarifs": "bureau",
              "chartrons-business-center": "fenetre", "temoignages": "detente", "faq": "lounge", "guide": "postes",
              "contact": "hero", "merci": "hero", "mentions-legales": "plafond-vert", "politique-de-confidentialite": "plafond-vert",
              "plan-du-site": "plafond-vert"}
# État du rendu en cours : compteur de photos (la première de la page est prioritaire) et préfixe des chemins.
# Remis à zéro explicitement par rendu.rendre() pour chaque mode et chaque page.
ETAT = SimpleNamespace(compteur=0, prefixe=PHOTO_PREFIX)
def photo(cle, alt, prioritaire=False, sizes="(max-width: 860px) 100vw, (max-width: 1220px) 50vw, 570px", plein=False):
    ETAT.compteur += 1
    if ETAT.compteur == 1: prioritaire = True
    p = ETAT.prefixe + cle
    attrs = 'fetchpriority="high" decoding="async"' if prioritaire else 'loading="lazy" decoding="async"'
    img = (f'<img src="{p}-800.webp" srcset="{p}-600.webp 600w, {p}-800.webp 800w, {p}-1000.webp 1000w, {p}-1200.webp 1200w{f", {p}-1600.webp 1600w" if plein else ""}" sizes="{sizes}" '
           f'width="1000" height="667" alt="{html.escape(alt)}" {attrs}>')
    # AVIF d'abord (20 % plus léger à qualité mesurée égale, scripts/generer_photos.py), WebP en repli (PERF-07)
    if plein or not avif(cle):
        return img
    return f'<picture><source type="image/avif" srcset="{p}-600.avif 600w, {p}-800.avif 800w, {p}-1000.avif 1000w, {p}-1200.avif 1200w" sizes="{sizes}">{img}</picture>'

def avif(cle, largeur=1200):
    if os.environ.get("SANS_AVIF"):  # aperçu sur un hébergeur qui ne sert pas l'AVIF
        return False
    return os.path.exists(os.path.join(SRC, "src", "img", "photos", f"{cle}-{largeur}.avif"))

ICONES = {
    "bureau": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><rect x='3' y='4' width='18' height='12' rx='2'/><path d='M3 20h18M8 16v4M16 16v4'/></svg>",
    "cowork": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><circle cx='9' cy='8' r='3'/><circle cx='17' cy='10' r='2.5'/><path d='M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M14 20c0-2.2 1.3-4 3-4s3 1.8 3 4'/></svg>",
    "reunion": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><rect x='3' y='5' width='18' height='11' rx='2'/><path d='M8 21h8M12 16v5'/></svg>",
    "fibre": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0'/><circle cx='12' cy='19.5' r='1'/></svg>",
    "telico": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z'/></svg>",
    "cafe": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M4 8h12v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM16 10h2a2 2 0 0 1 0 4h-2M7 3v2M11 3v2'/></svg>",
    "tram": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><rect x='5' y='3' width='14' height='15' rx='3'/><path d='M5 11h14M8 21l1-3M16 21l-1-3'/><circle cx='9' cy='15' r='1'/><circle cx='15' cy='15' r='1'/></svg>",
    "parking": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><rect x='3' y='3' width='18' height='18' rx='3'/><path d='M9 17V7h4a3 3 0 0 1 0 6H9'/></svg>",
    "pmr": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><circle cx='12' cy='4' r='2'/><path d='M10 8l1 6h5l2 6M9 12a5 5 0 1 0 6 6'/></svg>",
    "impression": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M6 9V3h12v6M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2'/><rect x='6' y='14' width='12' height='7'/></svg>",
    "securite": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z'/><path d='M9 12l2 2 4-4'/></svg>",
    "clim": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M12 2v20M2 12h20M5 5l14 14M19 5L5 19'/></svg>",
    "pin": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><path d='M12 22s7-6.5 7-12a7 7 0 1 0-14 0c0 5.5 7 12 7 12z'/><circle cx='12' cy='10' r='2.5'/></svg>",
    "mail": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><rect x='3' y='5' width='18' height='14' rx='2'/><path d='M3 7l9 6 9-6'/></svg>",
    "horloge": "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' aria-hidden='true'><circle cx='12' cy='12' r='9'/><path d='M12 7v5l3 2'/></svg>",
}
LOGO_SVG = "<svg viewBox='0 0 40 40' aria-hidden='true'><rect width='40' height='40' rx='9' fill='#111111'/><path d='M11 29V11h5v13h8v5zM26 11h4v9l-4 3z' fill='#fff'/></svg>"

# ---------------------------------------------------------------- slider de photos
SLIDERS = {
 "lieu": [
  ("openspace", "Postes de travail alignés le long des baies vitrées de l'open space, avec écrans et fauteuils ergonomiques"),
  ("vue", "Vue générale de l'open space avec postes de travail, canapés et végétation"),
  ("detente", "Espace détente avec canapés, à côté des postes de travail"),
  ("fenetre", "Baies vitrées de l'open space avec vue sur les toits du quartier des Chartrons"),
  ("postes", "Rangée de postes de travail équipés face aux fenêtres"),
  ("cuisine", "Cuisine de l'espace détente avec îlot central et deux personnes qui échangent"),
  ("plafond-vert", "Mur végétal suspendu au plafond de l'open space"),
  ("lounge", "Salon de l'espace détente avec fauteuils et panneaux acoustiques colorés"),
  ("salle-1", "Salle de réunion vitrée aux parois jaunes"),
 ],
}
FLECHE_G = "<svg viewBox='0 0 24 24' width='22' height='22' fill='none' stroke='currentColor' stroke-width='1.8' aria-hidden='true'><path d='M15 5l-7 7 7 7'/></svg>"
FLECHE_D = "<svg viewBox='0 0 24 24' width='22' height='22' fill='none' stroke='currentColor' stroke-width='1.8' aria-hidden='true'><path d='M9 5l7 7-7 7'/></svg>"
def slider_html(cle):
    photos = SLIDERS[cle]; n = len(photos)  # loading="lazy" sur toutes : la piste défile en horizontal, le navigateur charge à l'approche
    PIXEL = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
    def diapo(i, c, alt):
        img = photo(c, alt, sizes="(max-width: 860px) calc(113vw - 45px), 615px")
        if i == 0: return img
        # Diapositives 2 et suivantes : chargées par site.js à l'approche du carrousel, pour ne pas
        # concurrencer la photo du haut de page ; sans JavaScript, la balise noscript prend le relais.
        differe = re.sub(r'\bsrc="', f'src="{PIXEL}" data-src="', img, count=1).replace(' srcset="', ' data-srcset="')
        return differe + f"<noscript>{img}</noscript>"
    slides = "".join(
        f'<figure class="slide" role="group" aria-roledescription="diapositive" aria-label="{i + 1} sur {n}">'
        + diapo(i, c, alt) + "</figure>"
        for i, (c, alt) in enumerate(photos))
    points = "".join(f'<button type="button" aria-label="Photo {i + 1} sur {n}"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(n))
    return (f'<section class="slider" aria-roledescription="carrousel" aria-label="Photos du lieu">'
            f'<div class="slider-piste" tabindex="0" aria-label="Photos du lieu, faire défiler avec les flèches du clavier">{slides}</div>'
            f'<div class="slider-boutons"><button type="button" class="slider-prec" aria-label="Photo précédente" aria-disabled="true">{FLECHE_G}</button>'
            f'<button type="button" class="slider-suiv" aria-label="Photo suivante">{FLECHE_D}</button></div>'
            f'<div class="slider-points">{points}</div><p class="slider-etat visually-hidden" aria-live="polite"></p></section>')
