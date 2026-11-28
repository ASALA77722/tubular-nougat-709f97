#!/usr/bin/env python3
"""Vérifications locales du site « Les Beaux Repères ».

Usage : python3 scripts/verifier-site.py [dossier_racine]

Contrôle, sans réseau :
  - présence des fichiers de base et des pages de navigation ;
  - accueil compact avec 3 repères, bibliothèque de 10 guides et 4 pages Top 5 ;
  - liens et ancres internes (href/src relatifs et #ancre) ;
  - métadonnées essentielles (title, description, lang="fr") ;
  - cohérence du sitemap.xml avec les fichiers réels ;
  - absence des anciennes images IKEA en base64 dans index.html ;
  - mentions.html complète : éditeur, hébergeur, contact, confidentialité,
    droits RGPD, et absence de l'ancien avertissement « à compléter » ;
  - aucune trace de secret (clé, token, mot de passe) dans les fichiers web.

Code de sortie 0 si aucune erreur, 1 sinon. Les avertissements ne bloquent pas.
"""
import html
import json
import os
import re
import sys
from urllib.parse import unquote

RACINE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
SITE = "https://asala77722.github.io/tubular-nougat-709f97/"
FICHIERS_REQUIS = [
    "index.html", "guides.html", "top-5.html", "aide.html", "assistant-local.js",
    "mentions.html", "a-propos.html", "contact.html", "404.html",
    "favicon.svg", "robots.txt", "sitemap.xml", "_headers",
]
GUIDES_ATTENDUS = [
    "meilleurs-tapis-salon-hiver.html", "tapis-epais-tenir-chaud.html",
    "meilleurs-plaids-canape.html", "rechauffer-salon-sans-chauffage.html",
    "tapis-lavable-avis.html", "deco-cocooning-pas-cher.html",
    "rideaux-thermiques-choisir.html", "eclairage-salon-chaleureux.html",
    "tapis-animaux-choisir.html", "mesurer-tapis-salon.html",
]
PAGES = [
    "index.html", "guides.html", "top-5.html", "aide.html",
    "contact.html", "a-propos.html", "mentions.html", "404.html",
]

erreurs, avertissements = [], []


def lire(chemin_relatif):
    chemin = os.path.join(RACINE, chemin_relatif)
    if not os.path.exists(chemin):
        return None
    with open(chemin, encoding="utf-8") as flux:
        return flux.read()


# --- inventaire -------------------------------------------------------------
pages = []
for dossier, sous_dossiers, fichiers in os.walk(RACINE):
    sous_dossiers[:] = [d for d in sous_dossiers if d not in (".git", "scripts", "node_modules")]
    for nom in fichiers:
        if nom.endswith(".html"):
            pages.append(os.path.join(dossier, nom))

ids = {}
for page in pages:
    with open(page, encoding="utf-8") as flux:
        ids[page] = set(re.findall(r'\bid="([^"]+)"', flux.read()))


def relatif(chemin):
    return os.path.relpath(chemin, RACINE)


# --- liens et ancres --------------------------------------------------------
for page in pages:
    with open(page, encoding="utf-8") as flux:
        contenu = flux.read()
    for trouve in re.finditer(r'(?:href|src)="([^"]+)"', contenu):
        lien = html.unescape(trouve.group(1))
        if re.match(r"^(https?:|mailto:|tel:|data:|javascript:)", lien):
            continue
        if lien.startswith("#"):
            if len(lien) > 1 and unquote(lien[1:]) not in ids[page]:
                erreurs.append(f"{relatif(page)} : ancre interne introuvable {lien}")
            continue
        chemin_lien, _, fragment = lien.partition("#")
        if not chemin_lien:
            continue
        chemin_lien = unquote(chemin_lien.split("?")[0])
        # Un chemin absolu (/styles.css) est relatif à la racine du site source.
        base = RACINE if chemin_lien.startswith("/") else os.path.dirname(page)
        cible = os.path.normpath(os.path.join(base, chemin_lien.lstrip("/")))
        if not os.path.exists(cible):
            erreurs.append(f"{relatif(page)} : cible absente -> {lien}")
        elif fragment and cible in ids and unquote(fragment) not in ids[cible]:
            erreurs.append(f"{relatif(page)} : ancre absente dans {relatif(cible)} -> #{fragment}")

# --- fichiers attendus ------------------------------------------------------
for nom in FICHIERS_REQUIS:
    if not os.path.exists(os.path.join(RACINE, nom)):
        erreurs.append(f"fichier requis manquant : {nom}")

