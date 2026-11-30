# Groupe-Valmont

### Tache:


# Tâche 1 : Nettoyage des données 

Cette tâche consiste à nettoyer et préparer les données de réservation et les informations hôtelières du projet Valmont afin de disposer d'un jeu de données fiable pour les prochaines étapes du projet.

Le traitement est réalisé en Python avec la bibliothèque Pandas.

## 1. Explication du code de nettoyage (`GroupeValmont.py`)

Le script réalise un pipeline complet de préparation des données en plusieurs étapes clés :

* **Fusion des tables :** Les fichiers `Valmont_reservations.csv` (940 lignes) et `Valmont_hotels.csv` (32 lignes) sont fusionnés via la clé commune `hotel_id`.
* **Suppression des doublons :** 140 lignes dupliquées (basées sur `reservation_id`) sont supprimées, ramenant le jeu de données à 800 lignes.
* **Imputation des valeurs manquantes :** 
  * Pour la colonne numérique `nb_personnes` (20 valeurs manquantes), les trous sont comblés par la **médiane**.
  * Pour la colonne qualitative `petit_dejeuner` (20 valeurs manquantes), les trous sont comblés par le **mode** (valeur la plus fréquente).
* **Traitement des anomalies (Q9) et filtrage final :** Les réservations aberrantes sont identifiées, comptabilisées, puis écartées (**6 dossiers supprimés**).
* **Exportation :** Le fichier final propre et validé est enregistré sous le nom de **`Valmont_cleaned.csv`** (contenant exactement **794 lignes**).


## 2. Réponse à la Question 9

### A. Faut-il les bloquer avant confirmation ?
**Oui, de manière impérative.** Il faut mettre en place des filtres automatiques sur le système de réservation en amont pour empêcher la validation de tarifs nuls/négatifs , de séjours supérieurs à 30 nuits ou d'un nombre de personnes incohérent, évitant ainsi les erreurs de planning et les pertes financières.

### B. Nombre de dossiers anormaux par mois
Le script a identifié un total de **6 dossiers anormaux**, dont la répartition mensuelle affichée dans le terminal est la suivante :
* **Mois 1 :** 1 dossier
* **Mois 2 :** 1 dossier
* **Mois 3 :** 2 dossiers
* **Mois 5 :** 1 dossier
* **Mois 6 :** 1 dossier

*(Aucune anomalie sur les autres mois).* Cela montre qu'il s'agit d'erreurs humaines de saisie ponctuelles et non d'un problème saisonnier.


# Tâche 2 : analyse des annulations et des délais (Q1 et Q2)

On part du fichier nettoyé de la tâche 1 (`Valmont_cleaned.csv`, 794 réservations). Au total, 26 % des réservations sont annulées. Le code est dans `analyse_annulations/tache2_annulations.py` (`pip install -r analyse_annulations/requirements.txt`, puis `python analyse_annulations/tache2_annulations.py`). Le script affiche les résultats dans le terminal et génère les deux graphiques.

## Q1) Qu'est-ce qui distingue une réservation annulée d'une réservation honorée ?

Le revenue manager accuse les plateformes, les directeurs accusent le loisir. On a comparé les annulations selon chaque variable disponible.

**Canal.** Il n'y a quasiment pas de différence : 28 % d'annulations sur les OTA contre 27 % en direct, et le test du khi-deux ne montre aucun lien (p = 0,60). Les plateformes ne sont pas en cause.

**Segment.** À première vue les directeurs ont raison : le loisir annule 32 % du temps contre 16 % pour les affaires. Mais les clients loisir réservent beaucoup plus tôt (56 jours en médiane, contre 9 pour les affaires). Une régression logistique qui tient compte du délai montre que le segment ne compte plus (p = 0,32 pour les affaires et 0,60 pour les groupes).

**Ce qui distingue vraiment une annulation, c'est le délai de réservation** : 52 jours en médiane pour les annulées, contre 22 pour les honorées. Le week-end, le petit-déjeuner, la catégorie de l'hôtel, le mois du séjour et le prix n'ont aucun lien avec l'annulation. Le nombre de personnes est légèrement plus élevé sur les annulées (2 en médiane contre 1), mais cette variable n'est pas retenue dans le modèle final.

