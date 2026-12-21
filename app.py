"""Interface pédagogique du réseau bancaire. Lancer avec streamlit run app.py."""

import csv
import io
from pathlib import Path

import streamlit as st

from algorithmes import (bfs, comptes_apres_transferts, construire_graphe,
                         dfs, retrouver_chemin)
from dessin import dessiner_graphe


st.set_page_config(page_title="Réseau bancaire", page_icon="🏦", layout="wide")


def lire_transactions(texte):
    """Lit un CSV avec les colonnes emetteur et beneficiaire obligatoires."""
    lignes = csv.DictReader(io.StringIO(texte.lstrip("\ufeff")),
                            delimiter=";" if ";" in texte.splitlines()[0] else ",")
    if not {"emetteur", "beneficiaire"}.issubset(lignes.fieldnames or []):
        raise ValueError("Les colonnes emetteur et beneficiaire sont obligatoires.")
    transactions = []
    for numero, ligne in enumerate(lignes, start=2):
        emetteur = (ligne.get("emetteur") or "").strip()
        beneficiaire = (ligne.get("beneficiaire") or "").strip()
        if not emetteur or not beneficiaire:
            raise ValueError(f"Ligne {numero} : un compte est manquant.")
        transactions.append({"emetteur": emetteur, "beneficiaire": beneficiaire,
                             "montant": ligne.get("montant", ""), "date": ligne.get("date", "")})
    if not transactions:
        raise ValueError("Le fichier ne contient aucune transaction.")
    return transactions


def afficher_reseau(graphe, comptes, **options):
    # Une vue limitée garde les noms et les flèches lisibles sur les grands réseaux.
    visibles = list(comptes)[:18]
    st.image(dessiner_graphe(graphe, visibles, **options), width="stretch",
             alt="Graphe orienté des comptes et des transferts")
    if len(comptes) > len(visibles):
        st.caption(f"Vue limitée à {len(visibles)} comptes sur {len(comptes)}. Les calculs portent sur tout le réseau.")
    st.caption("● Compte  ·  → Sens du transfert  ·  Turquoise : parcours sélectionné  ·  Orange : cycle")


def liens_du_chemin(chemin):
    return list(zip(chemin, chemin[1:]))


st.title("🏦 Exploration du réseau bancaire")
st.write("Suivez les transferts entre les comptes et repérez les circuits de transactions.")

fichier = st.sidebar.file_uploader("Remplacer les données CSV", type=["csv"])
st.sidebar.caption("Sans fichier importé, les données fictives du projet sont utilisées.")
try:
    if fichier is not None:
        texte = fichier.getvalue().decode("utf-8-sig")
    else:
        texte = Path(__file__).with_name("transactions.csv").read_text(encoding="utf-8-sig")
    if not texte.strip():
        raise ValueError("Le fichier CSV est vide.")
    transactions = lire_transactions(texte)
except (ValueError, UnicodeDecodeError, OSError) as erreur:
    st.error(str(erreur))
    st.stop()

graphe = construire_graphe(transactions)
comptes = list(graphe)
cycles, etapes = dfs(graphe)

col1, col2, col3 = st.columns(3)
col1.metric("Comptes", len(comptes))
col2.metric("Transactions", len(transactions))
col3.metric("Cycles repérés par DFS", len(cycles))

reseau, exploration, circuits, donnees = st.tabs([
    "1 · Réseau", "2 · BFS / Chaînes", "3 · DFS / Cycles", "4 · Données"
])

with reseau:
    st.subheader("Les transferts entre les comptes")
    st.write("Chaque cercle représente un compte. Une flèche va de l’émetteur au bénéficiaire.")
    afficher_reseau(graphe, comptes)
    with st.expander("Comment lire le graphe ?"):
        st.write("A → B signifie que A a envoyé de l’argent à B. Plusieurs transactions entre les mêmes comptes partagent une flèche. Le tableau conserve chaque transaction.")

with exploration:
    st.subheader("BFS · Explorer par niveaux")
    st.write("BFS visite d’abord les voisins directs, puis les comptes à deux transferts, et ainsi de suite.")
    depart = st.selectbox("Compte de départ", comptes, key="depart_bfs")
    distances, parents = bfs(graphe, depart)
    distance_max = max(distances.values())
    niveau = st.slider("Niveau à afficher", 0, max(1, distance_max), min(2, distance_max))
    arrivee = st.selectbox("Compte d’arrivée", comptes, key="arrivee_bfs")
    chemin = retrouver_chemin(parents, arrivee)
    vue = st.radio("Vue du graphe", ["Progression par niveaux", "Chemin choisi"], horizontal=True)
    actifs = [c for c in distances if distances[c] <= niveau]
    liens = [(parents[c], c) for c in actifs if parents[c] is not None]
    if vue == "Chemin choisi" and chemin:
        afficher_reseau(graphe, chemin, liens_actifs=liens_du_chemin(chemin), comptes_actifs=chemin)
    else:
        afficher_reseau(graphe, list(distances), liens_actifs=liens,
                        comptes_actifs=actifs, niveaux=distances)
        st.write(f"Au niveau {niveau}, {len(actifs)} compte(s) sont atteints en au plus {niveau} transfert(s), départ compris.")
    if chemin:
        st.success(f"Chaîne minimale · {' → '.join(chemin)} · {distances[arrivee]} transfert(s)")
    else:
        st.info(f"Aucune chaîne de {depart} vers {arrivee} dans ces données.")
    for nombre in (2, 3):
        atteints = comptes_apres_transferts(graphe, depart, nombre)
        st.write(f"**Après exactement {nombre} transferts** · {', '.join(atteints) or 'Aucun compte'}")
    st.caption("Un parcours de longueur exacte peut repasser par un compte déjà rencontré.")

with circuits:
    st.subheader("DFS · Suivre une branche et chercher un retour")
    st.write("DFS avance dans une branche. Une flèche vers un compte encore dans le chemin révèle un cycle.")
    if cycles:
        choix = st.selectbox("Cycle repéré", range(len(cycles)),
                             format_func=lambda i: f"Cycle {i + 1}")
        cycle = cycles[choix]
        st.warning(" → ".join(cycle))
        visibles = list(dict.fromkeys(cycle))
        afficher_reseau(graphe, visibles, liens_cycle=liens_du_chemin(cycle), comptes_actifs=visibles)
        st.caption("DFS signale les cycles rencontrés pendant son parcours. D’autres cycles peuvent exister.")
    else:
        st.success("Aucun cycle détecté dans le réseau.")
    with st.expander("Suivre DFS pas à pas"):
        etape = st.slider("Étape du parcours", 1, len(etapes), 1)
        detail = etapes[etape - 1]
        st.write(detail["message"])
        chemin_dfs = detail["chemin"]
        st.write("Chemin courant · " + " → ".join(chemin_dfs))
        cycle_etape = detail["cycle"] or []
        afficher_reseau(graphe, list(dict.fromkeys(chemin_dfs)),
                        liens_actifs=liens_du_chemin(chemin_dfs), comptes_actifs=chemin_dfs,
                        liens_cycle=liens_du_chemin(cycle_etape))
        st.caption("Les 150 premières étapes au maximum sont conservées pour cette démonstration.")

with donnees:
    st.subheader("Transactions fournies à l’application")
    st.dataframe(transactions, use_container_width=True, hide_index=True)
    st.write("Le graphe est construit à partir des colonnes `emetteur` et `beneficiaire`. Les colonnes `montant` et `date` sont facultatives.")
