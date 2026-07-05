"""
==============================================================================
MODULE : clustering.py
==============================================================================
Responsabilité (voir 04_CLUSTERING.md) :
    - préparer les données nécessaires au clustering ;
    - appliquer une méthode de classification non supervisée (K-Means) ;
    - attribuer un cluster à chaque élève ;
    - produire les visualisations permettant d'interpréter les résultats.

Ce module NE fait NI la génération des données, NI les statistiques
descriptives, NI la prédiction d'une orientation (hors périmètre).
==============================================================================
"""

import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


VARIABLES_CLUSTERING_DEFAUT = [
    "note_maths",
    "note_francais",
    "note_svt",
    "note_philo",
    "note_anglais",
    "heures_etude_semaine",
    "participation_orale",
]


def preparer_donnees(df: pd.DataFrame, variables: list) -> tuple:
    """
    Sélectionne et standardise les variables utilisées pour le clustering.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données généré.
    variables : list[str]
        Colonnes numériques à utiliser pour le clustering.

    Retour
    ------
    tuple (numpy.ndarray, sklearn.preprocessing.StandardScaler)
        Matrice standardisée (moyenne 0, écart-type 1) et le scaler utilisé.

    Erreurs possibles
    -----------------
    KeyError si une variable demandée n'existe pas dans le DataFrame.
    """
    for v in variables:
        if v not in df.columns:
            raise KeyError(f"La variable '{v}' n'existe pas dans le jeu de données.")

    X = df[variables].copy()
    scaler = StandardScaler()
    X_std = scaler.fit_transform(X)
    return X_std, scaler


def determiner_k_optimal(X_std: np.ndarray, k_min: int = 2, k_max: int = 8,
                          graine: int = 42) -> dict:
    """
    Calcule l'inertie (méthode du coude) pour différentes valeurs de k,
    afin d'aider à choisir le nombre de clusters.

    Retour
    ------
    dict {k: inertie}
    """
    inerties = {}
    for k in range(k_min, k_max + 1):
        modele = KMeans(n_clusters=k, random_state=graine, n_init=10)
        modele.fit(X_std)
        inerties[k] = float(modele.inertia_)
    return inerties


def appliquer_clustering(df: pd.DataFrame, variables: list = None,
                          n_clusters: int = 4, graine: int = 42) -> pd.DataFrame:
    """
    Applique un clustering K-Means sur le jeu de données.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données généré.
    variables : list[str], optionnel
        Variables utilisées pour le clustering (défaut : notes + habitudes
        de travail de l'élève).
    n_clusters : int
        Nombre de groupes à identifier (défaut : 4).
    graine : int
        Graine du générateur aléatoire pour garantir la reproductibilité.

    Retour
    ------
    pandas.DataFrame
        Copie du DataFrame original enrichie d'une colonne "cluster".

    Erreurs possibles
    -----------------
    KeyError si une variable demandée n'existe pas dans le DataFrame.
    ValueError si n_clusters < 2 ou n_clusters > effectif.
    """
    if variables is None:
        variables = VARIABLES_CLUSTERING_DEFAUT

    if n_clusters < 2:
        raise ValueError("n_clusters doit être supérieur ou égal à 2.")
    if n_clusters > len(df):
        raise ValueError("n_clusters ne peut pas dépasser le nombre d'élèves.")

    X_std, _ = preparer_donnees(df, variables)
    modele = KMeans(n_clusters=n_clusters, random_state=graine, n_init=10)
    labels = modele.fit_predict(X_std)

    df_resultat = df.copy()
    df_resultat["cluster"] = labels
    return df_resultat


def resumer_clusters(df_resultat: pd.DataFrame, variables: list = None) -> pd.DataFrame:
    """
    Produit un résumé statistique (moyenne des variables) par cluster,
    afin de faciliter l'interprétation des profils d'élèves identifiés.

    Retour
    ------
    pandas.DataFrame
        Index = numéro de cluster, colonnes = moyennes des variables + effectif.
    """
    if variables is None:
        variables = VARIABLES_CLUSTERING_DEFAUT

    resume = df_resultat.groupby("cluster")[variables].mean().round(2)
    resume["effectif"] = df_resultat.groupby("cluster").size()
    return resume


