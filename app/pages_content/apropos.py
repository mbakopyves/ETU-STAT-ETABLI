"""
==============================================================================
PAGE : À propos / Méthodologie
==============================================================================
Page purement informative : elle explique comment les données ont été
générées et quels outils statistiques ont été mobilisés, pour répondre
aux exigences de traçabilité du TP INF232 (Thème D).
==============================================================================
"""

import streamlit as st

from src import generation
from ui_helpers import titre_section, carte_kpi


def render(nom_chef_de_groupe: str):
    titre_section(
        "Méthodologie",
        "Traçabilité du projet — TP INF232 (Thème D)",
        "Cette page documente la génération des données et les méthodes statistiques utilisées.",
    )

    graine = generation.nom_vers_graine(nom_chef_de_groupe)

    c1, c2 = st.columns(2)
    with c1:
        carte_kpi("Chef de groupe", nom_chef_de_groupe)
    with c2:
        carte_kpi("Graine numérique dérivée", graine)

    st.markdown("### Génération des données")
    st.markdown(
        """
        Le nom complet du chef de groupe est normalisé (minuscules, sans
        espaces superflus) puis transformé en une empreinte **SHA-256**.
        Les premiers chiffres de cette empreinte sont convertis en un
        entier, ramené à l'intervalle des entiers 32 bits : c'est la
        **graine** qui initialise le générateur pseudo-aléatoire
        `numpy.random.Generator`.

        Cette approche garantit :
        - qu'un même nom produit **toujours** exactement le même jeu de données ;
        - que deux noms différents produisent, dans l'immense majorité des cas,
          des graines et donc des données différentes ;
        - qu'aucune donnée réelle d'élève n'est utilisée (toutes les données
          sont synthétiques).
        """
    )

    st.markdown("### Variables générées")
    st.markdown(
        """
        | Variable | Description |
        |---|---|
        | `heures_etude_semaine` | Heures de travail personnel par semaine |
        | `taux_absence` | Taux d'absentéisme annuel (%) |
        | `note_maths`, `note_francais`, `note_svt`, `note_philo`, `note_anglais` | Notes disciplinaires sur 20 |
        | `participation_orale` | Indice de participation en classe (/10) |
        | `moyenne_generale` | Moyenne pondérée de l'année — **variable 1** |
        | `note_bac_blanc` | Note à l'examen blanc — **variable 2** |
        | `orientation` | Orientation recommandée — cible du modèle prédictif |
        """
    )

    st.markdown("### Méthodes statistiques mobilisées")
    st.markdown(
        """
        | Question du sujet | Méthode | Module |
        |---|---|---|
        | 1. Distribution des résultats | Statistique univariée (moyenne, médiane, écart-type, IQR, détection d'outliers) | `src/statistique.py` |
        | 2. Lien entre deux variables | Corrélation de Pearson et de Spearman, régression linéaire | `src/correlation.py` |
        | 3. Profils d'élèves | Classification non supervisée (K-Means, ACP, méthode du coude) | `src/clustering.py` |
        | 4. Aide à l'orientation | Classification supervisée (RandomForest) | `src/prediction.py` |
        """
    )

    st.markdown("### Architecture du projet")
    st.markdown(
        """
        Conformément à `docs/03_ARCHITECTURE_LOGICIEL_GLOBALE.md`, l'application
        (dossier `app/`) **ne réalise aucun calcul statistique**. Elle appelle
        uniquement les fonctions exposées par `src/api.py`, qui constitue le
        point d'entrée unique du moteur Data Science.
        """
    )

    st.caption(
        "Projet réalisé dans le cadre du TP INF232 — Statistique et Analyse "
        "de Données, Université de Yaoundé I."
    )
