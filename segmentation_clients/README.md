## 📌 Tâche 3 : Segmentation Comportementale des Clients (Question 7)

### 1. Compréhension du problème métier
L'ancien système de classification déclaratif (`affaires`, `loisir`, `groupe`) saisi à la réservation est obsolète. L'objectif est d'identifier les profils de séjours réels à partir des données comportementales observées pour remplacer l'intuition commerciale par une segmentation objective.

### 2. Méthodologie et justification des choix techniques
* **Prétraitement (`StandardScaler`) :** La normalisation est obligatoire pour harmoniser les échelles de grandeurs entre les variables en euros (`prix_nuit_eur`), les durées (`nb_nuits`, `delai_reservation_j`) et les effectifs (`nb_personnes`). Sans cela, le prix écraserait les autres critères de distance.
* **Choix du modèle (K-Means avec $k=6$) :** 
  * La **méthode du coude** montre une cassure d'inertie nette à $k=6$.
  * Le **score de silhouette** se stabilise à $0{,}275$, confirmant une bonne compacité et séparation des groupes.
  * Le passage à $k=6$ permet d'isoler le segment critique des *Planificateurs* ($47{,}1\%$ d'annulations).
* **Évaluation et rejet de DBSCAN :** Testé sur plusieurs valeurs de rayon ($\varepsilon=0{,}5$, $1{,}0$ et $1{,}5$), DBSCAN classe $74{,}1\%$ des données en bruit à $\varepsilon=0{,}5$ ou fusionne tout en un seul bloc à $\varepsilon=1{,}5$. Cela prouve l'absence de zones de densité fermées et valide K-Means comme seul algorithme adapté.

### 3. Résultats et conclusions pour la direction (Question 7)
* **Invalidation du motif « affaires » :** La table croisée montre que les clients déclarant voyager pour « affaires » s'éparpillent en réalité sur 4 clusters distincts ($51{,}6\%$ de Voyageurs Économiques, $23{,}0\%$ de Clientèle Premium, $12{,}9\%$ de Clients Fidèles et $12{,}6\%$ de Longs Séjours).
* **Les 6 profils réels identifiés :**
  1. **Voyageurs Économiques ($30{,}0\%$) :** Séjours courts solos (2,2 nuits, 140 €).
  2. **Clientèle Premium ($18{,}1\%$) :** Forte contribution ($366\ €$/nuit, $100\%$ en 5★).
  3. **Longs Séjours ($17{,}3\%$) :** Séjours de 5,1 nuits, socle de remplissage.
  4. **Groupes & Séminaires ($15{,}0\%$) :** Effectifs élevés (8,4 personnes en moyenne).
  5. **Planificateurs ($10{,}7\%$) :** Réservent 4 mois à l'avance avec $47{,}1\%$ d'annulations.
  6. **Clients Fidèles ($8{,}9\%$) :** Forte récurrence (29 nuitées cumulées).