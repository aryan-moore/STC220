"""Print the first three rows of each table in Data/MLB.sqlite."""

from pathlib import Path
import sqlite3


def print_table(columns, rows, max_width=120):
    """Show all columns in sections, keeping the same row numbers in each."""
    values = [
        ["NULL" if value is None else str(value).replace("\n", "\\n")
         for value in row]
        for row in rows
    ]
    widths = [
        max([len(column)] + [len(row[index]) for row in values])
        for index, column in enumerate(columns)
    ]
    groups = []
    group = []
    width = 8  # Space for the row-number column and borders.
    for index, column_width in enumerate(widths):
        if group and width + column_width + 3 > max_width:
            groups.append(group)
            group, width = [], 8
        group.append(index)
        width += column_width + 3
    if group:
        groups.append(group)

    for group in groups:
        print(f"\nColumns {group[0] + 1}–{group[-1] + 1} of {len(columns)}")
        section_widths = [3] + [widths[index] for index in group]
        border = "+" + "+".join("-" * (w + 2) for w in section_widths) + "+"

        def line(cells):
            return "| " + " | ".join(
                cell.ljust(w) for cell, w in zip(cells, section_widths)
            ) + " |"

        print(border)
        print(line(["Row"] + [columns[index] for index in group]))
        print(border)
        for number, row in enumerate(values, start=1):
            print(line([str(number)] + [row[index] for index in group]))
        print(border)


def main():
    database = Path(__file__).resolve().parents[1] / "Data" / "MLB.sqlite"
    connection = sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        tables = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        for table in tables:
            name = table["name"]
            quoted_name = '"' + name.replace('"', '""') + '"'
            cursor = connection.execute(f"SELECT * FROM {quoted_name} LIMIT 3")
            rows = cursor.fetchall()
            columns = [column[0] for column in cursor.description]
            print(f"\nTABLE: {name} — {len(rows)} sample rows, {len(columns)} columns")
            print_table(columns, rows)
            if not rows:
                print("(empty table)")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
