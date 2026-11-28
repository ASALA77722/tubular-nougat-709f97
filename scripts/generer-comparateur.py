#!/usr/bin/env python3
"""Génère comparer.html depuis data/produits.json et data/enseignes.json.

Règles tenues par ce script :
  - aucun prix inventé : seules les fiches dont le prix a été relevé à la
    main apparaissent, avec leur date ;
  - aucune URL marchande devinée : un lien absent reste absent ;
  - Amazon est la seule enseigne affiliée, et n'affiche jamais de prix.
"""
import html
import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CATEGORIES = [
    ("tapis", "Tapis", "tapis de salon"),
    ("plaids", "Plaids", "plaid"),
    ("rideaux", "Rideaux", "rideau occultant"),
    ("lumieres", "Lumières", "lampadaire liseuse"),
]

LIBELLES_CAT = {c: lib for c, lib, _ in CATEGORIES}


def charger():
    with open(os.path.join(RACINE, "data", "produits.json"), encoding="utf-8") as f:
        produits = json.load(f)
    with open(os.path.join(RACINE, "data", "enseignes.json"), encoding="utf-8") as f:
        enseignes = json.load(f)
    with open(os.path.join(RACINE, "data", "amazon-produits.json"), encoding="utf-8") as f:
        catalogue_amazon = json.load(f)

    for produit in catalogue_amazon.get("produits", []):
        asin = produit["asin"]
        produits["produits"].append({
            "id": f"amazon-{asin.lower()}",
            "asin": asin,
            "enseigne": "Amazon",
            "affilie": True,
            "nom": produit["marque"],
            "type": produit["titre"],
            "categorie": produit["categorie"],
            "caracteristiques": produit["details"],
            "prix_affiche": None,
            "prix": None,
            "url": f"https://www.amazon.fr/dp/{asin}?tag=lesbeauxreper-21",
            "note": produit.get("etat_au_controle", ""),
            "points_forts": [],
            "points_faibles": [],
            "releve": catalogue_amazon["controle_le"],
        })
    return produits, enseignes


def url_enseigne(enseigne, categorie, requete):
    """URL la plus fiable : catégorie vérifiée si elle existe, sinon recherche."""
    cats = enseigne.get("categories") or {}
    if categorie in cats:
        url = cats[categorie]
    elif enseigne.get("repli_recherche"):
        url = enseigne["repli_recherche"].replace("{q}", requete.replace(" ", "+"))
    else:
        return ""  # aucune adresse vérifiée : mieux vaut pas de lien qu'un lien mort
    return url.replace("&", "&amp;")


def date_fr(iso):
    if not iso:
        return ""
    a, m, j = iso.split("-")
    return f"{j}/{m}/{a}"


