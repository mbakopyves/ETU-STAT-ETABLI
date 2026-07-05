"""
==============================================================================
MODULE : generation.py
==============================================================================
Responsabilité (voir 01_GENERATION_DES_DONNEES.md) :
    - transformer le nom du chef de groupe en graine numérique ;
    - initialiser le générateur aléatoire ;
    - produire les observations (élèves de terminale, Thème D) ;
    - enregistrer le jeu de données au format CSV.

Ce module NE fait AUCUN traitement statistique (hors périmètre).
==============================================================================
"""

import hashlib
import os
import numpy as np
import pandas as pd


# ------------------------------------------------------------------------
# 1. Transformation du nom du chef de groupe en graine numérique
# ------------------------------------------------------------------------
def nom_vers_graine(nom_chef_de_groupe: str) -> int:
    """
    Transforme le nom du chef de groupe en une graine numérique reproductible.

    On utilise un hash SHA-256 du nom (normalisé) afin de garantir que :
      - deux exécutions avec le même nom produisent toujours la même graine ;
      - la graine est bien répartie sur l'espace des entiers 32 bits.

    Paramètres
    ----------
    nom_chef_de_groupe : str
        Nom complet du chef de groupe.

    Retour
    ------
    int
        Graine numérique (0 <= graine < 2**32) utilisable par numpy.
    """
    nom_normalise = nom_chef_de_groupe.strip().lower()
    empreinte = hashlib.sha256(nom_normalise.encode("utf-8")).hexdigest()
    graine = int(empreinte, 16) % (2**32)
    return graine


# ------------------------------------------------------------------------
# 2. Génération du jeu de données
# ------------------------------------------------------------------------
PRENOMS = [
    "Aline", "Bruno", "Carine", "David", "Elodie", "Franck", "Grace", "Hugo",
    "Ines", "Jean", "Kelly", "Leo", "Marie", "Noel", "Olga", "Paul",
    "Queen", "Rachel", "Steve", "Tania", "Ulrich", "Vanessa", "William",
    "Xaviera", "Yannick", "Zoe", "Adama", "Bella", "Cedric", "Diane",
]

NOMS = [
    "Nguemo", "Fotso", "Ngo Bilong", "Talla", "Mbarga", "Kouam", "Sadio",
    "Wamba", "Kenmogne", "Djoumessi", "Ngassa", "Fokou", "Mbia", "Tchoumi",
    "Assah", "Belinga", "Nkoulou", "Zang", "Owona", "Essomba",
]

FILIERES_ORIGINE = ["A", "C", "D", "TI"]

ORIENTATIONS = [
    "Scientifique",
    "Littéraire",
    "Économique/Gestion",
    "Technique/Industrielle",
]


def _generer_nom_eleve(rng: np.random.Generator) -> str:
    prenom = rng.choice(PRENOMS)
    nom = rng.choice(NOMS)
    return f"{prenom} {nom}"


def _note_bornee(valeur):
    """Borne une note entre 0 et 20."""
    return float(np.clip(valeur, 0, 20))


