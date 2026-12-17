# Cahier des Charges Power BI — AeroData Quality

Tableau de bord décisionnel pour le suivi qualité et opérationnel (contexte aéronautique : Bureau d'Études, Support, Méthodes).

## 1. Modèle de données (Star Schema + Tables de synthèse)

**Dimensions :**
- `referentiel_pieces_clean` (`id_piece` en clé primaire `1:*`).
- `Dim_Calendrier` (générée dynamiquement de `DateMin` à `DateMax` sur les 3 dates).
    - Relation active (`1:*`) vers `interventions_support_clean[date_ouverture]` et `controles_methodes_clean[date_controle]`.
    - Relation inactive (`1:*`) vers `interventions_support_clean[date_cloture]` (activée via USERELATIONSHIP pour compter les clôtures).
- `Dim_Type_Anomalie` (table déconnectée pour l'axe du graphique des anomalies).  
**Tables de faits :** `interventions_support_clean` (500 lignes), `controles_methodes_clean` (300 lignes).  
**Tables de synthèse déconnectées :** `synthese_financiere_audit`, `synthese_qualite_sources`.

## 2. Contexte & Charte Graphique

**Palette industrielle sobre :** fond gris très clair (`#F4F6F9`), cartes blanches avec bordures subtiles, bleu marine (`#1B365D`) et bleu acier (`#2B5C8F`) pour les visuels principaux, vert (`#27AE60`) pour la conformité, orange (`#E67E22`) et rouge (`#C0392B`) uniquement pour les alertes qualité.

## 3. Architecture des 4 Pages du Rapport

**Page 1 : Executive & Impact Financier (Direction & Sponsors)**
- 4 KPIs : Score Qualité Support (73,4 %), Score Qualité BE (92,5 %), Score Qualité Méthodes (100,0 %), Biais Financier Neutralisé (-7,04 M€).
- Visuels : Graphique en cascade (Waterfall) du coût brut (9,18 M€) au coût fiabilisé (2,14 M€) avec note précisant qu'il s'agit d'une correction de biais de mesure ; barres horizontales des scores par source ; bandeau d'alerte critique sur la pièce P-104 (21 tickets sans criticité).

**Page 2 : Data Quality & Complétude (Data Analysts & Data Stewards)**
- 4 KPIs : Taux Conformité Support, Interventions en Anomalie (133), Clés Orphelines (13), Taux Complétude Coût post-nettoyage.
- Visuels : Barres horizontales du volume d'anomalies par type (Dim_Type_Anomalie) ; Matrice Service × Type d'anomalie ; Tableau filtrable des tickets en anomalie avec la colonne texte Motif Anomalie.

**Page 3 : Pilotage Opérationnel Support & Méthodes (Managers & Métiers)**
- Filtres : 4 segments en liste déroulante (Année, Famille Moteur, Criticité, Atelier).
- 4 KPIs : Coût Total Fiabilisé (2,14 M€), Interventions Ouvertes / Clôturées, Délai Moyen Résolution (h), Taux Conformité Méthodes.
- Visuels : Barres empilées Coût Fiabilisé par famille_moteur et criticite (hors orphelines ou avec (Vide) annoté) ; Graphique combiné mensuel Ouvertes vs Clôturées & Délai Moyen avec info-bulle unifiée (Tooltip_Mensuel) ; Barres + ligne sur axe secondaire par atelier (Taux Conformité ~80 % vs Taux Rebut Moyen ~1,2 %).

**Page 4 : Gouvernance & Plan d'Actions (Data Owners : Support & BE)**
- 3 KPIs : Actions Curatives Ouvertes, Tickets Support à corriger (133), Pièces BE à compléter (3).
- Visuels : Tableau structuré du Plan d'Actions (Service / Anomalie / Volume / Priorité / Action corrective) ; Tableau ciblé BE des 3 pièces sans criticité mettant en avant P-104 (21 tickets) ; Encart des recommandations préventives SI (contrôles bloquants à la saisie, format ISO, liste déroulante BE).