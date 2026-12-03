#!/usr/bin/env python3
"""Construit le site ohzho.org (français et anglais) dans docs/, publié par GitHub Pages.

Usage : python3 construire.py

- Pages publiques : fragments dans source/fr/ et source/en/.
- Documents partenaires :
  * restreints : sur Google Drive, partagés par email ; une ligne par document dans
    source/documents-partenaires.csv  →  date;categorie;titre;lien
  * publics (rien de sensible) : PDF dans docs/partenaires/documents/, nommés
    AAAA-MM-JJ_categorie_Titre-du-document.pdf
  Catégories : compte-rendu, planning, reseau, finances, conventions, autre
  Le dépôt est public : n'y mettre aucun document confidentiel.
"""
import csv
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
DOMAINE = "https://www.ohzho.org"
CONTACT = "contact@ohzho.org"
VERSION = "5"

# clé : (chemin fr, chemin en, porte active)
PAGES = {
    "accueil": ("", "en/", None),
    "greenmind": ("greenmind/", "en/greenmind/", "greenmind"),
    "art": ("art/", "en/art/", "association"),
    "association": ("association/", "en/association/", "association"),
    "mentions": ("mentions-legales/", "en/legal-notice/", "association"),
    "partenaires": ("partenaires/", "en/partners/", "partenaires"),
}

META = {
    "fr": {
        "accueil": ("OHZHO — Greenmind.eco, recherche et transition",
                    "OHZHO, association loi 1901 : Greenmind.eco, veille des brevets, des publications et des appels à projets au service de la transition des territoires."),
        "greenmind": ("Greenmind.eco — OHZHO", "Greenmind.eco, l’initiative d’OHZHO pour la recherche et la transition écologique des territoires."),
        "art": ("Art — OHZHO", "OHZHO et l’art : la philosophie Hózhó et l’accompagnement d’artistes plasticiens."),
        "association": ("L’association — OHZHO", "Objet, branches d’activité et gouvernance de l’association OHZHO."),
        "mentions": ("Mentions légales — OHZHO", "Mentions légales du site ohzho.org."),
        "partenaires": ("Espace partenaires — OHZHO", "Documents partagés avec les partenaires associés d’OHZHO."),
    },
    "en": {
        "accueil": ("OHZHO — Greenmind.eco, research and transition",
                    "OHZHO, a French non-profit association: Greenmind.eco, monitoring of patents, publications and calls for projects for the transition of territories."),
        "greenmind": ("Greenmind.eco — OHZHO", "Greenmind.eco, OHZHO’s initiative for research and the ecological transition of territories."),
        "art": ("Art — OHZHO", "OHZHO and art: the Hózhó philosophy and support for visual artists."),
        "association": ("The association — OHZHO", "Purpose, branches and governance of the OHZHO association."),
        "mentions": ("Legal notice — OHZHO", "Legal notice of the ohzho.org website."),
        "partenaires": ("Partner area — OHZHO", "Documents shared with OHZHO’s associated partners."),
    },
}

