"""
==============================================================================
MODULE : api.py
==============================================================================
Responsabilité (voir 06_API_DATASCIENCE.md) :

    Ce module constitue le POINT D'ENTRÉE UNIQUE du moteur Data Science
    pour l'équipe Application. L'application ne doit JAMAIS appeler
    directement generation.py, statistique.py, correlation.py,
    clustering.py ou prediction.py : elle passe uniquement par les
    fonctions exposées ici.

    Principe (voir document de référence) :
        "L'application ne réalise aucun calcul statistique. Toutes les
        opérations d'analyse sont exécutées par le moteur Data Science."

Chaque fonction publique ci-dessous documente :
    - son objectif ;
    - ses paramètres d'entrée ;
    - sa valeur de retour ;
    - les erreurs possibles.
==============================================================================
"""

import os
import pandas as pd

from . import generation
from . import statistique
from . import correlation
from . import clustering
from . import prediction


# Emplacements par défaut (modifiables par l'application si besoin)
CHEMIN_CSV_DEFAUT = os.path.join(os.path.dirname(__file__), "..", "data", "dataset.csv")
CHEMIN_MODELE_DEFAUT = os.path.join(os.path.dirname(__file__), "..", "data", "modele_orientation.joblib")
DOSSIER_OUTPUTS_DEFAUT = os.path.join(os.path.dirname(__file__), "..", "outputs")


# --------------------------------------------------------------------------
# 1. GÉNÉRATION DES DONNÉES
# --------------------------------------------------------------------------
def api_generer_dataset(nom_chef_de_groupe: str, n_eleves: int = 300,
                         chemin_csv: str = CHEMIN_CSV_DEFAUT) -> dict:
    """
    Objectif
    --------
    Générer (ou régénérer) le jeu de données du projet de manière
    reproductible et l'enregistrer au format CSV.

    Paramètres
    ----------
    nom_chef_de_groupe : str
        Nom complet du chef de groupe (source de la graine aléatoire).
    n_eleves : int
        Nombre d'élèves à générer (défaut : 300).
    chemin_csv : str
        Chemin du fichier CSV de sortie.

    Retour
    ------
    dict
        {
          "nb_lignes": int,
          "nb_colonnes": int,
          "colonnes": list[str],
          "chemin_fichier": str
        }

    Erreurs possibles
    -----------------
    OSError si le fichier ne peut pas être écrit (droits, disque plein...).
    """
    df = generation.generer_dataset(nom_chef_de_groupe, n_eleves)
    chemin = generation.sauvegarder_dataset(df, chemin_csv)
    return {
        "nb_lignes": int(df.shape[0]),
        "nb_colonnes": int(df.shape[1]),
        "colonnes": list(df.columns),
        "chemin_fichier": chemin,
    }


def api_charger_dataset(chemin_csv: str = CHEMIN_CSV_DEFAUT) -> pd.DataFrame:
    """
    Objectif
    --------
    Charger le jeu de données déjà généré, pour affichage ou analyse.

    Paramètres
    ----------
    chemin_csv : str
        Chemin du fichier CSV à charger.

    Retour
    ------
    pandas.DataFrame

    Erreurs possibles
    -----------------
    FileNotFoundError si le fichier n'existe pas (l'application doit
    proposer de lancer `api_generer_dataset` au préalable).
    """
    if not os.path.exists(chemin_csv):
        raise FileNotFoundError(
            f"Le fichier '{chemin_csv}' est introuvable. "
            "Appelez d'abord api_generer_dataset()."
        )
    return pd.read_csv(chemin_csv)


# --------------------------------------------------------------------------
# 2. ANALYSE STATISTIQUE (Question 1)
# --------------------------------------------------------------------------
def api_analyse_statistique(variable: str = "moyenne_generale",
                             chemin_csv: str = CHEMIN_CSV_DEFAUT,
                             dossier_sortie: str = DOSSIER_OUTPUTS_DEFAUT) -> dict:
    """
    Objectif
    --------
    Répondre à la question 1 du sujet : décrire la distribution d'une
    variable (indicateurs statistiques + graphiques + interprétation).

    Paramètres
    ----------
    variable : str
        Variable à analyser (défaut : "moyenne_generale").
    chemin_csv : str
        Chemin du jeu de données.
    dossier_sortie : str
        Dossier où écrire les graphiques.

    Retour
    ------
    dict
        {
          "resultats": dict des indicateurs statistiques,
          "interpretation": str,
          "graphiques": list[str] (chemins des images générées)
        }

    Erreurs possibles
    -----------------
    FileNotFoundError si le dataset n'a pas encore été généré.
    KeyError si `variable` n'existe pas dans le jeu de données.
    """
    df = api_charger_dataset(chemin_csv)
    return statistique.analyser(df, variable, dossier_sortie)


# --------------------------------------------------------------------------
# 3. ANALYSE DE CORRÉLATION (Question 2)
# --------------------------------------------------------------------------
def api_analyse_correlation(variable_x: str = "heures_etude_semaine",
                             variable_y: str = "moyenne_generale",
                             chemin_csv: str = CHEMIN_CSV_DEFAUT,
                             dossier_sortie: str = DOSSIER_OUTPUTS_DEFAUT) -> dict:
    """
    Objectif
    --------
    Répondre à la question 2 du sujet : étudier la relation entre deux
    variables (corrélation + graphique + interprétation).

    Paramètres
    ----------
    variable_x, variable_y : str
        Les deux variables à comparer.
    chemin_csv : str
        Chemin du jeu de données.
    dossier_sortie : str
        Dossier où écrire le graphique.

    Retour
    ------
    dict
        {
          "resultats": dict des indicateurs de corrélation,
          "interpretation": str,
          "graphique": str (chemin de l'image générée)
        }

    Erreurs possibles
    -----------------
    FileNotFoundError si le dataset n'a pas encore été généré.
    KeyError si l'une des deux variables n'existe pas.
    """
    df = api_charger_dataset(chemin_csv)
    return correlation.analyser(df, variable_x, variable_y, dossier_sortie)


