import sqlite3
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

NETID = "am3125"

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "Data"
    / "TM.sqlite"
)

OUTPUT_PATH = BASE_DIR / f"{NETID}_prompt01.pdf"

SQL_TEMPLATE_PATH = BASE_DIR / "query_pitcher_details.sql"


# Strike-zone dimensions in feet
ZONE_BOTTOM = 1.5
ZONE_TOP = 3.5
ZONE_LEFT = -0.708
ZONE_RIGHT = 0.708


# ============================================================
# DATA CLEANING
# ============================================================

def normalize_pitch_type(pitch_type):
    """
    Standardize AutoPitchType values so equivalent pitch names
    are grouped consistently.
    """

    if pitch_type is None:
        return None

    raw = str(pitch_type).strip()

    if not raw:
        return None

    mapping = {
        "Four-Seam": "Four-Seam",
        "FourSeamFastBall": "Four-Seam",

        "Fastball": "Fastball",
        "FastBall": "Fastball",

        "TwoSeamFastBall": "Two-Seam",

        "Sinker": "Sinker",
        "Slider": "Slider",

        "Changeup": "Changeup",
        "ChangeUp": "Changeup",

        "Curveball": "Curveball",
        "Cutter": "Cutter",
        "Splitter": "Splitter",
        "Sweeper": "Sweeper",
        "Knuckleball": "Knuckleball",

        "Other": "Other",
        "Undefined": "Undefined",
    }

    return mapping.get(raw, raw)


# ============================================================
# PDF HELPERS
# ============================================================

