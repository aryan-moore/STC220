import sqlite3
from pathlib import Path

NETID = "am3125"
DB_PATH = Path(__file__).resolve().parents[2] / "Data" / "TM.sqlite"
OUTPUT_PATH = Path(__file__).resolve().parent / f"{NETID}_prompt01.pdf"


def normalize_pitch_type(pitch_type):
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


def is_in_zone(plate_loc_height, plate_loc_side):
    """Approximate MLB strike-zone box using plate coordinates."""
    if plate_loc_height is None or plate_loc_side is None:
        return False
    return abs(float(plate_loc_side)) <= 0.83 and 1.5 <= float(plate_loc_height) <= 3.5


def write_pdf(path, lines):
    """Create a very simple PDF containing the report text."""
    escaped_lines = []
    for line in lines:
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        escaped_lines.append(escaped)

    content_lines = []
    y = 760
    for line in escaped_lines:
        content_lines.append(f"BT /F1 12 Tf 72 {y} Td ({line}) Tj ET")
        y -= 18
    content = "\n".join(content_lines)

    pdf = [
        "%PDF-1.4\n",
        "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        "4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(content.encode('latin-1'))} >>\nstream\n{content}\nendstream\nendobj\n",
    ]

    pdf_start = "".join(pdf)
    xref_positions = [0]
    for block in pdf[:-1]:
        xref_positions.append(len("".join(pdf[: pdf.index(block) + 1]).encode("latin-1")))

    # The simpler xref trail below is robust for this small document.
    xref_offset = len(pdf_start.encode("latin-1"))
    xref = "xref\n0 6\n0000000000 65535 f \n"
    for pos in xref_positions[1:]:
        xref += f"{pos:010d} 00000 n \n"
    xref += f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"

    # Rebuild the PDF with the correct xref positions.
    full_pdf = pdf_start + xref
    with open(path, "wb") as f:
        f.write(full_pdf.encode("latin-1"))


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    pitcher_row = conn.execute(
        """
        SELECT Pitcher, COUNT(*) AS total_pitches
        FROM pitches
        WHERE Level = 'D1'
          AND substr(Date, 1, 4) = '2026'
        GROUP BY Pitcher
        HAVING COUNT(*) >= 500
        ORDER BY total_pitches DESC, Pitcher ASC
        LIMIT 1
        """
    ).fetchone()

    if pitcher_row is None:
        raise RuntimeError("No qualifying D1 pitcher with >= 500 pitches was found in 2026.")

    pitcher_name = pitcher_row["Pitcher"]
    total_pitches = int(pitcher_row["total_pitches"])

    pitch_rows = conn.execute(
        """
        SELECT AutoPitchType, PlateLocHeight, PlateLocSide
        FROM pitches
        WHERE Pitcher = ?
          AND substr(Date, 1, 4) = '2026'
        """,
        (pitcher_name,),
    ).fetchall()

    stats = {}
    for pitch_row in pitch_rows:
        pitch_type = normalize_pitch_type(pitch_row["AutoPitchType"])
        if pitch_type is None or pitch_type in {"Undefined", "Other"}:
            continue

        stats.setdefault(pitch_type, {"total": 0, "in_zone": 0})
        stats[pitch_type]["total"] += 1
        if is_in_zone(pitch_row["PlateLocHeight"], pitch_row["PlateLocSide"]):
            stats[pitch_type]["in_zone"] += 1

    ordered_stats = sorted(stats.items(), key=lambda item: (-item[1]["total"], item[0]))

    print(f"Selected D1 pitcher (2026): {pitcher_name}")
    print(f"Total pitches thrown: {total_pitches}")
    print(f"{'Pitch type':<16} {'Pitches':>8} {'In zone':>8} {'Zone %':>8}")

    report_lines = [
        "D1 Pitcher Zone-Percentage Report (2026)",
        f"Pitcher: {pitcher_name}",
        f"Total pitches thrown: {total_pitches}",
        "",
        "Pitch type        Pitches   In zone   Zone %",
    ]

    for pitch_type, values in ordered_stats:
        total = values["total"]
        in_zone = values["in_zone"]
        zone_pct = (in_zone / total * 100) if total else 0.0

        print(f"{pitch_type:<16} {total:>8} {in_zone:>8} {zone_pct:>7.2f}%")
        report_lines.append(f"{pitch_type:<16} {total:>8} {in_zone:>8} {zone_pct:>7.2f}%")

    output_dir = OUTPUT_PATH.parent
    output_dir.mkdir(parents=True, exist_ok=True)
    write_pdf(OUTPUT_PATH, report_lines)
    print(f"\nResults written to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
