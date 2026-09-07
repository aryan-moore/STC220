#!/usr/bin/env python3
"""Quick helper to inspect a SQLite database (list tables, schema, preview rows, run a query).

Usage examples:
  python3 view_tm_sqlite.py --db /full/path/to/Data/TM.sqlite --list
  python3 view_tm_sqlite.py --db /full/path/to/Data/TM.sqlite --schema my_table
  python3 view_tm_sqlite.py --db /full/path/to/Data/TM.sqlite --head my_table --rows 10
  python3 view_tm_sqlite.py --db /full/path/to/Data/TM.sqlite --query "SELECT count(*) FROM my_table"
"""

import argparse
import sqlite3
import sys
from typing import List


def open_conn(path: str):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def list_tables(conn) -> List[str]:
    cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    return [r[0] for r in cur.fetchall()]


def show_schema(conn, table: str):
    cur = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?;", (table,))
    row = cur.fetchone()
    if row and row[0]:
        print(row[0])
    else:
        print(f"No schema found for table: {table}")


def print_rows(rows, max_width=40):
    if not rows:
        print("(no rows)")
        return
    cols = rows[0].keys()
    # compute widths
    widths = []
    for c in cols:
        max_val = max((len(str(r[c])) for r in rows), default=0)
        widths.append(min(max(len(c), max_val), max_width))
    header = " | ".join(c.ljust(w) for c, w in zip(cols, widths))
    sep = "-+-".join("-" * w for w in widths)
    print(header)
    print(sep)
    for r in rows:
        print(" | ".join(str(r[c])[:w].ljust(w) for c, w in zip(cols, widths)))


def head_table(conn, table: str, rows: int):
    cur = conn.execute(f"SELECT * FROM \"{table}\" LIMIT ?;", (rows,))
    print_rows(cur.fetchall())


def run_query(conn, sql: str, limit: int | None = None):
    sql_to_run = sql
    if limit and 'limit' not in sql.lower():
        sql_to_run = sql.rstrip().rstrip(';') + f' LIMIT {limit};'
    cur = conn.execute(sql_to_run)
    print_rows(cur.fetchmany(1000))


def main():
    p = argparse.ArgumentParser(description='View SQLite DB (safe, read-only previews)')
    p.add_argument('--db', required=True, help='Path to the .sqlite file')
    p.add_argument('--list', action='store_true', help='List tables')
    p.add_argument('--schema', help='Show CREATE TABLE for given table')
    p.add_argument('--head', help='Show first N rows of table (use with --rows)')
    p.add_argument('--rows', type=int, default=10, help='Number of rows for --head')
    p.add_argument('--query', help='Run a SQL query (read-only). Use quotes around the query.')
    p.add_argument('--limit', type=int, help='Append a LIMIT to the query if none exists')
    args = p.parse_args()

    try:
        conn = open_conn(args.db)
    except Exception as e:
        print(f"Failed to open DB {args.db}: {e}")
        sys.exit(2)

    try:
        if args.list:
            tables = list_tables(conn)
            if not tables:
                print("(no tables found)")
            else:
                for t in tables:
                    print(t)
            return

        if args.schema:
            show_schema(conn, args.schema)
            return

        if args.head:
            head_table(conn, args.head, args.rows)
            return

        if args.query:
            run_query(conn, args.query, args.limit)
            return

        p.print_help()
    finally:
        conn.close()


if __name__ == '__main__':
    main()