def fiche(p):
    prix = p.get("prix")
    date = date_fr(p.get("releve"))
    pet = "".join(f"<li>{html.escape(str(x))}</li>" for x in (p.get("points_forts") or [])[:3])
    enseigne = str(p["enseigne"])
    rel = "sponsored nofollow noopener" if p.get("affilie") else "noopener noreferrer"
    lien = p.get("url")
    action = (
        f'<a class="cmp-link" href="{html.escape(str(lien), quote=True)}" rel="{rel}" target="_blank">'
        f'Voir chez {html.escape(enseigne)} ↗</a>'
        if lien else '<span class="cmp-off">Lien non disponible</span>'
    )
    recherche = " ".join(str(p.get(c, "")) for c in ("asin", "nom", "type", "caracteristiques"))
    identifiant = html.escape(str(p["id"]), quote=True)
    categorie = html.escape(str(p["categorie"]), quote=True)
    enseigne_attr = html.escape(enseigne, quote=True)
    prix_attr = f' data-prix="{html.escape(str(prix), quote=True)}"' if prix is not None else ""
    if prix is None:
        if p.get("affilie"):
            motif_prix = "vérifier l'offre actuelle sur Amazon"
        elif date:
            motif_prix = f"aucun prix affiché · fiche consultée le {date}"
        else:
            motif_prix = "aucun relevé récent · vérifier la fiche du marchand"
        prix_html = (
            '<p class="cmp-price cmp-price-unavailable">Prix non affiché'
            f'<small>{html.escape(motif_prix)}</small></p>'
        )
    else:
        date_libelle = "fiche consultée le" if p.get("affilie") else "relevé le"
        prix_html = (
            f'<p class="cmp-price">{html.escape(str(p.get("prix_affiche") or "—"))}'
            f'<small>{date_libelle} {date}</small></p>'
        )
    return (
        f'<article class="cmp-card" data-cat="{categorie}" data-shop="{enseigne_attr}" data-id="{identifiant}"'
        f'{prix_attr} data-search="{html.escape(recherche, quote=True)}">'
        f'<div class="cmp-head"><span class="cmp-brand">{html.escape(str(p["nom"]))}</span>'
        f'<span class="cmp-shop">{html.escape(enseigne)}</span></div>'
        f'<p class="cmp-type">{html.escape(str(p["type"]))}</p>'
        f'<p class="cmp-spec">{html.escape(str(p.get("caracteristiques", "")))}</p>'
        f'{prix_html}'
        f'<ul class="cmp-points">{pet}</ul>'
        f'<label class="cmp-pick"><input class="cmp-cb" type="checkbox" value="{identifiant}"> Comparer</label>'
        f'{action}</article>'
    )


def tops(produits):
    """Une liste complète par catégorie; les prix absents restent en fin de liste."""
    blocs = []
    for cat, libelle, _ in CATEGORIES:
        items = [p for p in produits if p["categorie"] == cat]
        if not items:
            continue
        items = sorted(items, key=lambda p: (p.get("prix") is None, p.get("prix") or 0))
        lignes = "".join(
            f'<li><strong>{html.escape(str(p["nom"]))}</strong> '
            f'{html.escape(str(p["type"]))} — '
            f'{html.escape(str(p.get("caracteristiques", "")))} · '
            f'{html.escape(str(p.get("prix_affiche") or "prix non affiché"))} '
            f'<span class="cmp-shop">({html.escape(str(p["enseigne"]))})</span></li>'
            for p in items
        )
        blocs.append(
            f'<details class="cmp-top"><summary>Références {libelle.lower()} '
            f'({len(items)} fiche{"s" if len(items) > 1 else ""})'
            f'</summary><ol class="cmp-top-list">{lignes}</ol></details>'
        )
    return blocs


def blocs_enseignes(enseignes):
    html = []
    for code, e in enseignes["enseignes"].items():
        liens = []
        for cat, libelle, requete in CATEGORIES:
            url = url_enseigne(e, cat, requete)
            if not url:
                continue
            rel = "sponsored nofollow noopener" if e["affilie"] else "noopener noreferrer"
            liens.append(f'<li><a href="{url}" rel="{rel}" target="_blank">{libelle} ↗</a></li>')
        if not liens:
            liens.append('<li class="cmp-off">Lien non disponible : aucune adresse vérifiée.</li>')
        if e["affilie"]:
            note = '<p class="cmp-note">Lien affilié : une commission peut être versée au site, sans changer le prix.</p>'
        elif not e.get("prix_publies"):
            note = '<p class="cmp-note">Aucun prix affiché : pas de source de prix fiable pour cette enseigne.</p>'
        else:
            note = ""
        nom = e["nom"].replace("&", "&amp;")
        html.append(
            f'<article class="cmp-shop-card"><h3>{nom}</h3>'
            f'<ul class="cmp-shop-links">{"".join(liens)}</ul>{note}</article>'
        )
    return html


