# Documentation technique — Moteur Data Science (`src/`)

Projet **ETU_STAT_ETABLI** — INF232 — Thème D (Établissement scolaire secondaire)
Chef de groupe : **Yankoua Mbakop Yves Stephane**

---

## 1. Organisation des modules

| Fichier               | Question du sujet | Rôle |
|------------------------|:---:|------|
| `generation.py`         | —   | Génère le jeu de données (graine = nom du chef de groupe) |
| `statistique.py`        | Q1  | Statistique descriptive de la moyenne générale |
| `correlation.py`        | Q2  | Corrélation heures d'étude / moyenne générale |
| `clustering.py`         | Q3  | Regroupement non supervisé des profils d'élèves (K-Means) |
| `prediction.py`         | Q4  | Prédiction supervisée de l'orientation (RandomForest) |
| `api.py`                | —   | **Point d'entrée unique** pour l'équipe Application |

> Règle d'architecture (voir `06_API_DATASCIENCE.md`) : l'équipe
> Application importe **uniquement** `src/api.py`. Elle n'appelle jamais
> directement `generation.py`, `statistique.py`, etc.

---

## 2. Reproductibilité

Le jeu de données est généré à partir du nom du chef de groupe :

```
graine = SHA256("yankoua mbakop yves stephane") mod 2^32 = 3414622275
```

Cette graine initialise `numpy.random.default_rng`, garantissant que
deux exécutions avec le même nom produisent exactement le même fichier
`data/dataset.csv` (vérifié par test d'égalité de DataFrame).

---

## 3. Description du jeu de données

300 élèves de terminale, 14 variables :

* `id_eleve`, `nom_eleve`, `filiere_origine` (identification)
* `heures_etude_semaine`, `taux_absence` (habitudes de travail)
* `note_maths`, `note_francais`, `note_svt`, `note_philo`, `note_anglais`,
  `participation_orale` (résultats disciplinaires)
* `moyenne_generale` — **variable 1** (analyse statistique, Q1)
* `note_bac_blanc` — utilisée avec `heures_etude_semaine` pour l'analyse
  de corrélation (Q2 utilise `heures_etude_semaine` et `moyenne_generale`)
* `orientation` — variable cible du modèle de prédiction (Q4) :
  Scientifique / Littéraire / Économique-Gestion / Technique-Industrielle

---

## 4. Utilisation de l'API (exemple)

```python
from src import api

# 1. Génération (une seule fois, ou pour régénérer)
api.api_generer_dataset("Yankoua Mbakop Yves Stephane", n_eleves=300)

# 2. Statistique descriptive (Q1)
resultat = api.api_analyse_statistique(variable="moyenne_generale")

# 3. Corrélation (Q2)
resultat = api.api_analyse_correlation("heures_etude_semaine", "moyenne_generale")

# 4. Clustering (Q3)
resultat = api.api_clustering(n_clusters=4)

# 5. Prédiction (Q4)
api.api_entrainer_modele_prediction()
resultat = api.api_predire_orientation({
    "note_maths": 15.0, "note_francais": 8.0, "note_svt": 14.0,
    "note_philo": 7.5, "note_anglais": 10.0, "heures_etude_semaine": 12.0,
    "taux_absence": 4.0, "participation_orale": 6.0,
    "moyenne_generale": 11.5, "note_bac_blanc": 10.5,
})
```

Voir `app/demo_app.py` pour un exemple complet d'intégration côté
application.

---

## 5. Méthodes utilisées

* **Statistique descriptive** : moyenne, médiane, mode, variance,
  écart-type, quartiles, détection des valeurs atypiques par la méthode
  de l'IQR (`Q1 - 1.5×IQR` / `Q3 + 1.5×IQR`).
* **Corrélation** : coefficient de Pearson (relation linéaire) et de
  Spearman (relation monotone), régression linéaire simple pour le tracé
  de la droite de tendance.
* **Clustering** : K-Means sur variables standardisées (`StandardScaler`),
  visualisation par Analyse en Composantes Principales (ACP/PCA),
  méthode du coude pour justifier le nombre de clusters.
* **Prédiction** : `RandomForestClassifier` (200 arbres, profondeur
  max. 8, pondération équilibrée des classes), séparation
  entraînement/test stratifiée (75/25), évaluation par accuracy,
  rapport de classification et matrice de confusion.

---

## 6. Dépendances

```
pandas
numpy
scipy
scikit-learn
matplotlib
joblib
```

Installation : `pip install -r requirements.txt`

---

## 7. Limites connues

* L'accuracy du modèle de prédiction (~52% sur 4 classes) reflète le
  caractère volontairement bruité des données générées ; en contexte
  réel, un accompagnement du conseil pédagogique reste indispensable.
* Le clustering ne préjuge pas d'une vérité terrain : les groupes sont
  des regroupements statistiques à interpréter avec prudence.
