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

On compare à catégorie égale, car un 5 étoiles coûte en moyenne trois fois plus cher qu'un 3 étoiles : en mélangeant tout, on ne saurait plus si un écart de prix vient du petit-déjeuner ou de la catégorie de l'hôtel. On utilise la médiane plutôt que la moyenne, car quelques prix très élevés ou très bas suffiraient à tirer la moyenne, alors que la médiane reste stable.

## 2. Où se trouvent les pertes

207 réservations annulées sur 794, soit **115 279 €** de chiffre d'affaires non encaissé.

| Délai de réservation | Réservations | Taux d'annulation | Perte |
|---|---|---|---|
| 0-14 jours | 257 | 16 % | 22 293 € |
| 15-30 jours | 159 | 23 % | 20 909 € |
| 31-90 jours | 286 | 30 % | 45 076 € |
| plus de 90 jours | 92 | 49 % | 27 002 € |

**Les réservations faites plus de 30 jours avant représentent 72 078 €, soit 63 % des pertes.**

La tâche 2 a montré que le délai de réservation est le facteur qui explique le plus les annulations. On découpe donc les pertes par tranche de délai pour savoir à partir de quand il faut durcir les conditions : au-delà de 30 jours, le taux d'annulation dépasse 30 % et se concentre l'essentiel des pertes.

## 3. Pertes par type de séjour (segments de la tâche 3)

| Type de séjour | Taux d'annulation | Prix médian | Réservées à +30 j | Perte |
|---|---|---|---|---|
| Clientèle Premium | 22 % | 360 € | 38 % | 32 581 € |
| Longs Séjours | 28 % | 135 € | 51 % | 25 342 € |
| Planificateurs Anticipés | 47 % | 142 € | 100 % | 22 599 € |
| Groupes & Séminaires | 32 % | 150 € | 73 % | 16 128 € |
| Voyageurs Économiques | 18 % | 139 € | 24 % | 12 956 € |
| Clients Fidèles | 20 % | 151 € | 35 % | 5 673 € |

![Argent perdu par type de séjour](../images/tache6_pertes_par_type.png)

Le groupe qui annule le plus n'est pas celui qui coûte le plus. Les Planificateurs Anticipés annulent près d'une réservation sur deux (47 %), mais c'est la Clientèle Premium qui fait perdre le plus d'argent (32 581 €), alors qu'elle n'annule que dans 22 % des cas : chaque nuit annulée y coûte environ 360 €. Il faut donc regarder à la fois le taux d'annulation et le montant perdu.

## 4. Politique proposée par type de séjour

| Type de séjour | Annulation | Tarif | Services | Gain net estimé |
|---|---|---|---|---|
| Planificateurs Anticipés | Non remboursable ou acompte | −10 % si non remboursable | — | 7 039 € |
| Groupes & Séminaires | Acompte à la signature | Devis | Petit-déj + salle en forfait | 4 171 € |
| Clientèle Premium | Acompte si réservé à +30 j | Inchangé | Petit-déj inclus et affiché | 3 808 € |
| Longs Séjours | Gratuite jusqu'à 7 j avant | Dégressif dès 4 nuits | — | 3 221 € |
| Voyageurs Économiques | Gratuite | Inchangé | Petit-déj facturé 12 € | 1 572 € (petit-déj) |
| Clients Fidèles | Gratuite | Inchangé | Petit-déj offert | 0 € |

![Gain net par type de séjour](../images/tache6_gain_par_type.png)

**Gain total estimé : environ 19 800 € sur l'échantillon** (18 239 € avec les conditions d'annulation + 1 572 € avec le petit-déjeuner).

Cibler 4 types au lieu de tout le monde garde environ 92 % du gain (18 239 € contre 19 780 €), sans durcir les conditions pour les 309 réservations des clients les plus sûrs.

Remplissage en semaine : ce sont les **Longs Séjours** (voir tâche 3).

Les Voyageurs Économiques et les Clients Fidèles annulent peu (18 % et 20 %) et réservent rarement plus de 30 jours à l'avance. Leur imposer un acompte rapporterait peu et risquerait de faire fuir des clients sûrs : on préfère leur laisser l'annulation gratuite comme avantage.

## 5. Méthode de calcul du gain

- Argent récupéré = perte sur les réservations à +30 jours × part des clients qui choisissent le tarif non remboursable.
- Coût de la remise = 10 % × chiffre d'affaires des réservations à +30 jours **non annulées** × la même part.
- Gain net = argent récupéré − coût de la remise.

| Scénario | Part de clients | Gain net (tous types confondus) |
|---|---|---|
| Prudent | 20 % | 11 303 € |
| Moyen | 35 % | 19 780 € |
| Optimiste | 50 % | 28 258 € |

On ne sait pas à l'avance combien de clients choisiront le tarif non remboursable. Plutôt que d'annoncer un chiffre unique qui donnerait une fausse impression de précision, on présente une fourchette : la direction voit le gain minimum (11 303 €) et peut décider en connaissant le risque.

## 6. Limites

- Les données sont un **échantillon** de 794 réservations, pas toute l'activité des 32 hôtels.
- Les pertes sont un **maximum** : une chambre annulée tôt a pu être revendue.
- 35 %, 10 % et 12 € sont des **hypothèses**, pas des résultats mesurés.
- `nb_personnes` et `petit_dejeuner` ont été complétés lors du nettoyage (20 valeurs chacun).