-- verify_bryant_2026.sql
-- Simple verification for Pitcher = 'Bryant, Luke' in 2026
-- This uses AutoPitchType consistently when available, falling back to TaggedPitchType.
-- Run:
--   sqlite3 /Users/aryanmoore/Documents/STC220/Data/TM.sqlite < Assignments/Prompt01/verify_bryant_2026.sql

.headers on
.mode column

-- 1) Total pitches for the pitcher (all years)
SELECT COUNT(*) AS total_bryant FROM pitches WHERE Pitcher='Bryant, Luke';

-- 2) Total pitches in 2026
SELECT COUNT(*) AS bryant_2026 FROM pitches WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%';

-- 3) Pitch-type counts in 2026 (prefer AutoPitchType; fallback to TaggedPitchType)
SELECT (CASE WHEN AutoPitchType IS NOT NULL AND AutoPitchType <> '' AND AutoPitchType <> 'Undefined' THEN AutoPitchType ELSE TaggedPitchType END) AS pitch_type, COUNT(*) AS cnt
FROM pitches
WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%'
GROUP BY pitch_type
ORDER BY cnt DESC;

-- 4) Null/empty counts for tag/auto fields
SELECT COUNT(*) AS tagged_null_or_empty FROM pitches WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%' AND (TaggedPitchType IS NULL OR TaggedPitchType='');
SELECT COUNT(*) AS auto_null_or_empty FROM pitches WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%' AND (AutoPitchType IS NULL OR AutoPitchType='');
SELECT COUNT(*) AS both_null_or_empty FROM pitches WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%' AND ((TaggedPitchType IS NULL OR TaggedPitchType='') AND (AutoPitchType IS NULL OR AutoPitchType=''));

-- 5) For each pitch type compute total, strike_count, ball_count, and zone_pct based on PitchCall
-- Consider a pitch 'in the zone' if PitchCall indicates a strike-like outcome (called/swinging/foul)
SELECT pitch_type,
       COUNT(*) AS total,
       SUM(CASE WHEN PitchCall LIKE '%Strike%' OR PitchCall LIKE '%Called%' OR PitchCall LIKE '%Swinging%' OR PitchCall LIKE '%Foul%' THEN 1 ELSE 0 END) AS strike_count,
       SUM(CASE WHEN PitchCall LIKE '%Ball%' THEN 1 ELSE 0 END) AS ball_count,
       ROUND(100.0 * SUM(CASE WHEN PitchCall LIKE '%Strike%' OR PitchCall LIKE '%Called%' OR PitchCall LIKE '%Swinging%' OR PitchCall LIKE '%Foul%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS zone_pct
FROM (
  SELECT (CASE WHEN AutoPitchType IS NOT NULL AND AutoPitchType <> '' AND AutoPitchType <> 'Undefined' THEN AutoPitchType ELSE TaggedPitchType END) AS pitch_type, PitchCall
  FROM pitches
  WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%'
)
GROUP BY pitch_type
ORDER BY total DESC;

-- 6) Sample rows (first 10) to inspect values
SELECT PitchUID, Date, Pitcher, TaggedPitchType, AutoPitchType, Balls, Strikes, PitchCall
FROM pitches
WHERE Pitcher='Bryant, Luke' AND Date LIKE '2026%'
LIMIT 10;