<p align="center">
  <img src="analyse_annulations/graph1_canal_segment.png" alt="Taux d'annulation par canal et par segment" width="750">
  <br><em>Taux d'annulation par canal de vente et par segment (ligne rouge : taux moyen de 26 %)</em>
</p>

## Q2) Un client qui réserve tôt est-il un client sûr ?

Non, c'est l'inverse : plus on réserve tôt, plus on annule.

| Délai de réservation | Taux d'annulation | Réservations |
|---|---|---|
| 0 à 7 jours | 15,8 % | 139 |
| 8 à 14 jours | 15,3 % | 118 |
| 15 à 30 jours | 23,3 % | 159 |
| 31 à 60 jours | 27,3 % | 161 |
| 61 à 90 jours | 32,8 % | 125 |
| plus de 90 jours | 48,9 % | 92 |

Au-delà de 90 jours, une réservation sur deux est annulée. Dans la régression, chaque tranche de 10 jours de délai en plus augmente les chances d'annulation d'environ 13 % (odds ratio 1,13). Les clients les plus fiables sont ceux qui réservent peu de temps avant leur séjour.

<p align="center">
  <img src="analyse_annulations/graph2_delai.png" alt="Taux d'annulation selon le délai de réservation" width="600">
  <br><em>Plus on réserve tôt, plus on annule</em>
</p>

## Pourquoi ces méthodes

| Méthode | Pourquoi on l'a choisie |
|---|---|
| Taux d'annulation par catégorie | Simple à lire, un directeur peut le comprendre directement |
| Test du khi-deux | Teste le lien entre deux variables qualitatives (canal, segment... et annulation) |
| Test de Mann-Whitney | Compare une variable chiffrée entre annulées et honorées. Délai et prix sont très asymétriques, donc on évite le test t qui suppose une distribution normale |
| Régression logistique | Mesure l'effet de chaque variable en tenant compte des autres. Elle montre que le segment n'agit qu'à travers le délai |
| Corrélation de Spearman (0,23) | Mesure le lien entre délai et annulation sans supposer qu'il est linéaire |

## Limites

Le délai est la seule variable qui explique les annulations, mais il ne suffit pas pour les prédire correctement (AUC de 0,66). On essaiera de l'améliorer dans la tâche 5. Il faut aussi être prudent sur les affaires qui réservent à plus de 30 jours : il n'y en a que 10 dans les données.

Tâche 3 : Segmentation des clients pour remplacer l'ancien système (Q7 et une partie de la Q8)

Tâche 4 : Modèle de prix et test de robustesse en haute saison (Q3 et Q4)

## Tâche 5 : Prédiction des annulations (Q5) et surréservation (Q6)

### Question 5 : Prédire si une réservation va être annulée
* **Ce qu'on a compris :** Dès qu'un client réserve, on veut estimer son risque d'annulation pour anticiper les chambres à remettre en vente.
* **Méthode retenue :** Modèle des **k-plus proches voisins (KNN)** avec standardisation (`StandardScaler`) et validation croisée à 5 plis (`StratifiedKFold`).
* **Pourquoi ce choix :** Le KNN compare chaque nouvelle réservation aux réservations passées similaires (délai, prix, durée, nombre de personnes, fidélité client, week-end, petit-déjeuner). La standardisation évite que le prix domine les autres variables. On utilise le score **ROC-AUC** car il y a beaucoup plus de séjours honorés (74,5 %) que d'annulations (25,5 %).
* **Résultats :** Le meilleur paramètre est **$k = 21$** avec un **ROC-AUC de 0,584** (meilleur que le hasard à 0,50, mais trop faible au seuil 0,50 pour trancher seul chambre par chambre, avec seulement 4 % de rappel sur les annulations).

![Q5 - ROC-AUC selon k](images/graph_q5.png)

* **Conclusion :** On utilise le modèle comme **indicateur de risque** pour relancer les réservations sensibles, mais on gère la revente de chambres à l'échelle globale de chaque hôtel (Question 6).

---

