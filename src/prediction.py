"""
==============================================================================
MODULE : prediction.py
==============================================================================
Responsabilité (voir 05_PREDICTION.md) :
    - préparer les données d'entraînement ;
    - entraîner le modèle de classification (RandomForest) ;
    - effectuer les prédictions d'orientation scolaire ;
    - retourner les résultats à l'application.

Le modèle constitue une AIDE à la décision et ne remplace pas
l'appréciation humaine du conseil pédagogique (voir document de référence).

Ce module NE fait NI la génération des données, NI le clustering,
NI l'affichage des résultats (hors périmètre).
==============================================================================
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


VARIABLES_PREDICTION_DEFAUT = [
    "note_maths",
    "note_francais",
    "note_svt",
    "note_philo",
    "note_anglais",
    "heures_etude_semaine",
    "taux_absence",
    "participation_orale",
    "moyenne_generale",
    "note_bac_blanc",
]
VARIABLE_CIBLE = "orientation"


def preparer_donnees_entrainement(df: pd.DataFrame, variables: list = None,
                                   variable_cible: str = VARIABLE_CIBLE,
                                   taille_test: float = 0.25, graine: int = 42):
    """
    Sépare le jeu de données en ensembles d'entraînement et de test.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données généré.
    variables : list[str], optionnel
        Variables explicatives (features).
    variable_cible : str
        Nom de la colonne à prédire (défaut : "orientation").
    taille_test : float
        Proportion réservée au test (défaut : 0.25).
    graine : int
        Graine du générateur aléatoire (reproductibilité).

    Retour
    ------
    tuple
        (X_train, X_test, y_train, y_test, encodeur_cible)

    Erreurs possibles
    -----------------
    KeyError si une variable demandée n'existe pas dans le DataFrame.
    """
    if variables is None:
        variables = VARIABLES_PREDICTION_DEFAUT

    for v in variables + [variable_cible]:
        if v not in df.columns:
            raise KeyError(f"La variable '{v}' n'existe pas dans le jeu de données.")

    X = df[variables].copy()
    encodeur_cible = LabelEncoder()
    y = encodeur_cible.fit_transform(df[variable_cible])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=taille_test, random_state=graine, stratify=y
    )
    return X_train, X_test, y_train, y_test, encodeur_cible


def entrainer_modele(X_train, y_train, graine: int = 42) -> RandomForestClassifier:
    """
    Entraîne un modèle de forêt aléatoire (RandomForestClassifier).

    Retour
    ------
    sklearn.ensemble.RandomForestClassifier
        Modèle entraîné.
    """
    modele = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=graine,
        class_weight="balanced",
    )
    modele.fit(X_train, y_train)
    return modele


def evaluer_modele(modele, X_test, y_test, encodeur_cible: LabelEncoder) -> dict:
    """
    Évalue les performances du modèle sur l'ensemble de test.

    Retour
    ------
    dict
        {
          "accuracy": float,
          "rapport_classification": dict,
          "matrice_confusion": list[list[int]],
          "classes": list[str],
          "importance_variables": dict
        }
    """
    y_pred = modele.predict(X_test)
    accuracy = float(accuracy_score(y_test, y_pred))

    noms_classes = list(encodeur_cible.classes_)
    rapport = classification_report(
        y_test, y_pred, target_names=noms_classes, output_dict=True, zero_division=0
    )
    matrice = confusion_matrix(y_test, y_pred).tolist()

    importance = dict(
        zip(modele.feature_names_in_, [round(float(i), 4) for i in modele.feature_importances_])
    )
    importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))

    return {
        "accuracy": round(accuracy, 4),
        "rapport_classification": rapport,
        "matrice_confusion": matrice,
        "classes": noms_classes,
        "importance_variables": importance,
    }


def generer_graphique_importance(evaluation: dict, dossier_sortie: str) -> str:
    """
    Produit un graphique en barres de l'importance des variables du modèle.
    """
    os.makedirs(dossier_sortie, exist_ok=True)
    importance = evaluation["importance_variables"]

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(list(importance.keys())[::-1], list(importance.values())[::-1],
            color="#55A868")
    ax.set_xlabel("Importance relative")
    ax.set_title("Importance des variables dans la prédiction de l'orientation")
    fig.tight_layout()

    chemin = os.path.join(dossier_sortie, "prediction_importance_variables.png")
    fig.savefig(chemin, dpi=120)
    plt.close(fig)
    return chemin


def generer_graphique_matrice_confusion(evaluation: dict, dossier_sortie: str) -> str:
    """
    Produit une visualisation de la matrice de confusion.
    """
    os.makedirs(dossier_sortie, exist_ok=True)
    matrice = np.array(evaluation["matrice_confusion"])
    classes = evaluation["classes"]

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(matrice, cmap="Blues")
    ax.set_xticks(range(len(classes)))
    ax.set_yticks(range(len(classes)))
    ax.set_xticklabels(classes, rotation=45, ha="right")
    ax.set_yticklabels(classes)
    ax.set_xlabel("Prédiction")
    ax.set_ylabel("Réalité")
    ax.set_title(f"Matrice de confusion (accuracy = {evaluation['accuracy']*100:.1f}%)")

    for i in range(matrice.shape[0]):
        for j in range(matrice.shape[1]):
            ax.text(j, i, str(matrice[i, j]), ha="center", va="center",
                    color="black" if matrice[i, j] < matrice.max() / 2 else "white")

    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    chemin = os.path.join(dossier_sortie, "prediction_matrice_confusion.png")
    fig.savefig(chemin, dpi=120)
    plt.close(fig)
    return chemin


def sauvegarder_modele(modele, encodeur_cible: LabelEncoder, chemin: str) -> str:
    """
    Sauvegarde le modèle entraîné et l'encodeur de la cible sur disque
    (format joblib), afin de pouvoir prédire sans ré-entraîner.
    """
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    joblib.dump({"modele": modele, "encodeur_cible": encodeur_cible}, chemin)
    return os.path.abspath(chemin)


def charger_modele(chemin: str) -> dict:
    """
    Recharge un modèle sauvegardé.

    Retour
    ------
    dict {"modele": ..., "encodeur_cible": ...}
    """
    return joblib.load(chemin)


def predire(modele, encodeur_cible: LabelEncoder, caracteristiques: dict,
            variables: list = None) -> dict:
    """
    Prédit l'orientation scolaire d'un élève à partir de ses caractéristiques.

    Paramètres
    ----------
    modele : RandomForestClassifier
        Modèle entraîné.
    encodeur_cible : LabelEncoder
        Encodeur utilisé pour décoder la classe prédite.
    caracteristiques : dict
        Dictionnaire {nom_variable: valeur} pour un élève.
    variables : list[str], optionnel
        Ordre des variables attendu par le modèle.

    Retour
    ------
    dict
        {
          "orientation_predite": str,
          "confiance": float,
          "probabilites": dict {classe: probabilité}
        }

    Erreurs possibles
    -----------------
    KeyError si une variable requise est manquante dans `caracteristiques`.
    """
    if variables is None:
        variables = VARIABLES_PREDICTION_DEFAUT

    manquantes = [v for v in variables if v not in caracteristiques]
    if manquantes:
        raise KeyError(f"Caractéristiques manquantes pour la prédiction : {manquantes}")

    X_nouveau = pd.DataFrame([{v: caracteristiques[v] for v in variables}])
    probabilites = modele.predict_proba(X_nouveau)[0]
    classe_predite_idx = int(np.argmax(probabilites))
    orientation_predite = encodeur_cible.inverse_transform([classe_predite_idx])[0]

    dict_probas = {
        classe: round(float(p), 4)
        for classe, p in zip(encodeur_cible.classes_, probabilites)
    }

    return {
        "orientation_predite": orientation_predite,
        "confiance": round(float(probabilites[classe_predite_idx]), 4),
        "probabilites": dict_probas,
    }


def entrainer_et_evaluer(df: pd.DataFrame, variables: list = None,
                          dossier_sortie: str = "../outputs",
                          chemin_modele: str = "../data/modele_orientation.joblib") -> dict:
    """
    Fonction de haut niveau exposée à l'API Data Science : prépare les
    données, entraîne le modèle, l'évalue, produit les graphiques et
    sauvegarde le modèle sur disque.
    """
    if variables is None:
        variables = VARIABLES_PREDICTION_DEFAUT

    X_train, X_test, y_train, y_test, encodeur = preparer_donnees_entrainement(
        df, variables
    )
    modele = entrainer_modele(X_train, y_train)
    evaluation = evaluer_modele(modele, X_test, y_test, encodeur)

    graphique_importance = generer_graphique_importance(evaluation, dossier_sortie)
    graphique_confusion = generer_graphique_matrice_confusion(evaluation, dossier_sortie)
    chemin_modele_sauve = sauvegarder_modele(modele, encodeur, chemin_modele)

    return {
        "modele": modele,
        "encodeur_cible": encodeur,
        "evaluation": evaluation,
        "graphiques": [graphique_importance, graphique_confusion],
        "chemin_modele": chemin_modele_sauve,
    }


if __name__ == "__main__":
    df = pd.read_csv("../data/dataset.csv")
    sortie = entrainer_et_evaluer(df)
    print("Accuracy :", sortie["evaluation"]["accuracy"])
    print("Importance des variables :", sortie["evaluation"]["importance_variables"])
    print("Modèle sauvegardé :", sortie["chemin_modele"])

    # Exemple de prédiction pour un nouvel élève
    exemple_eleve = {
        "note_maths": 15.0,
        "note_francais": 8.0,
        "note_svt": 14.0,
        "note_philo": 7.5,
        "note_anglais": 10.0,
        "heures_etude_semaine": 12.0,
        "taux_absence": 4.0,
        "participation_orale": 6.0,
        "moyenne_generale": 11.5,
        "note_bac_blanc": 10.5,
    }
    resultat_prediction = predire(sortie["modele"], sortie["encodeur_cible"], exemple_eleve)
    print("\nExemple de prédiction :", resultat_prediction)