T = {
    "fr": {
        "skip": "Aller au contenu", "quick": "Accès rapides", "partners": "Espace partenaires", "home": "OHZHO — accueil",
        "nav": [("greenmind", "Greenmind.eco"), ("association", "L’association"), ("partenaires", "Partenaires")],
        "contact": "Contact", "menu": "Menu", "other": ("EN", "English version"),
        "credit": "Peinture de &gt;|&lt; Papillon (détail)",
        "doors": {
            "greenmind": ("Greenmind.eco", "Recherche et transition : veille des brevets, des publications et des appels à projets.",
                          [("greenmind#mission", "Mission et valeurs"), ("greenmind#champs", "Champs de recherche"), ("greenmind#services", "Services"), ("greenmind#methode", "Notre méthode"), ("greenmind#actions", "Actions et programmes")]),
            "association": ("L’association", "Une association loi 1901, deux branches : Greenmind.eco et l’art.",
                            [("association", "Objet et gouvernance"), ("art", "Art et Hózhó"), ("mentions", "Mentions légales")]),
            "partenaires": ("Partenaires", "Les comptes rendus et documents partagés avec les partenaires associés.",
                            [("partenaires", "Accéder aux documents"), ("association#partenaires", "Devenir partenaire")]),
        },
        "pf": ("Un projet de recherche, un territoire, un partenariat ?", "Nous écrire →", "Prise%20de%20contact"),
        "foot": [("Greenmind.eco", [("greenmind#mission", "Mission et valeurs"), ("greenmind#services", "Services"), ("greenmind#methode", "Notre méthode")]),
                 ("L’association", [("association", "Objet et gouvernance"), ("art", "Art et Hózhó")]),
                 ("Partenaires", [("partenaires", "Documents partagés")])],
        "legal": "OHZHO — association régie par la loi du 1er juillet 1901", "mentions": "Mentions légales",
        # page partenaires
        "p_crumb": "Accueil", "p_eyebrow": "Partenaires associés", "p_h1": "Espace partenaires",
        "p_lead": "Les comptes rendus d’activité et les documents de travail partagés avec les partenaires associés d’OHZHO.",
        "p_box": ("Accès par email", "Les documents « Google Drive » s’ouvrent avec l’adresse email que nous avons autorisée pour vous.", "Dernier dépôt : "),
        "p_empty": "Aucun document pour l’instant. Le premier compte rendu arrivera ici.",
        "p_help": "Une question sur un document, un accès à ajouter pour un membre de votre structure ? Écrivez à",
        "p_open": "Ouvrir ↗", "p_new": "nouveau", "p_drive": "Google Drive · accès par email",
        "cats": {"compte-rendu": ("Comptes rendus d’activité", "L’avancement du projet, semaine après semaine."),
                 "planning": ("Planning et jalons", "Les grandes étapes, les livrables et les rendez-vous."),
                 "reseau": ("Réseau et compétences", "Les structures, les personnes et ce que chacun apporte."),
                 "finances": ("Budget et financements", "Ressources, emplois et pistes de financement partagées."),
                 "conventions": ("Conventions et documents de travail", "Projets de convention, notes et documents à relire."),
                 "autre": ("Autres documents", "")},
        "mois": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
    },
    "en": {
        "skip": "Skip to content", "quick": "Quick links", "partners": "Partner area", "home": "OHZHO — home",
        "nav": [("greenmind", "Greenmind.eco"), ("association", "The association"), ("partenaires", "Partners")],
        "contact": "Contact", "menu": "Menu", "other": ("FR", "Version française"),
        "credit": "Painting by &gt;|&lt; Papillon (detail)",
        "doors": {
            "greenmind": ("Greenmind.eco", "Research and transition: monitoring patents, publications and calls for projects.",
                          [("greenmind#mission", "Mission and values"), ("greenmind#champs", "Research fields"), ("greenmind#services", "Services"), ("greenmind#methode", "Our method"), ("greenmind#actions", "Actions and programmes")]),
            "association": ("The association", "A French non-profit association with two branches: Greenmind.eco and art.",
                            [("association", "Purpose and governance"), ("art", "Art and Hózhó"), ("mentions", "Legal notice")]),
            "partenaires": ("Partners", "Reports and working documents shared with associated partners.",
                            [("partenaires", "Open the documents"), ("association#partenaires", "Become a partner")]),
        },
        "pf": ("A research project, a territory, a partnership?", "Write to us →", "Contact"),
        "foot": [("Greenmind.eco", [("greenmind#mission", "Mission and values"), ("greenmind#services", "Services"), ("greenmind#methode", "Our method")]),
                 ("The association", [("association", "Purpose and governance"), ("art", "Art and Hózhó")]),
                 ("Partners", [("partenaires", "Shared documents")])],
        "legal": "OHZHO — non-profit association under the French law of 1 July 1901", "mentions": "Legal notice",
        "p_crumb": "Home", "p_eyebrow": "Associated partners", "p_h1": "Partner area",
        "p_lead": "Activity reports and working documents shared with OHZHO’s associated partners. Most documents are in French.",
        "p_box": ("Email access", "“Google Drive” documents open with the email address we have authorised for you.", "Latest upload: "),
        "p_empty": "No documents yet. The first activity report will appear here.",
        "p_help": "A question about a document, or access for a colleague? Write to",
        "p_open": "Open ↗", "p_new": "new", "p_drive": "Google Drive · email access",
        "cats": {"compte-rendu": ("Activity reports", "Project progress, week by week."),
                 "planning": ("Schedule and milestones", "Key stages, deliverables and meetings."),
                 "reseau": ("Network and skills", "The organisations, the people and what each brings."),
                 "finances": ("Budget and funding", "Shared resources, expenses and funding leads."),
                 "conventions": ("Agreements and working papers", "Draft agreements, notes and documents to review."),
                 "autre": ("Other documents", "")},
        "mois": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    },
}
CATS = ["compte-rendu", "planning", "reseau", "finances", "conventions", "autre"]


