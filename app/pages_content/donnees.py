"""
==============================================================================
PAGE : Données
==============================================================================
Permet au proviseur / conseil pédagogique de consulter le jeu de données
brut. Aucune analyse ici : uniquement de l'affichage et du filtrage simple,
ce qui reste une responsabilité de l'application (voir 03_ARCHITECTURE.md).
==============================================================================
"""

import streamlit as st

from src import api
from ui_helpers import titre_section, bloc_interpretation


def render():
    titre_section(
        "Données",
        "Registre des élèves",
        "Jeu de données généré par le moteur Data Science, consultable et filtrable.",
    )

    try:
        df = api.api_charger_dataset()
    except FileNotFoundError:
        st.warning("Aucun jeu de données disponible. Rendez-vous sur la page **Accueil** pour le générer.")
        return

    # ------------------------------------------------------------
    # Filtres simples (affichage uniquement, pas de calcul statistique)
    # ------------------------------------------------------------
    col1, col2, col3 = st.columns(3)
    with col1:
        filieres = st.multiselect(
            "Filière d'origine", sorted(df["filiere_origine"].unique()),
            default=list(sorted(df["filiere_origine"].unique())),
        )
    with col2:
        orientations = st.multiselect(
            "Orientation", sorted(df["orientation"].unique()),
            default=list(sorted(df["orientation"].unique())),
        )
    with col3:
        recherche_nom = st.text_input("Rechercher un élève par nom")

    df_filtre = df[
        df["filiere_origine"].isin(filieres) & df["orientation"].isin(orientations)
    ]
    if recherche_nom:
        df_filtre = df_filtre[df_filtre["nom_eleve"].str.contains(recherche_nom, case=False, na=False)]

    st.caption(f"{len(df_filtre)} élève(s) affiché(s) sur {len(df)}.")
    st.dataframe(df_filtre, use_container_width=True, height=460)

    st.download_button(
        "Exporter cette sélection en CSV",
        data=df_filtre.to_csv(index=False).encode("utf-8"),
        file_name="eleves_export.csv",
        mime="text/csv",
        icon=":material/download:",
    )

    bloc_interpretation(
        "Ce registre est la matière première de toutes les analyses de "
        "l'application. Il est régénéré de façon reproductible : le nom du "
        "chef de groupe détermine entièrement son contenu.",
        etiquette="À propos de ce tableau",
    )