# le script JS doit exister sous le nom exact cité dans les pages
accueil_brut = lire("index.html") or ""
for motif, libelle in ((r'src="/([^"]+\.js)"', "script"),
                       (r'href="/([^"]+\.css)"', "style")):
    m = re.search(motif, accueil_brut)
    if m and not os.path.exists(os.path.join(RACINE, m.group(1))):
        erreurs.append(f"{libelle} cité mais absent : {m.group(1)}")

dossier_articles = os.path.join(RACINE, "articles")
guides = sorted(os.listdir(dossier_articles)) if os.path.isdir(dossier_articles) else []
for manquant in GUIDES_ATTENDUS:
    if manquant not in guides:
        erreurs.append(f"guide manquant : articles/{manquant}")
SELECTIONS = {'top-tapis-salon.html', 'top-plaids-canape.html',
              'top-rideaux-occultants.html', 'top-lampes-salon.html'}
for inattendu in guides:
    if inattendu not in GUIDES_ATTENDUS and inattendu not in SELECTIONS:
        avertissements.append(f"article inattendu dans articles/ : {inattendu}")

# --- métadonnées ------------------------------------------------------------
for nom in PAGES:
    contenu = lire(nom)
    if contenu is None:
        continue
    if "<title>" not in contenu:
        erreurs.append(f"{nom} : balise <title> manquante")
    if 'name="description"' not in contenu:
        avertissements.append(f"{nom} : meta description absente")
    if 'lang="fr"' not in contenu:
        avertissements.append(f"{nom} : attribut lang=\"fr\" absent")

# --- sitemap ----------------------------------------------------------------
sitemap = lire("sitemap.xml")
if sitemap:
    for adresse in re.findall(r"<loc>([^<]+)</loc>", sitemap):
        chemin = adresse.replace(SITE, "").split("?")[0]
        if not chemin:
            continue
        cible = os.path.join(RACINE, chemin)
        if not (os.path.exists(cible) or os.path.exists(cible + ".html")):
            erreurs.append(f"sitemap.xml : adresse sans fichier correspondant -> {adresse}")

# --- anciennes photos IKEA en base64 ---------------------------------------
accueil = lire("index.html")
if accueil:
    if "data:image" in accueil:
        erreurs.append("index.html contient encore des images base64 (anciennes photos IKEA)")
    for nom in GUIDES_ATTENDUS:
        contenu = lire(f"articles/{nom}")
        if contenu and "data:image" in contenu:
            erreurs.append(f"articles/{nom} contient encore des images base64")

# --- avertissement des mentions incomplètes --------------------------------
mentions = lire("mentions.html")
if mentions:
    texte = html.unescape(mentions)
    # la page doit être complète : l'avertissement de chantier ne doit plus figurer
    if "À compléter avant publication" in texte or "cette page est une base éditoriale" in texte:
        erreurs.append("mentions.html : l'avertissement « à compléter » est toujours présent")
    obligatoires = {
        "éditeur identifié": "Éditeur du site",
        "hébergeur nommé": "GitHub Pages",
        "adresse de contact": "lesbeauxreperes@gmail.com",
        "confidentialité": "Confidentialité",
        "droits RGPD": "RGPD",
        "date de mise à jour": "Dernière mise à jour",
    }
    for libelle, chaine in obligatoires.items():
        if chaine not in texte:
            erreurs.append(f"mentions.html : information manquante ({libelle})")
    # aucune donnée personnelle inventée ne doit apparaître
    for interdit in ("SIREN", "SIRET", "TVA intracommunautaire"):
        if re.search(interdit + r"\s*[:]?\s*\d{5,}", texte):
            erreurs.append(f"mentions.html : identifiant {interdit} inventé")

# --- pages de sélection Amazon ------------------------------------------------
for slug in sorted(SELECTIONS):
    slug = slug[:-5]  # nom de fichier -> identifiant de page
    contenu = lire(f"articles/{slug}.html")
    if not contenu:
        erreurs.append(f"sélection : articles/{slug}.html manquant")
        continue
    liens = re.findall(r'href="(https://www\.amazon\.fr/[^"]*tag=lesbeauxreper-21[^"]*)"', contenu)
    if len(liens) < 3:
        erreurs.append(f"sélection {slug} : seulement {len(liens)} lien(s) Amazon")
    for l in liens:
        if 'rel="sponsored nofollow noopener"' not in contenu:
            erreurs.append(f"sélection {slug} : attribution rel=sponsored absente")
            break
    if re.search(r'\d+[.,]\d{2}\s*€', re.sub(r'<[^>]+>', ' ', contenu)):
        erreurs.append(f"sélection {slug} : un prix est affiché (interdit hors API Amazon)")

