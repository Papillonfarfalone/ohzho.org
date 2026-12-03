# ohzho.org

Site de l’association OHZHO, sur la trame de gucat.co (même structure, palette propre),
avec un **espace partenaires** protégé par email.

## Organisation du dépôt

| Dossier / fichier | Rôle |
|---|---|
| `source/` | Le texte des pages publiques (accueil, association, recherche, mentions légales, 404) |
| `construire.py` | Assemble les pages (en-tête, menu, pied de page) et la liste des documents partenaires |
| `site/` | **Le site publié**, tel qu’il est mis en ligne |
| `site/partenaires/documents/` | Les PDF réservés aux partenaires |
| `site/_headers` | En-têtes Cloudflare : pas d’indexation ni de cache pour `/partenaires/` |

Les passages surlignés en jaune dans les pages (classe `todo`) sont à compléter :
objet statutaire, composition du bureau, siège, numéro RNA.

## Déposer un document pour les partenaires

1. Exporter le PDF depuis le tableau de bord.
2. Le nommer `AAAA-MM-JJ_categorie_Titre-du-document.pdf`, par exemple
   `2026-12-07_compte-rendu_Semaine-49.pdf`.
   Catégories : `compte-rendu`, `planning`, `reseau`, `finances`, `conventions`, `autre`.
   Les accents sont permis dans le titre ; `d-intention` s’affiche « d’intention ».
3. Le placer dans `site/partenaires/documents/`.
4. Lancer `python3 construire.py`, puis enregistrer et pousser sur GitHub.
   Cloudflare met le site à jour tout seul en une minute environ.

Un document reste en ligne tant qu’il n’est pas supprimé du dossier.
Un PDF téléchargé peut être transféré : n’y mettre que ce qu’on accepte de voir circuler.

## Mise en ligne (une seule fois)

Le domaine reste enregistré chez OVH. On confie seulement sa gestion DNS à Cloudflare,
qui héberge le site et protège l’espace partenaires.

### 1. Relever les DNS actuels chez OVH (avant tout changement)
Console OVH → Noms de domaine → ohzho.org → Zone DNS.
Noter en particulier les enregistrements **MX** et **TXT** (messagerie, SPF, vérifications Google) :
ils doivent être recréés à l’identique chez Cloudflare, sinon les emails en @ohzho.org s’arrêtent.

### 2. Créer le projet Cloudflare Pages
- Créer un compte Cloudflare (offre gratuite).
- Workers & Pages → Créer → Pages → connecter GitHub → dépôt `Papillonfarfalone/ohzho.org`.
- Commande de build : *laisser vide*. Dossier de sortie : `site`.

### 3. Ajouter le domaine à Cloudflare
- Cloudflare → Ajouter un domaine → `ohzho.org` (offre gratuite).
- Vérifier que les MX et TXT relevés à l’étape 1 sont bien importés ; les compléter sinon.
- **Supprimer** les enregistrements qui pointent vers Google Sites (souvent `ghs.googlehosted.com`).
- Cloudflare donne deux serveurs de noms. Chez OVH : Noms de domaine → ohzho.org →
  Serveurs DNS → Modifier → remplacer par ceux de Cloudflare. Propagation : de quelques minutes à 24 h.
- Dans le projet Pages → Domaines personnalisés → ajouter `ohzho.org` et `www.ohzho.org`.

### 4. Protéger l’espace partenaires (Cloudflare Access)
- Zero Trust → Paramètres → Authentification → ajouter **One-time PIN**.
- Access → Applications → Ajouter → *Self-hosted* :
  - domaine `ohzho.org`, chemin `partenaires` ;
  - ajouter aussi `www.ohzho.org`, chemin `partenaires`, et l’adresse `*.pages.dev` du projet, chemin `partenaires`.
- Politique : *Allow* → Emails → la liste des partenaires (une adresse par personne).
- Durée de session : 1 semaine (suffisant pour un compte rendu hebdomadaire).

### 5. Vérifier, en navigation privée
- `https://ohzho.org/partenaires/` demande un email, envoie un code, ouvre la page.
- Une adresse absente de la liste est refusée.
- L’adresse directe d’un PDF (`…/partenaires/documents/xxx.pdf`) demande aussi l’email.
- Même essai sur l’adresse `….pages.dev/partenaires/` du projet : elle doit être protégée.
- Un email de test vers une adresse @ohzho.org arrive toujours.

Ajouter ou retirer un partenaire : modifier la liste d’emails de la politique Access. Rien à changer dans le site.

## Hébergement et confidentialité
- Ce dépôt doit rester **privé** : il contient les PDF partenaires.
- Les mentions légales indiquent Cloudflare comme hébergeur.
