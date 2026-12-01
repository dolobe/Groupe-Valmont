import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 1. CHARGEMENT, CONTROLE ET EXPLORATION DES DONNEES TARIFAIRES
df = pd.read_csv("nettoyage_des_donnees/Valmont_cleaned.csv").copy()  # MODIF : aligné avec le chemin du notebook

# Contrôle des règles issues de la Tâche 1
assert (df["prix_nuit_eur"] > 0).all(), "Erreur : prix à 0 € détecté"
assert (df["nb_nuits"] > 0).all() and (df["nb_nuits"] <= 30).all(), "Erreur : durée de séjour aberrante détectée"
assert (df["nb_personnes"] > 0).all(), "Erreur : nombre de personnes aberrant détecté"
assert (df["delai_reservation_j"] >= 0).all(), "Erreur : délai de réservation négatif détecté"

# Création de l'indicateur de haute saison (Juin, Juillet, Août, Décembre)
df["haute_saison"] = df["mois_sejour"].isin([6, 7, 8, 12]).astype(int)

print(f"Base chargée : {len(df)} réservations valides | Prix moyen : {df['prix_nuit_eur'].mean():.2f} €")
print("\n--- Prix moyen par catégorie d'hôtel ---")
print(df.groupby("categorie")["prix_nuit_eur"].agg(["count", "mean", "median", "std"]).round(2))

# 2. MODELISATION DE REFERENCE : REGRESSION LINEAIRE VS RANDOM FOREST
features_cat = ["categorie", "mois_sejour", "weekend", "canal", "segment_declare", "petit_dejeuner"]
features_num = ["delai_reservation_j", "distance_gare_km", "chambres", "salles_seminaire", "nb_nuits", "nb_personnes"]

for col in features_num:
    df[col] = pd.to_numeric(df[col], errors="coerce")

X_base = pd.get_dummies(df[features_cat + features_num], columns=features_cat, drop_first=True, dtype=float).fillna(0.0)
y = df["prix_nuit_eur"].astype(float)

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
    rmse = np.sqrt(mean_squared_error(y_test, pred))  # MODIF : compatible toutes versions de scikit-learn
    print(
        f"{nom:32s} -> R² = {r2_score(y_test, pred):.4f} | "
        f"MAE = {mean_absolute_error(y_test, pred):.2f} € | "
        f"RMSE = {rmse:.2f} €"
    )

# 3. MODELE FINAL AVEC INTERACTION ET GRILLE TARIFAIRE DEFENDABLE
grille_cat = ["categorie", "weekend", "canal", "segment_declare", "petit_dejeuner"]
grille_num = [
    "haute_saison", "delai_reservation_j", "distance_gare_km",
    "chambres", "salles_seminaire", "nb_nuits", "nb_personnes"
]

X_inter = pd.get_dummies(df[grille_cat + grille_num], columns=grille_cat, drop_first=True, dtype=float).fillna(0.0)

# Ajout des termes d'interaction Catégorie x Haute Saison
for col in [c for c in X_inter.columns if c.startswith("categorie_")]:
    X_inter[f"{col}_x_haute_saison"] = X_inter[col] * X_inter["haute_saison"]

X_train_inter = X_inter.loc[X_train_base.index]
X_test_inter = X_inter.loc[X_test_base.index]

lr_inter = LinearRegression().fit(X_train_inter, y_train)
pred_inter = lr_inter.predict(X_test_inter)
rmse_inter = np.sqrt(mean_squared_error(y_test, pred_inter))

print("\n=== ÉTAPE 2 : MODÈLE FINAL RETENU AVEC INTERACTION (TEST 20 %) ===")
print(
    f"{'Régression + Interaction':32s} -> R² = {r2_score(y_test, pred_inter):.4f} | "
    f"MAE = {mean_absolute_error(y_test, pred_inter):.2f} € | "
    f"RMSE = {rmse_inter:.2f} €"
)

# Extraction des coefficients de la grille tarifaire défendable
grille_coefs = pd.Series(lr_inter.coef_, index=X_inter.columns)
print("\n--- GRILLE TARIFAIRE EXTRAITE (IMPACTS EN € / NUIT) ---")
print(f"Tarif de base (constante du modèle) : {lr_inter.intercept_:.2f} € / nuit")
for variable, coef in grille_coefs.items():
    print(f"  {variable:38s} : {coef:+8.2f} €")

