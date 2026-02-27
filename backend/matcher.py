from difflib import get_close_matches, SequenceMatcher
import re
import sqlite3
from backend.db import get_db_connection
from backend.translator import translate_to_english


FETCH_ALL_FOOD_NAMES_QUERY = "SELECT name FROM foods WHERE name IS NOT NULL"
FETCH_FOOD_BY_NAME_QUERY = "SELECT * FROM foods WHERE name = ? LIMIT 1"

FUZZY_CUTOFF = 0.78
MIN_INPUT_LENGTH = 3

CONTAINMENT_PENALTY_TOKENS = {"fish", "meat", "beef", "mutton", "chicken", "pork"}


def _normalize_text(value: str) -> str:
    lowered = value.lower().strip()
    without_punct = re.sub(r"[^\w\s]", " ", lowered)
    return re.sub(r"\s+", " ", without_punct).strip()


def _fetch_food_names(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute(FETCH_ALL_FOOD_NAMES_QUERY).fetchall()
    return [row["name"] for row in rows if row["name"]]


def _fetch_food_by_name(conn: sqlite3.Connection, food_name: str) -> sqlite3.Row | None:
    return conn.execute(FETCH_FOOD_BY_NAME_QUERY, (food_name,)).fetchone()


def _find_exact_match(input_name: str, food_names: list[str]) -> str | None:
    lowered_input = input_name.casefold()
    for food_name in food_names:
        if food_name.casefold() == lowered_input:
            return food_name
    return None


def _build_normalized_name_map(food_names: list[str]) -> dict[str, str]:
    normalized_map = {}
    for food_name in food_names:
        normalized_name = _normalize_text(food_name)
        if normalized_name and normalized_name not in normalized_map:
            normalized_map[normalized_name] = food_name
    return normalized_map


def _containment_rank(input_normalized: str, candidate_normalized: str):
    input_tokens = input_normalized.split()
    candidate_tokens = candidate_normalized.split()
    extra_tokens = [token for token in candidate_tokens if token not in input_tokens]
    penalty = sum(2 for token in extra_tokens if token in CONTAINMENT_PENALTY_TOKENS)
    return (penalty, abs(len(candidate_tokens) - len(input_tokens)), len(candidate_normalized))


def _find_normalized_match(input_name: str, normalized_map: dict[str, str]) -> str | None:
    normalized_input = _normalize_text(input_name)
    if not normalized_input:
        return None

    if normalized_input in normalized_map:
        return normalized_map[normalized_input]

    candidates = [
        name for name in normalized_map
        if normalized_input in name
    ]

    if not candidates:
        return None

    best = min(candidates, key=lambda x: _containment_rank(normalized_input, x))
    return normalized_map[best]


def _find_fuzzy_match(input_name: str, normalized_map: dict[str, str]) -> str | None:
    normalized_input = _normalize_text(input_name)

    if len(normalized_input) < MIN_INPUT_LENGTH:
        return None

    candidate_pool = list(normalized_map.keys())
    if not candidate_pool:
        return None

    best_match = get_close_matches(
        normalized_input,
        candidate_pool,
        n=1,
        cutoff=FUZZY_CUTOFF,
    )

    if not best_match:
        return None

    ratio = SequenceMatcher(None, normalized_input, best_match[0]).ratio()
    if ratio < FUZZY_CUTOFF:
        return None

    return normalized_map[best_match[0]]


def _match_name(input_name: str, food_names: list[str], normalized_map: dict[str, str]) -> str | None:
    return (
        _find_exact_match(input_name, food_names)
        or _find_normalized_match(input_name, normalized_map)
        or _find_fuzzy_match(input_name, normalized_map)
    )


def find_ingredient(name: str) -> sqlite3.Row | None:
    cleaned_name = (name or "").strip()
    if not cleaned_name:
        return None

    try:
        with get_db_connection() as conn:
            food_names = _fetch_food_names(conn)
            if not food_names:
                return None

            normalized_map = _build_normalized_name_map(food_names)

            # 1️⃣ Normal matching
            matched_name = _match_name(cleaned_name, food_names, normalized_map)

            # 2️⃣ Translation fallback
            if not matched_name:
                translated = translate_to_english(cleaned_name)

                if translated and translated.lower() != cleaned_name.lower():
                    print(f"Translation attempted: {cleaned_name} -> {translated}")
                    matched_name = _match_name(translated, food_names, normalized_map)

            if not matched_name:
                return None

            return _fetch_food_by_name(conn, matched_name)

    except sqlite3.Error:
        return None