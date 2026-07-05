"""
==============================================================================
MODULE : style.py
==============================================================================
Identité visuelle de l'application : palette "Argent Chromé", reprise du
design system du projet Hash (SpaceX x Afrique x Sport), adaptée ici au
contexte d'un outil de pilotage pédagogique.

Ce module ne contient AUCUNE logique métier : uniquement des constantes
de couleurs/typographies et l'injection du CSS global.
==============================================================================
"""

import streamlit as st


# --------------------------------------------------------------------------
# 1. PALETTE — "Argent Chromé" (fond noir, accent argent/chrome)
# --------------------------------------------------------------------------
# Fond et surfaces (du plus profond au plus clair)
COULEUR_NOIR = "#080808"          # Fond général de l'application
COULEUR_SURFACE_1 = "#101010"     # Cartes, sidebar
COULEUR_SURFACE_2 = "#181818"     # Cartes légèrement surélevées
COULEUR_SURFACE_3 = "#222222"     # Éléments survolés / actifs
COULEUR_SURFACE_4 = "#2c2c2c"     # Bordures d'éléments interactifs
COULEUR_SURFACE_5 = "#363636"     # Séparateurs marqués

# Argent chromé — accent principal
COULEUR_CHROME = "#c0c0c0"
COULEUR_CHROME_VIF = "#d8d8d8"
COULEUR_CHROME_CLAIR = "#efefef"
COULEUR_CHROME_MOYEN = "#a0a0a0"
COULEUR_CHROME_FONCE = "#787878"
COULEUR_CHROME_PROFOND = "#505050"

# Texte
COULEUR_BLANC = "#ffffff"
COULEUR_TEXTE_1 = "#f0f0f0"       # Texte principal
COULEUR_TEXTE_2 = "#b0b0b0"       # Texte secondaire
COULEUR_TEXTE_3 = "#707070"       # Texte discret / légendes
COULEUR_TEXTE_4 = "#404040"       # Texte quasi invisible (fond sombre)

# États fonctionnels
COULEUR_SUCCES = "#22c55e"        # Bons résultats, points forts
COULEUR_ALERTE = "#ef4444"        # Valeurs atypiques, points faibles
COULEUR_AVERTISSEMENT = "#f59e0b"

# Bordures
BORDURE_FINE = "1px solid rgba(192, 192, 192, 0.10)"
BORDURE_MOYENNE = "1px solid rgba(192, 192, 192, 0.20)"
BORDURE_FORTE = "1px solid rgba(192, 192, 192, 0.40)"

# Anciens noms conservés par compatibilité (utilisés dans certaines pages)
COULEUR_ENCRE = COULEUR_CHROME
COULEUR_OR = COULEUR_CHROME_VIF
COULEUR_GRIS = COULEUR_TEXTE_2
COULEUR_PAPIER = COULEUR_NOIR
COULEUR_CARTE = COULEUR_SURFACE_1
COULEUR_BORDURE = "rgba(192, 192, 192, 0.15)"