# 4. AUDIT DE ROBUSTESSE EN HAUTE SAISON ET DECISION COMMERCIALE
cols_sans_saison = [c for c in X_inter.columns if "haute_saison" not in c]
lr_sans_saison = LinearRegression().fit(X_train_inter[cols_sans_saison], y_train)
df["pred_sans_saison"] = lr_sans_saison.predict(X_inter[cols_sans_saison])
df["biais_sans_saison"] = df["prix_nuit_eur"] - df["pred_sans_saison"]

cols_fixe = [c for c in X_inter.columns if "_x_haute_saison" not in c]
lr_fixe = LinearRegression().fit(X_train_inter[cols_fixe], y_train)
df["pred_fixe"] = lr_fixe.predict(X_inter[cols_fixe])
df["biais_fixe"] = df["prix_nuit_eur"] - df["pred_fixe"]

df["pred_final"] = lr_inter.predict(X_inter)
df["biais_final"] = df["prix_nuit_eur"] - df["pred_final"]

print("\n=== ÉTAPE 3 : AUDIT MENSUEL DU BIAIS SANS SAISONNALITÉ (Q4) ===")
audit_mensuel = df.groupby("mois_sejour").agg(
    reservations=("prix_nuit_eur", "count"),
    prix_reel_moy=("prix_nuit_eur", "mean"),
    prix_predit_moy=("pred_sans_saison", "mean"),
    biais_moyen_eur=("biais_sans_saison", "mean"),
).round(2)
print(audit_mensuel)

manque_a_gagner = (df.loc[df["haute_saison"] == 1, "biais_sans_saison"] * df.loc[df["haute_saison"] == 1, "nb_nuits"]).sum()
print(f"\nManque à gagner cumulé en haute saison sans règle saisonnière : {manque_a_gagner:,.2f} €")

print("\n=== COMPARAISON EN HAUTE SAISON PAR CATÉGORIE (SUPPLÉMENT FIXE VS INTERACTION) ===")
hs = df[df["haute_saison"] == 1]
audit_cat_hs = hs.groupby("categorie").agg(
    biais_supplement_fixe_eur=("biais_fixe", "mean"),
    biais_modele_interaction_eur=("biais_final", "mean"),
).round(2)
print(audit_cat_hs)

tarifs_saison = df.groupby(["categorie", "haute_saison"])["pred_final"].mean().unstack()
tarifs_saison["majoration_pct"] = ((tarifs_saison[1] - tarifs_saison[0]) / tarifs_saison[0] * 100).round(1)
tarifs_saison.columns = ["Basse_Saison_EUR", "Haute_Saison_EUR", "Majoration_%"]
print("\n=== RECOMMANDATION COMMERCIALE : MAJORATION HAUTE SAISON PAR CATÉGORIE ===")
print(tarifs_saison.round(2))

# 5. VISUALISATIONS
# Les images sont enregistrées dans le dossier du script (modele_prix/)
DOSSIER = Path(__file__).resolve().parent

# Graphique 1 : biais par mois, sans saison vs modèle retenu (Q4)
biais_mois = df.groupby("mois_sejour")[["biais_sans_saison", "biais_final"]].mean()
biais_mois.columns = ["Sans saison", "Modèle retenu"]
ax = biais_mois.plot(kind="bar", figsize=(10, 5), rot=0)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Écart moyen par mois (prix réel - prix prédit)")
ax.set_xlabel("Mois du séjour")
ax.set_ylabel("€ / nuit")
plt.tight_layout()
plt.savefig(DOSSIER / "graph_biais_mensuel.png", dpi=200)

# Graphique 2 : prix réel vs prix prédit sur le jeu de test (Q3)
fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(y_test, pred_inter, alpha=0.6)
limites = [y_test.min(), y_test.max()]
ax.plot(limites, limites, "k--", label="Prédiction parfaite")
ax.set_title("Prix réel vs prix prédit (test 20 %)")
ax.set_xlabel("Prix réel (€)")
ax.set_ylabel("Prix prédit (€)")
ax.legend()
plt.tight_layout()
plt.savefig(DOSSIER / "graph_reel_vs_predit.png", dpi=200)

# Graphique 3 : supplément fixe vs interaction en haute saison (Q4)
comparaison = audit_cat_hs.copy()
comparaison.columns = ["Supplément fixe", "Avec interaction"]
ax = comparaison.plot(kind="bar", figsize=(8, 5), rot=0)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Écart moyen en haute saison par catégorie")
ax.set_xlabel("")
ax.set_ylabel("€ / nuit")
plt.tight_layout()
plt.savefig(DOSSIER / "graph_haute_saison.png", dpi=200)
plt.close("all")