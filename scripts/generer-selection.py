#!/usr/bin/env python3
"""Construit la sélection produits de l'accueil à partir de fiches IKEA vérifiées.

Règle absolue : une URL de fiche n'est publiée que si elle a été ouverte et vérifiée.
Sinon on renvoie vers la recherche IKEA, qui aboutit toujours à un résultat réel.

Chaque entrée ci-dessous a été relevée sur ikea.com/fr le 27 novembre 2026 :
nom, dimensions, coloris et prix. Aucune donnée n'est inventée ni extrapolée.
Pour ajouter un produit : ouvrir sa fiche IKEA, copier les informations exactes,
puis relancer `python3 scripts/generer-selection.py`.

Le script n'écrit que la section #selection de index.html, entre les bornes
balisées, afin de ne jamais toucher au reste de la page.
"""
import html
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE_RELEVE = '27 novembre 2026'

# (catégorie affichée, [(nom, description, dimensions, prix, url, note, couleur)])
PRODUITS = [
    ("Tapis", [
        ("TIPHEDE", "Tapis tissé à plat", "155 × 220 cm · noir/naturel", "17,99 €",
         "https://www.ikea.com/fr/fr/p/tiphede-tapis-tisse-a-plat-noir-naturel-20470047/",
         "100 % coton, lavable à 40 °C selon la notice. Le plus grand format de la série.", "sable"),
        ("TIPHEDE", "Tapis tissé à plat", "120 × 180 cm · naturel/noir", "9,99 €",
         "https://www.ikea.com/fr/fr/p/tiphede-tapis-tisse-a-plat-naturel-noir-40456757/",
         "Même tissage à plat, format plus petit : pratique pour une entrée ou un coin lecture.", "naturel"),
        ("ÄRENDE", "Tapis poils hauts", "120 × 180 cm · blanc cassé", "39,99 €",
         "https://www.ikea.com/fr/fr/p/aerende-tapis-poils-hauts-blanc-casse-10605075/",
         "Texture épaisse et douce. Existe aussi en 80 × 80 cm (14,99 €) et en gris ou orange.", "lin"),
        ("STOPP FILT", "Sous-couche antidérapante", "123 × 185 cm", "6,99 €",
         "https://www.ikea.com/fr/fr/p/stopp-filt-thibaude-tapis-avec-anti-derapant-90550210/",
         "À placer sous le tapis. Peut être découpée pour adapter son format.", "gris"),
    ]),
    ("Plaids", [
        ("VITMOSSA", "Plaid polaire recyclé", "120 × 160 cm · gris", "1,99 €",
         "https://www.ikea.com/fr/fr/p/vitmossa-plaid-gris-90304889/",
         "Le plaid le plus accessible du catalogue : format d’appoint pour un canapé.", "gris"),
        ("DAGGKÅPOR", "Plaid polaire", "130 × 170 cm · beige clair", "4,99 €",
         "https://www.ikea.com/fr/fr/p/daggkapor-plaid-beige-clair-20624592/",
         "Format plus couvrant, existe en plusieurs coloris. Prix exclusif magasin selon la fiche IKEA : à confirmer en ligne.", "beige"),
        ("ROSTLÖNN", "Plaid", "130 × 170 cm · anthracite", "9,99 €",
         "https://www.ikea.com/fr/fr/p/rostloenn-plaid-anthracite-40630422/",
         "Coloris anthracite, rose clair ou brun jaune selon la variante choisie.", "anthracite"),
        ("KLIPPOXEL", "Plaid à franges", "130 × 170 cm · orange/rose", "19,99 €",
         "https://www.ikea.com/fr/fr/p/klippoxel-plaid-orange-rose-vif-00591795/",
         "Polyester recyclé, extrémités à franges. Coloris vifs, plus décoratif que discret.", "terracotta"),
    ]),
    ("Rideaux", [
        ("BENGTA", "Rideau occultant, 1 pièce", "210 × 250 cm · beige", "11,99 €",
         "https://www.ikea.com/fr/fr/p/bengta-rideau-occultant-1-piece-beige-ruflette-20602137/",
         "Occultant, polyester recyclé. La fiche indique un tissu filtrant la lumière : ce n’est pas un rideau isolant certifié.", "beige"),
        ("SILVERLÖNN", "Voilage, 2 pièces", "145 × 250 cm · blanc", "19,99 €",
         "https://www.ikea.com/fr/fr/p/silverloenn-voilage-2-pieces-blanc-ruflette-60491038/",
         "Voilage 100 % coton, passe-tringle. Laisse passer la lumière : à associer à un rideau occultant.", "blanc"),
        ("GINSTMOTT", "Rideaux, 2 pièces", "145 × 250 cm · beige", "24,99 €",
         "https://www.ikea.com/fr/fr/p/ginstmott-rideaux-2-pieces-beige-ruflette-80597171/",
         "Tissu filtrant, polyester recyclé résistant à la décoloration selon la fiche.", "beige"),
    ]),
    ("Lumières", [
        ("RÖDFLIK", "Lampadaire liseuse", "gris vert", "29,99 €",
         "https://www.ikea.com/fr/fr/p/roedflik-lampadaire-liseuse-gris-vert-90563571/",
         "Bras orientable : éclaire la page sans éblouir le reste de la pièce. Ampoule vendue séparément.", "vert"),
        ("KABBLEKA", "Baguette LED USB", "3 m · intensité réglable", "9,99 €",
         "https://www.ikea.com/fr/fr/p/kabbleka-baguette-lum-led-av-connect-usb-intensite-lumineuse-reglable-70594601/",
         "Éclairage indirect à coller. À placer hors de portée des enfants et loin des textiles.", "blanc"),
        ("GLADOM", "Table/plateau", "45 × 53 cm · noir", "14,99 €",
         "https://www.ikea.com/fr/fr/p/gladom-table-plateau-noir-50411990/",
         "Plateau amovible : sert de support de lampe ou de table d’appoint près du canapé.", "noir"),
    ]),
]

