# -*- coding: utf-8 -*-
"""Constantes du site : identité, coordonnées, chemins."""
import os, re

DOMAINE = "https://www.location-bureau-bordeaux.fr"
NOM = "Coworking Bordeaux Chartrons"
MARQUE = "Location Bureau Bordeaux"
TEL = "09\u00a072\u00a012\u00a057\u00a078"  # espaces insécables : le numéro ne se coupe jamais
TEL_INTL = "+33972125778"
EMAIL = "contact@shared-values.fr"
# Formulaire de contact : endpoint formto (instance auto-hébergée sur le VPS Kaizen). Le dashboard formto doit rediriger vers /merci/ après envoi.
FORMTO_ENDPOINT = "https://forms.kaizen-agency.fr/f/location-bureau-bordeaux"
ADRESSE = "9 rue André Darbon"
CP = "33300"
VILLE = "Bordeaux"
# Accueil, position et fiche Google (données structurées, pied de page)
HORAIRES = "du lundi au vendredi, de 8 h 30 à 18 h"
GPS = (44.8548305, -0.5677982)
FICHE_GOOGLE = "https://www.google.com/maps/place/?q=place_id:ChIJQTSRC3woVQ0RQzSFg8G_82o"

# Une seule promesse de délai, reprise partout (UX-07)
PROMESSE = "Réponse dans la journée ouvrée, par téléphone ou par e-mail."
DATE_MAJ = "2026-12-01"

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Anciennes URL du site WordPress → nouvelles pages (301). Source unique pour le .htaccess (prod)
# et le _redirects de Netlify (préprod). Motif Apache sans la barre initiale.
REDIRECTIONS = [
    ("coworking/?", "/coworking-bordeaux-chartrons/"),
    ("services-proposes/?", "/services/"),
    ("le-cadre/?", "/chartrons-business-center/"),
    ("category/la-presse/?", "/temoignages/"),
    ("article-dans-elle-sur-notre-coworking/?", "/temoignages/"),
    ("contact-2/?", "/contact/"),
    ("nous-contacter/?", "/contact/"),
    ("tarifs-2/?", "/tarifs/"),
    ("blog/?", "/guide/"),
    ("wp-content/.*", "/"),
    ("wp-admin/?.*", "/"),
    ("wp-login\\.php", "/"),
    ("feed/?", "/"),
    ("comments/feed/?", "/"),
    ("category/.*", "/guide/"),
    ("tag/.*", "/guide/"),
    ("author/.*", "/"),
    ("page/[0-9]+/?", "/"),
]

# Domaine du service de formulaire (formto) : autorisé dans la CSP pour l'envoi
FORMTO_ORIGINE = re.match(r"https://[^/]+", FORMTO_ENDPOINT).group(0)

# En-têtes de sécurité communs à la prod (Apache) et à la préprod (Netlify).
# La CSP est complétée au rendu avec les empreintes des deux seuls éléments en ligne (script de tête, style noscript).
ENTETES = [
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "SAMEORIGIN"),
    ("Referrer-Policy", "strict-origin-when-cross-origin"),
    ("Permissions-Policy", "camera=(), microphone=(), geolocation=()"),
]
def csp(empreintes_script, empreintes_style):
    return "; ".join([
        "default-src 'self'",
        "script-src 'self' " + " ".join(f"'sha256-{e}'" for e in empreintes_script),
        "style-src 'self' " + " ".join(f"'sha256-{e}'" for e in empreintes_style),
        "img-src 'self' data:",
        "font-src 'self'",
        f"connect-src 'self' {FORMTO_ORIGINE}",
        f"form-action 'self' {FORMTO_ORIGINE}",
        "frame-src https://www.google.com",
        "base-uri 'self'",
        "object-src 'none'",
        "frame-ancestors 'self'",
        "upgrade-insecure-requests",
    ])
