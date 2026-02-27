from pathlib import Path
import sqlite3


DB_PATH = Path(__file__).resolve().parent / "database" / "nutrition.db"

INGREDIENTS = [
    (
        "whole wheat flour",
        340.0,
        13.2,
        72.0,
        2.5,
        0.4,
        2.0,
        34.0,
        3.9,
        10.7,
        0.4,
        0.0,
        "gluten",
    ),
    (
        "refined wheat flour",
        364.0,
        10.3,
        76.3,
        1.0,
        0.3,
        2.0,
        15.0,
        1.2,
        2.7,
        0.2,
        0.0,
        "gluten",
    ),
    (
        "rice (white, raw)",
        365.0,
        7.1,
        80.0,
        0.7,
        0.1,
        1.0,
        10.0,
        0.8,
        1.3,
        0.2,
        0.0,
        "",
    ),
    (
        "toor dal",
        343.0,
        22.3,
        62.8,
        1.7,
        3.0,
        17.0,
        73.0,
        2.7,
        15.0,
        0.3,
        0.0,
        "legume",
    ),
    (
        "chickpea flour (besan)",
        387.0,
        22.0,
        58.0,
        6.7,
        10.8,
        64.0,
        45.0,
        4.9,
        10.8,
        0.7,
        0.0,
        "legume",
    ),
    (
        "paneer",
        296.0,
        18.3,
        1.2,
        22.0,
        0.5,
        22.0,
        208.0,
        0.2,
        0.0,
        14.0,
        0.6,
        "milk",
    ),
    (
        "ghee",
        900.0,
        0.0,
        0.0,
        100.0,
        0.0,
        2.0,
        0.0,
        0.0,
        0.0,
        62.0,
        4.0,
        "milk",
    ),
    (
        "oil",
        884.0,
        0.0,
        0.0,
        100.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        14.0,
        0.0,
        "",
    ),
    (
        "jaggery",
        383.0,
        0.4,
        98.0,
        0.1,
        97.0,
        38.0,
        80.0,
        11.0,
        0.0,
        0.0,
        0.0,
        "",
    ),
    (
        "milk (whole)",
        61.0,
        3.2,
        4.8,
        3.3,
        5.0,
        43.0,
        113.0,
        0.03,
        0.0,
        2.1,
        0.1,
        "milk",
    ),
    (
        "spinach",
        23.0,
        2.9,
        3.6,
        0.4,
        0.4,
        79.0,
        99.0,
        2.7,
        2.2,
        0.1,
        0.0,
        "",
    ),
    (
        "peanuts (raw)",
        567.0,
        25.8,
        16.1,
        49.2,
        4.7,
        18.0,
        92.0,
        4.6,
        8.5,
        6.8,
        0.0,
        "peanut",
    ),
]

ALIASES = {
    "atta": "whole wheat flour",
    "maida": "refined wheat flour",
    "tel": "oil",
}


def create_schema(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            energy_kcal REAL NOT NULL,
            protein REAL NOT NULL,
            carbs REAL NOT NULL,
            fat REAL NOT NULL,
            sugar REAL NOT NULL,
            sodium REAL NOT NULL,
            calcium REAL,
            iron REAL,
            fiber REAL,
            saturated_fat REAL,
            trans_fat REAL,
            allergen_tags TEXT
        );

        CREATE TABLE IF NOT EXISTS ingredient_aliases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alias TEXT UNIQUE NOT NULL,
            ingredient_id INTEGER NOT NULL,
            FOREIGN KEY (ingredient_id) REFERENCES ingredients(id)
        );
        """
    )


def seed_ingredients(conn: sqlite3.Connection) -> None:
    conn.executemany(
        """
        INSERT INTO ingredients (
            name,
            energy_kcal,
            protein,
            carbs,
            fat,
            sugar,
            sodium,
            calcium,
            iron,
            fiber,
            saturated_fat,
            trans_fat,
            allergen_tags
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(name) DO UPDATE SET
            energy_kcal = excluded.energy_kcal,
            protein = excluded.protein,
            carbs = excluded.carbs,
            fat = excluded.fat,
            sugar = excluded.sugar,
            sodium = excluded.sodium,
            calcium = excluded.calcium,
            iron = excluded.iron,
            fiber = excluded.fiber,
            saturated_fat = excluded.saturated_fat,
            trans_fat = excluded.trans_fat,
            allergen_tags = excluded.allergen_tags
        """,
        INGREDIENTS,
    )


def seed_aliases(conn: sqlite3.Connection) -> None:
    ingredient_ids = {
        name: ingredient_id
        for ingredient_id, name in conn.execute("SELECT id, name FROM ingredients")
    }

    alias_rows = []
    for alias, ingredient_name in ALIASES.items():
        ingredient_id = ingredient_ids.get(ingredient_name)
        if ingredient_id is None:
            raise ValueError(
                f"Alias target '{ingredient_name}' not found in ingredients table."
            )
        alias_rows.append((alias, ingredient_id))

    conn.executemany(
        """
        INSERT INTO ingredient_aliases (alias, ingredient_id)
        VALUES (?, ?)
        ON CONFLICT(alias) DO UPDATE SET ingredient_id = excluded.ingredient_id
        """,
        alias_rows,
    )


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        create_schema(conn)
        seed_ingredients(conn)
        seed_aliases(conn)
        conn.commit()

    print(f"Database initialized at: {DB_PATH}")


if __name__ == "__main__":
    main()
