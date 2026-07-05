"""
==============================================================================
PAGE : Analyse statistique (Question 1)
==============================================================================
Cette page appelle uniquement api.api_analyse_statistique(). Tous les
calculs (moyenne, médiane, écart-type, détection des valeurs atypiques...)
sont faits par src/statistique.py, jamais ici.
==============================================================================
"""

import streamlit as st
import pandas as pd

from src import api
from ui_helpers import titre_section, carte_kpi, bloc_interpretation


VARIABLES_NUMERIQUES = [
    "moyenne_generale", "note_bac_blanc", "note_maths", "note_francais",
    "note_svt", "note_philo", "note_anglais", "heures_etude_semaine",
    "taux_absence", "participation_orale",
]


def render():
    titre_section(
        "Question 1",
        "Analyse statistique descriptive",
        "Comment se répartissent les résultats des élèves sur une variable donnée ?",
    )

    variable = st.selectbox(
        "Variable à analyser", VARIABLES_NUMERIQUES,
        index=VARIABLES_NUMERIQUES.index("moyenne_generale"),
    )

    try:
        sortie = api.api_analyse_statistique(variable=variable)
    except FileNotFoundError:
        st.warning("Aucun jeu de données disponible. Rendez-vous sur la page **Accueil** pour le générer.")
        return

    resultats = sortie["resultats"]

    # ------------------------------------------------------------
    # Indicateurs clés
    # ------------------------------------------------------------
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        carte_kpi("Moyenne", resultats["moyenne"])
        carte_kpi("Médiane", resultats["mediane"])
    with c2:
        carte_kpi("Écart-type", resultats["ecart_type"])
        carte_kpi("Variance", resultats["variance"])
    with c3:
        carte_kpi("Minimum", resultats["minimum"])
        carte_kpi("Maximum", resultats["maximum"])
    with c4:
        carte_kpi("Q1 — Q3", f"{resultats['q1']} — {resultats['q3']}")
        carte_kpi("Valeurs atypiques", resultats["nb_valeurs_atypiques"])

    st.write("")

    # ------------------------------------------------------------
    # Graphiques produits par le moteur Data Science
    # ------------------------------------------------------------
    col_hist, col_box = st.columns(2)
    for chemin, colonne in zip(sortie["graphiques"], (col_hist, col_box)):
        with colonne:
            st.image(chemin, use_container_width=True)

    bloc_interpretation(resultats and sortie["interpretation"])

    if resultats["nb_valeurs_atypiques"] > 0:
        with st.expander(f"Voir les {resultats['nb_valeurs_atypiques']} élève(s) identifié(s) comme atypiques"):
            st.dataframe(pd.DataFrame(resultats["valeurs_atypiques"]), use_container_width=True)