def e(s):
    return html.escape(s, quote=True)


def date_txt(d, lang):
    m = T[lang]["mois"][d.month - 1]
    return f"{d.day} {m} {d.year}" if lang == "fr" else f"{m} {d.day}, {d.year}"


def gabarit(lang, cle, corps, noindex=False):
    t = T[lang]
    chemin = PAGES[cle][0 if lang == "fr" else 1]
    p = "../" * chemin.count("/") or "./"

    def url(ref):  # "greenmind#vision" -> chemin relatif dans la langue courante
        k, _, ancre = ref.partition("#")
        return p + PAGES[k][0 if lang == "fr" else 1] + (("#" + ancre) if ancre else "")

    autre = "en" if lang == "fr" else "fr"
    alt = p + PAGES[cle][0 if autre == "fr" else 1]
    titre, desc = META[lang][cle]
    porte = PAGES[cle][2]
    robots = '\n<meta name="robots" content="noindex, nofollow">' if noindex else ""
    cur = ' aria-current="page"'
    gm_ico = f'<img class="nav-ico" src="{p}assets/img/greenmind.png" alt="" width="22" height="22">'
    nav = "".join(
        f'<a class="top-link" href="{url(k)}" data-door="{k}" aria-haspopup="true" aria-expanded="false" aria-controls="portes"'
        f'{cur if porte == k else ""}>{gm_ico if k == "greenmind" else ""}{e(lbl)}</a>' for k, lbl in t["nav"])
    doors = ""
    for n, (k, _) in enumerate(t["nav"], 1):
        h, d, links = t["doors"][k]
        lis = "".join(f'<li><a href="{url(r)}">{e(l)}</a></li>' for r, l in links)
        if k == "greenmind":
            logo = f'<a class="door-logo" href="{url(k)}" tabindex="-1" aria-hidden="true"><img src="{p}assets/img/greenmind.png" alt="" width="72" height="71"></a>'
        elif k in ("association", "partenaires"):
            img = "papillon-art-vignette.jpg" if k == "association" else "papillon-partenaires-vignette.jpg"
            logo = (f'<a class="door-img" href="{url(k)}" tabindex="-1" aria-hidden="true"><img src="{p}assets/img/{img}" alt="" width="560" height="233" loading="lazy"></a>'
                    f'<p class="door-credit">{t["credit"]}</p>')
        else:
            logo = ""
        doors += (f'<section class="door" data-door="{k}">{logo}<p class="door-num">0{n}</p>'
                  f'<h2 class="door-title"><a href="{url(k)}">{e(h)} <span aria-hidden="true">→</span></a></h2>'
                  f'<p class="door-desc">{e(d)}</p><ul>{lis}</ul></section>')
    foot = "".join(f'<div><b>{e(h)}</b>' + "".join(f'<a href="{url(r)}">{e(l)}</a>' for r, l in L) + "</div>" for h, L in t["foot"])
    corps = corps.replace("{P}", p).replace("{CONTACT}", CONTACT)
    corps = re.sub(r"\{URL:([a-z]+(?:#[a-z0-9-]+)?)\}", lambda m: url(m[1]), corps)
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOMAINE}/{PAGES[cle][0 if l == "fr" else 1]}">' for l in ("fr", "en"))
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(desc)}">{robots}
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{hreflang}
<link rel="icon" type="image/png" href="{p}assets/img/favicon.png">
<link rel="stylesheet" href="{p}assets/css/site.css?v={VERSION}">
</head>
<body>
<a class="skip" href="#contenu">{t["skip"]}</a>
<div class="utility" aria-label="{t["quick"]}">
  <div class="wrap">
    <a class="lock" href="{url("partenaires")}">{t["partners"]}</a>
    <a href="mailto:{CONTACT}">{CONTACT}</a>
    <span class="lang"><b>{lang.upper()}</b> · <a href="{alt}" hreflang="{autre}" lang="{autre}" title="{t["other"][1]}">{t["other"][0]}</a></span>
  </div>
