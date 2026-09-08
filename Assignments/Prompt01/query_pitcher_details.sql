-- Query pitcher details template.
-- This file is meant to be executed by Python with parameters:
--   :pitcher_name, :level, :date_prefix
-- Example call from Python:
--   conn.execute(SQL, {"pitcher_name": "Lynch, Ryan", "level": "D1", "date_prefix": "2026%"})

.headers on
.mode column

SELECT
  p.AutoPitchType AS AutoPitchType,
  COUNT(*) AS total_thrown,
  SUM(CASE WHEN p.PlateLocHeight BETWEEN 1.5 AND 3.5
            AND p.PlateLocSide BETWEEN -0.708 AND 0.708 THEN 1 ELSE 0 END) AS in_zone,
  ROUND(100.0 * SUM(CASE WHEN p.PlateLocHeight BETWEEN 1.5 AND 3.5
            AND p.PlateLocSide BETWEEN -0.708 AND 0.708 THEN 1 ELSE 0 END) / COUNT(*), 2) AS zone_pct
FROM pitches p
WHERE p.Pitcher = :pitcher_name
  AND p.Level = :level
  AND p.Date LIKE :date_prefix
  AND p.AutoPitchType IS NOT NULL
  AND p.AutoPitchType <> ''
GROUP BY p.AutoPitchType
ORDER BY total_thrown DESC;

