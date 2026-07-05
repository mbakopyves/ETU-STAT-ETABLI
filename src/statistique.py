"""
==============================================================================
MODULE : statistique.py
==============================================================================
Responsabilité (voir 02_ANALYSE_STATISTIQUE.md) :
    - calculer les indicateurs statistiques descriptifs ;
    - détecter les valeurs atypiques (outliers) ;
    - produire les graphiques ;
    - interpréter les résultats.

Variable étudiée : moyenne_generale (première variable retenue par le
groupe pour répondre à la question 1 du sujet).

Ce module NE fait AUCUNE étude de corrélation, clustering ou classification
(hors périmètre).
==============================================================================
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def calculer_statistiques_descriptives(df: pd.DataFrame, variable: str) -> dict:
    """
    Calcule les indicateurs statistiques descriptifs d'une variable numérique.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données généré.
    variable : str
        Nom de la colonne à analyser (ex. "moyenne_generale").

    Retour
    ------
    dict
        Dictionnaire contenant : effectif, moyenne, mediane, mode, variance,
        ecart_type, min, max, q1, q3, iqr, valeurs_atypiques (liste d'index).

    Erreurs possibles
    -----------------
    KeyError si `variable` n'existe pas dans le DataFrame.
    """
    if variable not in df.columns:
        raise KeyError(f"La variable '{variable}' n'existe pas dans le jeu de données.")

    serie = df[variable].dropna()

    q1 = float(serie.quantile(0.25))
    q3 = float(serie.quantile(0.75))
    iqr = q3 - q1
    borne_basse = q1 - 1.5 * iqr
    borne_haute = q3 + 1.5 * iqr

    outliers_mask = (serie < borne_basse) | (serie > borne_haute)
    valeurs_atypiques = df.loc[serie[outliers_mask].index, ["id_eleve", variable]].to_dict(
        orient="records"
    )

    mode_serie = serie.mode()

    resultats = {
        "variable": variable,
        "effectif": int(serie.count()),
        "moyenne": round(float(serie.mean()), 3),
        "mediane": round(float(serie.median()), 3),
        "mode": round(float(mode_serie.iloc[0]), 3) if not mode_serie.empty else None,
        "variance": round(float(serie.var(ddof=1)), 3),
        "ecart_type": round(float(serie.std(ddof=1)), 3),
        "minimum": round(float(serie.min()), 3),
        "maximum": round(float(serie.max()), 3),
        "q1": round(q1, 3),
        "q3": round(q3, 3),
        "iqr": round(iqr, 3),
        "nb_valeurs_atypiques": int(outliers_mask.sum()),
        "valeurs_atypiques": valeurs_atypiques,
    }
    return resultats


def interpreter_statistiques(resultats: dict) -> str:
    """
    Génère une interprétation textuelle des résultats statistiques.

    Paramètres
    ----------
    resultats : dict
        Sortie de `calculer_statistiques_descriptives`.

    Retour
    ------
    str
        Texte d'interprétation en français.
    """
    v = resultats["variable"]
    moyenne = resultats["moyenne"]
    mediane = resultats["mediane"]
    ecart_type = resultats["ecart_type"]
    nb_outliers = resultats["nb_valeurs_atypiques"]

    if abs(moyenne - mediane) < 0.5:
        forme = "la distribution est relativement symétrique"
    elif moyenne > mediane:
        forme = "la distribution est étalée vers les valeurs hautes (asymétrie positive)"
    else:
        forme = "la distribution est étalée vers les valeurs basses (asymétrie négative)"

    dispersion = "faible" if ecart_type < 2 else ("modérée" if ecart_type < 4 else "forte")

    texte = (
        f"Sur {resultats['effectif']} élèves, la variable '{v}' présente une moyenne de "
        f"{moyenne}/20 et une médiane de {mediane}/20 : {forme}. "
        f"L'écart-type de {ecart_type} traduit une dispersion {dispersion} des résultats autour "
        f"de la moyenne. Les notes s'étendent de {resultats['minimum']} à {resultats['maximum']}, "
        f"avec 50% des élèves situés entre {resultats['q1']} et {resultats['q3']} (écart "
        f"interquartile = {resultats['iqr']}). "
    )
    if nb_outliers > 0:
        texte += (
            f"{nb_outliers} valeur(s) atypique(s) ont été détectée(s) (méthode de l'IQR), "
            "correspondant à des élèves en très grande difficulté ou au contraire très "
            "performants par rapport au reste de la classe."
        )
    else:
        texte += "Aucune valeur atypique n'a été détectée."

    return texte


def generer_graphiques(df: pd.DataFrame, variable: str, dossier_sortie: str) -> list:
    """
    Produit les graphiques nécessaires à l'interprétation de la variable.

    Génère :
      - un histogramme avec courbe de densité ;
      - une boîte à moustaches (boxplot) mettant en évidence les outliers.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données généré.
    variable : str
        Nom de la colonne à visualiser.
    dossier_sortie : str
        Dossier dans lequel enregistrer les images (.png).

    Retour
    ------
    list[str]
        Liste des chemins des fichiers image générés.
    """
    os.makedirs(dossier_sortie, exist_ok=True)
    serie = df[variable].dropna()
    fichiers = []

    # --- Histogramme ---
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.hist(serie, bins=15, color="#4C72B0", edgecolor="white", alpha=0.85)
    ax.axvline(serie.mean(), color="red", linestyle="--", label=f"Moyenne = {serie.mean():.2f}")
    ax.axvline(serie.median(), color="green", linestyle="--", label=f"Médiane = {serie.median():.2f}")
    ax.set_title(f"Distribution de la variable '{variable}'")
    ax.set_xlabel(variable)
    ax.set_ylabel("Effectif")
    ax.legend()
    fig.tight_layout()
    chemin_hist = os.path.join(dossier_sortie, f"histogramme_{variable}.png")
    fig.savefig(chemin_hist, dpi=120)
    plt.close(fig)
    fichiers.append(chemin_hist)

    # --- Boxplot ---
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.boxplot(serie, vert=True, patch_artist=True,
               boxprops=dict(facecolor="#DD8452", alpha=0.8))
    ax.set_title(f"Boîte à moustaches de '{variable}'")
    ax.set_ylabel(variable)
    fig.tight_layout()
    chemin_box = os.path.join(dossier_sortie, f"boxplot_{variable}.png")
    fig.savefig(chemin_box, dpi=120)
    plt.close(fig)
    fichiers.append(chemin_box)

    return fichiers


def analyser(df: pd.DataFrame, variable: str = "moyenne_generale",
             dossier_sortie: str = "../outputs") -> dict:
    """
    Fonction de haut niveau exposée à l'API Data Science.

    Combine calcul des statistiques, interprétation et génération des
    graphiques pour la variable étudiée.

    Retour
    ------
    dict
        {
          "resultats": dict des indicateurs,
          "interpretation": str,
          "graphiques": list[str]
        }
    """
    resultats = calculer_statistiques_descriptives(df, variable)
    interpretation = interpreter_statistiques(resultats)
    graphiques = generer_graphiques(df, variable, dossier_sortie)
    return {
        "resultats": resultats,
        "interpretation": interpretation,
        "graphiques": graphiques,
    }


if __name__ == "__main__":
    df = pd.read_csv("../data/dataset.csv")
    sortie = analyser(df, variable="moyenne_generale", dossier_sortie="../outputs")
    print(sortie["resultats"])
    print()
    print(sortie["interpretation"])
    print()
    print("Graphiques générés :", sortie["graphiques"])
