# ohzho.org

Site de l’association OHZHO (Greenmind.eco en tête, branche art en retrait), en français, en anglais et en italien,
sur la trame de gucat.co (même structure, palette propre), publié par GitHub Pages ; domaine et DNS chez OVH.

## Organisation du dépôt

| Dossier / fichier | Rôle |
|---|---|
| `source/fr/`, `source/en/`, `source/it/` | Le texte des pages, en français, en anglais et en italien (accueil, greenmind, art, association, mentions légales) |
| `source/404.html` | La page d’erreur, bilingue |
| `source/documents-partenaires.csv` | La liste des documents partenaires hébergés sur Google Drive |
| `construire.py` | Assemble les pages (en-tête, menu, pied de page, sélecteur FR · EN · IT) et la page partenaires dans les trois langues |
| `docs/` | **Le site publié** par GitHub Pages |
| `docs/partenaires/documents/` | PDF partenaires sans caractère sensible (publics de fait) |

Les passages surlignés en jaune dans les pages (classe `todo`) sont à compléter :
objet statutaire, composition du bureau, siège, numéro RNA.

## Ce dépôt est public

GitHub Pages gratuit ne publie que depuis un dépôt public : tout ce qui est ici
(pages, PDF, historique des modifications) est lisible par n’importe qui.
Rien de confidentiel dans ce dépôt, ni maintenant ni dans l’historique.

## Documents pour les partenaires

**Document restreint** (compte rendu, planning, budget…) : il reste sur Google Drive.
1. Le déposer dans le dossier Drive du projet.
2. Partager → ajouter les emails des partenaires concernés, accès « Lecteur ».
   Laisser l’accès général sur **« Limité »** (jamais « Tous les utilisateurs disposant du lien »).
3. Copier le lien et ajouter une ligne dans `source/documents-partenaires.csv` :
   `2026-12-07;compte-rendu;Semaine 49;https://drive.google.com/file/d/…/view`
4. Lancer `python3 construire.py`, enregistrer, pousser sur GitHub.

Le titre et la date apparaissent sur la page publique ; le contenu ne s’ouvre
qu’avec un compte Google autorisé. Ajouter ou retirer un partenaire se fait dans Drive.

**Document public** : le nommer `AAAA-MM-JJ_categorie_Titre.pdf`, le placer dans
`docs/partenaires/documents/`, puis construire et pousser.

Catégories : `compte-rendu`, `planning`, `reseau`, `finances`, `conventions`, `autre`.

## Mise en ligne (une seule fois)

### 1. Activer GitHub Pages
Dépôt → Settings → Pages → Source : *Deploy from a branch* → branche `main`, dossier `/docs`.
Le fichier `docs/CNAME` indique déjà `www.ohzho.org`.

### 2. Vérifier le domaine sur GitHub (protège contre la reprise du domaine par un tiers)
Paramètres du compte GitHub → Pages → Add a domain → `ohzho.org`.
GitHub donne un enregistrement TXT à créer chez OVH ; puis cliquer *Verify*.

### 3. DNS chez OVH
Console OVH → Noms de domaine → ohzho.org → Zone DNS. **Avant tout, exporter la zone**
(sauvegarde) et ne pas toucher aux enregistrements MX, SPF et autres TXT de messagerie.

Supprimer ce qui pointe vers Google Sites (en général `www` en CNAME vers
`ghs.googlehosted.com`, et des A vers `216.239.x.x` sur le domaine nu), puis créer :

| Sous-domaine | Type | Cible |
|---|---|---|
| *(vide)* | A | 185.199.108.153 |
| *(vide)* | A | 185.199.109.153 |
| *(vide)* | A | 185.199.110.153 |
| *(vide)* | A | 185.199.111.153 |
| *(vide)* | AAAA | 2606:50c0:8000::153 |
| *(vide)* | AAAA | 2606:50c0:8001::153 |
| *(vide)* | AAAA | 2606:50c0:8002::153 |
| *(vide)* | AAAA | 2606:50c0:8003::153 |
| www | CNAME | papillonfarfalone.github.io. |

Propagation : de quelques minutes à quelques heures.

### 4. Activer le HTTPS
Settings → Pages → cocher *Enforce HTTPS* dès que GitHub a émis le certificat.

### 5. Vérifier
- `https://www.ohzho.org` et `https://ohzho.org` ouvrent le nouveau site.
- Un lien Drive de la page partenaires s’ouvre avec un compte autorisé, et refuse un autre compte.
- Un email de test vers une adresse @ohzho.org arrive toujours.
- Ensuite seulement : dépublier le Google Site.
