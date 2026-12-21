"""Dessine le réseau en SVG. Les algorithmes restent dans algorithmes.py."""

from html import escape
from math import cos, sin, pi, hypot


def positions_des_comptes(comptes):
    # Placement lisible pour les comptes de l'exemple.
    positions_exemple = {
        "A": (85, 230), "B": (255, 100), "C": (435, 65), "D": (650, 120),
        "E": (455, 220), "F": (260, 355), "G": (450, 395), "H": (650, 335),
    }
    if all(compte in positions_exemple for compte in comptes):
        return {compte: positions_exemple[compte] for compte in comptes}

    # Pour d'autres données, les comptes sont placés sur un cercle.
    positions = {}
    for i, compte in enumerate(comptes):
        angle = 2 * pi * i / len(comptes) - pi / 2
        positions[compte] = (390 + 285 * cos(angle), 230 + 170 * sin(angle))
    return positions


def dessiner_graphe(graphe, comptes, liens_actifs=None, comptes_actifs=None,
                     liens_cycle=None, niveaux=None):
    """Renvoie une image SVG avec des flèches et des couleurs explicatives."""
    liens_actifs = set(liens_actifs or [])
    comptes_actifs = set(comptes_actifs or [])
    liens_cycle = set(liens_cycle or [])
    niveaux = niveaux or {}
    positions = positions_des_comptes(comptes)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="460" viewBox="0 0 780 460">',
           '<defs>',
           '<pattern id="grille" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<circle cx="2" cy="2" r="1" fill="#334963"/></pattern>']
    couleurs = {"normal": "#7790ac", "actif": "#35d8c1", "cycle": "#ff9b71"}
    for nom, couleur in couleurs.items():
        svg.append(f'<marker id="{nom}" markerWidth="9" markerHeight="9" '
                   f'refX="8" refY="4.5" orient="auto" markerUnits="userSpaceOnUse">'
                   f'<path d="M0 0 L9 4.5 L0 9 Z" fill="{couleur}"/></marker>')
    svg.append('</defs><rect width="780" height="460" rx="18" fill="#102239"/>'
               '<rect width="780" height="460" rx="18" fill="url(#grille)"/>')

    # Les flèches s'arrêtent au bord des cercles pour rester visibles.
    for depart in comptes:
        for arrivee in graphe[depart]:
            if arrivee not in positions:
                continue
            lien = (depart, arrivee)
            style = "cycle" if lien in liens_cycle else "actif" if lien in liens_actifs else "normal"
            couleur = couleurs[style]
            x1, y1 = positions[depart]
            x2, y2 = positions[arrivee]
            if depart == arrivee:
                forme = f'M {x1-15} {y1-19} C {x1-65} {y1-72}, {x1+65} {y1-72}, {x1+15} {y1-19}'
            else:
                dx, dy = x2 - x1, y2 - y1
                longueur = hypot(dx, dy)
                ux, uy = dx / longueur, dy / longueur
                # Courber les liens opposés pour pouvoir lire les deux sens.
                courbe = 24 if depart in graphe[arrivee] else 0
                mx = (x1 + x2) / 2 - uy * courbe
                my = (y1 + y2) / 2 + ux * courbe
                forme = (f'M {x1+27*ux:.1f} {y1+27*uy:.1f} '
                         f'Q {mx:.1f} {my:.1f} {x2-30*ux:.1f} {y2-30*uy:.1f}')
            epaisseur = 3.5 if style != "normal" else 2
            svg.append(f'<path d="{forme}" fill="none" stroke="{couleur}" '
                       f'stroke-width="{epaisseur}" marker-end="url(#{style})"/>')

    for compte, (x, y) in positions.items():
        actif = compte in comptes_actifs
        fond = "#137c76" if actif else "#223b56"
        bord = "#35d8c1" if actif else "#7790ac"
        nom = escape(str(compte))
        taille = 15 if len(nom) > 3 else 20
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" fill="{fond}" '
                   f'stroke="{bord}" stroke-width="2.5"/>'
                   f'<text x="{x:.1f}" y="{y+6:.1f}" text-anchor="middle" '
                   f'font-family="Arial, sans-serif" font-size="{taille}" '
                   f'font-weight="bold" fill="#ffffff">{nom}</text>')
        if compte in niveaux:
            svg.append(f'<text x="{x:.1f}" y="{y+42:.1f}" text-anchor="middle" '
                       f'font-family="Arial, sans-serif" font-size="12" '
                       f'fill="#aeece4">Niveau {niveaux[compte]}</text>')
    svg.append('</svg>')
    return ''.join(svg)
