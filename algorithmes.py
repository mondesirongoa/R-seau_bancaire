"""Les algorithmes du réseau bancaire, écrits en Python simple."""

from collections import deque


def construire_graphe(transactions):
    """Une liste de voisins sortants pour chaque compte."""
    graphe = {}
    for transaction in transactions:
        depart = transaction["emetteur"]
        arrivee = transaction["beneficiaire"]
        if depart not in graphe:
            graphe[depart] = []
        if arrivee not in graphe:
            graphe[arrivee] = []
        # Plusieurs virements entre les mêmes comptes donnent un seul lien.
        if arrivee not in graphe[depart]:
            graphe[depart].append(arrivee)
    return graphe


def bfs(graphe, depart):
    """Explore par niveaux et mémorise le compte précédent."""
    file = deque([depart])
    distances = {depart: 0}
    parents = {depart: None}

    while file:
        compte = file.popleft()
        for voisin in graphe[compte]:
            if voisin not in distances:
                distances[voisin] = distances[compte] + 1
                parents[voisin] = compte
                file.append(voisin)
    return distances, parents


def retrouver_chemin(parents, arrivee):
    """Remonte les comptes précédents pour reconstruire le chemin."""
    if arrivee not in parents:
        return []
    chemin = []
    compte = arrivee
    while compte is not None:
        chemin.append(compte)
        compte = parents[compte]
    chemin.reverse()
    return chemin


def comptes_apres_transferts(graphe, depart, nombre):
    """Comptes atteints après exactement nombre transferts, avec retours possibles."""
    comptes = {depart}
    for _ in range(nombre):
        suivants = set()
        for compte in comptes:
            suivants.update(graphe[compte])
        comptes = suivants
    return sorted(comptes)


def dfs(graphe):
    """Repère les cycles rencontrés et garde les premières étapes visuelles."""
    visites = set()
    actifs = set()
    chemin = []
    cycles = []
    etapes = []

    def noter(message, lien=None, cycle=None):
        if len(etapes) < 150:
            etapes.append({"chemin": chemin.copy(), "lien": lien,
                           "cycle": cycle, "message": message})

    for depart in graphe:
        if depart in visites:
            continue
        # Chaque élément garde un compte et ses voisins restant à explorer.
        pile = [(depart, iter(graphe[depart]))]
        visites.add(depart)
        actifs.add(depart)
        chemin.append(depart)
        noter(f"On entre dans le compte {depart}.")

        while pile:
            compte, voisins = pile[-1]
            voisin = next(voisins, None)
            if voisin is None:
                noter(f"On termine l’exploration de {compte} et on revient en arrière.")
                pile.pop()
                chemin.pop()
                actifs.remove(compte)
            elif voisin in actifs:
                cycle = chemin[chemin.index(voisin):] + [voisin]
                cycles.append(cycle)
                noter(f"Le lien {compte} → {voisin} revient dans le chemin. Cycle détecté.",
                      (compte, voisin), cycle)
            elif voisin not in visites:
                visites.add(voisin)
                actifs.add(voisin)
                chemin.append(voisin)
                pile.append((voisin, iter(graphe[voisin])))
                noter(f"On suit le transfert {compte} → {voisin}.", (compte, voisin))
    return cycles, etapes
