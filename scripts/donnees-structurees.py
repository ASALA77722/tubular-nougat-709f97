#!/usr/bin/env python3
"""Ajoute des données structurées schema.org aux pages du site.

Objectif : aider Google et les moteurs de recherche à comprendre chaque page,
pour qu'un internaute qui cherche « tapis salon chaleureux » ou « plaid canapé »
tombe sur le guide correspondant — sans avoir à saisir l'adresse du site.

Ce qui est fourni, et rien de plus :
  - l'accueil déclare le site et sa recherche interne (WebSite + SearchAction) ;
  - chaque guide déclare un article (Article) : titre, description, date de
    publication et de révision, auteur « Les Beaux Repères », éditeur ;
  - le fil d'Ariane des guides est décrit (BreadcrumbList).

Ce qui n'est PAS fourni, volontairement :
  - aucune note agrégée (AggregateRating) : le site n'a pas de vrais avis ;
  - aucun prix (Offer) : les prix IKEA ne viennent pas d'une API autorisée ;
  - aucune fausse date d'auteur ni faux nom de personne.

Le script est idempotent : il remplace un bloc existant au lieu d'en ajouter un.
"""
import json
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://asala77722.github.io/tubular-nougat-709f97/'
MARQUEUR = '<!-- donnees-structurees -->'
DATE_PUBLICATION = '2026-11-27'
DATE_REVISION = '2026-11-27'


def bloc_json(donnees):
    return (MARQUEUR + '\n<script type="application/ld+json">'
            + json.dumps(donnees, ensure_ascii=False, separators=(',', ':'))
            + '</script>')


def accueil():
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": SITE + "#site",
                "url": SITE,
                "name": "Les Beaux Repères",
                "description": ("Guides pratiques pour une maison plus confortable : "
                                "tapis, plaids, rideaux, éclairage et déco."),
                "inLanguage": "fr-FR",
                "publisher": {"@id": SITE + "#editeur"},
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": {"@type": "EntryPoint", "urlTemplate": SITE + "?q={search_term_string}"},
                    "query-input": "required name=search_term_string",
                },
            },
            {
                "@type": "Organization",
                "@id": SITE + "#editeur",
                "name": "Les Beaux Repères",
                "url": SITE,
                "email": "lesbeauxreperes@gmail.com",
            },
        ],
    }


def guide(chemin, url, titre, description):
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": titre,
                "description": description,
                "url": url,
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "datePublished": DATE_PUBLICATION,
                "dateModified": DATE_REVISION,
                "inLanguage": "fr-FR",
                "isAccessibleForFree": True,
                "author": {"@type": "Organization", "name": "Les Beaux Repères", "url": SITE},
                "publisher": {"@type": "Organization", "name": "Les Beaux Repères",
                              "url": SITE, "email": "lesbeauxreperes@gmail.com"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
                    {"@type": "ListItem", "position": 2, "name": "Les guides", "item": SITE + "#guides"},
                    {"@type": "ListItem", "position": 3, "name": titre, "item": url},
                ],
            },
        ],
    }


def extraire(page):
    titre = re.search(r'<title>(.*?)</title>', page, re.S)
    titre = re.sub(r'\s*—\s*Les Beaux Repères\s*$', '', titre.group(1)).strip() if titre else ''
    description = (re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)"', page)
                   or re.search(r'<meta[^>]*content="([^"]*)"[^>]*name="description"', page))
    description = description.group(1).strip() if description else ''
    return titre, description


def inserer(chemin, donnees):
    with open(chemin, encoding='utf-8') as flux:
        page = flux.read()

    nouveau = bloc_json(donnees)
    if MARQUEUR in page:
        page = re.sub(re.escape(MARQUEUR) + r'\s*<script type="application/ld\+json">.*?</script>',
                      nouveau, page, flags=re.S)
    else:
        page = page.replace('</head>', nouveau + '</head>', 1)

    with open(chemin, 'w', encoding='utf-8') as flux:
        flux.write(page)


def main():
    modifiees = []

    accueil_path = os.path.join(RACINE, 'index.html')
    inserer(accueil_path, accueil())
    modifiees.append('index.html')

    for fichier in sorted(os.listdir(os.path.join(RACINE, 'articles'))):
        if not fichier.endswith('.html'):
            continue
        chemin = os.path.join(RACINE, 'articles', fichier)
        with open(chemin, encoding='utf-8') as flux:
            page = flux.read()
        titre, description = extraire(page)
        url = SITE + 'articles/' + fichier
        inserer(chemin, guide(chemin, url, titre, description))
        modifiees.append('articles/' + fichier)

    print(f"Données structurées posées sur {len(modifiees)} pages :")
    for nom in modifiees:
        print("   ", nom)
    return 0


if __name__ == '__main__':
    sys.exit(main())
