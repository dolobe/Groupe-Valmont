# Segmentation de la clientèle (K-means)

## Réponse à la question 7 : combien de types de séjours ?

**Nous trouvons 6 types de séjours.**

Chaque réservation est rangée dans un groupe d'après 5 informations : le nombre de nuits, le nombre de personnes, le délai de réservation (en jours), le prix par nuit et le nombre de nuits déjà passées chez Valmont. Les groupes ne sont pas parfaitement séparés (le score de séparation est d'environ 0,28) : ce sont plutôt des tendances.

Le motif déclaré à la réservation (affaires, loisir, groupe) ne suffit pas à décrire les vrais comportements (voir plus bas).

## Ce que nous avons fait

1. **Les données** : le fichier `Valmont_cleaned.csv` (794 réservations), nettoyé par Raounek. Il n'y a aucune valeur manquante sur les 5 colonnes utilisées (le notebook affiche 0), car elles ont été remplies pendant le nettoyage. Limite : une réservation « groupe » a été remplie avec 1 seule personne.
2. **Même échelle** : les colonnes n'ont pas les mêmes unités (nuits, personnes, jours, euros). Nous les mettons à la même échelle pour que le prix, qui est un grand nombre, ne pèse pas plus que le nombre de personnes.
3. **K-means** : nous testons de 2 à 9 groupes.
4. **Choix du nombre de groupes** : voir ci-dessous.
5. **Description de chaque groupe** : moyennes sur les colonnes d'origine, puis comparaison avec l'annulation, le week-end, les hôtels 5 étoiles, le petit-déjeuner et le canal de réservation.

## Pourquoi K-means et pas DBSCAN ?

Il n'y a pas de colonne à prédire : nous cherchons des groupes. Nous voulons que chaque réservation ait un groupe, avec un profil moyen facile à lire.

Nous avons aussi testé DBSCAN (avec `min_samples = 10`, soit 2 fois le nombre de colonnes, comme dans le cours). Il ne donne rien d'utilisable :
- avec un rayon de 0,5, 588 réservations sur 794 ne vont dans aucun groupe ;
- avec 0,75, c'est encore 404 ;
- avec 1,5, il n'y a plus qu'un seul groupe.

## Pourquoi 6 groupes ?

- **Le coude** : quand on passe de 5 à 6 groupes, l'inertie (qui mesure à quel point les réservations d'un groupe se ressemblent) baisse d'environ 230. De 6 à 7, elle ne baisse plus que d'environ 95. Le gain devient donc beaucoup plus faible après 6.
- **La silhouette** (qui mesure si les groupes sont bien séparés) est la meilleure à 5 groupes (0,278), mais à 6 groupes elle est presque pareille (0,275).
- **L'annulation** : à 5 groupes, le taux d'annulation le plus élevé est de 36,3 %. À 6 groupes, un nouveau groupe apparaît avec 47,1 % d'annulation (les Planificateurs). Ce groupe est utile à connaître pour la direction, donc nous gardons 6.

Dans les deux cas (5 et 6 groupes), les hôtels 5 étoiles forment déjà un groupe à part à 100 %.

## Les 6 groupes

| Groupe | Nom | Réservations | Annulation | Réservations en week-end | Hôtels 5 étoiles | Ce qui le caractérise |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 0 | Longs séjours | 137 | 28,5 % | 25,5 % | 5,1 % | Séjours de 4 à 9 nuits (**5 en moyenne**), environ 145 € la nuit |
| 1 | Voyageurs économiques | 238 | 18,5 % | 31,9 % | 0,0 % | Séjours courts (**2,2 nuits**), réservés **20,7 jours avant**, environ 140 € la nuit |
| 2 | Groupes et séminaires | 119 | 31,9 % | 24,4 % | 29,4 % | Environ **12 personnes** (11,9) par réservation |
| 3 | Clientèle premium | 144 | 22,2 % | 38,2 % | 100 % | Environ **366 € la nuit**, uniquement des **hôtels 5 étoiles** |
| 4 | Clients fidèles | 71 | 19,7 % | 31,0 % | 18,3 % | Déjà **29,1 nuits** passées chez Valmont (environ 8 à 10 pour les autres groupes) |
| 5 | Planificateurs | 85 | **47,1 %** | 37,6 % | 28,2 % | Réservent **123,8 jours à l'avance** |

## Le motif déclaré ne suffit pas

- Le groupe 2 ne contient que des réservations déclarées « groupe » (100 %), et il en contient 119 sur 150 (79,3 %). Pour les groupes, le motif déclaré est donc assez fiable.
- Mais les réservations « affaires » se répartissent dans plusieurs groupes : 51,6 % dans le groupe 1, 23,0 % dans le groupe 3, 12,9 % dans le groupe 4 et 12,6 % dans le groupe 0. Les « loisir » sont aussi dispersés.
- Le groupe 1 est à 68,9 % « affaires », et le groupe 3 est partagé entre « affaires » (50,7 %) et « loisir » (45,8 %).

## Petit-déjeuner et canal de réservation

- Le petit-déjeuner va de 35,0 % (Longs séjours) à 50,4 % (Groupes et séminaires). La part des réservations passant par les plateformes (OTA) va de 37,8 % à 47,4 %.
- Ces écarts sont modérés : nous ne proposons pas de politique différente selon ces deux critères.
- 20 valeurs du petit-déjeuner avaient été remplies pendant le nettoyage.

## Idées d'actions (à valider avec Lina, tâche 6)

| Groupe | Idée | Pourquoi |
| :--- | :--- | :--- |
| Longs séjours | Prix dégressif à partir de 4 nuits | Tous les séjours du groupe durent au moins 4 nuits |
| Voyageurs économiques | Offres de dernière minute | Ils réservent peu de temps à l'avance et annulent le moins (18,5 %) |
| Groupes et séminaires | Offres pour entreprises (salles de réunion, devis) | Environ 12 personnes par réservation |
| Clientèle premium | Services haut de gamme | Uniquement des hôtels 5 étoiles (idée à valider, rien dans les données ne le prouve) |
| Clients fidèles | Programme de fidélité | Ce sont ceux qui sont déjà venus le plus souvent |
| Planificateurs | Acompte ou tarif non remboursable | 47,1 % d'annulation |

## Les annulations des Planificateurs

Nous avons calculé le chiffre d'affaires des réservations annulées (nombre de nuits × prix par nuit). Les Planificateurs représentent **22 599 €**, soit **19,6 %** du total annulé (115 279 €), alors qu'ils ne font que 10,7 % des réservations (85 sur 794). C'est un maximum : nous ne savons pas si les chambres ont été revendues. Le calcul du gain est confié à Lina.

## Quel groupe remplit les hôtels hors week-end ?

Ces chiffres comptent aussi les réservations annulées, ce sont donc des maximums. « Hors week-end » veut dire `weekend = non` dans le fichier.

- Les **Longs séjours** font le plus de nuits hors week-end : 516 nuits, soit environ 32 % du total.
- Les **Groupes et séminaires** sont les plus concentrés hors week-end : 74,0 % de leurs nuits.

**Notre recommandation :** viser en priorité les Longs séjours, car ils apportent le plus de nuits. Attention, ils annulent plus que les Voyageurs économiques (28,5 % contre 18,5 %).

## Limites

- Les groupes sont peu séparés (silhouette d'environ 0,28).
- `nb_nuits` compte les nuits, pas les chambres : un groupe de 12 personnes qui prend plusieurs chambres pèse moins que son poids réel.
- Les chiffres viennent d'un fichier de 794 réservations.