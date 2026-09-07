-- TM SQLite inspection helper - Print headers for ALL tables
-- Run this file interactively with sqlite3:
--   sqlite3 Data/TM.sqlite
--   .read Assignments/Prompt01/tm_inspect_queries.sql

.headers on
.mode column

-- Print all table names
.print === ALL TABLES ===
SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;

-- Print headers for each table
.print === HEADERS FOR file_metadata ===
PRAGMA table_info('file_metadata');

.print === HEADERS FOR pitches ===
PRAGMA table_info('pitches');

.print === HEADERS FOR player_positioning ===
PRAGMA table_info('player_positioning');

.print === HEADERS FOR pp_file_metadata ===
PRAGMA table_info('pp_file_metadata');
