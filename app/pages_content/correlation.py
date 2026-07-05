"""
==============================================================================
PAGE : Analyse de corrélation (Question 2)
==============================================================================
Cette page appelle uniquement api.api_analyse_correlation(). Le calcul des
coefficients (Pearson, Spearman, régression) est fait par
src/correlation.py, jamais ici.
==============================================================================
"""

import streamlit as st

from src import api
from ui_helpers import titre_section, carte_kpi, bloc_interpretation


VARIABLES_NUMERIQUES = [
    "heures_etude_semaine", "taux_absence", "note_maths", "note_francais",
    "note_svt", "note_philo", "note_anglais", "participation_orale",
    "moyenne_generale", "note_bac_blanc",
]


def render():
    titre_section(
        "Question 2",
        "Analyse de corrélation",
        "Existe-t-il un lien entre deux variables mesurées chez les élèves ?",
    )

    col1, col2 = st.columns(2)
    with col1:
        variable_x = st.selectbox(
            "Variable X", VARIABLES_NUMERIQUES,
            index=VARIABLES_NUMERIQUES.index("heures_etude_semaine"),
        )
    with col2:
        options_y = [v for v in VARIABLES_NUMERIQUES if v != variable_x]
        variable_y = st.selectbox(
            "Variable Y", options_y,
            index=options_y.index("moyenne_generale") if "moyenne_generale" in options_y else 0,
        )

    try:
        sortie = api.api_analyse_correlation(variable_x=variable_x, variable_y=variable_y)
    except FileNotFoundError:
        st.warning("Aucun jeu de données disponible. Rendez-vous sur la page **Accueil** pour le générer.")
        return

    resultats = sortie["resultats"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        carte_kpi("Pearson (r)", resultats["pearson_r"])
    with c2:
        carte_kpi("Spearman (ρ)", resultats["spearman_rho"])
    with c3:
        carte_kpi("Sens", resultats["sens"].capitalize())
    with c4:
        carte_kpi("Intensité", resultats["intensite"].capitalize())

    st.write("")
    st.image(sortie["graphique"], use_container_width=False, width=650)

    bloc_interpretation(sortie["interpretation"])