BADGES = {"sable": "#d9cbb5", "naturel": "#cfc3ad", "ivoire": "#e8e3d8", "lin": "#ddd3c2",
          "gris": "#b9b7b1", "beige": "#ddd0b8", "anthracite": "#5d6064", "terracotta": "#c26f4e",
          "vert": "#8b9a86", "blanc": "#f2efe8", "noir": "#3a3a37"}


def carte(nom, type_produit, dimensions, prix, url, note, couleur):
    return (
        '<article class="offer-card" data-cat="<CAT>">'
        '<div class="offer-photo" style="background:' + BADGES[couleur] + '">'
        '<div aria-label="Référence ' + html.escape(nom) + '" class="product-reference">'
        + html.escape(nom) + '</div>'
        '<span>IKEA · Fiche vérifiée</span></div>'
        '<div class="offer-body">'
        '<p class="card-category">' + html.escape(type_produit.upper()) + '</p>'
        '<h3>' + html.escape(nom) + '</h3>'
        '<p>' + html.escape(dimensions) + '</p>'
        '<strong class="offer-price">' + html.escape(prix) + '</strong>'
        '<p>' + html.escape(note) + '</p>'
        '<a class="button button-dark" href="' + url + '" rel="noopener noreferrer" target="_blank">'
        'Voir chez IKEA <span aria-hidden="true">↗</span></a>'
        '<small>Ouvre le site du vendeur · lien non affilié</small>'
        '</div></article>'
    )


def construire():
    onglets = ['<button class="cat-filter is-active" type="button" data-cat="tout">Tout</button>']
    blocs = []
    for categorie, produits in PRODUITS:
        onglets.append(
            f'<button class="cat-filter" type="button" data-cat="{categorie.lower()}">{categorie}</button>'
        )
        for nom, type_produit, dimensions, prix, url, note, couleur in produits:
            blocs.append(carte(nom, type_produit, dimensions, prix, url, note, couleur)
                         .replace('<CAT>', categorie.lower()))

    return (
        '<div class="section-top"><div><div class="eyebrow"><span class="eyebrow-line"></span> '
        'DES PRODUITS CONCRETS</div><h2>Repérés pour<br/><em>votre intérieur.</em></h2></div>'
        '<p>Des références réelles et des liens directs vers les boutiques. Aucun faux avis, '
        'aucune remise inventée.</p></div>'
        '<div class="cat-filter-bar" role="group" aria-label="Filtrer les produits par catégorie">'
        + ''.join(onglets) + '</div>'
        '<div class="offers-grid">' + ''.join(blocs) + '</div>'
        '<div class="offers-notice"><strong>Prix relevés le ' + DATE_RELEVE + '.</strong> '
        'Hors éventuels frais de livraison. Prix, disponibilité et livraison à votre adresse '
        'à confirmer chez IKEA. Sélection éditoriale non sponsorisée : nous ne sommes pas '
        'partenaires d’IKEA et ces liens ne génèrent aucune commission. Les produits n’ont pas '
        'été testés par nos soins. <strong>Visuels :</strong> les encarts affichent le nom du '
        'produit sur un fond de couleur neutre, et non une photographie du produit vendu ; '
        'référence, dimensions et prix sont à vérifier sur la fiche du vendeur.</div>'
    )


def main():
    chemin = os.path.join(RACINE, 'index.html')
    with open(chemin, encoding='utf-8') as flux:
        page = flux.read()

    debut = page.find('id="selection">')
    if debut < 0:
        raise SystemExit('Section #selection introuvable dans index.html')
    debut += len('id="selection">')
    fin = page.find('</section>', debut)
    if fin < 0:
        raise SystemExit('Fin de section introuvable')

    nouvelle = page[:debut] + construire() + page[fin:]
    with open(chemin, 'w', encoding='utf-8') as flux:
        flux.write(nouvelle)

    total = sum(len(p) for _, p in PRODUITS)
    print(f"Sélection reconstruite : {total} produits dans {len(PRODUITS)} catégories.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
