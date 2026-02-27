from pathlib import Path
import csv
import sqlite3
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "ifct" / "index.csv"
DB_PATH = PROJECT_ROOT / "database" / "nutrition.db"


KJ_TO_KCAL = 1 / 4.184  # Energy conversion factor


def clean_text(value):
    return (value or "").strip()


def clean_number(value):
    try:
        return float(value) if value else 0.0
    except ValueError:
        return 0.0


def load_ifct_rows():
    rows = []

    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = [
            "code",
            "name",
            "enerc",       # Energy (kJ in IFCT)
            "protcnt",
            "fatce",
            "choavldf",
            "fibtg",
            "ca",
            "fe",
        ]

        for col in required_columns:
            if col not in reader.fieldnames:
                raise ValueError(f"Missing required column in CSV: {col}")

        for record in reader:
            name = clean_text(record.get("name"))
            if not name:
                continue

            energy_kj = clean_number(record.get("enerc"))
            energy_kcal = round(energy_kj * KJ_TO_KCAL, 2)

            rows.append(
                (
                    clean_text(record.get("code")),
                    name,
                    energy_kcal,
                    clean_number(record.get("protcnt")),
                    clean_number(record.get("fatce")),
                    clean_number(record.get("choavldf")),
                    clean_number(record.get("fibtg")),
                    clean_number(record.get("ca")),
                    clean_number(record.get("fe")),
                )
            )

    return rows


def insert_rows(rows):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        cursor.executemany(
            """
            INSERT INTO foods (
                ifct_code,
                name,
                energy_kcal,
                protein_g,
                fat_g,
                carbs_g,
                fiber_g,
                calcium_mg,
                iron_mg
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(ifct_code) DO UPDATE SET
                name = excluded.name,
                energy_kcal = excluded.energy_kcal,
                protein_g = excluded.protein_g,
                fat_g = excluded.fat_g,
                carbs_g = excluded.carbs_g,
                fiber_g = excluded.fiber_g,
                calcium_mg = excluded.calcium_mg,
                iron_mg = excluded.iron_mg
            """,
            rows,
        )

        conn.commit()


def main():
    try:
        if not CSV_PATH.exists():
            raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

        rows = load_ifct_rows()
        insert_rows(rows)

        print(f"Imported {len(rows)} foods from IFCT (Energy converted to kcal).")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()