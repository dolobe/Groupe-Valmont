import pandas as pd
import matplotlib.pyplot as plt

# Chargement des données nettoyées par la tâche 1
df = pd.read_csv("nettoyage_des_donnees/Valmont_cleaned.csv")

print(df.shape)
print(df.columns)

# Question A : le petit-déjeuner fait-il monter le prix ?
# On compare à catégorie égale, car un 5 étoiles est toujours plus cher qu'un 3 étoiles
prix = df.groupby(["categorie", "petit_dejeuner"])["prix_nuit_eur"].median()
print(prix.unstack())

# Question B : le petit-déjeuner change-t-il le taux d'annulation ?
taux = df.groupby("petit_dejeuner")["a_annule"].apply(lambda x: (x == "oui").mean())
print(taux)

# Question C : combien d'argent perd-on à cause des annulations ?
annulees = df[df["a_annule"] == "oui"]
perte = (annulees["nb_nuits"] * annulees["prix_nuit_eur"]).sum()
print("Nombre d'annulations :", len(annulees))
print("Chiffre d'affaires perdu :", round(perte), "€")

# Question D : les pertes selon le délai de réservation
# On découpe le délai en tranches pour voir où on perd le plus
tranches = [0, 14, 30, 90, 1000]
noms = ["0-14 j", "15-30 j", "31-90 j", "plus de 90 j"]
df["tranche_delai"] = pd.cut(df["delai_reservation_j"], bins=tranches, labels=noms, include_lowest=True)

df["montant"] = df["nb_nuits"] * df["prix_nuit_eur"]
df["annule"] = df["a_annule"] == "oui"

resume = df.groupby("tranche_delai", observed=True).agg(
    reservations=("annule", "size"),
    taux_annulation=("annule", "mean"),
)
resume["perte_eur"] = df[df["annule"]].groupby("tranche_delai", observed=True)["montant"].sum().round()
print(resume)

# Question E : gain estimé de la politique d'annulation
# Pertes sur les réservations faites plus de 30 jours avant
perte_30j = df[df["annule"] & (df["delai_reservation_j"] > 30)]["montant"].sum()
print("Perte sur les réservations à plus de 30 jours :", round(perte_30j), "€")

# Hypothèses : part de cette perte récupérée grâce au tarif non remboursable
for nom, part in [("prudent", 0.2), ("moyen", 0.35), ("optimiste", 0.5)]:
    print(nom, ":", round(perte_30j * part), "€ récupérés")

# Question F : coût de la remise de 10 % et gain net
# Réservations à plus de 30 jours qui n'ont PAS été annulées
# (elles auraient payé quand même, donc la remise est une perte pour l'hôtel)
ca_30j_honore = df[~df["annule"] & (df["delai_reservation_j"] > 30)]["montant"].sum()
remise = 0.10

for nom, part in [("prudent", 0.2), ("moyen", 0.35), ("optimiste", 0.5)]:
    # Hypothèse : la même part de clients choisit le tarif non remboursable
    cout_remise = ca_30j_honore * part * remise
    gain_net = perte_30j * part - cout_remise
    print(nom, ": gain net =", round(gain_net), "€ (coût de la remise :", round(cout_remise), "€)")

# Question G : portrait de chaque type de séjour (segments de la tâche 3)
seg = pd.read_csv("segmentation_clients/Valmont_with_clusters.csv")
seg["annule"] = seg["a_annule"] == "oui"
seg["montant"] = seg["nb_nuits"] * seg["prix_nuit_eur"]
seg["plus_30j"] = seg["delai_reservation_j"] > 30

portrait = seg.groupby("nom_segment").agg(
    reservations=("annule", "size"),
    taux_annulation=("annule", "mean"),
    prix_median=("prix_nuit_eur", "median"),
    part_plus_30j=("plus_30j", "mean"),
)
portrait["perte_eur"] = seg[seg["annule"]].groupby("nom_segment")["montant"].sum().round()
print(portrait.round(2).sort_values("perte_eur", ascending=False))

# Question H : gain net par type de séjour (scénario moyen)
# On durcit les conditions seulement pour les types à risque ;
# Voyageurs Économiques et Clients Fidèles gardent l'annulation gratuite
types_concernes = ["Planificateurs Anticipés", "Clientèle Premium",
                   "Groupes & Séminaires", "Longs Séjours"]
part = 0.35     # hypothèse du scénario moyen
remise = 0.10   # remise du tarif non remboursable

resultats = []
for nom in seg["nom_segment"].unique():
    s = seg[(seg["nom_segment"] == nom) & seg["plus_30j"]]
    if nom in types_concernes:
        recupere = s[s["annule"]]["montant"].sum() * part
        cout = s[~s["annule"]]["montant"].sum() * part * remise
    else:
        recupere, cout = 0, 0
    resultats.append([nom, round(recupere), round(cout), round(recupere - cout)])

gains = pd.DataFrame(resultats, columns=["type", "recupere", "cout_remise", "gain_net"])
print(gains.sort_values("gain_net", ascending=False))
print("Gain net total :", gains["gain_net"].sum(), "€")

# Question I : gain si le petit-déjeuner devient payant pour les Voyageurs Économiques
prix_pdj = 12  # hypothèse : prix par personne et par nuit (hôtels 3-4 étoiles)

eco = seg[(seg["nom_segment"] == "Voyageurs Économiques")
          & (seg["petit_dejeuner"] == "oui")
          & ~seg["annule"]]
nb_pdj = (eco["nb_nuits"] * eco["nb_personnes"]).sum()
print("Petits-déjeuners servis aux Voyageurs Économiques :", nb_pdj)

# Hypothèse : une partie des clients renonce au petit-déjeuner s'il devient payant
for nom, garde in [("prudent", 0.3), ("moyen", 0.5), ("optimiste", 0.7)]:
    print(nom, ":", round(nb_pdj * garde * prix_pdj), "€ de recettes petit-déjeuner")

# Graphiques pour le README (enregistrés dans le dossier images/)

# Graphique 1 : argent perdu par type de séjour
pertes = portrait["perte_eur"].sort_values()
plt.figure(figsize=(8, 4))
plt.barh(pertes.index, pertes.values, color="#4C72B0")
plt.title("Argent perdu par les annulations, par type de séjour")
plt.xlabel("Chiffre d'affaires perdu (€)")
for i, v in enumerate(pertes.values):
    plt.text(v + 300, i, f"{v:,.0f} €".replace(",", " "), va="center")
plt.tight_layout()
plt.savefig("images/tache6_pertes_par_type.png")
plt.close()

# Graphique 2 : gain net de la politique proposée, par type de séjour
g = gains.sort_values("gain_net")
plt.figure(figsize=(8, 4))
plt.barh(g["type"], g["gain_net"], color="#55A868")
plt.title("Gain net estimé de la politique proposée (scénario moyen)")
plt.xlabel("Gain net (€)")
for i, v in enumerate(g["gain_net"]):
    plt.text(v + 100, i, f"{v:,.0f} €".replace(",", " "), va="center")
plt.tight_layout()
plt.savefig("images/tache6_gain_par_type.png")
plt.close()

print("Graphiques enregistrés dans images/")