def interpreter_clusters(resume: pd.DataFrame) -> str:
    """
    Génère une interprétation textuelle des profils de clusters obtenus,
    en comparant chaque groupe à la moyenne générale.
    """
    lignes = []
    moyenne_globale = resume.drop(columns="effectif").mean()

    for cluster_id, ligne in resume.iterrows():
        points_forts = []
        points_faibles = []
        for var in resume.columns:
            if var == "effectif":
                continue
            ecart = ligne[var] - moyenne_globale[var]
            if ecart > 0.5:
                points_forts.append(var)
            elif ecart < -0.5:
                points_faibles.append(var)

        description = f"Cluster {cluster_id} ({int(ligne['effectif'])} élèves) : "
        if points_forts:
            description += f"points forts en {', '.join(points_forts)}. "
        if points_faibles:
            description += f"points faibles en {', '.join(points_faibles)}. "
        if not points_forts and not points_faibles:
            description += "profil proche de la moyenne générale."
        lignes.append(description)

    return "\n".join(lignes)


def generer_graphique_pca(df_resultat: pd.DataFrame, variables: list = None,
                           dossier_sortie: str = "../outputs") -> str:
    """
    Projette les élèves sur un plan 2D (ACP) pour visualiser les clusters.

    Retour
    ------
    str
        Chemin du fichier image généré.
    """
    if variables is None:
        variables = VARIABLES_CLUSTERING_DEFAUT

    os.makedirs(dossier_sortie, exist_ok=True)
    X_std, _ = preparer_donnees(df_resultat, variables)

    pca = PCA(n_components=2, random_state=42)
    composantes = pca.fit_transform(X_std)

    fig, ax = plt.subplots(figsize=(7, 6))
    scatter = ax.scatter(
        composantes[:, 0], composantes[:, 1],
        c=df_resultat["cluster"], cmap="tab10", alpha=0.7
    )
    ax.set_xlabel(f"Composante 1 ({pca.explained_variance_ratio_[0]*100:.1f}% de variance)")
    ax.set_ylabel(f"Composante 2 ({pca.explained_variance_ratio_[1]*100:.1f}% de variance)")
    ax.set_title("Visualisation des clusters d'élèves (ACP à 2 dimensions)")
    legende = ax.legend(*scatter.legend_elements(), title="Cluster")
    ax.add_artist(legende)
    fig.tight_layout()

    chemin = os.path.join(dossier_sortie, "clustering_pca.png")
    fig.savefig(chemin, dpi=120)
    plt.close(fig)
    return chemin


def generer_graphique_coude(inerties: dict, dossier_sortie: str = "../outputs") -> str:
    """
    Produit le graphique de la méthode du coude pour justifier le choix de k.
    """
    os.makedirs(dossier_sortie, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(list(inerties.keys()), list(inerties.values()), marker="o", color="#4C72B0")
    ax.set_xlabel("Nombre de clusters (k)")
    ax.set_ylabel("Inertie intra-cluster")
    ax.set_title("Méthode du coude")
    fig.tight_layout()
    chemin = os.path.join(dossier_sortie, "clustering_coude.png")
    fig.savefig(chemin, dpi=120)
    plt.close(fig)
    return chemin


def analyser(df: pd.DataFrame, variables: list = None, n_clusters: int = 4,
             dossier_sortie: str = "../outputs") -> dict:
    """
    Fonction de haut niveau exposée à l'API Data Science.
    """
    if variables is None:
        variables = VARIABLES_CLUSTERING_DEFAUT

    X_std, _ = preparer_donnees(df, variables)
    inerties = determiner_k_optimal(X_std)
    df_resultat = appliquer_clustering(df, variables, n_clusters)
    resume = resumer_clusters(df_resultat, variables)
    interpretation = interpreter_clusters(resume)
    graphique_pca = generer_graphique_pca(df_resultat, variables, dossier_sortie)
    graphique_coude = generer_graphique_coude(inerties, dossier_sortie)

    return {
        "df_resultat": df_resultat,
        "resume_clusters": resume,
        "interpretation": interpretation,
        "inerties": inerties,
        "graphiques": [graphique_pca, graphique_coude],
    }


if __name__ == "__main__":
    df = pd.read_csv("../data/dataset.csv")
    sortie = analyser(df, n_clusters=4, dossier_sortie="../outputs")
    print(sortie["resume_clusters"])
    print()
    print(sortie["interpretation"])
    print()
    print("Graphiques générés :", sortie["graphiques"])
