"""
==============================================================================
PAGE : Clustering (Question 3)
==============================================================================
Cette page appelle uniquement api.api_clustering(). Le K-Means, l'ACP et
la méthode du coude sont calculés par src/clustering.py, jamais ici.
==============================================================================
"""

import streamlit as st
import pandas as pd

from src import api
from ui_helpers import titre_section, bloc_interpretation


def render():
    titre_section(
        "Question 3",
        "Profils d'élèves (classification non supervisée)",
        "Peut-on regrouper automatiquement les élèves en profils cohérents ?",
    )

    n_clusters = st.slider("Nombre de groupes à identifier", 2, 8, 4)

    try:
        sortie = api.api_clustering(n_clusters=n_clusters)
    except FileNotFoundError:
        st.warning("Aucun jeu de données disponible. Rendez-vous sur la page **Accueil** pour le générer.")
        return

    col_pca, col_coude = st.columns([3, 2])
    with col_pca:
        st.image(sortie["graphiques"][0], use_container_width=True)
    with col_coude:
        st.image(sortie["graphiques"][1], use_container_width=True)

    bloc_interpretation(
        sortie["interpretation"].replace("\n", "<br>"),
        etiquette="Profil de chaque groupe",
    )

    st.markdown("##### Profil moyen par groupe")
    resume_df = pd.DataFrame(sortie["resume_clusters"]).T
    resume_df.index.name = "cluster"
    st.dataframe(resume_df, use_container_width=True)

    st.markdown("##### Élèves classés par groupe")
    df_eleves = pd.DataFrame(sortie["eleves_avec_cluster"])
    cluster_choisi = st.selectbox(
        "Filtrer par groupe", ["Tous"] + sorted(df_eleves["cluster"].unique().tolist())
    )
    if cluster_choisi != "Tous":
        df_eleves = df_eleves[df_eleves["cluster"] == cluster_choisi]
    st.dataframe(df_eleves, use_container_width=True, height=320)
