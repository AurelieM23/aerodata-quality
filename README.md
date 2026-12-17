# AeroData Quality - Pipeline de Gouvernance & Qualité des Données

Projet de fiabilisation de données multi-sources appliqué à un contexte de maintenance aéronautique (Bureau d'Études, Support, Méthodes/Procédés), de l'audit SQL jusqu'à la restitution décisionnelle sous Power BI.

---

## Contexte & Problématique métier
Dans un environnement industriel, les indicateurs de pilotage reposent sur des systèmes d'information distincts qui communiquent parfois mal entre eux. Sans contrôle en amont, des anomalies techniques (doublons, clés étrangères orphelines, formats de dates mixtes, valeurs aberrantes) faussent directement les coûts et les délais affichés aux décideurs.

**Objectifs du projet :**
1. **Auditer** la qualité brute des extractions issues de trois services métiers.
2. **Automatiser** le nettoyage et la traçabilité des anomalies en Python, selon une approche **sans arbitrage destructif** (neutralisation des valeurs fausses via `NaN`/`NaT` et traçage par colonnes `flag_*` pour préserver les volumes réels d'activité).
3. **Chiffrer** l'impact financier du nettoyage et formuler des actions correctives à la source pour les équipes propriétaires (*Data Owners*).
4. **Restituer** les résultats dans un tableau de bord **Power BI** combinant gouvernance des données et pilotage opérationnel.

---

## Architecture des données
Le jeu de données synthétique (`gen_data.py`) simule **3 extractions CSV** reliées par l'identifiant pièce (`id_piece`) :

| Fichier (`data_raw/`) | Service émetteur | Rôle | Volume brut |
| :--- | :--- | :--- | :--- |
| `referentiel_pieces.csv` | Bureau d'Études (BE) | Table de dimension (catalogue pièces, criticité) | 40 lignes |
| `interventions_support.csv` | Support | Table de faits (tickets, délais, coûts) | 508 lignes |
| `controles_methodes.csv` | Méthodes / Procédés | Table de faits (conformité, taux de rebut) | 300 lignes |

En sortie du pipeline Python, **5 fichiers CSV** sont générés dans `data_clean/` pour alimenter Power BI :
- **3 tables principales** modélisées en étoile : `referentiel_pieces_clean.csv` (40 lignes), `interventions_support_clean.csv` (500 lignes dédupliquées) et `controles_methodes_clean.csv` (300 lignes).
- **2 tables de synthèse d'audit** (déconnectées du modèle) : `synthese_financiere_audit.csv` (décomposition du biais pour le graphique *Waterfall*) et `synthese_qualite_sources.csv` (scores initiaux par service).

---

## Résultats clés de l'audit & du nettoyage

- **Scores de conformité initiaux par source :**
  - Méthodes (`controles_methodes`) : **100,0 %**
  - Bureau d'Études (`referentiel_pieces`) : **92,5 %** *(3 criticités manquantes, dont la pièce `P-104` qui concentre 21 tickets au Support)*
  - Support (`interventions_support`) : **73,4 %** *(109 dates incohérentes, 13 clés orphelines, 9 durées négatives, 8 doublons exacts, 7 coûts aberrants à 999 999 €, 3 incohérences statut/temps)*
- **Impact financier neutralisé :**
  - Coût total brut avant nettoyage : **9,18 M€**
  - Coût total réel après fiabilisation : **2,14 M€**
  - **Biais corrigé : -7,04 M€** neutralisés avant ingestion dans Power BI.

![Synthèse Qualité et Impact Financier](notebooks/pipeline_qualite_files/pipeline_qualite_bilan.png)

---

## Restitution Power BI (Modèle en étoile & 4 Pages)

### Modélisation & DAX
- **Modèle en étoile (Star Schema) :** `referentiel_pieces_clean` et `Dim_Calendrier` (générée dynamiquement en DAX) filtrent les tables de faits `interventions_support_clean` et `controles_methodes_clean` en cardinalité `1:*` à direction unique, complétées par une table de paramètres `Dim_Type_Anomalie` et les deux tables de synthèse déconnectées.
- **Mesures DAX clés :** gestion d'une relation inactive sur `date_cloture` via `USERELATIONSHIP` (comparaison ouvertures vs clôtures), colonne calculée `Motif Anomalie` pour une lecture métier des flags, mesures de complétude post-nettoyage et info-bulle personnalisée unifiée (`Tooltip_Mensuel`).

### Structure du rapport (4 pages)
1. **`01. Executive & Impact Financier` :** Vue Direction présentant les scores de conformité par service, le graphique en cascade (*Waterfall*) retraçant le passage de `9,18 M€` à `2,14 M€` (correction de biais de mesure) et l'alerte critique sur la pièce `P-104`.
![Page 1 — Executive & Impact Financier](powerbi/sreenshots/areodataquality_powerbi_01_Executive_Impact_Financier.png)

2. **`02. Data Quality & Complétude` :** Suivi des anomalies par type, matrice *Service × Anomalie*, taux de complétude post-nettoyage et tableau d'action des tickets Support à corriger.
![Page 2 — Data Quality & Complétude](powerbi/sreenshots/areodataquality_powerbi_02_Data_Quality_Completude.png)

3. **`03. Pilotage Opérationnel Support & Méthodes` :** Coûts fiabilisés par famille moteur et criticité, évolution mensuelle des tickets ouverts vs clôturés et des délais de résolution, et performance qualité par atelier (taux de conformité et taux de rebut moyen).
![Page 3 — Pilotage Opérationnel](powerbi/sreenshots/areodataquality_powerbi_03_Pilotage_Opérationnel_Support_Méthodes.png)

4. **`04. Gouvernance & Plan d'Actions` :** Feuille de route des actions curatives et préventives par *Data Owner* (Support & Bureau d'Études), incluant le suivi des 3 pièces sans criticité.
![Page 4 — Gouvernance & Plan d'Actions](powerbi/sreenshots/areodataquality_powerbi_04_Gouvernance_Plan_Actions.png)

---

## Stack technique & Structure du projet

- **SQL (BigQuery) :** Audit initial des doublons, intégrité référentielle (`LEFT JOIN`), détection des valeurs aberrantes et jointures métiers (`sql/queries.sql`).
- **Python (`pandas`, `numpy`, `matplotlib`, `pathlib`) :** Chargement dynamique, normalisation, calcul des scores de qualité, application des flags de gouvernance et export (`notebooks/pipeline_qualite.ipynb`).
- **Power BI (Power Query & DAX) :** Modélisation en étoile, mesures de gouvernance et de pilotage opérationnel sur 4 pages.
- **Environnement :** Python géré avec **Poetry** (`pyproject.toml`, `poetry.lock`).

```text
aerodata-quality/
├── data_raw/               # 3 extractions CSV brutes générées
├── data_clean/             # 5 CSV exportés (3 tables nettoyées + 2 synthèses d'audit)
├── notebooks/
│   └── generateur_data.ipynb   # Script de génération du jeu de données synthétique (version notebook)
│   └── pipeline_qualite.ipynb  # Audit complet, règles de gouvernance et graphiques
├── powerbi/                    # Rapport Power BI (.pbix) et captures d'écran
│   ├── sreenshots/                    # Captures d'écran des 4 pages du rapport
│   ├── cahier_des_charges.md          # Cahier des charges du dashboard
│   ├── dashboard_areodataquality.pbix # Rapport Power Bi complet
│   ├── lien_acces_dashboard.txt       # url du rapport
├── sql/
│   └── queries.sql         # Requêtes d'audit initial (BigQuery)
├── gen_data.py             # Script de génération du jeu de données synthétique
├── pyproject.toml          # Dépendances Poetry
├── poetry.lock
└── README.md