</div>
<header class="site-header" id="top">
  <div class="wrap bar">
    <a class="brand" href="{url("accueil")}" aria-label="{t["home"]}">
      <img class="emblem" src="{p}assets/img/logo-ohzho.png" alt="" width="43" height="52">
      <span class="name">OHZHO</span>
    </a>
    <nav class="nav" aria-label="Navigation">{nav}</nav>
    <a class="btn line nav-contact" href="mailto:{CONTACT}">{t["contact"]}</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="portes">{t["menu"]}</button>
  </div>
  <div class="portes" id="portes" hidden>
    <div class="wrap doors">{doors}</div>
    <div class="portes-foot"><div class="wrap"><span>{e(t["pf"][0])}</span><a href="mailto:{CONTACT}?subject={t["pf"][2]}">{e(t["pf"][1])}</a></div></div>
  </div>
</header>
<script src="{p}assets/js/menu.js?v={VERSION}" defer></script>
<main id="contenu">
{corps}
</main>
<footer class="site-footer">
  <div class="wrap foot-grid">
    <div class="foot-marks"><img class="foot-logo" src="{p}assets/img/logo-ohzho-blanc.png" alt="OHZHO" width="96" height="116"><img class="foot-gm" src="{p}assets/img/greenmind.png" alt="Greenmind.eco" width="64" height="63"></div>
    {foot}
    <div><b>{t["contact"]}</b><a href="mailto:{CONTACT}">{CONTACT}</a></div>
  </div>
  <div class="wrap foot-legal">
    <span>{e(t["legal"])}</span>
    <span><a href="{url("mentions")}">{t["mentions"]}</a> · © {dt.date.today().year}</span>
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


def lire(*parts):
    with open(os.path.join(SOURCE, *parts), encoding="utf-8") as f:
        return f.read()


MOTIF = re.compile(r"^(\d{4})-(\d{2})-(\d{2})_([a-z-]+)_(.+)\.pdf$", re.I)
ELISION = re.compile(r"\b([dDlLjJnNsScC]|[qQ]u) (?=[aeiouyhéèêàâîôûAEIOUYHÉ])")