def generer_dataset(nom_chef_de_groupe: str, n_eleves: int = 300) -> pd.DataFrame:
    """
    Génère le jeu de données des élèves de terminale (Thème D).

    La reproductibilité est garantie : pour un même `nom_chef_de_groupe`
    et un même `n_eleves`, le DataFrame produit est strictement identique
    quelle que soit la machine ou le nombre d'exécutions.

    Variables générées
    -------------------
    id_eleve              : identifiant unique
    nom_eleve             : nom complet (fictif)
    filiere_origine       : filière de première (A, C, D, TI)
    heures_etude_semaine  : heures d'étude personnelle par semaine
    taux_absence          : taux d'absentéisme annuel (%)
    note_maths            : note de mathématiques (/20)
    note_francais         : note de français (/20)
    note_svt              : note de SVT (/20)
    note_philo            : note de philosophie (/20)
    note_anglais          : note d'anglais (/20)
    participation_orale   : indice de participation en classe (/10)
    moyenne_generale      : moyenne pondérée de l'année (/20)  -> variable 1
    note_bac_blanc        : note obtenue à l'examen blanc (/20) -> variable 2
    orientation           : orientation recommandée (cible - Machine Learning)

    Paramètres
    ----------
    nom_chef_de_groupe : str
        Nom complet du chef de groupe (source de la graine).
    n_eleves : int
        Nombre d'observations à générer (défaut : 300).

    Retour
    ------
    pandas.DataFrame
        Jeu de données structuré, prêt à être exploité par les autres modules.
    """
    graine = nom_vers_graine(nom_chef_de_groupe)
    rng = np.random.default_rng(graine)

    lignes = []
    for i in range(n_eleves):
        filiere = rng.choice(FILIERES_ORIGINE, p=[0.25, 0.30, 0.30, 0.15])

        # Profil de travail de l'élève (variable latente qui influence
        # les notes -> permet une corrélation réaliste et un clustering
        # significatif).
        serieux = rng.normal(loc=0, scale=1)  # capacité de travail latente

        heures_etude = _note_bornee_h = float(
            np.clip(rng.normal(loc=8 + 2 * serieux, scale=3), 0, 25)
        )
        taux_absence = float(np.clip(rng.normal(loc=8 - serieux, scale=4), 0, 40))

        # Effet filière sur certaines matières (biais réaliste)
        bonus_scientifique = 1.5 if filiere in ("C", "D") else -1.0
        bonus_litteraire = 1.5 if filiere == "A" else -0.5

        note_maths = _note_bornee(
            rng.normal(loc=10 + 1.2 * serieux + bonus_scientifique, scale=3)
        )
        note_svt = _note_bornee(
            rng.normal(loc=10 + 1.0 * serieux + bonus_scientifique * 0.6, scale=3)
        )
        note_francais = _note_bornee(
            rng.normal(loc=10 + 0.6 * serieux + bonus_litteraire, scale=2.5)
        )
        note_philo = _note_bornee(
            rng.normal(loc=10 + 0.7 * serieux + bonus_litteraire, scale=2.5)
        )
        note_anglais = _note_bornee(
            rng.normal(loc=10 + 0.5 * serieux, scale=2.5)
        )
        participation = float(
            np.clip(rng.normal(loc=5 + 0.8 * serieux, scale=2), 0, 10)
        )

        moyenne_generale = _note_bornee(
            0.25 * note_maths
            + 0.20 * note_francais
            + 0.20 * note_svt
            + 0.15 * note_philo
            + 0.10 * note_anglais
            + 0.10 * participation
        )

        note_bac_blanc = _note_bornee(
            0.6 * moyenne_generale + rng.normal(loc=0, scale=1.5)
        )

        # Orientation dépendante des points forts (règle + bruit) afin
        # que le module de prédiction (classification supervisée) ait
        # un signal exploitable.
        scores_orientation = {
            "Scientifique": note_maths * 1.3 + note_svt * 1.1,
            "Littéraire": note_francais * 1.3 + note_philo * 1.2 + 2,
            "Économique/Gestion": note_maths * 0.8 + note_francais * 0.8 + participation + 6,
            "Technique/Industrielle": note_maths * 0.9 + note_svt * 0.6 + heures_etude * 0.6 + 4,
        }
        bruit = rng.normal(loc=0, scale=3.5, size=len(ORIENTATIONS))
        scores_bruites = {
            k: v + bruit[j] for j, (k, v) in enumerate(scores_orientation.items())
        }
        orientation = max(scores_bruites, key=scores_bruites.get)

        lignes.append(
            {
                "id_eleve": i + 1,
                "nom_eleve": _generer_nom_eleve(rng),
                "filiere_origine": filiere,
                "heures_etude_semaine": round(heures_etude, 1),
                "taux_absence": round(taux_absence, 1),
                "note_maths": round(note_maths, 2),
                "note_francais": round(note_francais, 2),
                "note_svt": round(note_svt, 2),
                "note_philo": round(note_philo, 2),
                "note_anglais": round(note_anglais, 2),
                "participation_orale": round(participation, 2),
                "moyenne_generale": round(moyenne_generale, 2),
                "note_bac_blanc": round(note_bac_blanc, 2),
                "orientation": orientation,
            }
        )

    df = pd.DataFrame(lignes)
    return df


# ------------------------------------------------------------------------
# 3. Enregistrement du jeu de données
# ------------------------------------------------------------------------
def sauvegarder_dataset(df: pd.DataFrame, chemin_csv: str) -> str:
    """
    Enregistre le DataFrame au format CSV.

    Paramètres
    ----------
    df : pandas.DataFrame
        Jeu de données à sauvegarder.
    chemin_csv : str
        Chemin du fichier CSV de sortie.

    Retour
    ------
    str
        Chemin absolu du fichier écrit.
    """
    os.makedirs(os.path.dirname(chemin_csv), exist_ok=True)
    df.to_csv(chemin_csv, index=False, encoding="utf-8")
    return os.path.abspath(chemin_csv)


# ------------------------------------------------------------------------
# Point d'entrée en ligne de commande
# ------------------------------------------------------------------------
if __name__ == "__main__":
    NOM_CHEF_DE_GROUPE = "Yankoua Mbakop Yves Stephane"
    df = generer_dataset(NOM_CHEF_DE_GROUPE, n_eleves=300)
    chemin = sauvegarder_dataset(df, "../data/dataset.csv")
    print(f"Graine utilisée : {nom_vers_graine(NOM_CHEF_DE_GROUPE)}")
    print(f"Jeu de données généré : {df.shape[0]} lignes, {df.shape[1]} colonnes")
    print(f"Fichier écrit : {chemin}")
