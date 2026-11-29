import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# ==============================================================================
# 1. CHARGEMENT, CONTRÔLE ET EXPLORATION DES DONNÉES TARIFAIRES
# ==============================================================================

df = pd.read_csv("nettoyage_des_donnees/Valmont_cleaned.csv")

# Contrôle des règles métier issues de la Tâche 1
assert (df["prix_nuit_eur"] > 0).all(), "Erreur : prix à 0 € détecté"
assert (df["nb_nuits"] <= 30).all(), "Erreur : séjour aberrant détecté"

# Création de l'indicateur de haute saison (Juin, Juillet, Août, Décembre)
df["haute_saison"] = df["mois_sejour"].isin([6, 7, 8, 12]).astype(int)

print(f"Base chargée : {len(df)} réservations valides | Prix moyen : {df['prix_nuit_eur'].mean():.2f} €")
print("\n--- Prix moyen par catégorie d'hôtel ---")
print(df.groupby("categorie")["prix_nuit_eur"].agg(["count", "mean", "median", "std"]).round(2))

# ==============================================================================
# 2. MODÉLISATION DE RÉFÉRENCE : RÉGRESSION LINÉAIRE VS RANDOM FOREST (Q3)
# ==============================================================================

features_cat = ["categorie", "mois_sejour", "weekend", "canal", "segment_declare", "petit_dejeuner"]
features_num = ["delai_reservation_j", "distance_gare_km", "chambres", "salles_seminaire", "nb_nuits", "nb_personnes"]

X_base = pd.get_dummies(df[features_cat + features_num], columns=features_cat, drop_first=True, dtype=float)
y = df["prix_nuit_eur"]

# Découpage 80 % entraînement / 20 % test (identique pour tous les modèles)
X_train_base, X_test_base, y_train, y_test = train_test_split(
    X_base, y, test_size=0.2, random_state=42
)

# Modèle 1 : Régression Linéaire additive
lr_base = LinearRegression().fit(X_train_base, y_train)
pred_lr_base = lr_base.predict(X_test_base)

# Modèle 2 : Random Forest (benchmark non-linéaire)
rf_model = RandomForestRegressor(n_estimators=200, random_state=42).fit(X_train_base, y_train)
pred_rf = rf_model.predict(X_test_base)

print("\n=== ÉTAPE 1 : COMPARAISON DES MODÈLES DE RÉFÉRENCE (TEST 20 %) ===")
for nom, pred in [
    ("Régression Linéaire (additive)", pred_lr_base),
    ("Random Forest (200 arbres)", pred_rf),
]:
    print(
        f"{nom:32s} -> R² = {r2_score(y_test, pred):.4f} | "
        f"MAE = {mean_absolute_error(y_test, pred):.2f} € | "
        f"RMSE = {root_mean_squared_error(y_test, pred):.2f} €"
    )