def page(cartes, blocs_top, shops, enseignes_cartes):
    nb = len(cartes)
    options_enseignes = "".join(
        f'<option value="{html.escape(nom, quote=True)}">{html.escape(nom)}</option>'
        for nom in enseignes_cartes
    )
    # Le <head> est assemblé à part : les accolades du JSON-LD cassent une f-string.
    head = (
        '<html lang="fr"><head><meta charset="utf-8">'
        '<meta content="width=device-width,initial-scale=1" name="viewport">'
        '<meta content="Comparez des produits IKEA, Amazon et d’autres enseignes : filtres par catégorie, affichage Top N et comparaison côte à côte." name="description">'
        '<title>Comparer les produits — Les Beaux Repères</title>'
        '<link href="/styles-ec1b9fee.css" rel="stylesheet">'
        '<script defer src="/app-025a10b6.js"></script>'
        '<script defer src="/comparateur.js"></script>'
        '<link href="https://tubular-nougat-709f97.netlify.app/comparer.html" rel="canonical">'
        '<link href="/favicon.svg" rel="icon" type="image/svg+xml">'
        '<meta content="Comparer les produits — Les Beaux Repères" property="og:title">'
        '<meta content="Filtres par catégorie et enseigne, Top N et comparaison côte à côte." property="og:description">'
        '<meta content="https://tubular-nougat-709f97.netlify.app/comparer.html" property="og:url">'
        '<meta content="website" property="og:type">'
        '<meta content="Les Beaux Repères" property="og:site_name">'
        '<meta content="fr_FR" property="og:locale">'
        '<script type="application/ld+json">'
        '{"@context":"https://schema.org","@type":"CollectionPage",'
        '"name":"Comparer les produits — Les Beaux Repères",'
        '"url":"https://tubular-nougat-709f97.netlify.app/comparer.html",'
        '"inLanguage":"fr-FR",'
        '"description":"Comparateur de tapis, plaids, rideaux et luminaires : critères, prix relevés avec leur date et liens vers les enseignes.",'
        '"isPartOf":{"@type":"WebSite","name":"Les Beaux Repères","url":"https://tubular-nougat-709f97.netlify.app/"}}'
        '</script></head><body>'
    )

    nav = (
        '<a class="skip" href="#main">Aller au contenu</a>'
        '<header class="site-header"><div class="shell header-inner">'
        '<a class="brand" href="/index.html"><span aria-hidden="true" class="brand-mark">⌂</span>'
        '<span>LES BEAUX<span class="brand-second">REPÈRES</span></span></a>'
        '<nav aria-label="Navigation principale" class="desktop-nav">'
        '<a href="/index.html#guides">Les guides</a>'
        '<a href="/comparer.html" aria-current="page">Comparer</a>'
        '<a href="/amazon.html">Amazon</a>'
        '</nav><a class="header-cta" href="/index.html">Retour à l’accueil ↗</a>'
        '<button aria-controls="mobile-nav" aria-expanded="false" aria-label="Ouvrir le menu" '
        'class="menu-toggle" type="button"><span></span><span></span></button></div>'
        '<nav aria-label="Navigation mobile" class="mobile-nav" hidden id="mobile-nav">'
        '<a href="/index.html#guides">Les guides</a><a href="/comparer.html">Comparer</a>'
        '<a href="/amazon.html">Amazon</a></nav></header>'
    )

    options_cat = "".join(f'<option value="{c}">{l}</option>' for c, l, _ in CATEGORIES)

    corps = f'''<main class="shell" id="main">
<div class="eyebrow"><span class="eyebrow-line"></span> COMPARER</div>
<h1>Comparer avant d’acheter</h1>
<p class="cmp-intro">Recherchez par marque, nom ou ASIN, filtrez par catégorie, puis choisissez combien de fiches afficher. Cochez deux références pour une comparaison côte à côte. <strong>Les prix Amazon ne sont pas affichés</strong>; les autres prix affichés portent leur date de relevé. Ce comparateur aide à examiner les informations disponibles, pas à présenter les produits comme testés.</p>

<section class="cmp-controls" aria-label="Filtres du comparateur">
  <div class="cmp-row">
    <label for="cmp-query">Rechercher</label>
    <input id="cmp-query" type="search" autocomplete="off" placeholder="Marque, produit, dimensions ou ASIN">
    <label for="cmp-cat">Catégorie</label>
    <select id="cmp-cat"><option value="tout">Tout</option>{options_cat}</select>
    <label for="cmp-shop">Enseigne</label>
    <select id="cmp-shop"><option value="tout">Toutes</option>{options_enseignes}</select>
    <label for="cmp-n">Afficher</label>
    <select id="cmp-n"><option value="1">Top 1</option><option value="2">Top 2</option><option value="3">Top 3</option><option value="5">Top 5</option><option value="10">Top 10</option><option value="20">Top 20</option><option value="50">Top 50</option><option value="100">Top 100</option><option value="999999" selected>Tout</option></select>
    <label for="cmp-sort">Trier par</label>
    <select id="cmp-sort"><option value="note">Ordre de la sélection</option><option value="prix-asc">Prix croissant</option><option value="prix-desc">Prix décroissant</option></select>
  </div>
  <p class="cmp-status" id="cmp-status" role="status">Références affichées : {nb}.</p>
</section>

<h2>Toutes les références à comparer</h2>
<div class="cmp-grid" id="cmp-grid">
{chr(10).join(cartes)}
</div>

<section class="cmp-compare" id="cmp-compare" hidden>
  <h2>Comparaison côte à côte</h2>
  <div class="cmp-table-wrap"><table class="cmp-table" id="cmp-table"></table></div>
  <button class="button button-dark" id="cmp-clear" type="button">Effacer la sélection</button>
</section>

<h2>Références par catégorie</h2>
<p>La liste ci-dessous comprend toutes les fiches de chaque catégorie. Dans le comparateur, utilisez « Top N » pour limiter les cartes affichées; les prix inconnus sont laissés vides, jamais estimés.</p>
<div class="cmp-tops">{chr(10).join(blocs_top)}</div>

<h2>Chercher chez d’autres enseignes</h2>
<p>Mêmes mots-clés, plusieurs boutiques. Les prix varient : vérifiez toujours sur la fiche du vendeur. Un prix n’est affiché que lorsqu’il dispose d’un relevé daté; les prix Amazon et ceux des autres références à revalider restent vides.</p>
<div class="cmp-shops">{chr(10).join(shops)}</div>

<p class="cmp-note"><strong>Les prix IKEA affichés ont été relevés le 27 novembre 2026.</strong> Ils peuvent changer; vérifiez le prix final chez le vendeur. Aucun prix Amazon n’est recopié et les prix des autres références restent vides tant qu’ils ne sont pas revalidés. Les produits ne sont pas testés par nos soins. Les liens Amazon sont affiliés : une commission peut être versée au site, sans changer le prix payé. <strong>Portée Amazon :</strong> les fiches présentées ne sont pas exhaustives; avec le seul identifiant Partenaire, sans accès à une API ou à un flux produit autorisé, une couverture vérifiable de 80 % du catalogue ne peut pas être garantie.</p>
<p><a class="back-link" href="/index.html">← Retour à l’accueil</a></p>
</main>'''

    pied = (
        '<footer class="site-footer"><div class="shell footer-bottom">'
        '<span class="affiliate-disclosure">En tant que Partenaire Amazon, Les Beaux Repères perçoit un bénéfice '
        'sur les achats remplissant les conditions requises.</span><span>© 2026 Les Beaux Repères</span>'
        '<a href="/mentions.html">Mentions &amp; transparence</a>'
        '<a href="/a-propos.html">À propos et méthode</a>'
        '<a href="/contact.html">Contact</a></div></footer></body></html>'
    )

    return "<!DOCTYPE html>\n" + head + nav + corps + pied


def main():
    produits, enseignes = charger()
    fiches = [fiche(p) for p in produits["produits"]]
    blocs_top = tops(produits["produits"])
    shops = blocs_enseignes(enseignes)
    noms_enseignes = sorted({p["enseigne"] for p in produits["produits"]})
    chemin = os.path.join(RACINE, "comparer.html")
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(page(fiches, blocs_top, shops, noms_enseignes))
    print(f"comparer.html écrit : {len(fiches)} fiches, {len(blocs_top)} tops, {len(shops)} enseignes")


if __name__ == "__main__":
    main()
