# Tâche 4 — Modèle de tarification et audit de saisonnalité (Questions 3 & 4)

Ce dossier contient le script de modélisation tarifaire (`modele_prix.py`) développé à partir de la base nettoyée `nettoyage_des_donnees/Valmont_cleaned.csv` (**794 réservations valides**, prix moyen de **195,54 €/nuit**).

---

## Question 3 — Grille tarifaire défendable et lisible

### Méthode et choix du modèle
* **Échantillon :** Découpage 80 % entraînement / 20 % test appliqué de manière identique à trois approches.
* **Benchmark :** Une régression linéaire additive ($R^2 = 0{,}9533$, MAE $= 18{,}20\text{ €}$) et un Random Forest à 200 arbres ($R^2 = 0{,}9590$, MAE $= 16{,}89\text{ €}$) mettent en évidence un effet croisé entre la catégorie d'hôtel et la saison.
* **Modèle retenu :** Une **régression linéaire avec interaction `Catégorie × Haute Saison`**, qui surpasse le Random Forest ($R^2 = 0{,}9655$, MAE $= 15{,}48\text{ €}$, RMSE $= 19{,}80\text{ €}$) tout en restant 100 % interprétable par les équipes commerciales.

### Grille tarifaire extraite (impacts en € / nuit)

| Paramètre tarifaire | Impact (€ / nuit) | Règle commerciale |
| :--- | :---: | :--- |
| **Tarif de base (3★, semaine, basse saison)** | **92,47 €** | Prix plancher de référence |
| **Catégorie 4 étoiles** | **+54,76 €** | Supplément standing intermédiaire |
| **Catégorie 5 étoiles** | **+224,63 €** | Supplément haut de gamme |
| **Supplément Week-end** | **+24,59 €** | Majoration fin de semaine |
| **Clientèle Groupe** | **−31,01 €** | Remise commerciale volume |
| **Anticipation (`delai_reservation_j`)** | **−0,25 € / jour** | Réduction *early booking* |
| **Haute saison (base 3★)** | **+24,06 €** | Juin, juillet, août et décembre |
| **Interaction 4★ × Haute saison** | **+11,65 €** | Soit **+35,71 €** au total en 4★ |
| **Interaction 5★ × Haute saison** | **+48,56 €** | Soit **+72,62 €** au total en 5★ |

* **Décision commerciale :** Déployer cette grille standardisée comme tarif de référence afin de remplacer la fixation intuitive des prix et d'encadrer les remises accordées.

---

## Question 4 — Audit de robustesse en haute saison

### Constats chiffrés
* **Impact d'une grille sans saisonnalité :** L'audit mensuel (`Prix réel − Prix prédit`) montre que les 4 mois de haute saison (**juin, juillet, août et décembre**) sont systématiquement sous-évalués de **26,67 € à 28,76 €/nuit**, générant un **manque à gagner cumulé de 21 402,12 €** sur l'échantillon.
* **Limites d'un supplément fixe en euros :** Appliquer une hausse fixe unique surévalue les hôtels **3★ de 12,88 €/nuit** (risque de perte de clientèle) et sous-évalue les hôtels **5★ de 21,04 €/nuit** (perte de marge). Le modèle avec interaction ramène ce biais moyen sous **2 €/nuit** sur toutes les gammes (**−0,91 €** en 3★, **+0,57 €** en 4★, **+1,72 €** en 5★).

### Recommandation tarifaire par catégorie

| Catégorie | Prix moyen Basse Saison | Prix moyen Haute Saison | Majoration recommandée |
| :--- | :---: | :---: | :---: |
| **3 étoiles** | 101,65 € | 125,39 € | **+23,4 %** |
| **4 étoiles** | 153,83 € | 187,99 € | **+22,2 %** |
| **5 étoiles** | 322,74 € | 397,47 € | **+23,2 %** |

* **Décision commerciale :** Appliquer automatiquement une **majoration proportionnelle d'environ +23 %** durant les mois de **juin, juillet, août et décembre** plutôt qu'un supplément fixe en euros.

---

## Exécution du script

Depuis la racine du dépôt `Groupe-Valmont` :

```bash
python modele_prix/modele_prix.py