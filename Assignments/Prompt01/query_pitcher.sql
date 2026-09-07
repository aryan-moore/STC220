-- Query pitcher data from TM.sqlite
-- Run from command line:
--   sqlite3 /Users/aryanmoore/Documents/STC220/Data/TM.sqlite < Assignments/Prompt01/query_pitcher.sql
-- OR interactively:
--   sqlite3 /Users/aryanmoore/Documents/STC220/Data/TM.sqlite
--   .read Assignments/Prompt01/query_pitcher.sql

.headers on
.mode column

-- Replace the pitcher name below if you want a different pitcher (format in DB is "Last, First")
-- e.g. set PITCHER = 'Bryant, Luke'
-- Replace YEAR_PREFIX if your Date column stores ISO dates (YYYY-MM-DD). Keep as '2026' to filter 2026.
-- To run: sqlite3 /Users/aryanmoore/Documents/STC220/Data/TM.sqlite < Assignments/Prompt01/query_pitcher.sql

-- Configuration
-- Edit these values before running if needed
-- NOTE: Pitcher name must match exactly as stored (case-sensitive content but SQLite comparisons are case-insensitive by default)
PRAGMA temp_store = MEMORY;

-- Main filter: pitcher and year
-- Create a temporary view so multiple statements can reference the filtered set
DROP VIEW IF EXISTS filtered;
CREATE TEMP VIEW filtered AS
	SELECT *,
			(CASE WHEN AutoPitchType IS NOT NULL AND AutoPitchType <> '' AND AutoPitchType <> 'Undefined' THEN AutoPitchType ELSE TaggedPitchType END) AS pitch_type
	FROM pitches
	WHERE Pitcher = 'Bryant, Luke'
		AND ("Date" LIKE '2026%');

-- 1) Total pitches thrown in 2026 by the pitcher
SELECT 'Total Pitches (2026)' AS metric, COUNT(*) AS value FROM filtered;

-- 2) Count by pitch type
SELECT pitch_type AS PitchType, COUNT(*) AS Count
FROM filtered
GROUP BY pitch_type
ORDER BY Count DESC;

-- 3) For each pitch type: total, strikes count, balls count, zone% (strikes/total)
SELECT
	pitch_type AS PitchType,
	COUNT(*) AS Total,
	SUM(CASE WHEN COALESCE(Strikes,0) > 0 THEN 1 ELSE 0 END) AS StrikeCount,
	SUM(CASE WHEN COALESCE(Balls,0) > 0 THEN 1 ELSE 0 END) AS BallCount,
	ROUND(100.0 * SUM(CASE WHEN COALESCE(Strikes,0) > 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS ZonePercent
FROM filtered
GROUP BY pitch_type
ORDER BY Total DESC;

-- Optional: show sample rows (first 10) with useful columns
SELECT PitchUID, Date, Time, Pitcher, pitch_type, TaggedPitchType, AutoPitchType, Balls, Strikes, PitchCall, PlayResult
FROM filtered
LIMIT 10;

-- Clean up
DROP VIEW IF EXISTS filtered;

