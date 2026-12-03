#!/usr/bin/env python3
"""Construit le site ohzho.org dans le dossier docs/ (publié par GitHub Pages).

Usage : python3 construire.py

- Les pages publiques sont écrites à partir des fragments du dossier source/.
- L'espace partenaires (site/partenaires/index.html) est reconstruit à partir
  des PDF déposés dans site/partenaires/documents/, nommés ainsi :
      AAAA-MM-JJ_categorie_titre-du-document.pdf
  categorie : compte-rendu, planning, reseau, finances, conventions, autre
  ex. 2026-12-07_compte-rendu_Semaine-49.pdf
  Ce dossier est public : n'y mettre que des documents sans caractère sensible.
- Les documents restreints restent sur Google Drive, partagés par email avec
  chaque partenaire ; on les référence dans source/documents-partenaires.csv :
      date;categorie;titre;lien
      2026-12-07;compte-rendu;Semaine 49;https://drive.google.com/file/d/…/view
  Les accents sont permis dans le titre (Réseau-et-compétences) ; « d-intention »
  devient « d’intention ».
"""
import datetime as dt
import html
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ICI, "docs")
SOURCE = os.path.join(ICI, "source")
DOCS = os.path.join(SITE, "partenaires", "documents")
CSV = os.path.join(SOURCE, "documents-partenaires.csv")
DOMAINE = "https://ohzho.org"
CONTACT = "contact@ohzho.org"
VERSION = "1"

PAGES = [
    # (chemin, fichier source, titre, description, porte active)
    ("", "accueil.html", "OHZHO — Recherche et territoires",
     "OHZHO, association : veille des brevets, des publications et des appels à projets au service des chercheurs et des territoires.", None),
    ("association/", "association.html", "L’association — OHZHO",
     "Objet, activités et gouvernance de l’association OHZHO.", "association"),
    ("recherche/", "recherche.html", "Recherche — OHZHO",
     "Les champs de recherche et la méthode de veille d’OHZHO.", "recherche"),
    ("mentions-legales/", "mentions-legales.html", "Mentions légales — OHZHO",
     "Mentions légales du site ohzho.org.", "association"),
]

CATEGORIES = [
    ("compte-rendu", "Comptes rendus d’activité", "L’avancement du projet, semaine après semaine."),
    ("planning", "Planning et jalons", "Les grandes étapes, les livrables et les rendez-vous."),
    ("reseau", "Réseau et compétences", "Les structures, les personnes et ce que chacun apporte."),
    ("finances", "Budget et financements", "Ressources, emplois et pistes de financement partagées."),
    ("conventions", "Conventions et documents de travail", "Projets de convention, notes et documents à relire."),
    ("autre", "Autres documents", ""),
]
CAT = {k: (t, h) for k, t, h in CATEGORIES}
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def e(s):
    return html.escape(s, quote=True)


def date_fr(d):
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def gabarit(chemin, titre, description, porte, corps, noindex=False):
    p = "../" * chemin.count("/")  # préfixe relatif vers la racine
    p = p or "./"
    actif = lambda k: ' aria-current="page"' if porte == k else ""
    robots = '\n<meta name="robots" content="noindex, nofollow">' if noindex else ""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(description)}">{robots}
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<link rel="icon" type="image/png" href="{p}assets/img/favicon.png">
<link rel="stylesheet" href="{p}assets/css/site.css?v={VERSION}">
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<div class="utility" aria-label="Accès rapides">
  <div class="wrap">
    <a class="lock" href="{p}partenaires/">Espace partenaires</a>
    <a href="mailto:{CONTACT}">{CONTACT}</a>
    <span class="lang"><b>FR</b></span>
  </div>