def escape_pdf_text(value):
    """
    Escape characters with special meaning inside a PDF string.
    """

    text = str(value)

    return (
        text
        .replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def write_pdf(
    path,
    pitcher_name,
    total_pitches,
    auto_rows,
    tt_rows,
):
    """
    Create a one-page PDF report containing:
        1. Pitcher information
        2. AutoPitchType table
        3. TT_Class table
        4. Methodology
    """

    text_ops = []
    draw_ops = []

    PAGE_WIDTH = 612
    PAGE_HEIGHT = 792

    # --------------------------------------------------------
    # BASIC DRAWING FUNCTIONS
    # --------------------------------------------------------

    def add_text(
        x,
        y,
        text,
        size=10,
        bold=False,
    ):
        font = "/F2" if bold else "/F1"

        text_ops.append(
            f"BT "
            f"{font} {size} Tf "
            f"1 0 0 1 {x:.2f} {y:.2f} Tm "
            f"({escape_pdf_text(text)}) Tj "
            f"ET"
        )

    def estimate_text_width(text, size):
        """
        Approximate Helvetica text width.

        This is sufficient for centering the numeric table cells
        without requiring an external PDF library.
        """

        return len(str(text)) * size * 0.50

    def add_centered_text(
        left,
        right,
        y,
        text,
        size=10,
        bold=False,
    ):
        text = str(text)

        text_width = estimate_text_width(
            text,
            size,
        )

        cell_center = (left + right) / 2

        x = cell_center - (text_width / 2)

        add_text(
            x,
            y,
            text,
            size,
            bold,
        )

    def add_line(
        x1,
        y1,
        x2,
        y2,
    ):
        draw_ops.append(
            f"{x1:.2f} {y1:.2f} m "
            f"{x2:.2f} {y2:.2f} l S"
        )

    def add_rectangle(
        x,
        y,
        width,
        height,
    ):
        draw_ops.append(
            f"{x:.2f} {y:.2f} "
            f"{width:.2f} {height:.2f} re S"
        )

    # --------------------------------------------------------
    # TABLE FUNCTION
    # --------------------------------------------------------

    def add_table(
        title,
        first_column_header,
        rows,
        x,
        title_y,
        column_widths,
        row_height,
    ):
        """
        Draw a table from top to bottom.

        Returns the y coordinate of the bottom of the table.
        """

        headers = [
            first_column_header,
            "Pitches",
            "In Zone",
            "Zone %",
        ]

        # Table title
        add_text(
            x,
            title_y,
            title,
            11,
            bold=True,
        )

        # Keep title close to table
        table_top = title_y - 13

        table_width = sum(column_widths)

        # Header + data rows
        number_of_rows = len(rows) + 1

        table_height = (
            number_of_rows
            * row_height
        )

        table_bottom = (
            table_top
            - table_height
        )

        # ----------------------------------------------------
        # COLUMN EDGES
        # ----------------------------------------------------

        column_edges = [x]

        current_x = x

        for width in column_widths:
            current_x += width
            column_edges.append(current_x)

        # ----------------------------------------------------
        # OUTER BORDER
        # ----------------------------------------------------

        add_rectangle(
            x,
            table_bottom,
            table_width,
            table_height,
        )

        # ----------------------------------------------------
        # VERTICAL LINES
        # ----------------------------------------------------

        for edge in column_edges[1:-1]:
            add_line(
                edge,
                table_bottom,
                edge,
                table_top,
            )

        # ----------------------------------------------------
        # HORIZONTAL LINES
        # ----------------------------------------------------

        for row_number in range(
            1,
            number_of_rows
        ):
            line_y = (
                table_top
                - row_number * row_height
            )

            add_line(
                x,
                line_y,
                x + table_width,
                line_y,
            )

        # ----------------------------------------------------
        # HEADER TEXT
        # ----------------------------------------------------

        header_baseline = (
            table_top
            - row_height
            + ((row_height - 10) / 2)
            + 2
        )

        # First column left aligned
        add_text(
            column_edges[0] + 7,
            header_baseline,
            headers[0],
            9,
            bold=True,
        )

        # Remaining headers centered
        for index in range(1, 4):
            add_centered_text(
                column_edges[index],
                column_edges[index + 1],
                header_baseline,
                headers[index],
                9,
                bold=True,
            )

        # ----------------------------------------------------
        # DATA ROWS
        # ----------------------------------------------------

        for row_index, row in enumerate(rows):

            label, total, in_zone, zone_pct = row

            row_top = (
                table_top
                - (row_index + 1)
                * row_height
            )

            baseline = (
                row_top
                - row_height
                + ((row_height - 9) / 2)
                + 2
            )

            # First column
            add_text(
                column_edges[0] + 7,
                baseline,
                label,
                9,
            )

            # Pitches
            add_centered_text(
                column_edges[1],
                column_edges[2],
                baseline,
                total,
                9,
            )

            # In Zone
            add_centered_text(
                column_edges[2],
                column_edges[3],
                baseline,
                in_zone,
                9,
            )

            # Zone %
            add_centered_text(
                column_edges[3],
                column_edges[4],
                baseline,
                f"{zone_pct:.2f}%",
                9,
            )

        return table_bottom

    # ========================================================
    # PAGE HEADER
    # ========================================================

    add_text(
        55,
        755,
        "Aryan Moore",
        16,
        bold=True,
    )

    add_text(
        55,
        730,
        "D1 Pitcher Zone-Percentage Report (2026)",
        14,
        bold=True,
    )

    add_text(
        55,
        701,
        f"Pitcher: {pitcher_name}",
        10,
        bold=True,
    )

    add_text(
        55,
        684,
        f"Total pitches thrown in 2026: {total_pitches:,}",
        10,
    )

    # ========================================================
    # TABLE DIMENSIONS
    # ========================================================

    column_widths = [
        200,  # Pitch Type / TT_Class
        90,   # Pitches
        90,   # In Zone
        120,  # Zone %
    ]

    # Number of table rows, including each table's header.
    total_table_rows = (
        len(auto_rows)
        + len(tt_rows)
        + 2
    )

    # Aim for compact 21-point rows.
    row_height = 21

    # If there are unusually many pitch classifications,
    # reduce row height so everything still fits.
    if total_table_rows > 18:
        row_height = 19

    if total_table_rows > 22:
        row_height = 17

    if total_table_rows > 26:
        row_height = 15

    # ========================================================
    # AUTO PITCH TYPE TABLE
    # ========================================================

    auto_bottom = add_table(
        title="AutoPitchType Summary",
        first_column_header="Pitch Type",
        rows=auto_rows,
        x=55,
        title_y=650,
        column_widths=column_widths,
        row_height=row_height,
    )

    # ========================================================
    # TT CLASS TABLE
    # ========================================================

    # Small gap between tables.
    tt_title_y = auto_bottom - 17

    tt_bottom = add_table(
        title="TT_Class Summary",
        first_column_header="TT_Class",
        rows=tt_rows,
        x=55,
        title_y=tt_title_y,
        column_widths=column_widths,
        row_height=row_height,
    )

    # ========================================================
    # METHODOLOGY
    # ========================================================

    methodology_y = tt_bottom - 22

    add_text(
        55,
        methodology_y,
        "Methodology",
        10,
        bold=True,
    )

    add_text(
            55,
            methodology_y - 15,
            "I made the following two choices after talking with Prof. Maloof and Trevor, which I believe are reasonable and defensible:",
            9,
        )

    add_text(
        55,
        methodology_y - 29,
        "1. AutoPitchType was used to classify individual pitch types on a more granular level, while TT_Class was used to classify",
        9,
    )

    add_text(
        55,
        methodology_y - 43,
        "pitches into broader categories. This approach allows for a more comprehensive understanding of the pitcher's performance.",
        9,
    )

    add_text(
        55,
        methodology_y - 71,
        "2. A fixed strike zone from 1.5 to 3.5 feet vertically and -0.708 to 0.708 feet horizontally (horizontal plate dimension) was used to",
        9,
    )

    add_text(
        55,
        methodology_y - 85,
        "calculate zone percentage, and while not completely accurate for every batter, it provides a reasonable approximation.",
        9,
    )

    # ========================================================
    # BUILD PDF CONTENT
    # ========================================================

    # Black lines and thin table borders.
    draw_ops.insert(
        0,
        "0.5 w",
    )

    draw_ops.insert(
        0,
        "0 0 0 RG",
    )

    content = "\n".join(
        draw_ops + text_ops
    ).encode(
        "latin-1",
        errors="replace",
    )

    # ========================================================
    # RAW PDF OBJECTS
    # ========================================================

    objects = [
        # 1: Catalog
        b"<< /Type /Catalog /Pages 2 0 R >>",

        # 2: Pages
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",

        # 3: Page
        (
            b"<< "
            b"/Type /Page "
            b"/Parent 2 0 R "
            b"/MediaBox [0 0 612 792] "
            b"/Resources << "
            b"/Font << "
            b"/F1 4 0 R "
            b"/F2 5 0 R "
            b">> "
            b">> "
            b"/Contents 6 0 R "
            b">>"
        ),

        # 4: Regular Helvetica
        (
            b"<< "
            b"/Type /Font "
            b"/Subtype /Type1 "
            b"/BaseFont /Helvetica "
            b">>"
        ),

        # 5: Bold Helvetica
        (
            b"<< "
            b"/Type /Font "
            b"/Subtype /Type1 "
            b"/BaseFont /Helvetica-Bold "
            b">>"
        ),

        # 6: Page content
        (
            f"<< /Length {len(content)} >>\n"
            f"stream\n"
            f"{content.decode('latin-1')}\n"
            f"endstream"
        ).encode(
            "latin-1"
        ),
    ]

    # ========================================================
    # WRITE PDF FILE
    # ========================================================

    pdf = bytearray(
        b"%PDF-1.4\n"
    )

    offsets = [0]

    for object_number, obj in enumerate(
        objects,
        start=1,
    ):
        offsets.append(
            len(pdf)
        )

        pdf.extend(
            f"{object_number} 0 obj\n".encode(
                "latin-1"
            )
        )

        pdf.extend(obj)

        pdf.extend(
            b"\nendobj\n"
        )

    xref_offset = len(pdf)

    pdf.extend(
        f"xref\n0 {len(offsets)}\n".encode(
            "latin-1"
        )
    )

    pdf.extend(
        b"0000000000 65535 f \n"
    )

    for offset in offsets[1:]:
        pdf.extend(
            f"{offset:010d} 00000 n \n".encode(
                "latin-1"
            )
        )

    pdf.extend(
        (
            f"trailer\n"
            f"<< /Size {len(offsets)} "
            f"/Root 1 0 R >>\n"
            f"startxref\n"
            f"{xref_offset}\n"
            f"%%EOF\n"
        ).encode(
            "latin-1"
        )
    )

    with open(
        path,
        "wb",
    ) as handle:
        handle.write(pdf)


# ============================================================
# DATABASE QUERIES
# ============================================================

def select_pitcher(conn):
    """
    Select the D1 pitcher with the greatest number of pitches
    thrown in 2026, excluding Luke Bryant, provided the pitcher
    threw at least 500 pitches.
    """

    row = conn.execute(
        """
        SELECT
            Pitcher,
            COUNT(*) AS total_pitches

        FROM pitches

        WHERE Level = 'D1'
          AND substr(Date, 1, 4) = '2026'
          AND Pitcher <> 'Bryant, Luke'

        GROUP BY Pitcher

        HAVING COUNT(*) >= 500

        ORDER BY
            total_pitches DESC,
            Pitcher ASC

        LIMIT 1
        """
    ).fetchone()

    if row is None:
        raise RuntimeError(
            "No D1 pitcher with at least 500 pitches "
            "in 2026 was found."
        )

    return (
        row["Pitcher"],
        int(row["total_pitches"]),
    )


def load_query_template():
    """
    Load query_pitcher_details.sql.

    Lines beginning with a period are SQLite command-line
    commands rather than SQL, so they are removed.
    """

    if not SQL_TEMPLATE_PATH.exists():
        raise FileNotFoundError(
            f"Missing SQL template: "
            f"{SQL_TEMPLATE_PATH}"
        )

    raw_sql = SQL_TEMPLATE_PATH.read_text(
        encoding="utf-8"
    )

    cleaned_lines = []

    for line in raw_sql.splitlines():

        stripped = line.strip()

        if stripped.startswith("."):
            continue

        cleaned_lines.append(line)

    return "\n".join(
        cleaned_lines
    )


def summarize_pitch_types(
    conn,
    pitcher_name,
):
    """
    Use query_pitcher_details.sql to calculate zone percentage
    by AutoPitchType.
    """

    sql = load_query_template()

    rows = conn.execute(
        sql,
        {
            "pitcher_name": pitcher_name,
            "level": "D1",
            "date_prefix": "2026%",
        },
    ).fetchall()

    stats = []

    for row in rows:

        pitch_type = normalize_pitch_type(
            row["AutoPitchType"]
        )

        if pitch_type is None:
            continue

        if pitch_type in {
            "Undefined",
            "Other",
        }:
            continue

        total = int(
            row["total_thrown"]
        )

        in_zone = int(
            row["in_zone"]
        )

        if row["zone_pct"] is None:
            zone_pct = 0.0
        else:
            zone_pct = float(
                row["zone_pct"]
            )

        stats.append(
            (
                pitch_type,
                total,
                in_zone,
                zone_pct,
            )
        )

    return stats


def summarize_pitch_classes(
    conn,
    pitcher_name,
):
    """
    Calculate zone percentage by TT_Class.
    """

    rows = conn.execute(
        """
        SELECT
            TT_Class,

            COUNT(*) AS total_thrown,

            SUM(
                CASE
                    WHEN PlateLocHeight
                         BETWEEN 1.5 AND 3.5

                     AND PlateLocSide
                         BETWEEN -0.708 AND 0.708

                    THEN 1

                    ELSE 0
                END
            ) AS in_zone

        FROM pitches

        WHERE Pitcher = ?
          AND Level = 'D1'
          AND substr(Date, 1, 4) = '2026'
          AND TT_Class IS NOT NULL
          AND TRIM(TT_Class) <> ''

        GROUP BY TT_Class

        ORDER BY
            total_thrown DESC,
            TT_Class ASC
        """,
        (
            pitcher_name,
        ),
    ).fetchall()

    stats = []

    for row in rows:

        tt_class = str(
            row["TT_Class"]
        ).strip()

        total = int(
            row["total_thrown"]
        )

        in_zone = int(
            row["in_zone"] or 0
        )

        if total > 0:
            zone_pct = (
                in_zone
                / total
                * 100.0
            )
        else:
            zone_pct = 0.0

        stats.append(
            (
                tt_class,
                total,
                in_zone,
                zone_pct,
            )
        )

    return stats


# ============================================================
# CONSOLE OUTPUT
# ============================================================

def print_table(
    title,
    first_column_header,
    rows,
):
    """
    Print a readable version of a table to the terminal.
    """

    print()
    print(title)

    print(
        f"{first_column_header:<22}"
        f"{'Pitches':>10}"
        f"{'In Zone':>10}"
        f"{'Zone %':>12}"
    )

    print(
        "-" * 54
    )

    for (
        label,
        total,
        in_zone,
        zone_pct,
    ) in rows:

        print(
            f"{label:<22}"
            f"{total:>10}"
            f"{in_zone:>10}"
            f"{zone_pct:>11.2f}%"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # Verify database
    # --------------------------------------------------------

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: "
            f"{DB_PATH}"
        )

    # --------------------------------------------------------
    # Connect
    # --------------------------------------------------------

    conn = sqlite3.connect(
        DB_PATH
    )

    conn.row_factory = sqlite3.Row

    try:

        # ----------------------------------------------------
        # Select pitcher
        # ----------------------------------------------------

        (
            pitcher_name,
            total_pitches,
        ) = select_pitcher(
            conn
        )

        # ----------------------------------------------------
        # Generate summaries
        # ----------------------------------------------------

        auto_rows = summarize_pitch_types(
            conn,
            pitcher_name,
        )

        tt_rows = summarize_pitch_classes(
            conn,
            pitcher_name,
        )

        # ----------------------------------------------------
        # Terminal output
        # ----------------------------------------------------

        print(
            f"Selected D1 pitcher: "
            f"{pitcher_name}"
        )

        print(
            f"Total pitches thrown in 2026: "
            f"{total_pitches}"
        )

        print_table(
            "AutoPitchType Summary",
            "Pitch Type",
            auto_rows,
        )

        print_table(
            "TT_Class Summary",
            "TT_Class",
            tt_rows,
        )

        # ----------------------------------------------------
        # Create output directory if necessary
        # ----------------------------------------------------

        OUTPUT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # ----------------------------------------------------
        # Generate PDF
        # ----------------------------------------------------

        write_pdf(
            OUTPUT_PATH,
            pitcher_name,
            total_pitches,
            auto_rows,
            tt_rows,
        )

        print()
        print(
            f"PDF written to: "
            f"{OUTPUT_PATH}"
        )

    finally:

        conn.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()