# Tâche 4 — Modélisation tarifaire et audit de saisonnalité (Questions 3 & 4)

Ce dossier contient le script de tarification (`modele_prix.py`) développé sur la base nettoyée `nettoyage_des_donnees/Valmont_cleaned.csv` (**794 réservations valides**, prix moyen de **195,54 €/nuit**).

---

## Structure et méthodologie du script (`modele_prix.py`)

1. **Contrôle qualité et préparation :** Vérification des bornes issues de la Tâche 1 (prix strictement positifs, durées de 1 à 30 nuits, effectifs et délais valides) et création de l'indicateur `haute_saison` regroupant **juin, juillet, août et décembre**.
2. **Benchmark de référence (80 % entraînement / 20 % test) :** Évaluation comparative sur le même jeu de test entre une régression linéaire additive et un *Random Forest* (200 arbres).
3. **Modèle final à interaction :** Intégration du croisement `Catégorie × Haute Saison` afin d'obtenir une grille tarifaire à la fois plus précise que le *Random Forest* et directement interprétable en euros par nuit.
4. **Audit de robustesse saisonnière :** Simulation des écarts (`Prix réel − Prix prédit`) entre une grille sans saisonnalité, un supplément saisonnier fixe en euros et le modèle retenu.

---

## Question 3 — Grille tarifaire défendable et lisible

### Performance des modèles (jeu de test 20 %)

| Modèle évalué | $R^2$ | Erreur moyenne (MAE) | RMSE |
| :--- | :---: | :---: | :---: |
| Régression linéaire (additive) | 0,9533 | 18,20 € | 23,03 € |
| Random Forest (200 arbres) | 0,9590 | 16,89 € | 21,58 € |
| **Régression linéaire + Interaction (retenu)** | **0,9655** | **15,48 €** | **19,80 €** |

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
* **Impact d'une grille sans saisonnalité :** L'audit mensuel montre que les 4 mois de haute saison (**juin : +28,28 €**, **juillet : +26,67 €**, **août : +27,00 €**, **décembre : +28,76 €**) sont systématiquement sous-évalués, générant un **manque à gagner cumulé de 21 402,12 €** sur l'échantillon.
* **Échec d'un supplément fixe vs modèle à interaction :** En haute saison, un supplément fixe unique surévalue les **3★ de 12,88 €/nuit** (risque de perte de clientèle) et sous-évalue les **5★ de 21,04 €/nuit** (perte de marge). Le modèle avec interaction ramène ce biais moyen sous **2 €/nuit** sur toutes les gammes (**−0,91 €** en 3★, **+0,57 €** en 4★, **+1,72 €** en 5★).

### Recommandation tarifaire par catégorie

| Catégorie | Prix moyen Basse Saison | Prix moyen Haute Saison | Majoration recommandée |
| :--- | :---: | :---: | :---: |
| **3 étoiles** | 101,65 € | 125,39 € | **+23,4 %** |
| **4 étoiles** | 153,83 € | 187,99 € | **+22,2 %** |
| **5 étoiles** | 322,74 € | 397,47 € | **+23,2 %** |

* **Décision commerciale :** Appliquer automatiquement une **majoration proportionnelle d'environ +23 %** durant les mois de **juin, juillet, août et décembre** plutôt qu'un supplément fixe en euros.

---

## Visualisations clés

![Prix réel vs prix prédit](graph_reel_vs_predit.png)
![Écart moyen par mois](graph_biais_mensuel.png)
![Écart moyen en haute saison par catégorie](graph_haute_saison.png)

## Exécution du script

Depuis la racine du dépôt `Groupe-Valmont` :

```bash
python modele_prix/modele_prix.py
```