# AeroData Quality — Pipeline de Gouvernance & Qualité des Données

Projet de fiabilisation de données multi-sources appliqué à un contexte de maintenance aéronautique (Bureau d'Études, Support, Méthodes/Procédés), de l'audit SQL jusqu'à la restitution décisionnelle sous Power BI.

---

## Contexte & Problématique métier
Dans un environnement industriel, les indicateurs de pilotage reposent sur des systèmes d'information distincts qui communiquent parfois mal entre eux. Sans contrôle en amont, des anomalies techniques (doublons, clés étrangères orphelines, formats de dates mixtes, valeurs aberrantes) faussent directement les coûts et les délais affichés aux décideurs.

**Objectifs du projet :**
1. **Auditer** la qualité brute des extractions issues de trois services métiers.
2. **Automatiser** le nettoyage et la traçabilité des anomalies en Python, selon une approche **sans arbitrage destructif** (neutralisation des valeurs fausses via `NaN`/`NaT` et traçage par colonnes `flag_*` pour préserver les volumes réels d'activité).
3. **Chiffrer** l'impact financier du nettoyage et formuler des actions correctives à la source pour les équipes propriétaires (*Data Owners*).

---

## Architecture des données
Le jeu de données synthétique (`gen_data.py`) simule **3 extractions CSV** reliées par l'identifiant pièce (`id_piece`) :

| Fichier (`data_raw/`) | Service émetteur | Rôle | Volume brut |
| :--- | :--- | :--- | :--- |
| `referentiel_pieces.csv` | Bureau d'Études (BE) | Table de dimension (catalogue pièces, criticité) | 40 lignes |
| `interventions_support.csv` | Support | Table de faits (tickets, délais, coûts) | 508 lignes |
| `controles_methodes.csv` | Méthodes / Procédés | Table de faits (conformité, taux de rebut) | 300 lignes |

---

## Résultats clés de l'audit & du nettoyage

* **Scores de conformité initiaux par source :**
  * Méthodes (`controles_methodes`) : **100,0 %**
  * Bureau d'Études (`referentiel_pieces`) : **92,5 %** *(3 criticités manquantes, dont la pièce `P-104` qui concentre 21 tickets au Support)*
  * Support (`interventions_support`) : **73,4 %** *(109 dates incohérentes, 13 clés orphelines, 9 durées négatives, 8 doublons exacts, 7 coûts aberrants à 999 999 €, 3 incohérences statut/temps)*
* **Impact financier neutralisé :**
  * Coût total brut avant nettoyage : **9,18 M€**
  * Coût total réel après fiabilisation : **2,14 M€**
  * **Biais corrigé : -7,04 M€** neutralisés avant ingestion dans Power BI.

![Synthèse Qualité et Impact Financier](notebooks/pipeline_qualite_files/pipeline_qualite_bilan.png)

---

## Stack technique & Structure du projet

* **SQL (BigQuery) :** Audit initial des doublons, intégrité référentielle (`LEFT JOIN`), détection des valeurs aberrantes et jointures métiers (`sql/queries.sql`).
* **Python (`pandas`, `numpy`, `matplotlib`, `pathlib`) :** Chargement dynamique, normalisation, calcul des scores de qualité, application des flags de gouvernance et export (`notebooks/pipeline_qualite.ipynb`).
* **Environnement :** Python géré avec **Poetry** (`pyproject.toml`, `poetry.lock`).

```text
aerodata-quality/
├── data_raw/               # Extractions CSV brutes générées
├── data_clean/             # Tables nettoyées et flaggées prêtes pour Power BI
├── notebooks/
│   └── generateur_data.ipynb   # Script de génération du jeu de données synthétique (version notebook)
│   └── pipeline_qualite.ipynb  # Audit complet, règles de gouvernance et graphiques
├── sql/
│   └── queries.sql         # Requêtes d'audit initial (BigQuery)
├── gen_data.py             # Script de génération du jeu de données synthétique (version script)
├── pyproject.toml          # Dépendances Poetry
├── poetry.lock
└── README.md