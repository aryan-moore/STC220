-- Display headers and first row of pitches table
-- Run: sqlite3 /Users/aryanmoore/Documents/STC220/Data/TM.sqlite < Assignments/Prompt01/show_first_row.sql

.headers on
.mode column

.print === FIRST ROW OF DATA ===
SELECT * FROM pitches LIMIT 1;
