import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# 1. CHARGEMENT, CONTROLE ET EXPLORATION DES DONNEES TARIFAIRES

df = pd.read_csv("nettoyage_des_donnees/Valmont_cleaned.csv")

# Contrôle des regles issues de la Tache 1
assert (df["prix_nuit_eur"] > 0).all(), "Erreur : prix à 0 € détecté"
assert (df["nb_nuits"] <= 30).all(), "Erreur : séjour aberrant détecté"

# Creation de l'indicateur de haute saison (Juin, Juillet, Août, Décembre)
df["haute_saison"] = df["mois_sejour"].isin([6, 7, 8, 12]).astype(int)

print(f"Base chargée : {len(df)} réservations valides | Prix moyen : {df['prix_nuit_eur'].mean():.2f} €")
print("\n--- Prix moyen par catégorie d'hôtel ---")
print(df.groupby("categorie")["prix_nuit_eur"].agg(["count", "mean", "median", "std"]).round(2))

# 2. MODELISATION DE REFERENCE : REGRESSION LINEAIRE VS RANDOM FOREST

features_cat = ["categorie", "mois_sejour", "weekend", "canal", "segment_declare", "petit_dejeuner"]
features_num = ["delai_reservation_j", "distance_gare_km", "chambres", "salles_seminaire", "nb_nuits", "nb_personnes"]

X_base = pd.get_dummies(df[features_cat + features_num], columns=features_cat, drop_first=True, dtype=float)
y = df["prix_nuit_eur"]

# Decoupage 80 % entrainement / 20 % test (identique pour tous les modeles)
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

# 3 MODELE FINAL AVEC INTERACTION ET GRILLE TARIFAIRE DEFENDABLE
grille_cat = ["categorie", "weekend", "canal", "segment_declare", "petit_dejeuner"]
grille_num = [
    "haute_saison", "delai_reservation_j", "distance_gare_km",
    "chambres", "salles_seminaire", "nb_nuits", "nb_personnes"
]

X_inter = pd.get_dummies(df[grille_cat + grille_num], columns=grille_cat, drop_first=True, dtype=float)

# Ajout des termes d'interaction Catégorie x Haute Saison
for col in [c for c in X_inter.columns if c.startswith("categorie_")]:
    X_inter[f"{col}_x_haute_saison"] = X_inter[col] * X_inter["haute_saison"]

X_train_inter = X_inter.loc[X_train_base.index]
X_test_inter = X_inter.loc[X_test_base.index]

lr_inter = LinearRegression().fit(X_train_inter, y_train)
pred_inter = lr_inter.predict(X_test_inter)

print("\n=== ÉTAPE 2 : MODÈLE FINAL RETENU AVEC INTERACTION (TEST 20 %) ===")
print(
    f"{'Régression + Interaction':32s} -> R² = {r2_score(y_test, pred_inter):.4f} | "
    f"MAE = {mean_absolute_error(y_test, pred_inter):.2f} € | "
    f"RMSE = {root_mean_squared_error(y_test, pred_inter):.2f} €"
)

# Extraction des coefficients de la grille tarifaire défendable
grille_coefs = pd.Series(lr_inter.coef_, index=X_inter.columns)
print("\n--- GRILLE TARIFAIRE EXTRAITE (IMPACTS EN € / NUIT) ---")
print(f"Tarif de base (constante du modèle) : {lr_inter.intercept_:.2f} € / nuit")
for variable, coef in grille_coefs.items():
    print(f"  {variable:38s} : {coef:+8.2f} €")
