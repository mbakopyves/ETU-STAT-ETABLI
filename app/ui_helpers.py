"""
==============================================================================
MODULE : ui_helpers.py
==============================================================================
Petites fonctions qui fabriquent des blocs HTML réutilisables (en-tête,
carte indicateur, bloc d'interprétation...). Regrouper ces fonctions ici
évite de dupliquer le même bout de HTML dans chaque page.

Aucune de ces fonctions ne fait de calcul : elles reçoivent des valeurs
déjà calculées par le moteur Data Science (src/api.py) et se contentent
de les mettre en forme.
==============================================================================
"""

import streamlit as st


def entete_application(nom_etablissement: str, sous_titre: str):
    """
    Affiche l'en-tête façon "en-tête de courrier officiel" en haut de
    chaque page : un blason (rond avec initiale), le nom de
    l'établissement, et un sous-titre.
    """
    initiale = nom_etablissement.strip()[0].upper() if nom_etablissement.strip() else "E"
    st.markdown(
        f"""
        <div class="entete-etablissement">
            <div class="entete-blason">{initiale}</div>
            <div>
                <div class="entete-titre">{nom_etablissement}</div>
                <div class="entete-soustitre">{sous_titre}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def titre_section(numero: str, titre: str, description: str = ""):
    """
    Affiche un titre de section numéroté (ex. "Question 1") suivi
    d'une courte description, séparé du contenu par un filet doré.
    """
    st.markdown(
        f"""
        <div style="margin-top:6px;">
            <span style="font-family:'JetBrains Mono', monospace; color:#C9A227;
                         font-size:0.85rem; font-weight:600;">{numero}</span>
            <h2 style="margin-top:2px; margin-bottom:4px;">{titre}</h2>
            <p style="color:#5B6472; margin-top:0;">{description}</p>
        </div>
        <hr class="filet-or" />
        """,
        unsafe_allow_html=True,
    )


def carte_kpi(label: str, valeur, unite: str = ""):
    """
    Affiche une carte indicateur (KPI) : un label en petites majuscules
    et une valeur mise en avant en gros caractères "mono".

    Paramètres
    ----------
    label : str
        Nom de l'indicateur (ex. "Moyenne").
    valeur : str | int | float
        Valeur déjà calculée par le moteur Data Science.
    unite : str
        Unité optionnelle affichée en plus petit à côté de la valeur.
    """
    st.markdown(
        f"""
        <div class="carte-kpi">
            <div class="label">{label}</div>
            <div class="valeur">{valeur} <small>{unite}</small></div>
            <div class="filet"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def bloc_interpretation(texte: str, etiquette: str = "Lecture des résultats"):
    """
    Affiche un bloc de texte façon "note de service" pour présenter
    l'interprétation en langage clair fournie par le moteur Data Science.
    """
    st.markdown(
        f"""
        <div class="bloc-interpretation">
            <span class="etiquette">{etiquette}</span>
            {texte}
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge(texte: str, dore: bool = False):
    """Retourne le HTML d'un petit badge (utilisé dans les tableaux)."""
    classe = "badge badge-or" if dore else "badge"
    return f'<span class="{classe}">{texte}</span>'
