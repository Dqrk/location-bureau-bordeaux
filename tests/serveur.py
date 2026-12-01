# -*- coding: utf-8 -*-
"""Serveur local pour les tests navigateur : sert dist/prod avec les URL propres
et les en-têtes de dist/netlify/_headers (dont la CSP), comme la préprod.

Usage : python3 tests/serveur.py [port]   (8772 par défaut)
"""
import functools, http.server, os, re, sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(RACINE, "dist", "prod")


def entetes_communs():
    txt = open(os.path.join(RACINE, "dist", "netlify", "_headers"), encoding="utf-8").read()
    bloc = txt.split("/*\n", 1)[1].split("\n/", 1)[0]
    return [tuple(l.strip().split(": ", 1)) for l in bloc.splitlines() if ": " in l and "X-Robots-Tag" not in l]


class Gestionnaire(http.server.SimpleHTTPRequestHandler):
    ENTETES = entetes_communs()

    def end_headers(self):
        for k, v in self.ENTETES:
            self.send_header(k, v.replace("upgrade-insecure-requests", "").rstrip("; "))
        super().end_headers()

    def send_head(self):
        chemin = self.translate_path(self.path)
        if not os.path.exists(chemin) and not re.search(r"\.[a-z0-9]+$", self.path.split("?")[0]):
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            return open(os.path.join(PROD, "404.html"), "rb")
        return super().send_head()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8772
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Gestionnaire, directory=PROD)).serve_forever()
