# ETU_STAT_ETABLI

Application de pilotage pédagogique pour établissement scolaire secondaire.
Projet réalisé dans le cadre du TP INF232 — Statistique et Analyse de
Données (Thème D), Université de Yaoundé I.

Chef de groupe : **Yankoua Mbakop Yves Stephane**

---

## 1. Ce que fait l'application

À partir d'un jeu de données d'élèves de terminale généré automatiquement
et de façon reproductible, l'application permet de répondre aux quatre
questions du sujet :

| Question | Réponse apportée |
|---|---|
| 1 | Distribution statistique de la moyenne générale (ou de toute autre variable) |
| 2 | Corrélation entre deux variables (ex. heures d'étude / moyenne générale) |
| 3 | Regroupement des élèves en profils similaires (clustering K-Means) |
| 4 | Proposition d'orientation scolaire pour un élève (RandomForest) |

## 2. Structure du projet

```
etu_stat_etabli/
├── src/                    Moteur Data Science (généré par l'équipe Data Science)
│   ├── generation.py       Génération reproductible du jeu de données
│   ├── statistique.py      Question 1
│   ├── correlation.py      Question 2
│   ├── clustering.py       Question 3
│   ├── prediction.py       Question 4
│   ├── api.py              Point d'entrée unique consommé par l'application
│   └── docs/                Documentation technique du moteur
├── app/                    Application (interface utilisateur)
│   ├── streamlit_app.py    Point d'entrée de l'application
│   ├── style.py            Charte graphique (couleurs, typographies, CSS)
│   ├── ui_helpers.py       Composants d'interface réutilisables
│   └── pages_content/      Une page = un fichier
│       ├── accueil.py
│       ├── donnees.py
│       ├── statistique.py
│       ├── correlation.py
│       ├── clustering.py
│       ├── prediction.py
│       └── apropos.py
├── data/                   Jeu de données généré + modèle entraîné
├── outputs/                Graphiques produits par le moteur Data Science
├── Rapport_ETU_STAT_ETABLI.docx   Rapport écrit du TP
└── requirements.txt
```

L'application (`app/`) ne réalise **aucun calcul statistique** : elle
appelle uniquement les fonctions exposées par `src/api.py`, conformément
à `docs/03_ARCHITECTURE_LOGICIEL_GLOBALE.md` et
`docs/06_API_DATASCIENCE.md`.

## 3. Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Lancement

```bash
streamlit run app/streamlit_app.py
```

L'application s'ouvre automatiquement dans le navigateur à l'adresse
`http://localhost:8501`. Au premier lancement, si aucun jeu de données
n'existe encore, une bannière sur la page **Accueil** propose de le
générer en un clic.

## 5. Reproductibilité des données

Le nom du chef de groupe est transformé en une graine numérique via un
hachage SHA-256 (voir `src/generation.py` et
`src/docs/01_GENERATION_DES_DONNEES.md`). Relancer la génération avec le
même nom produit toujours exactement le même jeu de données — la valeur
de la graine est affichée sur la page **Méthodologie** de l'application,
pour vérification.
