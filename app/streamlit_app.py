"""
==============================================================================
APPLICATION : streamlit_app.py
==============================================================================
Point d'entrée de l'application (équipe Application, voir AGENTS.md).

Ce fichier :
    1. configure la page Streamlit et charge le style visuel ;
    2. affiche la sidebar personnalisée (sidebar.py) et récupère la page
       choisie ;
    3. redirige vers la page choisie (chaque page est un module dans
       pages_content/).

Conformément à 06_API_DATASCIENCE.md, ce fichier et les pages qu'il
appelle NE FONT AUCUN calcul statistique : ils appellent uniquement les
fonctions de src/api.py et affichent les résultats retournés.

Lancement (depuis la racine du projet "etu_stat_etabli") :
    streamlit run app/streamlit_app.py
==============================================================================
"""

import os
import sys

import streamlit as st

# Permet d'importer le package "src" (le moteur Data Science) et les
# modules locaux (style.py, ui_helpers.py, sidebar.py, pages_content/...)
# quelle que soit la manière dont Streamlit est lancé.
RACINE_PROJET = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.abspath(RACINE_PROJET))
sys.path.insert(0, os.path.dirname(__file__))

from style import injecter_css
from ui_helpers import entete_application
from sidebar import render_sidebar
from pages_content import accueil, donnees, statistique, correlation, clustering, prediction, apropos
from src import api


# --------------------------------------------------------------------------
# 1. Configuration générale de la page
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="ETU_STAT_ETABLI — Pilotage pédagogique",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)
injecter_css()

# --------------------------------------------------------------------------
# 2. Sidebar personnalisée : navigation + graine des données
# --------------------------------------------------------------------------
page_choisie = render_sidebar(api)
NOM_CHEF_DE_GROUPE = st.session_state["nom_chef_de_groupe"]

# --------------------------------------------------------------------------
# 3. En-tête de l'application
# --------------------------------------------------------------------------
entete_application(
    nom_etablissement="ETU_STAT_ETABLI",
    sous_titre="Outil d'analyse des résultats scolaires — Terminale · Thème D",
)

# --------------------------------------------------------------------------
# 4. Routage vers la page choisie
# --------------------------------------------------------------------------
if page_choisie == "Accueil":
    accueil.render(NOM_CHEF_DE_GROUPE)
elif page_choisie == "Données":
    donnees.render()
elif page_choisie == "Q1":
    statistique.render()
elif page_choisie == "Q2":
    correlation.render()
elif page_choisie == "Q3":
    clustering.render()
elif page_choisie == "Q4":
    prediction.render()
elif page_choisie == "Méthodologie":
    apropos.render(NOM_CHEF_DE_GROUPE)
