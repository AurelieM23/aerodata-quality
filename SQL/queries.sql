-- 1. Détection des doublons : Combien de id_intervention apparaissent plus d'une fois dans interventions_support ?
SELECT id_intervention, count(*) as cpt
FROM `aerodataquality.areodata.interventions_support`
GROUP BY id_intervention
HAVING COUNT(*) > 1;

-- 2. Contrôle d'intégrité (Clés orphelines) : Quels id_piece présents dans interventions_support n'ont aucune correspondance dans referentiel_pieces ?
SELECT 
  UPPER(TRIM(I.id_piece)) AS id_piece,
  COUNT(*) AS nb_interventions_orphelines
FROM `aerodataquality.areodata.interventions_support` AS I
LEFT JOIN `aerodataquality.areodata.referentiel_pieces` AS R
  ON UPPER(TRIM(I.id_piece)) = UPPER(TRIM(R.id_piece))
WHERE R.id_piece IS NULL
GROUP BY 1;

-- 3. Audit des valeurs aberrantes : Lister les interventions dont le temps_resolution_h est négatif ou dont le cout_eur dépasse 50 000 €.
SELECT id_intervention, id_piece, temps_resolution_h, cout_eur
FROM `aerodataquality.areodata.interventions_support`
WHERE temps_resolution_h < 0 OR cout_eur > 50000;

-- 4. Indicateur métier : Calculer le nombre d'interventions et le coût total par famille_moteur et par criticite.
SELECT 
  R.famille_moteur, 
  COALESCE(R.criticite, 'Non Renseigné') AS criticite, 
  COUNT(I.id_intervention) AS nombre_interventions, 
  ROUND(SUM(I.cout_eur), 2) AS cout_total
FROM `aerodataquality.areodata.referentiel_pieces` AS R
JOIN `aerodataquality.areodata.interventions_support` AS I 
  ON UPPER(TRIM(I.id_piece)) = UPPER(TRIM(R.id_piece))
GROUP BY 1, 2;