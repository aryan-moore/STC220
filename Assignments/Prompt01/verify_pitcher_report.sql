.headers on
.mode column

WITH top_pitcher AS (
  SELECT Pitcher, COUNT(*) AS total_pitches
  FROM pitches
  WHERE Level = 'D1'
    AND Date LIKE '2026%'
    AND Pitcher <> 'Bryant, Luke'
  GROUP BY Pitcher
  HAVING COUNT(*) >= 500
  ORDER BY total_pitches DESC, Pitcher ASC
  LIMIT 1
)
SELECT 'Selected pitcher' AS label, Pitcher, total_pitches
FROM top_pitcher;

SELECT
  p.AutoPitchType AS AutoPitchType,
  COUNT(*) AS total_thrown,
  SUM(CASE WHEN p.PlateLocHeight BETWEEN 1.5 AND 3.5
            AND p.PlateLocSide BETWEEN -0.708 AND 0.708 THEN 1 ELSE 0 END) AS in_zone,
  ROUND(100.0 * SUM(CASE WHEN p.PlateLocHeight BETWEEN 1.5 AND 3.5
            AND p.PlateLocSide BETWEEN -0.708 AND 0.708 THEN 1 ELSE 0 END) / COUNT(*), 2) AS zone_pct
FROM pitches p
WHERE p.Pitcher = (
  SELECT Pitcher
  FROM pitches
  WHERE Level = 'D1'
    AND Date LIKE '2026%'
    AND Pitcher <> 'Bryant, Luke'
  GROUP BY Pitcher
  HAVING COUNT(*) >= 500
  ORDER BY COUNT(*) DESC, Pitcher ASC
  LIMIT 1
)
  AND p.Level = 'D1'
  AND p.Date LIKE '2026%'
  AND p.AutoPitchType IS NOT NULL
  AND p.AutoPitchType <> ''
GROUP BY p.AutoPitchType
ORDER BY total_thrown DESC;

SELECT
  p.TT_Class AS TT_Class,
  COUNT(*) AS total_thrown,
  SUM(CASE WHEN p.PlateLocHeight BETWEEN 1.5 AND 3.5
            AND p.PlateLocSide BETWEEN -0.708 AND 0.708 THEN 1 ELSE 0 END) AS in_zone,
  ROUND(100.0 * SUM(CASE WHEN p.PlateLocHeight BETWEEN 1.5 AND 3.5
            AND p.PlateLocSide BETWEEN -0.708 AND 0.708 THEN 1 ELSE 0 END) / COUNT(*), 2) AS zone_pct
FROM pitches p
WHERE p.Pitcher = (
  SELECT Pitcher
  FROM pitches
  WHERE Level = 'D1'
    AND Date LIKE '2026%'
    AND Pitcher <> 'Bryant, Luke'
  GROUP BY Pitcher
  HAVING COUNT(*) >= 500
  ORDER BY COUNT(*) DESC, Pitcher ASC
  LIMIT 1
)
  AND p.Level = 'D1'
  AND p.Date LIKE '2026%'
  AND p.TT_Class IS NOT NULL
  AND p.TT_Class <> ''
GROUP BY p.TT_Class
ORDER BY total_thrown DESC;
