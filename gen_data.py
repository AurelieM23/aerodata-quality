import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

os.makedirs("data_raw", exist_ok=True)

# 1. Référentiel Pièces (Bureau d'Études)
familles = ["Turbine", "Compresseur", "Chambre_Combustion", "Boite_Relais"]
criticites = ["Critique", "Majeure", "Mineure"]
pieces = []

for i in range(1, 41):
    pid = f"P-{100 + i}"
    pieces.append(
        {
            "id_piece": pid,
            "designation": f"Composant_{familles[i % 4]}_{i}",
            "famille_moteur": familles[i % 4],
            "criticite": np.random.choice(criticites, p=[0.3, 0.45, 0.25]),
            "date_mise_en_service": (
                datetime(2018, 1, 1) + timedelta(days=random.randint(0, 2000))
            ).strftime("%Y-%m-%d"),
        }
    )

df_pieces = pd.DataFrame(pieces)
# Injection de valeurs manquantes sur la criticité
df_pieces.loc[[3, 17, 29], "criticite"] = np.nan
df_pieces.to_csv("data_raw/referentiel_pieces.csv", index=False)

# 2. Interventions Support
statuts = ["Clôturé", "En cours", "En attente pièce"]
interventions = []
valid_pids = [f"P-{100 + i}" for i in range(1, 41)]

for i in range(1, 501):
    pid = random.choice(valid_pids)
    # Anomalies sur id_piece (casse, espaces, clés orphelines)
    if i % 25 == 0:
        pid = pid.lower() + " "
    elif i % 37 == 0:
        pid = f"P-99{random.randint(1, 5)}"  # Pièce inexistante au BE

    d_ouv = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 650))
    statut = np.random.choice(statuts, p=[0.75, 0.15, 0.10])

    if statut == "Clôturé":
        duree_jours = random.randint(1, 20)
        d_clo = d_ouv + timedelta(days=duree_jours)
        # Anomalie : date de clôture antérieure à l'ouverture
        if i % 40 == 0:
            d_clo = d_ouv - timedelta(days=3)
        d_clo_str = (
            d_clo.strftime("%d/%m/%Y") if i % 15 == 0 else d_clo.strftime("%Y-%m-%d")
        )
        temps_h = round(duree_jours * random.uniform(2.5, 6.0), 1)
    else:
        d_clo_str = None
        temps_h = np.nan

    # Anomalie : temps négatif ou coût aberrant
    if i % 55 == 0:
        temps_h = -12.5
    cout = round(random.uniform(250, 8500), 2)
    if i % 70 == 0:
        cout = 999999.00

    interventions.append(
        {
            "id_intervention": f"INT-{1000 + i}",
            "id_piece": pid,
            "date_ouverture": (
                d_ouv.strftime("%d/%m/%Y")
                if i % 12 == 0
                else d_ouv.strftime("%Y-%m-%d")
            ),
            "date_cloture": d_clo_str,
            "statut": statut,
            "temps_resolution_h": temps_h,
            "cout_eur": cout,
        }
    )

df_interventions = pd.DataFrame(interventions)
# Injection de 8 doublons exacts
df_interventions = pd.concat(
    [df_interventions, df_interventions.iloc[:8]], ignore_index=True
)
df_interventions.to_csv("data_raw/interventions_support.csv", index=False)

# 3. Contrôles Méthodes / Procédés
ateliers = ["Tarnos_A1", "Tarnos_B2", "Bordes_C1"]
controles = []
for i in range(1, 301):
    pid = random.choice(valid_pids)
    conf = np.random.choice(
        ["Conforme", "Non-Conforme", "En attente"], p=[0.80, 0.15, 0.05]
    )
    rebus = round(random.uniform(2.0, 12.0), 2) if conf == "Non-Conforme" else 0.0
    controles.append(
        {
            "id_controle": f"CTRL-{2000 + i}",
            "id_piece": pid.lower() if i % 20 == 0 else pid,
            "date_controle": (
                datetime(2025, 1, 1) + timedelta(days=random.randint(0, 650))
            ).strftime("%Y-%m-%d"),
            "conformite": conf,
            "taux_rebus_pct": rebus,
            "atelier": random.choice(ateliers),
        }
    )

df_controles = pd.DataFrame(controles)
df_controles.to_csv("data_raw/controles_methodes.csv", index=False)

print("Jeu de données généré avec succès dans le dossier 'data_raw/' !")