def documents():
    out = []
    if os.path.isdir(DOCS):
        for nom in sorted(os.listdir(DOCS)):
            if not nom.lower().endswith(".pdf"):
                continue
            chemin = os.path.join(DOCS, nom)
            m = MOTIF.match(nom)
            if m:
                d, cat, titre = dt.date(int(m[1]), int(m[2]), int(m[3])), m[4].lower(), m[5]
            else:
                d, cat, titre = dt.date.fromtimestamp(os.path.getmtime(chemin)), "autre", nom[:-4]
                print(f"  ! nom non conforme, rangé dans « Autres » : {nom}", file=sys.stderr)
            titre = ELISION.sub(lambda m: m[1] + "’", re.sub(r"[-_]+", " ", titre).strip())
            taille = os.path.getsize(chemin)
            out.append({"href": "/partenaires/documents/" + nom, "date": d, "cat": cat if cat in CATS else "autre",
                        "titre": titre[:1].upper() + titre[1:],
                        "info": "PDF · " + (f"{taille / 1048576:.1f} Mo" if taille >= 1048576 else f"{max(1, round(taille / 1024))} Ko")})
    if os.path.exists(CSV):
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
                out.append({"href": lien, "date": d, "cat": cat if cat in CATS else "autre", "titre": titre, "info": None})
    return out


def page_partenaires(lang, docs):
    t = T[lang]
    auj = dt.date.today()
    dernier = max((d["date"] for d in docs), default=None)
    blocs = ""
    for k in CATS:
        L = sorted([d for d in docs if d["cat"] == k], key=lambda d: d["date"], reverse=True)
        if not L:
            continue
        titre, aide = t["cats"][k]
        items = ""
        for d in L:
            neuf = f'<em class="nb">{t["p_new"]}</em>' if (auj - d["date"]).days <= 7 else ""
            info = d["info"] or t["p_drive"]
            items += (f'<li><a href="{e(d["href"])}" target="_blank" rel="noopener"><span class="d">{date_txt(d["date"], lang)}</span>'
                      f'<span class="t">{e(d["titre"])}{neuf}<small>{e(info)}</small></span><span class="o">{t["p_open"]}</span></a></li>')
        hint = f'<p class="hint">{aide}</p>' if aide else ""
        blocs += f'<div class="docs-group"><h2>{titre}</h2>{hint}<ul class="docs">{items}</ul></div>'
    blocs = blocs or f'<p class="empty-docs">{t["p_empty"]}</p>'
    b1, b2, b3 = t["p_box"]
    corps = f"""<section class="page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="{{URL:accueil}}">{t["p_crumb"]}</a> · <a href="./">{t["p_h1"]}</a></p>
    <p class="eyebrow">{t["p_eyebrow"]}</p>
    <h1>{t["p_h1"]}</h1>
    <p class="lead">{t["p_lead"]}</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="restricted"><span class="lock"><b>{b1}</b></span><span>{b2}</span><span>{(b3 + date_txt(dernier, lang)) if dernier else ""}</span></div>
    {blocs}
    <p class="disclaimer">{t["p_help"]} <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>
  </div>
</section>"""
    return gabarit(lang, "partenaires", corps, noindex=True)


SOURCES = {"accueil": "accueil.html", "greenmind": "greenmind.html", "art": "art.html",
           "association": "association.html", "mentions": "mentions-legales.html"}


def main():
    for lang in ("fr", "en"):
        for cle, src in SOURCES.items():
            chemin = PAGES[cle][0 if lang == "fr" else 1]
            ecrire(chemin + "index.html", gabarit(lang, cle, lire(lang, src)))
    docs = documents()
    for lang in ("fr", "en"):
        ecrire(PAGES["partenaires"][0 if lang == "fr" else 1] + "index.html", page_partenaires(lang, docs))
    # 404 bilingue, chemins absolus (servie à toutes les profondeurs)
    page = gabarit("fr", "accueil", lire("404.html"), noindex=True)
    page = re.sub(r'(href|src)="\./', r'\1="/', page)
    page = re.sub(r"<title>.*?</title>", "<title>Page introuvable — Page not found — OHZHO</title>", page)
    ecrire("404.html", page)
    plan = "".join(f"<url><loc>{DOMAINE}/{PAGES[k][i]}</loc></url>" for k in SOURCES for i in (0, 1))
    ecrire("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{plan}</urlset>\n')
    print(f"Site construit dans docs/ — {len(SOURCES)} pages × 2 langues, espace partenaires : {len(docs)} document(s).")


if __name__ == "__main__":
    main()
