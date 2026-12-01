#!/usr/bin/env bash
# Mise en production du site sur le serveur Apache, avec retour arrière en une commande.
#
# Principe : chaque mise en ligne est copiée dans un dossier daté (releases/AAAAMMJJ-HHMMSS),
# puis le lien « current » (racine web du site) bascule d'un coup vers ce dossier.
# Les 5 dernières versions sont gardées : le retour arrière ne fait que rebasculer le lien.
#
# Prérequis (une seule fois sur le serveur) : accès SSH, la racine web du domaine pointe sur
# $DEPLOY_CHEMIN/current. Variables à définir (ou dans un fichier .env.deploiement non commité) :
#   DEPLOY_HOTE    utilisateur@serveur        ex. deploy@vps.exemple.fr
#   DEPLOY_CHEMIN  dossier du site            ex. /var/www/location-bureau-bordeaux
#   SITE_URL       URL publique               ex. https://www.location-bureau-bordeaux.fr
#
# Usage : scripts/deployer_prod.sh             build, tests, envoi, bascule, vérification
#         scripts/deployer_prod.sh --essai      build et tests seulement, rien n'est envoyé
#         scripts/deployer_prod.sh --retour     revient à la version précédente
#         scripts/deployer_prod.sh --versions   liste les versions présentes sur le serveur
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env.deploiement ] && . ./.env.deploiement
: "${DEPLOY_HOTE:?DEPLOY_HOTE manquant}" "${DEPLOY_CHEMIN:?DEPLOY_CHEMIN manquant}" "${SITE_URL:=https://www.location-bureau-bordeaux.fr}"
GARDER=5

distant() { ssh -o BatchMode=yes "$DEPLOY_HOTE" "$@"; }

case "${1:-}" in
  --versions)
    distant "ls -1 '$DEPLOY_CHEMIN/releases' && echo 'en ligne :' && readlink '$DEPLOY_CHEMIN/current'"; exit 0;;
  --retour)
    precedente=$(distant "cd '$DEPLOY_CHEMIN/releases' && ls -1 | sort | grep -B1 \"\$(basename \"\$(readlink ../current)\")\" | head -1")
    [ -n "$precedente" ] || { echo "Aucune version précédente."; exit 1; }
    distant "ln -sfn '$DEPLOY_CHEMIN/releases/$precedente' '$DEPLOY_CHEMIN/current.tmp' && mv -T '$DEPLOY_CHEMIN/current.tmp' '$DEPLOY_CHEMIN/current'"
    echo "Retour à $precedente."; python3 scripts/verifier_site.py "$SITE_URL"; exit $?;;
esac

echo "1/4 Build et tests"
python3 build.py
python3 -m unittest discover -s tests -q
grep -q 'content="noindex, nofollow"' dist/prod/index.html && { echo "La prod porte le noindex de la préprod : arrêt."; exit 1; }
[ "${1:-}" = "--essai" ] && { echo "Essai terminé, rien n'a été envoyé."; exit 0; }

version=$(date +%Y%m%d-%H%M%S)
echo "2/4 Envoi de la version $version"
distant "mkdir -p '$DEPLOY_CHEMIN/releases/$version'"
dernier=$(distant "readlink '$DEPLOY_CHEMIN/current' || true")
# --link-dest : les fichiers inchangés (photos, polices) ne sont pas renvoyés
rsync -az --delete ${dernier:+--link-dest="$dernier"} dist/prod/ "$DEPLOY_HOTE:$DEPLOY_CHEMIN/releases/$version/"

echo "3/4 Bascule"
distant "ln -sfn '$DEPLOY_CHEMIN/releases/$version' '$DEPLOY_CHEMIN/current.tmp' && mv -T '$DEPLOY_CHEMIN/current.tmp' '$DEPLOY_CHEMIN/current'"
distant "cd '$DEPLOY_CHEMIN/releases' && ls -1 | sort | head -n -$GARDER | xargs -r rm -rf"

echo "4/4 Vérification en ligne"
if ! python3 scripts/verifier_site.py "$SITE_URL"; then
  echo "Vérification en échec : retour automatique à la version précédente."
  "$0" --retour; exit 1
fi
echo "Version $version en ligne."