### Question 6 : Combien de chambres surréserver par hôtel sans risque ?
* **Ce qu'on a compris :** Refuser un client à l'arrivée coûte beaucoup plus cher qu'une chambre vide. Il faut donc un plafond prudent adapté à la taille et à l'historique de chaque hôtel.
* **Méthode retenue :** Calcul d'un plafond par hôtel avec une marge de sécurité de 50 % et arrondi à l'entier inférieur :
  `overbooking_max = floor(chambres × taux_annulation_hôtel × 0,5)`
* **Pourquoi ce choix :** Multiplier la capacité par le taux d'annulation donne le nombre moyen de chambres libérées. Le facteur `0,5` protège l'hôtel les jours où il y a moins d'annulations que prévu.
* **Résultats :**
  * Un hôtel sans annulation (`H44` à Paris) a un plafond de **0 chambre**.
  * Exemples de plafonds autorisés : **+25 chambres** pour `H40` (Paris), **+40 chambres** pour `H42` (Nice), jusqu'à **+47 chambres** pour `H58` (voir `data/Valmont_overbooking_hotels.csv`).

![Q6 - Top 10 surréservation max](images/graph_q6.png)

* **Conclusion :** Appliquer ce plafond par hôtel uniquement en période de forte demande permet de récupérer environ **12 863 €** de chiffre d'affaires sur l'échantillon sans risquer de refuser un client.

Tâche 6 : Politique tarifaire, services inclus et chiffrage des gains sur les chambres vides (fin de la Q8)

Code : `politique_tarifaire/tache6.py`. Détails complets : `politique_tarifaire/README.md`.

**Ce qu'on a compris :** la direction veut des règles pour fixer les tarifs, les conditions d'annulation et les services inclus de chaque type de séjour, et savoir combien elle peut récupérer sur les chambres laissées vides.

**Méthode retenue :** calcul du chiffre d'affaires perdu par les annulations (nuits × prix), découpé par délai de réservation (résultat de la tâche 2) puis par type de séjour (segments de la tâche 3), et estimation du gain net d'une politique d'annulation ciblée selon trois scénarios.

**Pourquoi ce choix :** la tâche 2 montre que le délai explique les annulations, et la tâche 3 donne les types de séjour réels. Les scénarios donnent une fourchette honnête, car on ne sait pas combien de clients choisiront le tarif non remboursable.

**Résultats :**
- Le petit-déjeuner n'est pas facturé : à catégorie égale, le prix médian est presque le même avec ou sans (écart de moins de 6 €), et il ne réduit pas les annulations (26,4 % contre 25,6 %).
- Les annulations représentent 115 279 € sur l'échantillon, dont 63 % viennent des réservations faites plus de 30 jours avant.
- La Clientèle Premium annule peu (22 %) mais fait perdre le plus d'argent (32 581 €), à cause de son prix (360 €/nuit).

![Argent perdu par type de séjour](images/tache6_pertes_par_type.png)

| Type de séjour | Annulation | Services | Gain net estimé |
|---|---|---|---|
| Planificateurs Anticipés | Non remboursable ou acompte (−10 %) | — | 7 039 € |
| Groupes & Séminaires | Acompte à la signature | Petit-déj + salle en forfait | 4 171 € |
| Clientèle Premium | Acompte si réservé à +30 j | Petit-déj inclus et affiché | 3 808 € |
| Longs Séjours | Gratuite jusqu'à 7 j avant, tarif dégressif dès 4 nuits | — | 3 221 € |
| Voyageurs Économiques | Gratuite | Petit-déj facturé 12 € | 1 572 € |
| Clients Fidèles | Gratuite | Petit-déj offert | 0 € |

![Gain net par type de séjour](images/tache6_gain_par_type.png)

**Conclusion :** une politique d'annulation ciblée sur 4 types de séjour, avec le petit-déjeuner facturé aux Voyageurs Économiques, rapporterait environ **19 800 €** sur l'échantillon (scénario moyen, fourchette de 11 000 à 28 000 €). Ce gain s'ajoute à celui de la surréservation de la tâche 5 (12 863 €). Les Longs Séjours sont le type qui remplit le plus les hôtels en semaine (tâche 3).