# --- page de recherches Amazon affiliées ------------------------------------
asins_attendus = []
recherches_amazon = lire("amazon.html")
if not recherches_amazon:
    erreurs.append("page des recherches Amazon manquante : amazon.html")
else:
    liens_recherche = list(re.finditer(
        r'<a\b[^>]*href="(https://www\.amazon\.fr/s\?k=[^"]*tag=lesbeauxreper-21[^"]*)"[^>]*>',
        recherches_amazon,
    ))
    if len(liens_recherche) != 300:
        erreurs.append(f"amazon.html : 300 liens affiliés attendus, {len(liens_recherche)} trouvés")
    if len({m.group(1) for m in liens_recherche}) != len(liens_recherche):
        erreurs.append("amazon.html : des liens affiliés sont dupliqués")
    for lien in liens_recherche:
        if 'rel="sponsored nofollow noopener"' not in lien.group(0):
            erreurs.append("amazon.html : un lien ne porte pas rel=sponsored nofollow noopener")
            break
    for categorie in ("Tapis", "Plaids", "Rideaux", "Lumières"):
        if categorie not in recherches_amazon:
            erreurs.append(f"amazon.html : catégorie manquante ({categorie})")
    if "luminaires" in recherches_amazon.lower():
        erreurs.append("amazon.html : utiliser la catégorie « lumieres », jamais « luminaires »")
    if re.search(r'\d+[.,]\d{2}\s*€', re.sub(r'<[^>]+>', ' ', recherches_amazon)):
        erreurs.append("amazon.html : aucun prix Amazon ne doit être affiché")
    if "80 %" not in recherches_amazon or "pas un inventaire exhaustif" not in recherches_amazon:
        erreurs.append("amazon.html : ne pas présenter les recherches comme 80 % du catalogue Amazon")

    donnees_catalogue = lire("data/amazon-produits.json")
    if not donnees_catalogue:
        erreurs.append("data/amazon-produits.json : catalogue de fiches Amazon manquant")
    else:
        try:
            catalogue = json.loads(donnees_catalogue)
            asins_attendus = [produit["asin"] for produit in catalogue["produits"]]
            if catalogue.get("controle_le") is not None:
                erreurs.append("data/amazon-produits.json : retirer les dates de contrôle non revalidées")
            if any("etat_au_controle" in produit for produit in catalogue["produits"]):
                erreurs.append("data/amazon-produits.json : ne pas publier d'états de stock non actualisés")
            if len(asins_attendus) != 15:
                erreurs.append(f"data/amazon-produits.json : 15 fiches directes attendues, {len(asins_attendus)} trouvées")
            if "B0C89WC5RZ" not in asins_attendus:
                erreurs.append("data/amazon-produits.json : l'ASIN B0C89WC5RZ manque à la sélection")
        except (json.JSONDecodeError, KeyError, TypeError):
            erreurs.append("data/amazon-produits.json : catalogue JSON invalide")

    liens_produits = list(re.finditer(
        r'<a\b(?=[^>]*href="https://www\.amazon\.fr/dp/(?P<asin>[A-Z0-9]{10})\?tag=lesbeauxreper-21")[^>]*>(?P<texte>.*?)</a>',
        recherches_amazon, re.S,
    ))
    asins_affiches = [lien.group("asin") for lien in liens_produits]
    if len(liens_produits) != len(asins_attendus):
        erreurs.append(
            f"amazon.html : {len(asins_attendus)} fiches directes attendues, {len(liens_produits)} trouvées"
        )
    if len(asins_attendus) != len(set(asins_attendus)):
        erreurs.append("data/amazon-produits.json : un ASIN de fiche directe est dupliqué")
    if set(asins_affiches) != set(asins_attendus):
        erreurs.append("amazon.html : les ASIN des fiches directes ne correspondent pas au catalogue")
    for lien in liens_produits:
        if 'rel="sponsored nofollow noopener"' not in lien.group(0):
            erreurs.append("amazon.html : une fiche directe ne porte pas rel=sponsored nofollow noopener")
            break
        if "Partenaire Amazon" not in html.unescape(lien.group("texte")):
            erreurs.append("amazon.html : la mention « Partenaire Amazon » manque sur une fiche directe")
            break

    for page in [p for p in pages if os.path.relpath(p, RACINE) != "apercu-comparateur.html"]:
        with open(page, encoding="utf-8") as flux:
            source = flux.read()
        if os.path.relpath(page, RACINE) != "amazon.html" and 'href="/amazon.html"' not in source:
            erreurs.append(f"{relatif(page)} : lien vers Recherches Amazon manquant dans le menu")

