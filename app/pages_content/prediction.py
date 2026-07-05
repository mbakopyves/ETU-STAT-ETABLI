"""
==============================================================================
PAGE : Prédiction (Question 4)
==============================================================================
Cette page appelle uniquement api.api_entrainer_modele_prediction() et
api.api_predire_orientation(). L'entraînement du RandomForest et la
prédiction sont faits par src/prediction.py, jamais ici.
==============================================================================
"""

import os
import streamlit as st

from src import api
from ui_helpers import titre_section, carte_kpi, bloc_interpretation


def render():
    titre_section(
        "Question 4",
        "Aide à l'orientation scolaire",
        "Le modèle propose une orientation à titre indicatif : il ne remplace pas l'avis du conseil pédagogique.",
    )

    onglet_modele, onglet_predire = st.tabs(["📊 Performance du modèle", "🎓 Prédire une orientation"])

    # ------------------------------------------------------------
    # Onglet 1 : entraînement / performance du modèle
    # ------------------------------------------------------------
    with onglet_modele:
        modele_existe = os.path.exists(api.CHEMIN_MODELE_DEFAUT)

        if st.button("Entraîner / ré-entraîner le modèle", type="primary" if not modele_existe else "secondary"):
            try:
                with st.spinner("Entraînement du modèle en cours..."):
                    st.session_state["evaluation_modele"] = api.api_entrainer_modele_prediction()
            except FileNotFoundError:
                st.warning("Aucun jeu de données disponible. Rendez-vous sur la page **Accueil** pour le générer.")

        evaluation = st.session_state.get("evaluation_modele")
        if evaluation is None and modele_existe:
            # Ré-entraîne silencieusement une fois pour afficher les métriques
            # si l'utilisateur n'a pas encore cliqué sur le bouton pendant
            # cette session (le modèle sauvegardé existe déjà sur disque).
            try:
                evaluation = api.api_entrainer_modele_prediction()
                st.session_state["evaluation_modele"] = evaluation
            except FileNotFoundError:
                evaluation = None

        if evaluation is None:
            st.info("Cliquez sur le bouton ci-dessus pour entraîner le modèle et afficher ses performances.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                carte_kpi("Précision (accuracy)", f"{evaluation['accuracy'] * 100:.1f}", "%")
            with c2:
                variable_top = list(evaluation["importance_variables"].items())[0]
                carte_kpi("Variable la plus déterminante", variable_top[0])
            with c3:
                carte_kpi("Nombre de classes", len(evaluation["classes"]))

            st.write("")
            col_import, col_confusion = st.columns(2)
            with col_import:
                st.image(evaluation["graphiques"][0], use_container_width=True)
            with col_confusion:
                st.image(evaluation["graphiques"][1], use_container_width=True)

            bloc_interpretation(
                f"Le modèle atteint une précision de {evaluation['accuracy'] * 100:.1f}% sur les "
                f"élèves de test qu'il n'a jamais vus pendant l'entraînement. La variable la plus "
                f"utile pour orienter un élève est <b>{variable_top[0]}</b>. Ce résultat doit rester "
                "une aide à la décision, discutée en conseil pédagogique.",
                etiquette="Comment lire ces performances",
            )

    # ------------------------------------------------------------
    # Onglet 2 : formulaire de prédiction pour un élève
    # ------------------------------------------------------------
    with onglet_predire:
        st.write("Renseignez le profil d'un élève pour obtenir une proposition d'orientation.")

        with st.form("formulaire_prediction"):
            col1, col2 = st.columns(2)
            with col1:
                note_maths = st.slider("Note de mathématiques", 0.0, 20.0, 10.0, 0.5)
                note_francais = st.slider("Note de français", 0.0, 20.0, 10.0, 0.5)
                note_svt = st.slider("Note de SVT", 0.0, 20.0, 10.0, 0.5)
                note_philo = st.slider("Note de philosophie", 0.0, 20.0, 10.0, 0.5)
                note_anglais = st.slider("Note d'anglais", 0.0, 20.0, 10.0, 0.5)
            with col2:
                heures_etude_semaine = st.slider("Heures d'étude personnelle / semaine", 0.0, 25.0, 8.0, 0.5)
                taux_absence = st.slider("Taux d'absence (%)", 0.0, 40.0, 5.0, 0.5)
                participation_orale = st.slider("Participation orale (/10)", 0.0, 10.0, 5.0, 0.5)
                moyenne_generale = st.slider("Moyenne générale", 0.0, 20.0, 10.0, 0.5)
                note_bac_blanc = st.slider("Note au bac blanc", 0.0, 20.0, 10.0, 0.5)

            valider = st.form_submit_button("Proposer une orientation", type="primary")

        if valider:
            caracteristiques = {
                "note_maths": note_maths,
                "note_francais": note_francais,
                "note_svt": note_svt,
                "note_philo": note_philo,
                "note_anglais": note_anglais,
                "heures_etude_semaine": heures_etude_semaine,
                "taux_absence": taux_absence,
                "participation_orale": participation_orale,
                "moyenne_generale": moyenne_generale,
                "note_bac_blanc": note_bac_blanc,
            }
            try:
                resultat = api.api_predire_orientation(caracteristiques)
            except FileNotFoundError:
                st.warning("Le modèle n'a pas encore été entraîné. Rendez-vous dans l'onglet **Performance du modèle**.")
            else:
                st.markdown(
                    f"""
                    <div class="bloc-interpretation">
                        <span class="etiquette">Orientation proposée</span>
                        <b style="font-size:1.3rem;">{resultat['orientation_predite']}</b><br>
                        Niveau de confiance du modèle : <b>{resultat['confiance'] * 100:.1f}%</b>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.write("")
                st.markdown("###### Détail des probabilités par orientation")
                st.bar_chart(resultat["probabilites"])
