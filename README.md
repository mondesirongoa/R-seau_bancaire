# Exploration d’un réseau bancaire

Petite application Python et Streamlit pour illustrer les deux problèmes de l’exercice. Les données fournies sont fictives.

## Démarrage

Depuis le dossier du projet, avec Python installé, ouvrir un terminal et saisir

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit ouvre l’application dans le navigateur. Sur Windows, `py` peut remplacer `python` si nécessaire.

## Utilisation

1. **Réseau** montre les comptes et le sens des transferts.
2. **BFS / Chaînes** permet de choisir le départ, de parcourir les niveaux et de chercher une chaîne minimale vers une arrivée. La vue « Chemin choisi » met cette chaîne en couleur. Les listes donnent aussi les comptes atteints après exactement deux ou trois transferts.
3. **DFS / Cycles** affiche les cycles repérés pendant le parcours. Le menu permet de choisir un cycle et l’encadré montre les étapes de DFS.
4. **Données** présente les transactions utilisées.

## Données de la banque

Remplacer `transactions.csv` ou importer un CSV UTF-8 dans la barre latérale. Les colonnes obligatoires sont `emetteur` et `beneficiaire`. `montant` et `date` sont facultatives. Les séparateurs virgule et point-virgule sont acceptés.

```csv
emetteur,beneficiaire,montant,date
A,B,150000,2026-12-01
B,C,90000,2026-12-02
```

Chaque ligne est une transaction. Plusieurs transactions entre les mêmes comptes partagent une flèche dans le graphe. Les calculs utilisent le sens des liens. Ils ne vérifient ni les dates ni les montants. Une chaîne indique une connexion dans le réseau et ne prouve pas que les mêmes fonds ont circulé sur toute la chaîne.

## Lire le code

- `app.py` organise les écrans et lit les données.
- `algorithmes.py` construit le graphe, explore avec BFS et repère les retours avec DFS.
- `dessin.py` place les comptes et dessine les flèches et les couleurs.

BFS donne le nombre minimal de transferts en considérant chaque lien comme une étape. DFS repère les cycles rencontrés pendant son parcours. Il ne liste pas nécessairement tous les cycles possibles. Un cycle mérite une analyse complémentaire et ne prouve pas une fraude.

Pour garder le dessin lisible, chaque vue affiche au maximum 18 comptes. Les calculs portent sur toutes les transactions. Le suivi visuel conserve les 150 premières étapes de DFS. Cette application est conçue pour une démonstration pédagogique locale. Pour des données bancaires réelles, respecter les règles d’accès et de confidentialité de la banque.