</div>
<header class="site-header" id="top">
  <div class="wrap bar">
    <a class="brand" href="{p}" aria-label="OHZHO — accueil">
      <img class="emblem" src="{p}assets/img/logo-ohzho.png" alt="" width="43" height="52">
      <span class="name">OHZHO</span>
    </a>
    <nav class="nav" aria-label="Navigation principale"><a class="top-link" href="{p}association/" data-door="association" aria-haspopup="true" aria-expanded="false" aria-controls="portes"{actif("association")}>L’association</a><a class="top-link" href="{p}recherche/" data-door="recherche" aria-haspopup="true" aria-expanded="false" aria-controls="portes"{actif("recherche")}>Recherche</a><a class="top-link" href="{p}partenaires/" data-door="partenaires" aria-haspopup="true" aria-expanded="false" aria-controls="portes"{actif("partenaires")}>Partenaires</a></nav>
    <a class="btn line nav-contact" href="mailto:{CONTACT}">Contact</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="portes">Menu</button>
  </div>
  <div class="portes" id="portes" hidden>
    <div class="wrap doors">
        <section class="door" data-door="association">
          <p class="door-num">01</p>
          <h2 class="door-title"><a href="{p}association/">L’association <span aria-hidden="true">→</span></a></h2>
          <p class="door-desc">Une association au service d’un collectif de chercheurs et de partenaires.</p>
          <ul><li><a href="{p}association/#objet">Objet</a></li><li><a href="{p}association/#activites">Ce que fait OHZHO</a></li><li><a href="{p}association/#gouvernance">Gouvernance</a></li><li><a href="{p}mentions-legales/">Mentions légales</a></li></ul>
        </section>
        <section class="door" data-door="recherche">
          <p class="door-num">02</p>
          <h2 class="door-title"><a href="{p}recherche/">Recherche <span aria-hidden="true">→</span></a></h2>
          <p class="door-desc">Quatre champs, une méthode : veille des brevets, des publications et des appels à projets.</p>
          <ul><li><a href="{p}recherche/#energie">Communautés énergétiques</a></li><li><a href="{p}recherche/#alimentation">Systèmes alimentaires</a></li><li><a href="{p}recherche/#monnaies">Monnaies locales et ESS</a></li><li><a href="{p}recherche/#eau">Eau et agriculture</a></li><li><a href="{p}recherche/#methode">Notre méthode</a></li></ul>
        </section>
        <section class="door" data-door="partenaires">
          <p class="door-num">03</p>
          <h2 class="door-title"><a href="{p}partenaires/">Partenaires <span aria-hidden="true">→</span></a></h2>
          <p class="door-desc">L’espace réservé aux partenaires associés : comptes rendus et documents de travail.</p>
          <ul><li><a href="{p}partenaires/">Accéder à l’espace réservé</a></li><li><a href="{p}association/#partenaires">Devenir partenaire</a></li></ul>
        </section>
    </div>
    <div class="portes-foot">
      <div class="wrap">
        <span>Un projet de recherche, un territoire, un partenariat ?</span>
        <a href="mailto:{CONTACT}?subject=Prise%20de%20contact">Nous écrire →</a>
      </div>
    </div>
  </div>
</header>
<script src="{p}assets/js/menu.js?v={VERSION}" defer></script>
<main id="contenu">
{corps.replace("{P}", p).replace("{CONTACT}", CONTACT)}
</main>
<footer class="site-footer">
  <div class="wrap foot-grid">
    <div><img class="foot-logo" src="{p}assets/img/logo-ohzho-blanc.png" alt="OHZHO" width="96" height="116"></div>
    <div><b>L’association</b><a href="{p}association/">Objet et activités</a><a href="{p}association/#gouvernance">Gouvernance</a></div>
    <div><b>Recherche</b><a href="{p}recherche/">Champs de recherche</a><a href="{p}recherche/#methode">Notre méthode</a></div>
    <div><b>Partenaires</b><a class="lock" href="{p}partenaires/">Espace réservé</a></div>
    <div><b>Contact</b><a href="mailto:{CONTACT}">{CONTACT}</a></div>
  </div>
  <div class="wrap foot-legal">
    <span>OHZHO — association régie par la loi du 1er juillet 1901</span>
    <span><a href="{p}mentions-legales/">Mentions légales</a> · © {dt.date.today().year}</span>
  </div>