def injecter_css():
    """
    Injecte le CSS personnalisé dans la page Streamlit courante.
    Doit être appelé une seule fois, juste après st.set_page_config().
    """
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;600;700;800&family=Barlow:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Barlow', sans-serif;
            color: {COULEUR_TEXTE_1};
        }}

        .stApp {{
            background-color: {COULEUR_NOIR};
        }}

        h1, h2, h3 {{
            font-family: 'Barlow Condensed', sans-serif;
            color: {COULEUR_BLANC};
            font-weight: 700;
            letter-spacing: 0.01em;
        }}

        p, span, label, div {{
            color: {COULEUR_TEXTE_1};
        }}

        /* ---- En-tête façon "letterhead" institutionnel sombre ---- */
        .entete-etablissement {{
            display: flex;
            align-items: center;
            gap: 18px;
            padding: 22px 28px;
            background: {COULEUR_SURFACE_1};
            border: {BORDURE_FINE};
            border-left: 4px solid {COULEUR_CHROME};
            border-radius: 6px;
            margin-bottom: 28px;
        }}
        .entete-blason {{
            width: 52px;
            height: 52px;
            min-width: 52px;
            border-radius: 10px;
            background: {COULEUR_NOIR};
            color: {COULEUR_CHROME};
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Barlow Condensed', sans-serif;
            font-weight: 800;
            font-size: 24px;
            border: {BORDURE_MOYENNE};
        }}
        .entete-titre {{
            font-family: 'Barlow Condensed', sans-serif;
            font-size: 1.6rem;
            font-weight: 800;
            color: {COULEUR_BLANC};
            line-height: 1.2;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }}
        .entete-soustitre {{
            font-family: 'Barlow', sans-serif;
            font-size: 0.92rem;
            color: {COULEUR_TEXTE_2};
        }}

        /* ---- Cartes indicateurs (KPI) ---- */
        .carte-kpi {{
            background: {COULEUR_SURFACE_1};
            border: {BORDURE_FINE};
            border-radius: 6px;
            padding: 18px 20px;
            height: 100%;
        }}
        .carte-kpi .label {{
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: {COULEUR_TEXTE_3};
            font-weight: 600;
            margin-bottom: 6px;
        }}
        .carte-kpi .valeur {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.9rem;
            font-weight: 600;
            color: {COULEUR_CHROME_CLAIR};
        }}
        .carte-kpi .valeur small {{
            font-size: 1rem;
            color: {COULEUR_TEXTE_3};
            font-family: 'Barlow', sans-serif;
        }}
        .carte-kpi .filet {{
            width: 32px;
            height: 3px;
            background: {COULEUR_CHROME};
            margin-top: 10px;
            border-radius: 2px;
        }}

        /* ---- Bloc d'interprétation ---- */
        .bloc-interpretation {{
            background: {COULEUR_SURFACE_1};
            border: {BORDURE_FINE};
            border-left: 4px solid {COULEUR_CHROME};
            border-radius: 6px;
            padding: 18px 22px;
            font-size: 0.98rem;
            line-height: 1.65;
            color: {COULEUR_TEXTE_1};
        }}
        .bloc-interpretation .etiquette {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: {COULEUR_CHROME};
            font-weight: 600;
            display: block;
            margin-bottom: 8px;
        }}

        /* ---- Badges ---- */
        .badge {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 0.78rem;
            font-weight: 600;
            background: {COULEUR_SURFACE_3};
            color: {COULEUR_TEXTE_1};
        }}
        .badge-or {{
            background: {COULEUR_CHROME};
            color: {COULEUR_NOIR};
        }}

        /* Séparateur chromé réutilisable */
        .filet-or {{
            height: 2px;
            background: linear-gradient(90deg, {COULEUR_CHROME}, transparent);
            border: none;
            margin: 6px 0 22px 0;
        }}

        /* ================================================================
           SIDEBAR — inspirée de shadcn/ui "sidebar-07"
           ================================================================ */
        [data-testid="stSidebarUserContent"],
        section[data-testid="stSidebar"] > div {{
            padding-top: 1rem !important;
        }}
        
        /* Remove hover and active background effects for toggle button */
        .st-key-sb_toggle button {{
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: {COULEUR_CHROME} !important;
            padding-top: 0px !important;
            padding-bottom: 0px !important;
            margin-bottom: 4px !important;
            transition: none !important;
        }}
        .st-key-sb_toggle button:hover,
        .st-key-sb_toggle button:active,
        .st-key-sb_toggle button:focus {{
            background-color: transparent !important;
            color: {COULEUR_CHROME} !important;
            border: none !important;
            box-shadow: none !important;
            transition: none !important;
        }}

        section[data-testid="stSidebar"] {{
            background-color: {COULEUR_SURFACE_1} !important;
            border-right: {BORDURE_FINE};
        }}
        section[data-testid="stSidebar"] * {{
            color: {COULEUR_TEXTE_1} !important;
        }}
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea {{
            color: {COULEUR_NOIR} !important;
            background-color: {COULEUR_CHROME_CLAIR} !important;
            caret-color: {COULEUR_NOIR} !important;
            border: none !important;
        }}
        section[data-testid="stSidebar"] input::placeholder {{
            color: {COULEUR_TEXTE_3} !important;
            opacity: 0.8;
        }}

        /* Groupe d'items de nav : libellé discret en petites majuscules */
        .sb-group-label {{
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: {COULEUR_TEXTE_3} !important;
            font-weight: 600;
            padding: 4px 8px;
            margin-top: 6px;
        }}

        /* En-tête de la sidebar (bloc "établissement") */
        .sb-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 6px 4px 10px 4px;
        }}
        .sb-header .sb-avatar {{
            width: 32px;
            height: 32px;
            min-width: 32px;
            border-radius: 7px;
            background: {COULEUR_NOIR};
            border: {BORDURE_MOYENNE};
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Barlow Condensed', sans-serif;
            font-weight: 800;
            color: {COULEUR_CHROME} !important;
        }}
        .sb-header .sb-titre {{
            font-family: 'Barlow Condensed', sans-serif;
            font-weight: 700;
            font-size: 1rem;
            color: {COULEUR_BLANC} !important;
            line-height: 1.1;
        }}
        .sb-header .sb-soustitre {{
            font-size: 0.74rem;
            color: {COULEUR_TEXTE_3} !important;
        }}

        /* Pied de sidebar (bloc "utilisateur") */
        .sb-footer {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px 4px;
            border-top: {BORDURE_FINE};
            margin-top: 8px;
        }}
        .sb-footer .sb-avatar-user {{
            width: 30px;
            height: 30px;
            min-width: 30px;
            border-radius: 50%;
            background: linear-gradient(135deg, {COULEUR_CHROME_FONCE}, {COULEUR_CHROME});
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Barlow Condensed', sans-serif;
            font-weight: 800;
            color: {COULEUR_NOIR} !important;
            font-size: 0.85rem;
        }}
        .sb-footer .sb-nom {{
            font-size: 0.85rem;
            font-weight: 600;
            color: {COULEUR_TEXTE_1} !important;
            line-height: 1.1;
        }}
        .sb-footer .sb-role {{
            font-size: 0.72rem;
            color: {COULEUR_TEXTE_3} !important;
        }}

        /* Boutons de navigation : lignes plates façon liste, pas de gros
           bouton bombé. On neutralise le style "primary/secondary" par
           défaut de Streamlit pour reproduire des lignes de menu sobres. */
        section[data-testid="stSidebar"] button {{
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            justify-content: flex-start !important;
            font-family: 'Barlow', sans-serif !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            padding: 6px 10px !important;
            border-radius: 6px !important;
            color: {COULEUR_TEXTE_2} !important;
            transition: background-color 0.15s ease;
        }}
        section[data-testid="stSidebar"] button:hover {{
            background-color: {COULEUR_SURFACE_3} !important;
            color: {COULEUR_TEXTE_1} !important;
        }}
        /* Item de navigation actif (type="primary") : fond chromé clair */
        section[data-testid="stSidebar"] button[kind="primary"] {{
            background-color: rgba(192, 192, 192, 0.14) !important;
            color: {COULEUR_CHROME_CLAIR} !important;
            font-weight: 600 !important;
            border-left: 2px solid {COULEUR_CHROME} !important;
        }}

        /* ---- Contrôles génériques (formulaires, sliders, onglets) ---- */
        .stSlider [data-baseweb="slider"] {{
            padding-top: 6px;
        }}
        .stTabs [data-baseweb="tab"] {{
            color: {COULEUR_TEXTE_2};
        }}
        .stTabs [aria-selected="true"] {{
            color: {COULEUR_CHROME_CLAIR} !important;
        }}
        div[data-testid="stMetricValue"] {{
            color: {COULEUR_CHROME_CLAIR};
        }}
        .stDataFrame {{
            border: {BORDURE_FINE};
            border-radius: 6px;
        }}

        /* Color all Material Symbols with the primary color */
        [data-testid="stIconMaterial"] {{
            color: {COULEUR_CHROME} !important;
        }}

        /* Hide default Streamlit sidebar toggle buttons */
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapseButton"] {{
            display: none !important;
        }}

        footer {{visibility: hidden;}}
        #MainMenu {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )
