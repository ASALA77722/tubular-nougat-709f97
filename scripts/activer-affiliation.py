#!/usr/bin/env python3
"""Active les liens affiliés Amazon sur le site « Les Beaux Repères ».

CE SCRIPT N'EST PAS À LANCER AVANT D'AVOIR ÉTÉ ACCEPTÉE PAR AMAZON PARTENAIRES.

Il transforme le site pour que les visites vers Amazon portent votre identifiant
partenaire (« tag »), afin qu'Amazon sache que la vente vient de vous.

Usage :
    python3 scripts/activer-affiliation.py --tag monidentifiant-21 \\
        --je-confirme-que-mon-compte-est-accepte

Sans le drapeau de confirmation, le script refuse de s'exécuter : il affiche
seulement ce qu'il ferait.

Ce que le script modifie :
  1. Ajout de la mention obligatoire « Partenaire Amazon » dans le pied de page
     de toutes les pages (exigence du contrat Amazon Associates).
  2. Ajout d'un lien de recherche Amazon portant votre tag sous chaque section
     marchande et sous les cartes produits de l'accueil.
  3. Marquage de ces liens en rel="sponsored nofollow noopener" (transparence
     pour les moteurs de recherche et pour vos visiteurs).
  4. Remplacement des mentions « liens non affiliés » par une formulation exacte,
     afin de ne jamais affirmer une fausse information aux lecteurs.

Ce que le script ne fait PAS :
  - il n'invente aucun prix Amazon (le contrat interdit d'afficher un prix hors
    API officielle) ;
  - il n'écrit aucune fausse donnée, aucun avis, aucune promotion ;
  - il ne touche pas aux liens IKEA, qui restent non affiliés.
"""
import argparse
import glob
import html
import os
import re
import shutil
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MENTION_PIED = (
    '<span class="affiliate-disclosure">En tant que Partenaire Amazon, '
    'Les Beaux Repères perçoit un bénéfice sur les achats remplissant les '
    'conditions requises.</span>'
)

NOTE_AFFILIEE = (
    '<p class="shop-note">Transparence : ce lien de recherche vers Amazon est un '
    'lien affilié. Si vous achetez après avoir cliqué, une commission peut être '
    'versée au site, sans changer le prix que vous payez. Les liens vers IKEA '
    'restent, eux, non affiliés. Vérifiez toujours prix, dimensions et '
    'disponibilité sur la fiche du vendeur.</p>'
)


def verifier_tag(tag):
    """Un tag Amazon France ressemble à « monidentifiant-21 »."""
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{1,30}-21', tag):
        raise SystemExit(
            f"Tag refusé : « {tag} ».\n"
            "Un identifiant partenaire Amazon France se termine par « -21 » "
            "et ne contient que des lettres, des chiffres et des tirets.\n"
            "Exemple : lesbeauxreperes-21"
        )


REQUETES = {
    'index.html': 'tapis salon',
    'a-propos.html': 'tapis salon',
}

# Pages sans contenu marchand : elles reçoivent la mention légale, jamais un
# lien commercial. Un lien d'achat sur une page de contact ou de mentions
# légales serait déplacé et nuirait à l'examen du site par Amazon.
SANS_LIEN = {'contact.html', 'mentions.html', '404.html'}


def requete_depuis_page(chemin, contenu, defaut='tapis salon'):
    """Construit une requête de recherche courte et pertinente."""
    nom = os.path.basename(chemin)
    if nom in REQUETES:
        return REQUETES[nom]
    titre = re.search(r'<h1>(.*?)</h1>', contenu, re.S)
    if not titre:
        return defaut
    texte = html.unescape(re.sub(r'<[^>]+>', '', titre.group(1)))
    for coupe in (' : ', ' ?', ',', ' :'):
        texte = texte.split(coupe)[0]
    return texte.strip()[:60] or defaut


def lien_amazon(tag, requete):
    from urllib.parse import quote_plus
    return (
        f'<a class="button button-amazon" href="https://www.amazon.fr/s?k={quote_plus(requete)}'
        f'&amp;tag={tag}" rel="sponsored nofollow noopener" target="_blank">'
        f'Voir des produits proches sur Amazon ↗</a>'
    )


def transformer(chemin, tag, simulation=True):
    with open(chemin, encoding='utf-8') as flux:
        contenu = flux.read()
    original = contenu

    # 1. mention obligatoire dans le pied de page
    if 'affiliate-disclosure' not in contenu:
        contenu = re.sub(
            r'(<div class="shell footer-bottom">)',
            r'\1' + MENTION_PIED,
            contenu,
            count=1,
        )

    # 2. lien de recherche Amazon dans la section marchande, s'il n'existe pas déjà
    if 'amazon.fr/s?k=' not in contenu and os.path.basename(chemin) not in SANS_LIEN:
        requete = requete_depuis_page(chemin, contenu)
        bloc = lien_amazon(tag, requete)
        if '<section id="liens-boutiques">' in contenu:
            contenu = contenu.replace(
                '</section><section id="guides-associes">',
                bloc + '</section><section id="guides-associes">',
                1,
            )
        elif 'class="offers-notice"' in contenu:
            contenu = contenu.replace(
                '<div class="offers-notice">',
                bloc + '<div class="offers-notice">',
                1,
            )

    # 2 bis. une réponse de FAQ affirme l'absence d'affiliation : la corriger
    contenu = contenu.replace(
        'Les liens actuels sont non affiliés et ne génèrent aucune commission '
        'pour le site.',
        'Les liens vers les fiches IKEA sont non affiliés et ne génèrent aucune '
        'commission pour le site. Seul le lien de recherche Amazon est affilié, '
        'et cette information est signalée à côté du lien.',
    )

    # 3. mentions de transparence exactes
    contenu = contenu.replace(
        '<p class="shop-note">Liens ordinaires non affiliés : aucune commission '
        'versée au site. L’achat et le service après-vente se font chez IKEA. '
        'Aucun partenariat IKEA revendiqué.</p>',
        NOTE_AFFILIEE,
    )

    if contenu == original:
        return False
    if not simulation:
        with open(chemin, 'w', encoding='utf-8') as flux:
            flux.write(contenu)
    return True


def main():
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument('--tag', required=True, help='identifiant partenaire, terminé par -21')
    analyse.add_argument('--je-confirme-que-mon-compte-est-accepte', action='store_true',
                         help='obligatoire : atteste que le compte Amazon a été accepté')
    analyse.add_argument('--simulation', action='store_true', help='montre sans écrire')
    options = analyse.parse_args()

    verifier_tag(options.tag)

    pages = sorted(glob.glob(os.path.join(RACINE, '*.html')) +
                   glob.glob(os.path.join(RACINE, 'articles', '*.html')))

    simulation = options.simulation or not options.je_confirme_que_mon_compte_est_accepte

    if simulation:
        print("MODE SIMULATION — aucun fichier ne sera modifié.\n")
        if not options.je_confirme_que_mon_compte_est_accepte:
            print("Pour appliquer réellement, ajoutez :")
            print("  --je-confirme-que-mon-compte-est-accepte\n")

    modifiees = []
    for page in pages:
        if transformer(page, options.tag, simulation=simulation):
            modifiees.append(os.path.relpath(page, RACINE))

    print(f"Tag utilisé : {options.tag}")
    print(f"Pages qui {'seraient' if simulation else 'ont été'} modifiées : {len(modifiees)}")
    for nom in modifiees:
        print("   ", nom)
    if not simulation:
        print("\nRelancez ensuite : python3 scripts/verifier-site.py")
    return 0


if __name__ == '__main__':
    sys.exit(main())
