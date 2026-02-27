from pathlib import Path
import sqlite3


DB_PATH = Path(__file__).resolve().parent.parent / "database" / "nutrition.db"


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA foreign_keys = OFF;

        DROP TABLE IF EXISTS foods;

        PRAGMA foreign_keys = ON;

        CREATE TABLE foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ifct_code TEXT UNIQUE,
            name TEXT NOT NULL COLLATE NOCASE,
            energy_kcal REAL CHECK (energy_kcal IS NULL OR energy_kcal >= 0),
            protein_g REAL CHECK (protein_g IS NULL OR protein_g >= 0),
            fat_g REAL CHECK (fat_g IS NULL OR fat_g >= 0),
            carbs_g REAL CHECK (carbs_g IS NULL OR carbs_g >= 0),
            fiber_g REAL CHECK (fiber_g IS NULL OR fiber_g >= 0),
            calcium_mg REAL CHECK (calcium_mg IS NULL OR calcium_mg >= 0),
            iron_mg REAL CHECK (iron_mg IS NULL OR iron_mg >= 0)
        );

        CREATE INDEX idx_foods_name ON foods(name);
        """
    )


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        create_schema(conn)
        conn.commit()

    print(f"Schema initialized at: {DB_PATH}")


if __name__ == "__main__":
    main()