# --- Fiches Amazon réservées aux pages dédiées -------------------------------
if asins_attendus:
    accueil_source = lire("index.html") or ""
    if "AMAZON-HOME:START" in accueil_source or re.search(r'<article class="offer-card\b', accueil_source):
        erreurs.append("index.html : les fiches IKEA/Amazon de la page d’accueil doivent rester retirées")
    if 'href="/amazon.html"' not in accueil_source:
        erreurs.append("index.html : le lien vers les recherches Amazon est manquant")

    comparateur = lire("comparer.html") or ""
    liens_comparateur = list(re.finditer(
        r'<a\b[^>]*href="https://www\.amazon\.fr/dp/(?P<asin>[A-Z0-9]{10})\?tag=lesbeauxreper-21"[^>]*>',
        comparateur,
    ))
    if len(liens_comparateur) != len(asins_attendus):
        erreurs.append(
            f"comparer.html : {len(asins_attendus)} fiches Amazon attendues, {len(liens_comparateur)} trouvées"
        )
    if {lien.group("asin") for lien in liens_comparateur} != set(asins_attendus):
        erreurs.append("comparer.html : les fiches Amazon ne correspondent pas au catalogue")
    cartes_amazon = re.findall(
        r'<article\b(?=[^>]*\bdata-shop="Amazon")[^>]*>.*?</article>', comparateur, re.S
    )
    if len(cartes_amazon) != len(asins_attendus):
        erreurs.append(f"comparer.html : 15 cartes Amazon attendues, {len(cartes_amazon)} trouvées")
    for carte in cartes_amazon:
        if "data-prix=" in carte or re.search(r'\d+[.,]\d{2}\s*€', re.sub(r"<[^>]+>", " ", carte)):
            erreurs.append("comparer.html : aucun prix Amazon ne doit être affiché ou trié comme zéro")
            break
    for lien in liens_comparateur:
        if 'rel="sponsored nofollow noopener"' not in lien.group(0):
            erreurs.append("comparer.html : un lien Amazon n'est pas signalé sponsored")
            break
    if 'id="cmp-query"' not in comparateur or 'id="cmp-shop"' not in comparateur:
        erreurs.append("comparer.html : recherche de fiches ou filtre par enseigne manquant")
    if 'value="2">Top 2' not in comparateur:
        erreurs.append("comparer.html : option Top 2 absente")
    for nombre in ("1", "3", "5", "10", "20", "50", "100"):
        if f'value="{nombre}">Top {nombre}' not in comparateur:
            erreurs.append(f"comparer.html : option Top {nombre} absente")
            break

# --- accueil compact, bibliothèque, Top 5 et centre d’aide --------------------
accueil = lire("index.html") or ""
if any(rep in accueil for rep in (
    'id="top-5"', 'id="selection"', 'id="selection-amazon"',
    "AMAZON-HOME:START", 'class="selection-card"', 'class="offer-card'
)):
    erreurs.append("index.html : un bloc de sélection produit est encore présent")
nb_cartes_accueil = len(re.findall(r'<article class="feature-card\b', accueil))
if nb_cartes_accueil != 3:
    erreurs.append(f"index.html : 3 guides mis en avant attendus, {nb_cartes_accueil} trouvés")
for identifiant in ("guides", "inspiration", "approche"):
    if f'id="{identifiant}"' not in accueil:
        erreurs.append(f"index.html : ancre de navigation #{identifiant} manquante")
for destination, libelle in (("/guides.html", "bibliothèque"), ("/comparer.html", "comparateur"),
                              ("/amazon.html", "recherches Amazon"), ("/aide.html", "centre d’aide")):
    if f'href="{destination}"' not in accueil:
        erreurs.append(f"index.html : le lien vers {libelle} est manquant")
if 'data-affiliate="true"' in accueil:
    avertissements.append("un lien est marqué affilié sans programme actif : à vérifier")

guides_page = lire("guides.html") or ""
liens_guides = re.findall(r'<a class="guide-card\b[^>]*href="([^"]+)"', guides_page)
if len(liens_guides) != 10:
    erreurs.append(f"guides.html : 10 guides attendus, {len(liens_guides)} trouvés")
if len(set(liens_guides)) != 10:
    erreurs.append("guides.html : les destinations de guides doivent être uniques")
attendus_liens_guides = {"/articles/" + nom for nom in GUIDES_ATTENDUS}
if set(liens_guides) != attendus_liens_guides:
    erreurs.append("guides.html : les 10 liens ne correspondent pas aux articles attendus")
if 'id="guide-search"' not in guides_page or 'data-filter="tout"' not in guides_page:
    erreurs.append("guides.html : recherche ou filtres de catégories manquants")
