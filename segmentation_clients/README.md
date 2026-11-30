# Tâche 3 : Segmentation Comportementale de la Clientèle

Ce sous-dossier contient les scripts et analyses de la **Tâche 3**, visant à remplacer le motif de réservation déclaré par une segmentation comportementale non supervisée des clients du Groupe Valmont.


## 1. Objectif & Données d'entrée

L'objectif est d'isoler des profils homogènes de clients à partir du fichier nettoyé `Valmont_cleaned.csv` (issu de la Tâche 1).

La segmentation repose sur 5 variables comportementales :
* `nb_nuits` : Durée du séjour en nuits
* `nb_personnes` : Nombre d'occupants dans la chambre
* `delai_reservation_j` : Délai entre la réservation et la date d'arrivée (jours)
* `prix_nuit_eur` : Prix payé par nuitée (€)
* `nuitees_cumulees_client` : Historique de fidélité du client (nuitées passées)


## 2. Méthodologie

1. **Normalisation (`StandardScaler`)** :
   * Mise à l'échelle obligatoire pour harmoniser les unités (euros, jours, personnes) avant le calcul des distances euclidiennes.

2. **Évaluation du nombre de clusters \\(k\\)** :
   * Test de \\(k=2\\) à \\(k=9\\) avec `KMeans(n_init=10)`.
   * **Coude de l'inertie** : Cassure visible à \\(k=6\\).
   * **Score de Silhouette** : Valeur stable à \\(0{,}275\\).
   * **Critère métier** : Le choix de \\(k=6\\) permet d'isoler le groupe à fort risque d'annulation (*Planificateurs*).

3. **Invalidation de DBSCAN** :
   * Test avec \\(\varepsilon = 0{,}5\\) et `min_samples = 10`.
   * Rejeté : **74 % des réservations sont classées en bruit (`-1`)**, ce qui montre une distribution sans zones de densité fermées et rend l'algorithme inadapté pour classer l'ensemble de la clientèle.


## 3. Description des 6 Segments

| Cluster | Nom du Segment | Effectif | Prix Moyen | Caractéristique principale |
| :--- | :--- | :---: | :---: | :--- |
| **0** | **Longs Séjours** | 137 | 145 € | Séjours longs (5 nuits en moyenne), 31.9% du remplissage semaine |
| **1** | **Voyageurs Économiques** | 238 | 140 € | Séjours courts (2.2 nuits), réservation de dernière minute (20.7 j) |
| **2** | **Groupes & Séminaires** | 119 | 184 € | Réservations volumineuses (11.9 personnes en moyenne) |
| **3** | **Clientèle Premium** | 144 | 366 € | 100% en hôtels 5 étoiles, fort pouvoir d'achat |
| **4** | **Clients Fidèles** | 71 | 175 € | Historique important (29.1 nuitées cumulées), faible annulation |
| **5** | **Planificateurs** | 85 | 175 € | Réservation très anticipée (123.8 jours) et fort taux d'annulation (47.1%) |


## 4. Réponses aux questions métiers du sujet

* **Question 7 (Fiabilité du motif déclaré)** :
  Le motif "affaires" est trompeur. La matrice de croisement montre qu'il se disperse dans 4 clusters différents (du groupe économique à 140 €/nuit au groupe Premium à 366 €/nuit).

* **Question 8a (Remplissage des hôtels en semaine)** :
  Le segment des **Longs Séjours (Cluster 0)** est le principal contributeur au remplissage hors week-end, générant **516 nuitées en semaine** (soit 31.9 % du volume total).
