"""
==============================================================================
MODULE : sidebar.py
==============================================================================
Barre latérale personnalisée, inspirée de la structure shadcn/ui
"sidebar-07" (en-tête établissement, groupes de navigation, item
extensible "Analyses" avec sous-pages, pied utilisateur) avec un mode
réduit qui n'affiche plus que les icônes.

Ce module ne fait aucun calcul : il gère uniquement la navigation
(st.session_state) et, pour le confort, expose le petit formulaire qui
permet de changer le nom utilisé comme graine des données (voir
src/generation.py) en appelant l'API du moteur Data Science.
==============================================================================
"""

import streamlit as st

from style import COULEUR_CHROME


PAGE_ACCUEIL = "Accueil"
PAGE_DONNEES = "Données"
PAGE_METHODOLOGIE = "Méthodologie"

# (clé de page, icône, libellé complet)
SOUS_PAGES_ANALYSE = [
    ("Q1", ":material/trending_up:", "Statistique"),
    ("Q2", ":material/link:", "Corrélation"),
    ("Q3", ":material/extension:", "Clustering"),
    ("Q4", ":material/track_changes:", "Prédiction"),
]


def _initialiser_etat():
    st.session_state.setdefault("sidebar_reduit", False)
    st.session_state.setdefault("page_actuelle", PAGE_ACCUEIL)
    st.session_state.setdefault("derniere_sous_page_analyse", SOUS_PAGES_ANALYSE[0][0])
    st.session_state.setdefault("nom_chef_de_groupe", "Yankoua Mbakop Yves Stephane")


def _aller_a(page_key: str):
    st.session_state["page_actuelle"] = page_key
    if page_key in [cle for cle, _, _ in SOUS_PAGES_ANALYSE]:
        st.session_state["derniere_sous_page_analyse"] = page_key


def _bouton_nav(icone: str, libelle: str, page_key: str, reduit: bool, indente: bool = False):
    """Un item de navigation : icône seule en mode réduit, icône + libellé sinon."""
    actif = st.session_state["page_actuelle"] == page_key
    prefixe = "   " if (indente and not reduit) else ""
    texte = f"{prefixe}{libelle}" if not reduit else ""
    if st.button(
        texte, key=f"nav_{page_key}", use_container_width=True,
        type="primary" if actif else "secondary",
        icon=icone,
        help=libelle if reduit else None,
    ):
        _aller_a(page_key)
        st.rerun()


def _css_largeur_sidebar(reduit: bool):
    """Réduit la largeur physique de la sidebar en mode icônes."""
    largeur = "84px" if reduit else "290px"
    alignement = "center" if reduit else "flex-end"
    padding_droite = "0px" if reduit else "14px"
    st.markdown(
        f"""
        <style>
        section[data-testid="stSidebar"] {{
            width: {largeur} !important;
            min-width: {largeur} !important;
        }}
        section[data-testid="stSidebar"] > div {{
            width: {largeur} !important;
        }}
        /* Alignement dynamique du bouton de réduction */
        .st-key-sb_toggle button {{
            justify-content: {alignement} !important;
            padding-right: {padding_droite} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(api_module) -> str:
    """
    Affiche la sidebar complète et retourne la clé de la page courante
    parmi : "Accueil", "Données", "Q1", "Q2", "Q3", "Q4", "Méthodologie".
    """
    _initialiser_etat()
    reduit = st.session_state["sidebar_reduit"]
    _css_largeur_sidebar(reduit)

    with st.sidebar:
        # ---------------------------------------------------------
        # Bouton de réduction + En-tête établissement
        # ---------------------------------------------------------
        if st.button(
            "",
            key="sb_toggle",
            use_container_width=True,
            icon=":material/menu_open:" if not reduit else ":material/menu:",
        ):
            st.session_state["sidebar_reduit"] = not reduit
            st.rerun()

        if reduit:
            st.markdown(
                """
                <div class="sb-header" style="justify-content:center;">
                    <div class="sb-avatar">É</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="sb-header">
                    <div class="sb-avatar">É</div>
                    <div>
                        <div class="sb-titre">ETU_STAT_ETABLI</div>
                        <div class="sb-soustitre">Établissement</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<hr class='filet-or'>", unsafe_allow_html=True)

        # ---------------------------------------------------------
        # Groupe "Pilotage"
        # ---------------------------------------------------------
        if not reduit:
            st.markdown('<div class="sb-group-label">Pilotage</div>', unsafe_allow_html=True)

        _bouton_nav(":material/home:", "Tableau de bord", PAGE_ACCUEIL, reduit)
        _bouton_nav(":material/list_alt:", "Données", PAGE_DONNEES, reduit)

        if reduit:
            # En mode réduit, "Analyses" devient une seule icône qui ramène
            # à la dernière sous-page consultée (comme un groupe replié).
            page_cible = st.session_state["derniere_sous_page_analyse"]
            _bouton_nav(":material/bar_chart:", "Analyses", page_cible, reduit)
        else:
            st.markdown(
                '<div style="padding:6px 10px; font-size:0.9rem; '
                f'color:{COULEUR_CHROME}; font-weight:600; display:flex; align-items:center; gap:8px;">'
                '<span class="material-symbols-rounded" style="font-size:1.1rem;">bar_chart</span>'
                'Analyses</div>',
                unsafe_allow_html=True,
            )
            for cle, icone, libelle in SOUS_PAGES_ANALYSE:
                _bouton_nav(icone, f"{cle} · {libelle}", cle, reduit, indente=True)

        # ---------------------------------------------------------
        # Groupe "Ressources"
        # ---------------------------------------------------------
        if not reduit:
            st.markdown('<div class="sb-group-label">Ressources</div>', unsafe_allow_html=True)
        _bouton_nav(":material/menu_book:", "Méthodologie", PAGE_METHODOLOGIE, reduit)

        # ---------------------------------------------------------
        # Graine des données (masqué en mode réduit, pas la place)
        # ---------------------------------------------------------
        if not reduit:
            st.markdown("<hr class='filet-or'>", unsafe_allow_html=True)
            st.markdown('<div class="sb-group-label">Graine des données</div>', unsafe_allow_html=True)
            with st.form("form_nom_graine", clear_on_submit=False):
                nom_saisi = st.text_input(
                    "Nom (personne ou chef de groupe)",
                    value=st.session_state["nom_chef_de_groupe"],
                    label_visibility="collapsed",
                    help=(
                        "Change entièrement le jeu de données généré : le même nom "
                        "reproduit toujours exactement les mêmes élèves, un nom "
                        "différent produit un jeu de données différent."
                    ),
                )
                valider_nom = st.form_submit_button("✅ Valider et régénérer", use_container_width=True)

            if valider_nom and nom_saisi.strip():
                st.session_state["nom_chef_de_groupe"] = nom_saisi.strip()
                with st.spinner("Régénération des données..."):
                    api_module.api_generer_dataset(
                        nom_saisi.strip(), n_eleves=st.session_state.get("n_eleves", 300)
                    )
                st.success("Données régénérées avec ce nom.")
                st.rerun()

        # ---------------------------------------------------------
        # Pied de sidebar : utilisateur
        # ---------------------------------------------------------
        if reduit:
            st.markdown(
                """
                <div class="sb-footer" style="justify-content:center; border-top:none;">
                    <div class="sb-avatar-user">G</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="sb-footer">
                    <div class="sb-avatar-user">G</div>
                    <div>
                        <div class="sb-nom">GROUPE45</div>
                        <div class="sb-role">Étudiant · L2 Informatique</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    return st.session_state["page_actuelle"]
