## Tâche 3 : Segmentation Comportementale des Clients (Question 7)

### 1. Objectif & Constat Métier
L'ancien système déclaratif (`affaires`, `loisir`, `groupe`) saisi lors de la réservation n'est plus fiable. 
La preuve : les clients déclarant voyager pour « affaires » s'éparpillent en réalité sur 4 profils réels (**51,6 %** Voyageurs Économiques, **23,0 %** Premium, **12,9 %** Fidèles et **12,6 %** Longs Séjours).

### 2. Démarche Technique & Justifications
* **Normalisation (`StandardScaler`) :** Indispensable pour équilibrer l'impact du prix en euros (€) et des durées ou effectifs dans les calculs de distance.
* **Choix du modèle ($k=6$ K-Means) :** Validé par la cassure d'inertie (méthode du coude) et un score de silhouette de $0{,}275$. Ce choix permet d'isoler le segment clé des *Planificateurs* ($47{,}1\%$ d'annulations).
* **Rejet de DBSCAN :** DBSCAN rejette $74{,}1\%$ des données en bruit à $\varepsilon=0{,}5$ et fusionne tout en un bloc unique à $\varepsilon=1{,}5$, ce qui prouve l'absence de zones de densité fermées et valide K-Means.

### 3. Les 6 Types de Séjours Réels (Question 7)

| Cluster | Segment Réel | Part (%) | Nuits moy. | Prix/nuit (€) | Caractéristiques & Comportement Clé |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **0** | **Longs Séjours** | 17,3 % | 5,1 | 145 € | Séjours longs en semaine, socle de remplissage. |
| **1** | **Voyageurs Économiques** | 30,0 % | 2,2 | 140 € | Séjours courts solos, budget maîtrisé. |
| **2** | **Groupes & Séminaires** | 15,0 % | 2,9 | 184 € | Effectifs élevés (8,4 personnes en moyenne). |
| **3** | **Clientèle Premium** | 18,1 % | 3,4 | 366 € | 100 % en hôtels 5 étoiles, contribution élevée. |
| **4** | **Clients Fidèles** | 8,9 % | 5,1 | 175 € | Récurrence forte (29 nuitées cumulées). |
| **5** | **Planificateurs** | 10,7 % | 2,4 | 175 € | Réservation 4 mois à l'avance, **47,1 % d'annulations**. |