# --------------------------------------------------------------------------
# 4. CLUSTERING (Question 3)
# --------------------------------------------------------------------------
def api_clustering(n_clusters: int = 4, variables: list = None,
                    chemin_csv: str = CHEMIN_CSV_DEFAUT,
                    dossier_sortie: str = DOSSIER_OUTPUTS_DEFAUT) -> dict:
    """
    Objectif
    --------
    Répondre à la question 3 du sujet : identifier automatiquement des
    groupes d'élèves aux profils similaires.

    Paramètres
    ----------
    n_clusters : int
        Nombre de groupes à identifier (défaut : 4).
    variables : list[str], optionnel
        Variables utilisées pour le clustering.
    chemin_csv : str
        Chemin du jeu de données.
    dossier_sortie : str
        Dossier où écrire les graphiques.

    Retour
    ------
    dict
        {
          "eleves_avec_cluster": list[dict] (id_eleve, nom_eleve, cluster, ...),
          "resume_clusters": dict (profil moyen par cluster),
          "interpretation": str,
          "graphiques": list[str]
        }

    Erreurs possibles
    -----------------
    FileNotFoundError si le dataset n'a pas encore été généré.
    KeyError si une variable demandée n'existe pas.
    ValueError si n_clusters est invalide.
    """
    df = api_charger_dataset(chemin_csv)
    sortie = clustering.analyser(df, variables, n_clusters, dossier_sortie)

    colonnes_utiles = ["id_eleve", "nom_eleve", "cluster"]
    eleves = sortie["df_resultat"][colonnes_utiles].to_dict(orient="records")

    return {
        "eleves_avec_cluster": eleves,
        "resume_clusters": sortie["resume_clusters"].to_dict(orient="index"),
        "interpretation": sortie["interpretation"],
        "graphiques": sortie["graphiques"],
    }


# --------------------------------------------------------------------------
# 5. PRÉDICTION (Question 4)
# --------------------------------------------------------------------------
def api_entrainer_modele_prediction(
    chemin_csv: str = CHEMIN_CSV_DEFAUT,
    dossier_sortie: str = DOSSIER_OUTPUTS_DEFAUT,
    chemin_modele: str = CHEMIN_MODELE_DEFAUT,
) -> dict:
    """
    Objectif
    --------
    Entraîner (ou ré-entraîner) le modèle de prédiction d'orientation
    scolaire et documenter ses performances.

    Paramètres
    ----------
    chemin_csv : str
        Chemin du jeu de données d'entraînement.
    dossier_sortie : str
        Dossier où écrire les graphiques d'évaluation.
    chemin_modele : str
        Chemin où sauvegarder le modèle entraîné.

    Retour
    ------
    dict
        {
          "accuracy": float,
          "rapport_classification": dict,
          "matrice_confusion": list[list[int]],
          "classes": list[str],
          "importance_variables": dict,
          "graphiques": list[str],
          "chemin_modele": str
        }

    Erreurs possibles
    -----------------
    FileNotFoundError si le dataset n'a pas encore été généré.
    """
    df = api_charger_dataset(chemin_csv)
    sortie = prediction.entrainer_et_evaluer(df, dossier_sortie=dossier_sortie,
                                              chemin_modele=chemin_modele)
    resultat = dict(sortie["evaluation"])
    resultat["graphiques"] = sortie["graphiques"]
    resultat["chemin_modele"] = sortie["chemin_modele"]
    return resultat


def api_predire_orientation(caracteristiques_eleve: dict,
                             chemin_modele: str = CHEMIN_MODELE_DEFAUT) -> dict:
    """
    Objectif
    --------
    Répondre à la question 4 du sujet : proposer une orientation scolaire
    pour un élève à partir de ses caractéristiques. Ce résultat est une
    AIDE À LA DÉCISION et ne remplace pas l'appréciation humaine.

    Paramètres
    ----------
    caracteristiques_eleve : dict
        Dictionnaire contenant au minimum les clés :
        note_maths, note_francais, note_svt, note_philo, note_anglais,
        heures_etude_semaine, taux_absence, participation_orale,
        moyenne_generale, note_bac_blanc.
    chemin_modele : str
        Chemin du modèle entraîné (voir api_entrainer_modele_prediction).

    Retour
    ------
    dict
        {
          "orientation_predite": str,
          "confiance": float (entre 0 et 1),
          "probabilites": dict {classe: probabilité}
        }

    Erreurs possibles
    -----------------
    FileNotFoundError si le modèle n'a pas encore été entraîné (l'application
    doit proposer d'appeler `api_entrainer_modele_prediction` au préalable).
    KeyError si une caractéristique requise est manquante.
    """
    if not os.path.exists(chemin_modele):
        raise FileNotFoundError(
            f"Le modèle '{chemin_modele}' est introuvable. "
            "Appelez d'abord api_entrainer_modele_prediction()."
        )
    donnees_modele = prediction.charger_modele(chemin_modele)
    return prediction.predire(
        donnees_modele["modele"], donnees_modele["encodeur_cible"], caracteristiques_eleve
    )
