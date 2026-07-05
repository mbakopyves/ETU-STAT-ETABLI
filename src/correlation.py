"""
==============================================================================
MODULE : correlation.py
==============================================================================
Responsabilité (voir 03_ANALYSE_DES_CORRELATION.md) :
    - mesurer la relation entre deux variables ;
    - produire une représentation graphique adaptée (nuage de points) ;
    - interpréter les résultats obtenus.

Variables étudiées : heures_etude_semaine (X) et moyenne_generale (Y)
(les deux variables retenues par le groupe pour répondre à la question 2
du sujet).

Ce module NE fait AUCUNE classification, prédiction ou génération de
données (hors périmètre).
==============================================================================
"""

import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def calculer_correlation(df: pd.DataFrame, variable_x: str, variable_y: str) -> dict:
    """
    Calcule les indicateurs de corrélation entre deux variables numériques.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données généré.
    variable_x, variable_y : str
        Noms des deux colonnes à comparer.

    Retour
    ------
    dict
        {
          "variable_x", "variable_y",
          "pearson_r", "pearson_p_value",
          "spearman_rho", "spearman_p_value",
          "sens", "intensite",
          "droite_regression": {"pente", "intercept"}
        }

    Erreurs possibles
    -----------------
    KeyError si l'une des deux variables n'existe pas dans le DataFrame.
    """
    for v in (variable_x, variable_y):
        if v not in df.columns:
            raise KeyError(f"La variable '{v}' n'existe pas dans le jeu de données.")

    sous_df = df[[variable_x, variable_y]].dropna()
    x = sous_df[variable_x]
    y = sous_df[variable_y]

    pearson_r, pearson_p = stats.pearsonr(x, y)
    spearman_rho, spearman_p = stats.spearmanr(x, y)
    pente, intercept, r_value, p_value, std_err = stats.linregress(x, y)

    if pearson_r > 0.02:
        sens = "positive"
    elif pearson_r < -0.02:
        sens = "négative"
    else:
        sens = "quasi nulle / inexistante"

    abs_r = abs(pearson_r)
    if abs_r < 0.2:
        intensite = "très faible"
    elif abs_r < 0.4:
        intensite = "faible"
    elif abs_r < 0.6:
        intensite = "modérée"
    elif abs_r < 0.8:
        intensite = "forte"
    else:
        intensite = "très forte"

    return {
        "variable_x": variable_x,
        "variable_y": variable_y,
        "pearson_r": round(float(pearson_r), 4),
        "pearson_p_value": float(pearson_p),
        "spearman_rho": round(float(spearman_rho), 4),
        "spearman_p_value": float(spearman_p),
        "sens": sens,
        "intensite": intensite,
        "droite_regression": {
            "pente": round(float(pente), 4),
            "intercept": round(float(intercept), 4),
        },
    }


def interpreter_correlation(resultats: dict) -> str:
    """
    Génère une interprétation textuelle de la corrélation mesurée.
    """
    vx, vy = resultats["variable_x"], resultats["variable_y"]
    r = resultats["pearson_r"]
    p = resultats["pearson_p_value"]
    sens = resultats["sens"]
    intensite = resultats["intensite"]

    significativite = (
        "statistiquement significative (p < 0.05)"
        if p < 0.05
        else "non significative au seuil de 5% (p >= 0.05)"
    )

    texte = (
        f"Le coefficient de corrélation de Pearson entre '{vx}' et '{vy}' est de {r} "
        f"(coefficient de Spearman : {resultats['spearman_rho']}). "
        f"Cette relation est {sens}, d'intensité {intensite}, et {significativite}. "
    )
    if sens == "positive" and intensite not in ("très faible",):
        texte += (
            f"Concrètement, plus le nombre d'heures d'étude augmente, plus la moyenne "
            f"générale a tendance à augmenter également."
        )
    elif sens == "négative" and intensite not in ("très faible",):
        texte += (
            f"Concrètement, une augmentation de '{vx}' est associée à une diminution de '{vy}'."
        )
    else:
        texte += "Aucune tendance claire ne se dégage entre ces deux variables."

    return texte


def generer_graphique(df: pd.DataFrame, variable_x: str, variable_y: str,
                       resultats: dict, dossier_sortie: str) -> str:
    """
    Produit un nuage de points avec droite de régression.

    Retour
    ------
    str
        Chemin du fichier image généré.
    """
    os.makedirs(dossier_sortie, exist_ok=True)
    sous_df = df[[variable_x, variable_y]].dropna()
    x = sous_df[variable_x]
    y = sous_df[variable_y]

    pente = resultats["droite_regression"]["pente"]
    intercept = resultats["droite_regression"]["intercept"]

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(x, y, alpha=0.5, color="#4C72B0", label="Élèves")
    x_ligne = np.linspace(x.min(), x.max(), 100)
    y_ligne = pente * x_ligne + intercept
    ax.plot(x_ligne, y_ligne, color="red",
            label=f"Régression (r = {resultats['pearson_r']})")
    ax.set_xlabel(variable_x)
    ax.set_ylabel(variable_y)
    ax.set_title(f"Relation entre '{variable_x}' et '{variable_y}'")
    ax.legend()
    fig.tight_layout()

    chemin = os.path.join(dossier_sortie, f"correlation_{variable_x}_{variable_y}.png")
    fig.savefig(chemin, dpi=120)
    plt.close(fig)
    return chemin


def analyser(df: pd.DataFrame, variable_x: str = "heures_etude_semaine",
             variable_y: str = "moyenne_generale",
             dossier_sortie: str = "../outputs") -> dict:
    """
    Fonction de haut niveau exposée à l'API Data Science.
    """
    resultats = calculer_correlation(df, variable_x, variable_y)
    interpretation = interpreter_correlation(resultats)
    graphique = generer_graphique(df, variable_x, variable_y, resultats, dossier_sortie)
    return {
        "resultats": resultats,
        "interpretation": interpretation,
        "graphique": graphique,
    }


if __name__ == "__main__":
    df = pd.read_csv("../data/dataset.csv")
    sortie = analyser(df, "heures_etude_semaine", "moyenne_generale", "../outputs")
    print(sortie["resultats"])
    print()
    print(sortie["interpretation"])
    print()
    print("Graphique généré :", sortie["graphique"])