</footer>
</body>
</html>
"""


def ecrire(chemin_rel, contenu):
    cible = os.path.join(SITE, chemin_rel)
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    with open(cible, "w", encoding="utf-8") as f:
        f.write(contenu)


def lire_source(nom):
    with open(os.path.join(SOURCE, nom), encoding="utf-8") as f:
        return f.read()


MOTIF = re.compile(r"^(\d{4})-(\d{2})-(\d{2})_([a-z-]+)_(.+)\.pdf$", re.I)


def documents():
    out = []
    if not os.path.isdir(DOCS):
        return out
    for nom in sorted(os.listdir(DOCS)):
        if not nom.lower().endswith(".pdf"):
            continue
        chemin = os.path.join(DOCS, nom)
        m = MOTIF.match(nom)
        if m:
            d = dt.date(int(m[1]), int(m[2]), int(m[3]))
            cat = m[4].lower() if m[4].lower() in CAT else "autre"
            titre = m[5]
        else:
            d = dt.date.fromtimestamp(os.path.getmtime(chemin))
            cat, titre = "autre", nom[:-4]
            print(f"  ! nom non conforme, rangé dans « Autres » : {nom}", file=sys.stderr)
        titre = re.sub(r"[-_]+", " ", titre).strip()
        titre = re.sub(r"\b([dDlLjJnNsScCqu]{1,2}) (?=[aeiouyhéèêàâîôûAEIOUYHÉ])", lambda m: m[1] + "’" if m[1].lower() in ("d", "l", "j", "n", "s", "c", "qu") else m[0], titre)
        titre = titre[:1].upper() + titre[1:]
        taille = os.path.getsize(chemin)
        out.append({"nom": nom, "date": d, "cat": cat, "titre": titre,
                    "taille": f"{taille / 1048576:.1f} Mo" if taille >= 1048576 else f"{max(1, round(taille / 1024))} Ko"})
    return out


def documents_drive():
    out = []
    if not os.path.exists(CSV):
        return out
    import csv
    with open(CSV, encoding="utf-8") as f:
        for n, row in enumerate(csv.reader(f, delimiter=";"), 1):
            if not row or row[0].strip().startswith("#") or row[0].strip().lower() == "date":
                continue
            try:
                d = dt.date.fromisoformat(row[0].strip())
                cat, titre, lien = row[1].strip().lower(), row[2].strip(), row[3].strip()
            except (ValueError, IndexError):
                print(f"  ! ligne {n} illisible dans documents-partenaires.csv", file=sys.stderr)
                continue
            if not lien.startswith("https://"):
                print(f"  ! ligne {n} : le lien doit commencer par https://", file=sys.stderr)
                continue
            out.append({"lien": lien, "date": d, "cat": cat if cat in CAT else "autre",
                        "titre": titre, "taille": "Google Drive · accès par email"})
    return out


def page_partenaires():
    docs = documents() + documents_drive()
    auj = dt.date.today()
    dernier = max((d["date"] for d in docs), default=None)
    blocs = []
    for k, titre, aide in CATEGORIES:
        L = sorted([d for d in docs if d["cat"] == k], key=lambda d: d["date"], reverse=True)
        if not L:
            continue
        items = ""
        for d in L:
            neuf = '<em class="nb">nouveau</em>' if (auj - d["date"]).days <= 7 else ""
            href = d["lien"] if "lien" in d else "./documents/" + d["nom"]
            info = d["taille"] if "lien" in d else "PDF · " + d["taille"]
            items += (f'<li><a href="{e(href)}" target="_blank" rel="noopener">'
                      f'<span class="d">{date_fr(d["date"])}</span><span class="t">{e(d["titre"])}{neuf}<small>{e(info)}</small></span>'
                      f'<span class="o">Ouvrir ↗</span></a></li>')
        hint = f'<p class="hint">{aide}</p>' if aide else ""
        blocs.append(f'<div class="docs-group"><h2>{titre}</h2>{hint}<ul class="docs">{items}</ul></div>')
    liste = "".join(blocs) or '<p class="empty-docs">Aucun document déposé pour l’instant. Le premier compte rendu arrivera ici.</p>'
    corps = f"""<section class="page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="{{P}}">Accueil</a> · <a href="./">Espace partenaires</a></p>
    <p class="eyebrow">Partenaires associés</p>
    <h1>Espace partenaires</h1>
    <p class="lead">Les comptes rendus d’activité et les documents de travail partagés avec les partenaires associés d’OHZHO.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="restricted"><span class="lock"><b>Accès par email</b></span><span>Les documents marqués « Google Drive » s’ouvrent avec l’adresse email que nous avons autorisée pour vous.</span><span>{"Dernier dépôt : " + date_fr(dernier) if dernier else ""}</span></div>
    {liste}
    <p class="disclaimer">Une question sur un document, un accès à ajouter pour un membre de votre structure ? Écrivez à <a href="mailto:{{CONTACT}}">{{CONTACT}}</a>.</p>
  </div>
</section>"""
    ecrire("partenaires/index.html", gabarit("partenaires/", "Espace partenaires — OHZHO",
           "Espace réservé aux partenaires associés d’OHZHO.", "partenaires", corps, noindex=True))
    return len(docs)


def main():
    for chemin, src, titre, desc, porte in PAGES:
        ecrire(chemin + "index.html", gabarit(chemin, titre, desc, porte, lire_source(src)))
    ecrire("404.html", gabarit("", "Page introuvable — OHZHO", "Page introuvable.", None, lire_source("404.html"), noindex=True)
           .replace('href="./', 'href="/').replace('src="./', 'src="/'))
    n = page_partenaires()
    plan = "".join(f"<url><loc>{DOMAINE}/{c}</loc></url>" for c, *_ in PAGES)
    ecrire("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{plan}</urlset>\n')
    print(f"Site construit dans docs/ — {len(PAGES)} pages publiques, espace partenaires : {n} document(s).")


if __name__ == "__main__":
    main()
