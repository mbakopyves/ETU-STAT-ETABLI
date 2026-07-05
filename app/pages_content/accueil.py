"""
==============================================================================
PAGE : Accueil
==============================================================================
Cette page ne calcule rien elle-même : elle appelle src/api.py pour
générer / charger les données puis affiche un résumé.
==============================================================================
"""

import streamlit as st
import plotly.express as px

from src import api
from ui_helpers import titre_section, carte_kpi, bloc_interpretation
from style import (
    COULEUR_CHROME, COULEUR_CHROME_CLAIR, COULEUR_TEXTE_1, COULEUR_TEXTE_2,
    COULEUR_SURFACE_1, COULEUR_SUCCES, COULEUR_ALERTE, COULEUR_AVERTISSEMENT,
)


COULEURS_ORIENTATION = {
    "Scientifique": COULEUR_CHROME_CLAIR,
    "Littéraire": COULEUR_ALERTE,
    "Économique/Gestion": COULEUR_CHROME,
    "Technique/Industrielle": COULEUR_SUCCES,
}


def render(nom_chef_de_groupe: str):
    titre_section(
        "Tableau de bord",
        "Vue d'ensemble de l'établissement",
        "Résumé du jeu de données actuellement chargé et accès rapide aux quatre analyses.",
    )

    # ----------------------------------------------------------------
    # Bloc génération / régénération des données
    # ----------------------------------------------------------------
    dataset_existe = True
    try:
        df = api.api_charger_dataset()
    except FileNotFoundError:
        dataset_existe = False
        df = None

    with st.expander("Génération du jeu de données", icon=":material/settings:", expanded=not dataset_existe):
        st.write(
            "Le jeu de données est généré automatiquement et de façon "
            "**reproductible** à partir d'un nom (voir `src/generation.py`) : "
            "deux générations avec le même nom produisent toujours "
            "exactement les mêmes élèves ; un nom différent produit un "
            "jeu de données différent. Le nom utilisé se change dans la "
            "barre latérale, sous **Nom utilisé comme graine des données**."
        )
        st.caption(f"Nom actuellement utilisé comme graine : **{nom_chef_de_groupe}**")
        col1, col2 = st.columns([3, 1])
        with col1:
            n_eleves = st.slider(
                "Nombre d'élèves à générer", 50, 1000, 300, step=50, key="n_eleves"
            )
        with col2:
            st.write("")
            st.write("")
            lancer = st.button("Générer / régénérer", type="primary", use_container_width=True)
        if lancer:
            with st.spinner("Génération du jeu de données en cours..."):
                info = api.api_generer_dataset(nom_chef_de_groupe, n_eleves=n_eleves)
            st.success(
                f"Jeu de données généré : {info['nb_lignes']} élèves, "
                f"{info['nb_colonnes']} variables."
            )
            st.rerun()

    if df is None:
        st.info("Aucun jeu de données n'est disponible pour le moment. Générez-le ci-dessus pour commencer.")
        return

    # ----------------------------------------------------------------
    # Indicateurs clés (issus du moteur Data Science)
    # ----------------------------------------------------------------
    stats_moyenne = api.api_analyse_statistique(variable="moyenne_generale")["resultats"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        carte_kpi("Effectif", stats_moyenne["effectif"], "élèves")
    with c2:
        carte_kpi("Moyenne générale", stats_moyenne["moyenne"], "/ 20")
    with c3:
        carte_kpi("Écart-type", stats_moyenne["ecart_type"], "")
    with c4:
        carte_kpi("Valeurs atypiques", stats_moyenne["nb_valeurs_atypiques"], "élève(s)")

    st.write("")

    col_gauche, col_droite = st.columns([3, 2])

    with col_gauche:
        st.markdown("##### Répartition des filières d'origine")
        repartition_filiere = df["filiere_origine"].value_counts().reset_index()
        repartition_filiere.columns = ["Filière", "Effectif"]
        fig = px.bar(
            repartition_filiere, x="Filière", y="Effectif",
            color_discrete_sequence=[COULEUR_CHROME],
        )
        fig.update_layout(
            plot_bgcolor=COULEUR_SURFACE_1, paper_bgcolor=COULEUR_SURFACE_1,
            font_family="Barlow", font_color=COULEUR_TEXTE_1,
            margin=dict(t=10, b=10, l=10, r=10),
            height=300,
        )
        fig.update_xaxes(gridcolor="rgba(192,192,192,0.08)")
        fig.update_yaxes(gridcolor="rgba(192,192,192,0.08)")
        st.plotly_chart(fig, use_container_width=True)

    with col_droite:
        st.markdown("##### Orientations recommandées (historique)")
        repartition_orientation = df["orientation"].value_counts().reset_index()
        repartition_orientation.columns = ["Orientation", "Effectif"]
        fig2 = px.pie(
            repartition_orientation, names="Orientation", values="Effectif",
            color="Orientation", color_discrete_map=COULEURS_ORIENTATION, hole=0.45,
        )
        fig2.update_layout(
            font_family="Barlow", font_color=COULEUR_TEXTE_1,
            paper_bgcolor=COULEUR_SURFACE_1, plot_bgcolor=COULEUR_SURFACE_1,
            margin=dict(t=10, b=10, l=10, r=10),
            height=300, showlegend=True, legend=dict(orientation="h", y=-0.15),
        )
        st.plotly_chart(fig2, use_container_width=True)

    bloc_interpretation(
        "Ce tableau de bord donne une première photographie de l'établissement. "
        "Utilisez le menu à gauche pour répondre, dans l'ordre, aux quatre "
        "questions du conseil pédagogique : distribution des résultats, "
        "lien entre le travail personnel et la réussite, profils d'élèves, "
        "et aide à l'orientation.",
        etiquette="Comment lire ce tableau de bord",
    )