categories_attendues = {
    "tapis", "plaids", "rideaux", "lumieres", "deco", "confort",
    "hiver", "entretien", "animaux", "dimensions", "budget",
}
categories_filtres = set(re.findall(r'data-filter="([^"]+)"', guides_page))
if categories_attendues - categories_filtres:
    erreurs.append("guides.html : certains filtres thématiques attendus sont absents")
categories_cartes = set()
for valeur in re.findall(r'data-category="([^"]+)"', guides_page):
    categories_cartes.update(valeur.split())
if categories_attendues - categories_cartes:
    erreurs.append("guides.html : une catégorie ne mène à aucun guide associé")

top_page = lire("top-5.html") or ""
nb_top = len(re.findall(r'<a class="hub-card\b', top_page))
if nb_top != 4:
    erreurs.append(f"top-5.html : 4 sélections thématiques attendues, {nb_top} trouvées")

aide_page = lire("aide.html") or ""
for chaine in ('id="assistant-form"', 'id="assistant-log"', 'assistant-local.js',
               "n’utilise pas de modèle d’IA générative"):
    if chaine not in aide_page:
        erreurs.append(f"aide.html : fonction ou transparence manquante ({chaine})")

# Les relevés futurs du 28/11 ne sont ni publiés comme actuels ni remplacés par une fausse date.
for chemin in ("index.html", "amazon.html", "comparer.html", "data/amazon-produits.json", "data/produits.json", "data/enseignes.json", "sitemap.xml"):
    contenu = lire(chemin) or ""
    if any(date_future in contenu for date_future in ("2026-11-28", "28 novembre 2026", "28/11/2026")):
        erreurs.append(f"{chemin} : date du 28/11/2026 à retirer ou revalider avant publication")
try:
    catalogue_produits = json.loads(lire("data/produits.json") or "{}")
    for produit in catalogue_produits.get("produits", []):
        if produit.get("prix") is not None and not produit.get("releve"):
            erreurs.append(f"data/produits.json : prix sans date de relevé ({produit.get('id', 'produit')})")
except (json.JSONDecodeError, TypeError):
    erreurs.append("data/produits.json : catalogue de produits invalide")

# --- données structurées ----------------------------------------------------
for nom in ["index.html", "guides.html", "top-5.html"] + [f"articles/{g}" for g in GUIDES_ATTENDUS]:
    contenu = lire(nom)
    if not contenu:
        continue
    for bloc in re.findall(r'<script type="application/ld\+json">(.*?)</script>', contenu, re.S):
        try:
            json.loads(bloc)
        except Exception:
            erreurs.append(f"{nom} : données structurées JSON invalides")
    if nom != "index.html" and 'application/ld+json' not in contenu:
        avertissements.append(f"{nom} : pas de données structurées")

# --- secrets ----------------------------------------------------------------
# Recherche d'affectations réelles, pas de simples mots : « token » ou « secret »
# peuvent apparaître dans un texte éditorial, une chaîne base64 peut ressembler à AKIA.
motifs_secrets = re.compile(
    r"(api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9_\-]{12,}|"
    r"secret\s*[:=]\s*['\"][A-Za-z0-9_\-]{12,}|"
    r"password\s*[:=]\s*['\"][^'\"]{6,}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"gh[pousr]_[A-Za-z0-9]{30,}|"
    r"AKIA[0-9A-Z]{16}(?![A-Za-z0-9+/=]))",
    re.I,
)
for dossier, sous_dossiers, fichiers in os.walk(RACINE):
    sous_dossiers[:] = [d for d in sous_dossiers if d not in (".git", "scripts", "node_modules")]
    for nom in fichiers:
        if nom.endswith((".html", ".js", ".css", ".xml", ".txt")):
            chemin = os.path.join(dossier, nom)
            with open(chemin, encoding="utf-8", errors="ignore") as flux:
                if motifs_secrets.search(flux.read()):
                    erreurs.append(f"{relatif(chemin)} : motif évoquant un secret détecté")

# --- rapport ----------------------------------------------------------------
nb_guides = sum(nom in guides for nom in GUIDES_ATTENDUS)
nb_selections = sum(nom in guides for nom in SELECTIONS)
print(f"Pages HTML analysées : {len(pages)} | Guides éditoriaux : {nb_guides}/10 | Sélections Top 5 : {nb_selections}/4")
print(f"ERREURS : {len(erreurs)}")
for erreur in erreurs:
    print("  ✗", erreur)
print(f"AVERTISSEMENTS : {len(avertissements)}")
for avertissement in avertissements:
    print("  !", avertissement)
sys.exit(0 if not erreurs else 1)
