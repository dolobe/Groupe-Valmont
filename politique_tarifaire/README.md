# Tâche 6 : Politique tarifaire, services inclus et gain sur les chambres vides

Réponse à la fin de la Q8 et à la synthèse (conditions par type de séjour, gain estimé sur les chambres vides).
Script : `tache6.py`. Données : `Valmont_cleaned.csv` (tâche 1) et `Valmont_with_clusters.csv` (tâche 3).

## Ce que la direction demande

La direction veut remplacer l'intuition par des règles : fixer les tarifs, les conditions d'annulation et les services inclus pour chaque type de séjour, afin de perdre moins d'argent à cause des chambres laissées vides par les annulations.

## 1. Services inclus : le petit-déjeuner

| Catégorie | Prix médian sans petit-déj | Prix médian avec petit-déj |
|---|---|---|
| 3 étoiles | 107 € | 111 € |
| 4 étoiles | 163 € | 161 € |
| 5 étoiles | 349 € | 343 € |

- Taux d'annulation : 26,4 % sans petit-déjeuner, 25,6 % avec.
- **Constat : le petit-déjeuner n'est pas facturé (prix identique) et ne réduit pas les annulations.**

✏️ Pourquoi comparer à catégorie égale, et pourquoi la médiane.

## 2. Où se trouvent les pertes

207 réservations annulées sur 794, soit **115 279 €** de chiffre d'affaires non encaissé.

| Délai de réservation | Réservations | Taux d'annulation | Perte |
|---|---|---|---|
| 0-14 jours | 257 | 16 % | 22 293 € |
| 15-30 jours | 159 | 23 % | 20 909 € |
| 31-90 jours | 286 | 30 % | 45 076 € |
| plus de 90 jours | 92 | 49 % | 27 002 € |

**Les réservations faites plus de 30 jours avant représentent 72 078 €, soit 63 % des pertes.**

✏️ Pourquoi découper par tranches de délai.

## 3. Pertes par type de séjour (segments de la tâche 3)

| Type de séjour | Taux d'annulation | Prix médian | Réservées à +30 j | Perte |
|---|---|---|---|---|
| Clientèle Premium | 22 % | 360 € | 38 % | 32 581 € |
| Longs Séjours | 28 % | 135 € | 51 % | 25 342 € |
| Planificateurs Anticipés | 47 % | 142 € | 100 % | 22 599 € |
| Groupes & Séminaires | 32 % | 150 € | 73 % | 16 128 € |
| Voyageurs Économiques | 18 % | 139 € | 24 % | 12 956 € |
| Clients Fidèles | 20 % | 151 € | 35 % | 5 673 € |

✏️ Ce qui surprend dans ce tableau.

## 4. Politique proposée par type de séjour

| Type de séjour | Annulation | Tarif | Services | Gain net estimé |
|---|---|---|---|---|
| Planificateurs Anticipés | Non remboursable ou acompte | −10 % si non remboursable | — | 7 039 € |
| Groupes & Séminaires | Acompte à la signature | Devis | Petit-déj + salle en forfait | 4 171 € |
| Clientèle Premium | Acompte si réservé à +30 j | Inchangé | Petit-déj inclus et affiché | 3 808 € |
| Longs Séjours | Gratuite jusqu'à 7 j avant | Dégressif dès 4 nuits | — | 3 221 € |
| Voyageurs Économiques | Gratuite | Inchangé | Petit-déj facturé 12 € | 1 572 € (petit-déj) |
| Clients Fidèles | Gratuite | Inchangé | Petit-déj offert | 0 € |

**Gain total estimé : environ 19 800 € sur l'échantillon** (18 239 € avec les conditions d'annulation + 1 572 € avec le petit-déjeuner).

Cibler 4 types au lieu de tout le monde garde environ 92 % du gain (18 239 € contre 19 780 €), sans durcir les conditions pour les 309 réservations des clients les plus sûrs.

Remplissage en semaine : ce sont les **Longs Séjours** (voir tâche 3).

✏️ Pourquoi ne pas durcir les conditions pour les Voyageurs Économiques et les Clients Fidèles.

## 5. Méthode de calcul du gain

- Argent récupéré = perte sur les réservations à +30 jours × part des clients qui choisissent le tarif non remboursable.
- Coût de la remise = 10 % × chiffre d'affaires des réservations à +30 jours **non annulées** × la même part.
- Gain net = argent récupéré − coût de la remise.

| Scénario | Part de clients | Gain net (tous types confondus) |
|---|---|---|
| Prudent | 20 % | 11 303 € |
| Moyen | 35 % | 19 780 € |
| Optimiste | 50 % | 28 258 € |

✏️ Pourquoi 3 scénarios plutôt qu'un seul chiffre.

## 6. Limites

- Les données sont un **échantillon** de 794 réservations, pas toute l'activité des 32 hôtels.
- Les pertes sont un **maximum** : une chambre annulée tôt a pu être revendue.
- 35 %, 10 % et 12 € sont des **hypothèses**, pas des résultats mesurés.
- `nb_personnes` et `petit_dejeuner` ont été complétés lors du nettoyage (20 valeurs chacun).