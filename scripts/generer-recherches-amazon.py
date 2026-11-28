#!/usr/bin/env python3
"""Génère une page de recherches Amazon affiliées, sans prix ni faux produits."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://tubular-nougat-709f97.netlify.app/"
TAG_ATTENDU = "lesbeauxreper-21"
DATE_SITEMAP = "2026-11-27"


def combinaison(prefixe: str, premiers: list[str], seconds: list[str]) -> list[str]:
    return [f"{prefixe} {a} {b}".strip() for a in premiers for b in seconds]


GROUPES = [
    (
        "tapis", "Tapis", [
            ("Formats et couleurs du salon", combinaison(
                "tapis salon",
                ["120x170", "140x200", "160x230", "200x290", "200x300"],
                ["beige", "écru", "gris", "terracotta", "vert sauge"],
            )),
            ("Matières et formes", combinaison(
                "tapis",
                ["en laine", "en coton", "en jute", "en sisal", "en polypropylène"],
                ["beige", "écru", "rond", "rectangulaire", "tissé à plat"],
            )),
            ("Pièces et usages", [
                "tapis de couloir long", "tapis couloir 80x300", "tapis d'entrée antidérapant",
                "tapis entrée lavable", "tapis rond salon 120 cm", "tapis rond beige 160 cm",
                "tapis sous table basse", "tapis sous canapé antidérapant", "tapis salon petit espace",
                "tapis salon facile à entretenir", "tapis lavable en machine salon",
                "tapis chambre à poils courts", "tapis descente de lit coton",
                "tapis enfant lavable salon", "tapis chambre enfant antidérapant",
                "tapis animaux poils courts", "tapis pour chien facile à nettoyer",
                "tapis extérieur balcon", "tapis extérieur terrasse", "tapis cuisine lavable antidérapant",
                "tapis bureau antidérapant", "tapis coton tissé à plat", "tapis jute entrée",
                "paillasson intérieur", "sous tapis antidérapant",
            ]),
        ],
    ),
    (
        "plaids", "Plaids", [
            ("Matières et couleurs", combinaison(
                "plaid",
                ["polaire", "coton", "laine", "sherpa", "gaze de coton"],
                ["beige", "écru", "gris", "vert sauge", "terracotta"],
            )),
            ("Formats et styles", combinaison(
                "plaid",
                ["130x170", "150x200", "180x220", "220x240", "240x260"],
                ["à franges", "épais", "léger", "réversible", "pour canapé"],
            )),
            ("Canapé, fauteuil et lit", [
                "plaid pour canapé d'angle", "plaid grande taille canapé",
                "plaid lavable en machine canapé", "plaid doux canapé salon",
                "plaid épais canapé hiver", "plaid léger canapé été", "plaid fauteuil lecture",
                "plaid décoratif canapé beige", "jeté de canapé coton lavable",
                "jeté de canapé grande taille", "couverture polaire canapé",
                "couverture laine canapé", "plaid réversible canapé", "plaid à carreaux canapé",
                "plaid rayé canapé", "plaid style berbère canapé", "plaid tissé canapé",
                "plaid à pompons canapé", "plaid bout de lit une personne",
                "jeté de lit deux personnes", "couverture de canapé lavable",
                "plaid pour méridienne canapé", "plaid canapé gris clair", "plaid canapé écru",
                "plaid canapé vert sauge",
            ]),
        ],
    ),
    (
        "rideaux", "Rideaux", [
            ("Occultants : dimensions et couleurs", combinaison(
                "rideau occultant",
                ["140x240", "140x260", "135x250", "145x250", "280x260"],
                ["beige", "blanc", "gris", "vert sauge", "terracotta"],
            )),
            ("Matières et finitions", combinaison(
                "rideau",
                ["en lin", "en velours", "en coton", "thermique", "voilage"],
                ["beige", "blanc", "à oeillets", "à ruflette", "pour chambre"],
            )),
            ("Fenêtres et pièces", [
                "rideau occultant chambre beige", "rideau occultant chambre noir",
                "rideau occultant salon", "rideau thermique fenêtre", "rideau isolant fenêtre froid",
                "rideau double épaisseur thermique", "rideau baie vitrée 300 cm",
                "rideau grande fenêtre salon", "rideau court cuisine fenêtre",
                "voilage blanc 140x240", "voilage lin beige salon", "voilage deux panneaux salon",
                "rideau occultant deux panneaux", "rideau sans perçage fenêtre",
                "rideau à oeillets 140x240", "rideau ruflette 140x250",
                "rideaux velours beige salon", "rideau rose chambre", "rideau blanc salon léger",
                "rideau gris occultant salon", "store rideau tamisant salon",
                "double rideau avec voilage", "tringle rideau extensible", "embrasse rideau aimantée",
                "doublure thermique rideau",
            ]),
        ],
    ),
    (
        "lumieres", "Lumières", [
            ("Lampes et couleurs", combinaison(
                "",
                ["lampadaire liseuse", "lampadaire arc", "lampe à poser", "lampe de chevet", "applique murale"],
                ["bois", "noir", "blanc", "laiton", "rotin"],
            )),
            ("Éclairage du salon et de la chambre", combinaison(
                "",
                ["lampe de table", "lampe liseuse", "lampe sur pied", "applique murale", "lampe de bureau"],
                ["avec abat-jour tissu", "à intensité réglable", "avec variateur", "tactile", "sans fil rechargeable"],
            )),
            ("Ampoules et éclairage d'appoint", [
                "ampoule LED E27 blanc chaud 2700K", "ampoule LED E14 blanc chaud",
                "ampoule connectée E27 dimmable", "ampoule LED filament ambré",
                "ampoule GU10 LED blanc chaud", "ruban LED USB 3 m", "ruban LED connecté salon",
                "guirlande lumineuse intérieur salon", "guirlande lumineuse à piles",
                "lampe rechargeable sans fil table", "lampe de chevet tactile",
                "lampe de lecture pince réglable", "veilleuse décorative salon",
                "éclairage indirect meuble TV LED", "éclairage LED sous étagère USB",
                "plafonnier LED salon dimmable", "plafonnier bois chambre",
                "applique murale salon orientable", "applique murale liseuse chambre",
                "lampadaire liseuse avec variateur", "lampadaire trépied salon",
                "lampe à poser céramique salon", "lampe vintage salon métal",
                "lampe de table rotin salon", "guirlande LED blanc chaud décoration",
            ]),
        ],
    ),
]


def toutes_les_recherches() -> list[tuple[str, str, str, str]]:
    lignes = []
    for slug, categorie, sous_groupes in GROUPES:
        for titre, recherches in sous_groupes:
            if len(recherches) != 25:
                raise ValueError(f"{categorie} / {titre}: attendu 25 recherches, reçu {len(recherches)}")
            for recherche in recherches:
                lignes.append((slug, categorie, titre, recherche))
    normalisees = [" ".join(recherche.casefold().split()) for _, _, _, recherche in lignes]
    if len(lignes) != 300 or len(set(normalisees)) != 300:
        raise ValueError(f"Attendu 300 recherches distinctes; reçu {len(lignes)}")
    return lignes


def generer_selection_produits() -> tuple[str, int]:
    """Construit des liens directs à partir du catalogue de références à vérifier."""
    catalogue = json.loads((ROOT / "data/amazon-produits.json").read_text(encoding="utf-8"))
    if catalogue.get("controle_le") is not None:
        raise ValueError("Ne pas publier de date de contrôle Amazon non revalidée.")

    produits = catalogue.get("produits")
    categories = {slug: nom for slug, nom, _ in GROUPES}
    if not isinstance(produits, list) or not produits:
        raise ValueError("Le catalogue de fiches Amazon est vide ou invalide.")

    asins: set[str] = set()
    par_categorie: dict[str, list[dict[str, str]]] = {slug: [] for slug in categories}
    for produit in produits:
        if not isinstance(produit, dict):
            raise ValueError("Chaque fiche du catalogue Amazon doit être un objet JSON.")
        asin = produit.get("asin", "")
        categorie = produit.get("categorie", "")
        if not isinstance(asin, str) or not re.fullmatch(r"[A-Z0-9]{10}", asin):
            raise ValueError(f"ASIN Amazon invalide : {asin!r}")
        if not isinstance(categorie, str):
            raise ValueError(f"Catégorie Amazon invalide pour {asin} : {categorie!r}")
        if asin in asins:
            raise ValueError(f"ASIN Amazon dupliqué : {asin}")
        asins.add(asin)
        if categorie not in par_categorie:
            raise ValueError(f"Catégorie Amazon inconnue pour {asin} : {categorie!r}")
        for champ in ("marque", "titre", "details"):
            if not isinstance(produit.get(champ), str) or not produit[champ].strip():
                raise ValueError(f"Champ {champ!r} manquant pour l'ASIN {asin}.")
        par_categorie[categorie].append(produit)

    if any(not fiches for fiches in par_categorie.values()):
        raise ValueError("Chaque catégorie doit contenir au moins une fiche produit à consulter.")

    groupes_html = []
    for slug, nom in categories.items():
        fiches = par_categorie[slug]
        libelle_fiches = "fiche" if len(fiches) == 1 else "fiches"
        cartes = []
        for produit in fiches:
            url = f"https://www.amazon.fr/dp/{produit['asin']}?tag={TAG_ATTENDU}"
            cartes.append(
                '<li><article class="amazon-product-card">'
                '<p class="amazon-product-brand">' + html.escape(produit["marque"]) + '</p>'
                '<h4>' + html.escape(produit["titre"]) + '</h4>'
                '<p class="amazon-product-details">' + html.escape(produit["details"]) + '</p>'
                '<a class="amazon-product-link" href="' + html.escape(url, quote=True) + '" '
                'rel="sponsored nofollow noopener" target="_blank">'
                'Voir la fiche — Partenaire Amazon ↗</a></article></li>'
            )
        groupes_html.append(
            f'<section class="amazon-product-group" aria-labelledby="selection-{slug}">'
            f'<h3 id="selection-{slug}">{html.escape(nom)} <small>{len(fiches)} {libelle_fiches}</small></h3>'
            '<ul class="amazon-product-grid" data-amazon-products="' + slug + '">'
            + "".join(cartes) + '</ul></section>'
        )

    selection = (
        '<section class="amazon-selection" id="selection" aria-labelledby="titre-selection">'
        f'<h2 id="titre-selection">Fiches produits à consulter <small>{len(produits)} fiches</small></h2>'
        '<p>Voici des liens directs vers des références à vérifier sur Amazon.fr. Titres, caractéristiques, '
        'variantes, vendeurs et disponibilités peuvent évoluer : consulte la fiche avant de commander. '
        'Cette sélection n’est ni exhaustive, ni un classement, ni un test par Les Beaux Repères.</p>'
        '<div class="amazon-product-groups">' + "".join(groupes_html) + '</div></section>'
    )
    return selection, len(produits)


def generer_page() -> str:
    configuration = json.loads((ROOT / "data/enseignes.json").read_text(encoding="utf-8"))
    amazon = configuration["enseignes"]["amazon"]
    modele = amazon.get("repli_recherche", "")
    if not amazon.get("affilie") or "{q}" not in modele or f"tag={TAG_ATTENDU}" not in modele:
        raise ValueError("Le modèle Amazon ne porte pas l'identifiant partenaire configuré.")

    selection_html, nombre_produits = generer_selection_produits()
    liens_par_groupe: dict[tuple[str, str], list[str]] = {}
    for slug, categorie, titre, recherche in toutes_les_recherches():
        url = modele.replace("{q}", quote_plus(recherche))
        if not url.startswith("https://www.amazon.fr/s?k=") or f"tag={TAG_ATTENDU}" not in url:
            raise ValueError(f"Lien Amazon inattendu : {url}")
        liens_par_groupe.setdefault((slug, titre), []).append(
            '<li data-amazon-item><a href="' + html.escape(url, quote=True) + '" '
            'rel="sponsored nofollow noopener" target="_blank">'
            + html.escape(recherche[0].upper() + recherche[1:])
            + ' — rechercher sur Amazon ↗</a></li>'
        )

    sections = []
    for slug, categorie, sous_groupes in GROUPES:
        contenu_groupes = []
        for titre, _ in sous_groupes:
            items = liens_par_groupe[(slug, titre)]
            contenu_groupes.append(
                '<details data-amazon-group><summary>' + html.escape(titre)
                + f' — {len(items)} recherches</summary><ul class="cmp-shop-links">'
                + "".join(items) + "</ul></details>"
            )
        sections.append(
            f'<section id="{slug}" aria-labelledby="titre-{slug}">'
            f'<h2 id="titre-{slug}">{html.escape(categorie)} <small>75 recherches</small></h2>'
            + "".join(contenu_groupes) + "</section>"
        )

    schema = json.dumps({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "300 recherches Amazon pour la maison — Les Beaux Repères",
        "url": SITE + "amazon.html",
        "inLanguage": "fr-FR",
        "description": "300 recherches et des fiches directes classées par tapis, plaids, rideaux et lumières. Aucun prix n'est affiché.",
        "isPartOf": {"@type": "WebSite", "name": "Les Beaux Repères", "url": SITE},
    }, ensure_ascii=False, separators=(",", ":"))

    return f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="300 recherches et {nombre_produits} fiches Amazon pour tapis, plaids, rideaux et lumières. Liens affiliés signalés, sans prix recopiés.">
<title>300 recherches Amazon pour la maison — Les Beaux Repères</title>
<link href="/styles-ec1b9fee.css" rel="stylesheet"><link href="/amazon-selection.css" rel="stylesheet"><script defer src="/app-025a10b6.js"></script>
<link rel="canonical" href="{SITE}amazon.html"><link href="/favicon.svg" rel="icon" type="image/svg+xml">
<meta property="og:title" content="300 recherches Amazon pour la maison — Les Beaux Repères">
<meta property="og:description" content="Tapis, plaids, rideaux et lumières : recherches et fiches Amazon, sans prix recopiés.">
<meta property="og:url" content="{SITE}amazon.html"><meta property="og:type" content="website">
<meta property="og:site_name" content="Les Beaux Repères"><meta property="og:locale" content="fr_FR">
<script type="application/ld+json">{schema}</script></head><body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="site-header"><div class="shell header-inner">
<a class="brand" href="/index.html"><span aria-hidden="true" class="brand-mark">⌂</span><span>LES BEAUX<span class="brand-second">REPÈRES</span></span></a>
<nav aria-label="Navigation principale" class="desktop-nav"><a href="/index.html#guides">Les guides</a><a href="/comparer.html">Comparer</a><a href="/amazon.html" aria-current="page">Amazon</a></nav>
<a class="header-cta" href="/comparer.html">Comparer les références ↗</a>
<button class="menu-toggle" type="button" aria-controls="mobile-nav" aria-expanded="false" aria-label="Ouvrir le menu"><span></span><span></span></button></div>
<nav class="mobile-nav" aria-label="Navigation mobile" id="mobile-nav" hidden><a href="/index.html#guides">Les guides</a><a href="/comparer.html">Comparer</a><a href="/amazon.html" aria-current="page">Amazon</a></nav></header>
<main class="shell legal-main" id="main"><div class="eyebrow"><span class="eyebrow-line"></span> RECHERCHES PARTENAIRES</div>
<h1>300 recherches Amazon pour la maison</h1>
<p>Choisis une fiche directe ou un thème puis ouvre les liens sur Amazon. Les recherches renvoient des résultats, pas des produits testés ni des recommandations précises. Les références et leurs caractéristiques ne sont pas actualisées en direct : vérifie toujours le vendeur, le prix, les dimensions et la disponibilité avant d’acheter.</p>
<p><strong>Liens affiliés Amazon :</strong> les recherches et fiches ci-dessous portent l’identifiant partenaire du site. Si tu achètes après avoir cliqué, une commission peut être versée au site, sans changer le prix que tu paies. Aucun prix Amazon n’est recopié ici.</p>
<p><strong>Portée du catalogue :</strong> cette page propose 300 pistes de recherche et {nombre_produits} fiches directes, pas un inventaire exhaustif. Avec le seul identifiant Partenaire Amazon, sans accès à une API ou à un flux produit autorisé, nous ne pouvons pas recenser ni maintenir une couverture vérifiable de 80 % de tous les produits Amazon.</p>
<nav aria-label="Accès rapide Amazon"><p><a href="#selection">Fiches produits ({nombre_produits})</a> · <a href="#tapis">Tapis (75 recherches)</a> · <a href="#plaids">Plaids (75 recherches)</a> · <a href="#rideaux">Rideaux (75 recherches)</a> · <a href="#lumieres">Lumières (75 recherches)</a></p></nav>
<div class="simple-search"><label for="amazon-filter">Filtrer les 300 recherches</label><div class="simple-search-row"><input id="amazon-filter" type="search" autocomplete="off" placeholder="Ex. beige, lavable, 160x230"></div><p id="amazon-status" role="status">300 recherches réparties en 12 rubriques. Ouvre une rubrique pour afficher ses liens.</p></div>
<div class="article-content">{selection_html}{''.join(sections)}
<p class="shop-note"><strong>À savoir :</strong> Amazon peut modifier les prix et les stocks à tout moment. Aucun prix ni avis Amazon n’est affiché sur cette page. Pour connaître les conditions exactes de rémunération, consulte ton tableau de bord Amazon Partenaires.</p>
<p><a class="back-link" href="/comparer.html">← Retour au comparateur</a></p></div></main>
<footer class="site-footer"><div class="shell footer-bottom"><span class="affiliate-disclosure">En tant que Partenaire Amazon, Les Beaux Repères perçoit un bénéfice sur les achats remplissant les conditions requises.</span><span>© 2026 Les Beaux Repères</span><a href="/comparer.html">Comparer</a><a href="/mentions.html">Mentions &amp; transparence</a><a href="/index.html">Accueil</a></div></footer>
<script>
(function () {{
  var champ = document.getElementById('amazon-filter');
  var status = document.getElementById('amazon-status');
  var groupes = Array.prototype.slice.call(document.querySelectorAll('details[data-amazon-group]'));
  function normaliser(texte) {{ return texte.toLocaleLowerCase('fr-FR').normalize('NFD').replace(/[\\u0300-\\u036f]/g, ''); }}
  champ.addEventListener('input', function () {{
    var terme = normaliser(champ.value.trim());
    var visibles = 0;
    groupes.forEach(function (groupe) {{
      var elements = Array.prototype.slice.call(groupe.querySelectorAll('[data-amazon-item]'));
      var dansGroupe = 0;
      elements.forEach(function (element) {{
        var ok = !terme || normaliser(element.textContent).indexOf(terme) !== -1;
        element.hidden = !ok;
        if (ok) {{ visibles++; dansGroupe++; }}
      }});
      groupe.hidden = dansGroupe === 0;
      if (terme) groupe.open = dansGroupe > 0;
      else groupe.open = false;
    }});
    status.textContent = terme ? visibles + ' recherche(s) correspondante(s).' : '300 recherches réparties en 12 rubriques. Ouvre une rubrique pour afficher ses liens.';
  }});
}})();
</script></body></html>'''


def ajouter_navigation() -> int:
    """Ajoute un accès à la page dans les menus desktop et mobile existants."""
    nb = 0
    motif_nav = re.compile(
        r'(<nav\b(?=[^>]*class="[^"]*\b(?P<type>desktop-nav|mobile-nav)\b[^"]*")[^>]*>)'
        r'(.*?)</nav>', re.S
    )
    motif_comparer = re.compile(r'<a\b(?=[^>]*href="(?:/)?comparer\.html")[^>]*>.*?</a>', re.S)
    for chemin in sorted(list(ROOT.glob("*.html")) + list((ROOT / "articles").glob("*.html"))):
        texte = chemin.read_text(encoding="utf-8")
        if 'href="/amazon.html"' in texte or 'href="amazon.html"' in texte:
            continue

        def modifier(match: re.Match) -> str:
            nonlocal nb
            prefixe, corps = match.group(1), match.group(3)
            if "amazon.html" in corps:
                return match.group(0)
            lien_comparer = motif_comparer.search(corps)
            if not lien_comparer:
                return match.group(0)
            href = "amazon.html" if chemin.name == "apercu-comparateur.html" else "/amazon.html"
            nouveau = lien_comparer.group(0) + f'<a href="{href}">Amazon</a>'
            nb += 1
            return prefixe + motif_comparer.sub(lambda _: nouveau, corps, count=1) + "</nav>"

        modifie = motif_nav.sub(modifier, texte)
        if modifie != texte:
            chemin.write_text(modifie, encoding="utf-8")
    return nb


def ajouter_sitemap() -> bool:
    chemin = ROOT / "sitemap.xml"
    texte = chemin.read_text(encoding="utf-8")
    url = SITE + "amazon.html"
    bloc_url = re.compile(r"<url>(?:(?!</url>).)*?<loc>" + re.escape(url) + r"</loc>.*?</url>", re.S)
    match = bloc_url.search(texte)
    if match:
        ancien = match.group(0)
        nouveau, remplacements = re.subn(
            r"<lastmod>[^<]*</lastmod>",
            f"<lastmod>{DATE_SITEMAP}</lastmod>",
            ancien,
            count=1,
        )
        if not remplacements:
            nouveau = ancien.replace("<url>", f"<url><lastmod>{DATE_SITEMAP}</lastmod>", 1)
        if nouveau == ancien:
            return False
        chemin.write_text(texte.replace(ancien, nouveau, 1), encoding="utf-8")
        return True
    entree = f"<url><lastmod>{DATE_SITEMAP}</lastmod><loc>{url}</loc></url>"
    if "</urlset>" not in texte:
        raise ValueError("sitemap.xml ne contient pas de balise de fermeture urlset")
    chemin.write_text(texte.replace("</urlset>", entree + "</urlset>", 1), encoding="utf-8")
    return True


def generer_section_accueil() -> str:
    """Construit une section Amazon avec des liens à vérifier sur la fiche marchande."""
    catalogue = json.loads((ROOT / "data/amazon-produits.json").read_text(encoding="utf-8"))
    if catalogue.get("controle_le") is not None:
        raise ValueError("Ne pas afficher de date de contrôle Amazon non revalidée.")
    categories = {slug: nom for slug, nom, _ in GROUPES}
    cartes = []
    for produit in catalogue["produits"]:
        slug = produit["categorie"]
        nom_categorie = categories[slug]
        filtre = "lumières" if slug == "lumieres" else slug
        asin = produit["asin"]
        url = f"https://www.amazon.fr/dp/{asin}?tag={TAG_ATTENDU}"
        recherche = " ".join((asin, produit["marque"], produit["titre"], produit["details"], "Amazon"))
        cartes.append(
            f'<article class="offer-card amazon-home-card" data-cat="{html.escape(filtre, quote=True)}" '
            f'data-search="{html.escape(recherche, quote=True)}">'
            '<div class="offer-photo amazon-home-visual" aria-label="Visuel typographique, pas une photo du produit">'
            '<div class="product-reference">' + html.escape(produit["marque"]) + '</div>'
            '<span>Amazon · fiche directe</span></div>'
            '<div class="offer-body">'
            f'<p class="card-category">{html.escape(nom_categorie.upper())} · FICHE DIRECTE</p>'
            f'<h3>{html.escape(produit["titre"])}</h3>'
            f'<p>{html.escape(produit["details"])}</p>'
            f'<a class="button button-amazon" href="{html.escape(url, quote=True)}" '
            'rel="sponsored nofollow noopener" target="_blank">Voir sur Amazon '
            '<span aria-hidden="true">↗</span></a>'
            '<small>Prix non affiché · vérifier la fiche Amazon</small>'
            '</div></article>'
        )

    return (
        '<section class="shell offers-section amazon-home-section" id="selection-amazon">'
        '<div class="section-top"><div><div class="eyebrow"><span class="eyebrow-line"></span> '
        'SÉLECTION AMAZON</div><h2>Des fiches directes<br/><em>à comparer.</em></h2></div>'
        f'<p>{len(cartes)} fiches directes réparties entre tapis, plaids, rideaux et éclairage. '
        'Les photos, vendeurs, variantes, prix et disponibilités sont à vérifier sur la fiche marchande.</p></div>'
        '<div class="amazon-home-actions"><a class="button button-dark" href="/comparer.html">'
        'Comparer Amazon, IKEA et les autres ↗</a><a class="text-link" href="/amazon.html">'
        'Parcourir les 300 recherches Amazon ↗</a></div>'
        '<div class="offers-grid">' + "".join(cartes) + '</div>'
        '<div class="offers-notice"><strong>Liens affiliés Amazon :</strong> une commission peut être versée '
        'au site après un achat, sans changer le prix payé. Aucun prix Amazon n’est recopié et ces fiches '
        'ne sont pas des produits testés. Les cartes restent textuelles : aucune photo Amazon n’est copiée '
        'sur le site. <strong>Limites :</strong> cette sélection n’est pas exhaustive. Avec le seul '
        'identifiant Partenaire Amazon et sans accès à une API ou à un flux produit autorisé, une couverture '
        'vérifiable de 80 % du catalogue Amazon ne peut pas être garantie.</div></section>'
    )


def mettre_a_jour_accueil() -> None:
    debut = "<!-- AMAZON-HOME:START -->"
    fin = "<!-- AMAZON-HOME:END -->"
    chemin = ROOT / "index.html"
    texte = chemin.read_text(encoding="utf-8")
    motif = re.compile(re.escape(debut) + r".*?" + re.escape(fin), re.S)
    if not motif.search(texte):
        raise SystemExit("index.html : marqueurs de la section Amazon introuvables.")
    remplacement = debut + chr(10) + generer_section_accueil() + chr(10) + fin
    chemin.write_text(motif.sub(lambda _: remplacement, texte, count=1), encoding="utf-8")


def main() -> None:
    page = generer_page()
    liens = re.findall(r'<a href="https://www\.amazon\.fr/s\?k=[^"]*tag=lesbeauxreper-21', page)
    catalogue = json.loads((ROOT / "data/amazon-produits.json").read_text(encoding="utf-8"))
    nombre_produits = len(catalogue.get("produits", []))
    liens_produits = re.findall(
        r'<a\b[^>]*href="https://www\.amazon\.fr/dp/[A-Z0-9]{10}\?tag=lesbeauxreper-21"[^>]*>', page
    )
    if len(liens) != 300:
        raise SystemExit(f"Vérification interrompue : 300 liens de recherche attendus, {len(liens)} générés.")
    if len(liens_produits) != nombre_produits:
        raise SystemExit(
            f"Vérification interrompue : {nombre_produits} fiches directes attendues, {len(liens_produits)} générées."
        )
    if any('rel="sponsored nofollow noopener"' not in lien for lien in liens_produits):
        raise SystemExit("Vérification interrompue : une fiche directe ne porte pas les attributs rel attendus.")
    (ROOT / "amazon.html").write_text(page, encoding="utf-8")
    mettre_a_jour_accueil()
    menus = ajouter_navigation()
    sitemap_modifie = ajouter_sitemap()
    print(f"Page amazon.html générée avec {len(liens)} recherches et {len(liens_produits)} fiches affiliées.")
    print(f"Menus mis à jour : {menus} liens ; sitemap : {'mis à jour' if sitemap_modifie else 'déjà à jour'}.")


if __name__ == "__main__":
    main()
