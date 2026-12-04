#!/usr/bin/env python3
"""Construit le site ohzho.org (français, anglais, italien) dans docs/, publié par GitHub Pages.

Usage : python3 construire.py

- Pages publiques : fragments dans source/fr/, source/en/ et source/it/.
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
VERSION = "9"

LANGS = ("fr", "en", "it")
# clé : chemins par langue et porte active du menu
PAGES = {
    "accueil": {"fr": "", "en": "en/", "it": "it/", "porte": None},
    "greenmind": {"fr": "greenmind/", "en": "en/greenmind/", "it": "it/greenmind/", "porte": "greenmind"},
    "restructuring": {"fr": "restructuring/", "en": "en/restructuring/", "it": "it/ristrutturazione/", "porte": "restructuring"},
    "art": {"fr": "art/", "en": "en/art/", "it": "it/arte/", "porte": "association"},
    "association": {"fr": "association/", "en": "en/association/", "it": "it/associazione/", "porte": "association"},
    "mentions": {"fr": "mentions-legales/", "en": "en/legal-notice/", "it": "it/note-legali/", "porte": "association"},
    "partenaires": {"fr": "partenaires/", "en": "en/partners/", "it": "it/partner/", "porte": "partenaires"},
}

META = {
    "fr": {
        "accueil": ("OHZHO — Greenmind.eco, recherche et transition",
                    "OHZHO, association loi 1901 : Greenmind.eco, veille des brevets, des publications et des appels à projets au service de la transition des territoires."),
        "greenmind": ("Greenmind.eco — OHZHO", "Greenmind.eco, l’initiative d’OHZHO pour la recherche et la transition écologique des territoires."),
        "restructuring": ("Restructuring associatif — OHZHO", "Associations en difficulté : diagnostic, financements, négociation, en s’appuyant d’abord sur les dispositifs publics et les financeurs solidaires."),
        "art": ("Art — OHZHO", "OHZHO et l’art : la philosophie Hózhó et l’accompagnement d’artistes plasticiens."),
        "association": ("L’association — OHZHO", "Objet, branches d’activité et gouvernance de l’association OHZHO."),
        "mentions": ("Mentions légales — OHZHO", "Mentions légales du site ohzho.org."),
        "partenaires": ("Espace partenaires — OHZHO", "Documents partagés avec les partenaires associés d’OHZHO."),
    },
    "en": {
        "accueil": ("OHZHO — Greenmind.eco, research and transition",
                    "OHZHO, a French non-profit association: Greenmind.eco, monitoring of patents, publications and calls for projects for the transition of territories."),
        "greenmind": ("Greenmind.eco — OHZHO", "Greenmind.eco, OHZHO’s initiative for research and the ecological transition of territories."),
        "restructuring": ("Non-profit restructuring — OHZHO", "Non-profits in difficulty: diagnosis, funding, negotiation, drawing first on public support schemes and solidarity funders."),
        "art": ("Art — OHZHO", "OHZHO and art: the Hózhó philosophy and support for visual artists."),
        "association": ("The association — OHZHO", "Purpose, branches and governance of the OHZHO association."),
        "mentions": ("Legal notice — OHZHO", "Legal notice of the ohzho.org website."),
        "partenaires": ("Partner area — OHZHO", "Documents shared with OHZHO’s associated partners."),
    },
    "it": {
        "accueil": ("OHZHO — Greenmind.eco, ricerca e transizione",
                    "OHZHO, associazione di diritto francese: Greenmind.eco, monitoraggio di brevetti, pubblicazioni e bandi per la transizione dei territori."),
        "greenmind": ("Greenmind.eco — OHZHO", "Greenmind.eco, l’iniziativa di OHZHO per la ricerca e la transizione ecologica dei territori."),
        "restructuring": ("Ristrutturazione associativa — OHZHO", "Associazioni in difficoltà: diagnosi, finanziamenti, negoziazione, appoggiandosi prima ai dispositivi pubblici e ai finanziatori solidali."),
        "art": ("Arte — OHZHO", "OHZHO e l’arte: la filosofia Hózhó e il sostegno agli artisti visivi."),
        "association": ("L’associazione — OHZHO", "Scopo, rami di attività e governance dell’associazione OHZHO."),
        "mentions": ("Note legali — OHZHO", "Note legali del sito ohzho.org."),
        "partenaires": ("Area partner — OHZHO", "Documenti condivisi con i partner associati di OHZHO."),
    },
}

T = {
    "fr": {
        "skip": "Aller au contenu", "quick": "Accès rapides", "partners": "Espace partenaires", "home": "OHZHO — accueil",
        "nav": [("greenmind", "Greenmind.eco"), ("restructuring", "Restructuring"), ("association", "L’association"), ("partenaires", "Partenaires")],
        "contact": "Contact", "menu": "Menu", "selfname": "Version française",
        "credit": "Peinture de &gt;|&lt; Papillon (détail)",
        "credit_assoc": "&gt;|&lt; Papillon, « J’arrive où je suis étranger », 2019 (détail)",
        "doors": {
            "greenmind": ("Greenmind.eco", "Recherche et transition : veille des brevets, des publications et des appels à projets.",
                          [("greenmind#mission", "Mission et valeurs"), ("greenmind#champs", "Champs de recherche"), ("greenmind#services", "Services"), ("greenmind#methode", "Notre méthode"), ("greenmind#actions", "Actions et programmes")]),
            "restructuring": ("Restructuring associatif", "Associations en difficulté : nous les relions d’abord aux dispositifs publics et aux financeurs solidaires, puis aux experts.",
                              [("restructuring#ecosysteme", "Un écosystème à mobiliser"), ("restructuring#offre", "Notre offre"), ("restructuring#voies", "Amiable ou judiciaire"), ("restructuring#methode", "Notre méthode")]),
            "association": ("L’association", "Une association loi 1901, deux branches : Greenmind.eco et l’art.",
                            [("association", "Objet et gouvernance"), ("art", "Art et Hózhó"), ("mentions", "Mentions légales")]),
            "partenaires": ("Partenaires", "Les comptes rendus et documents partagés avec les partenaires associés.",
                            [("partenaires", "Accéder aux documents"), ("association#partenaires", "Devenir partenaire")]),
        },
        "pf": ("Un projet de recherche, un territoire, un partenariat ?", "Nous écrire →", "Prise%20de%20contact"),
        "foot": [("Greenmind.eco", [("greenmind#mission", "Mission et valeurs"), ("greenmind#services", "Services"), ("greenmind#methode", "Notre méthode")]),
                 ("Restructuring", [("restructuring", "Associations en difficulté"), ("restructuring#ecosysteme", "Dispositifs et financeurs")]),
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
        "nav": [("greenmind", "Greenmind.eco"), ("restructuring", "Restructuring"), ("association", "The association"), ("partenaires", "Partners")],
        "contact": "Contact", "menu": "Menu", "selfname": "English version",
        "credit": "Painting by &gt;|&lt; Papillon (detail)",
        "credit_assoc": "&gt;|&lt; Papillon, <i>J’arrive où je suis étranger</i>, 2019 (detail)",
        "doors": {
            "greenmind": ("Greenmind.eco", "Research and transition: monitoring patents, publications and calls for projects.",
                          [("greenmind#mission", "Mission and values"), ("greenmind#champs", "Research fields"), ("greenmind#services", "Services"), ("greenmind#methode", "Our method"), ("greenmind#actions", "Actions and programmes")]),
            "restructuring": ("Non-profit restructuring", "Non-profits in difficulty: we connect them first to public schemes and solidarity funders, then to experts.",
                              [("restructuring#ecosysteme", "An ecosystem to draw on"), ("restructuring#offre", "What we do"), ("restructuring#voies", "Out of court or in court"), ("restructuring#methode", "Our method")]),
            "association": ("The association", "A French non-profit association with two branches: Greenmind.eco and art.",
                            [("association", "Purpose and governance"), ("art", "Art and Hózhó"), ("mentions", "Legal notice")]),
            "partenaires": ("Partners", "Reports and working documents shared with associated partners.",
                            [("partenaires", "Open the documents"), ("association#partenaires", "Become a partner")]),
        },
        "pf": ("A research project, a territory, a partnership?", "Write to us →", "Contact"),
        "foot": [("Greenmind.eco", [("greenmind#mission", "Mission and values"), ("greenmind#services", "Services"), ("greenmind#methode", "Our method")]),
                 ("Restructuring", [("restructuring", "Non-profits in difficulty"), ("restructuring#ecosysteme", "Schemes and funders")]),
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
    "it": {
        "skip": "Vai al contenuto", "quick": "Accesso rapido", "partners": "Area partner", "home": "OHZHO — home",
        "nav": [("greenmind", "Greenmind.eco"), ("restructuring", "Ristrutturazione"), ("association", "L’associazione"), ("partenaires", "Partner")],
        "contact": "Contatti", "menu": "Menu", "selfname": "Versione italiana",
        "credit": "Dipinto di &gt;|&lt; Papillon (dettaglio)",
        "credit_assoc": "&gt;|&lt; Papillon, « J’arrive où je suis étranger », 2019 (dettaglio)",
        "doors": {
            "greenmind": ("Greenmind.eco", "Ricerca e transizione: monitoraggio di brevetti, pubblicazioni e bandi.",
                          [("greenmind#mission", "Missione e valori"), ("greenmind#champs", "Ambiti di ricerca"), ("greenmind#services", "Servizi"), ("greenmind#methode", "Il nostro metodo"), ("greenmind#actions", "Azioni e programmi")]),
            "restructuring": ("Ristrutturazione associativa", "Associazioni in difficoltà: le colleghiamo prima ai dispositivi pubblici e ai finanziatori solidali, poi agli esperti.",
                              [("restructuring#ecosysteme", "Un ecosistema da attivare"), ("restructuring#offre", "La nostra offerta"), ("restructuring#voies", "Via stragiudiziale o giudiziale"), ("restructuring#methode", "Il nostro metodo")]),
            "association": ("L’associazione", "Un’associazione di diritto francese con due rami: Greenmind.eco e l’arte.",
                            [("association", "Scopo e governance"), ("art", "Arte e Hózhó"), ("mentions", "Note legali")]),
            "partenaires": ("Partner", "I resoconti e i documenti di lavoro condivisi con i partner associati.",
                            [("partenaires", "Accedi ai documenti"), ("association#partenaires", "Diventa partner")]),
        },
        "pf": ("Un progetto di ricerca, un territorio, una collaborazione?", "Scriveteci →", "Contatto"),
        "foot": [("Greenmind.eco", [("greenmind#mission", "Missione e valori"), ("greenmind#services", "Servizi"), ("greenmind#methode", "Il nostro metodo")]),
                 ("Ristrutturazione", [("restructuring", "Associazioni in difficoltà"), ("restructuring#ecosysteme", "Dispositivi e finanziatori")]),
                 ("L’associazione", [("association", "Scopo e governance"), ("art", "Arte e Hózhó")]),
                 ("Partner", [("partenaires", "Documenti condivisi")])],
        "legal": "OHZHO — associazione senza scopo di lucro ai sensi della legge francese del 1° luglio 1901", "mentions": "Note legali",
        "p_crumb": "Home", "p_eyebrow": "Partner associati", "p_h1": "Area partner",
        "p_lead": "I resoconti di attività e i documenti di lavoro condivisi con i partner associati di OHZHO. La maggior parte dei documenti è in francese.",
        "p_box": ("Accesso tramite email", "I documenti «Google Drive» si aprono con l’indirizzo email che abbiamo autorizzato per voi.", "Ultimo caricamento: "),
        "p_empty": "Ancora nessun documento. Il primo resoconto di attività comparirà qui.",
        "p_help": "Una domanda su un documento o un accesso per un collega? Scrivete a",
        "p_open": "Apri ↗", "p_new": "nuovo", "p_drive": "Google Drive · accesso tramite email",
        "cats": {"compte-rendu": ("Resoconti di attività", "L’avanzamento del progetto, settimana dopo settimana."),
                 "planning": ("Calendario e tappe", "Le fasi principali, i risultati attesi e gli appuntamenti."),
                 "reseau": ("Rete e competenze", "Le strutture, le persone e ciò che ciascuno apporta."),
                 "finances": ("Bilancio e finanziamenti", "Risorse, spese e piste di finanziamento condivise."),
                 "conventions": ("Accordi e documenti di lavoro", "Bozze di accordo, note e documenti da rileggere."),
                 "autre": ("Altri documenti", "")},
        "mois": ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"],
    },
}
CATS =["compte-rendu", "planning", "reseau", "finances", "conventions", "autre"]


def e(s):
    return html.escape(s, quote=True)


def date_txt(d, lang):
    m = T[lang]["mois"][d.month - 1]
    return f"{m} {d.day}, {d.year}" if lang == "en" else f"{d.day} {m} {d.year}"


def gabarit(lang, cle, corps, noindex=False):
    t = T[lang]
    chemin = PAGES[cle][lang]
    p = "../" * chemin.count("/") or "./"

    def url(ref):  # "greenmind#vision" -> chemin relatif dans la langue courante
        k, _, ancre = ref.partition("#")
        return p + PAGES[k][lang] + (("#" + ancre) if ancre else "")

    switch = " · ".join(f"<b>{l.upper()}</b>" if l == lang else f'<a href="{p + PAGES[cle][l]}" hreflang="{l}" lang="{l}" title="{T[l]["selfname"]}">{l.upper()}</a>' for l in LANGS)
    titre, desc = META[lang][cle]
    porte = PAGES[cle]["porte"]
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
        elif k in ("restructuring", "association", "partenaires"):
            img = "papillon-" + k + "-vignette.jpg"
            credit = t["credit_assoc"] if k == "association" else t["credit"]
            logo = (f'<a class="door-img" href="{url(k)}" tabindex="-1" aria-hidden="true"><img src="{p}assets/img/{img}" alt="" width="560" height="233" loading="lazy"></a>'
                    f'<p class="door-credit">{credit}</p>')
        else:
            logo = ""
        doors += (f'<section class="door" data-door="{k}">{logo}<p class="door-num">0{n}</p>'
                  f'<h2 class="door-title"><a href="{url(k)}">{e(h)} <span aria-hidden="true">→</span></a></h2>'
                  f'<p class="door-desc">{e(d)}</p><ul>{lis}</ul></section>')
    foot = "".join(f'<div><b>{e(h)}</b>' + "".join(f'<a href="{url(r)}">{e(l)}</a>' for r, l in L) + "</div>" for h, L in t["foot"])
    corps = corps.replace("{P}", p).replace("{CONTACT}", CONTACT)
    corps = re.sub(r"\{URL:([a-z]+(?:#[a-z0-9-]+)?)\}", lambda m: url(m[1]), corps)
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOMAINE}/{PAGES[cle][l]}">' for l in LANGS)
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
    <span class="lang">{switch}</span>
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


SOURCES = {"accueil": "accueil.html", "greenmind": "greenmind.html", "restructuring": "restructuring.html", "art": "art.html",
           "association": "association.html", "mentions": "mentions-legales.html"}


def main():
    for lang in LANGS:
        for cle, src in SOURCES.items():
            chemin = PAGES[cle][lang]
            ecrire(chemin + "index.html", gabarit(lang, cle, lire(lang, src)))
    docs = documents()
    for lang in LANGS:
        ecrire(PAGES["partenaires"][lang] + "index.html", page_partenaires(lang, docs))
    # 404 bilingue, chemins absolus (servie à toutes les profondeurs)
    page = gabarit("fr", "accueil", lire("404.html"), noindex=True)
    page = re.sub(r'(href|src)="\./', r'\1="/', page)
    page = re.sub(r"<title>.*?</title>", "<title>Page introuvable — Page not found — OHZHO</title>", page)
    ecrire("404.html", page)
    plan = "".join(f"<url><loc>{DOMAINE}/{PAGES[k][i]}</loc></url>" for k in SOURCES for i in LANGS)
    ecrire("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{plan}</urlset>\n')
    print(f"Site construit dans docs/ — {len(SOURCES)} pages × {len(LANGS)} langues, espace partenaires : {len(docs)} document(s).")


if __name__ == "__main__":
    main()
