LEVEL_MESSAGES = {
    "Excess": "Exceeds recommended daily intake.",
    "High": "Provides a high daily intake contribution.",
    "Moderate": "Provides a moderate daily intake contribution.",
    "Low": "Provides limited daily intake contribution.",
    "Very Low": "Provides very limited daily intake contribution.",
}


def _to_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _classify_level(percentage: float) -> str:
    if percentage >= 100:
        return "Excess"
    if percentage >= 50:
        return "High"
    if percentage >= 20:
        return "Moderate"
    if percentage >= 10:
        return "Low"
    return "Very Low"


def analyze_rda(rda_percentages: dict) -> dict:
    analysis = {}

    for nutrient_name, percentage_value in rda_percentages.items():
        percentage = round(_to_float(percentage_value), 2)
        level = _classify_level(percentage)
        analysis[nutrient_name] = {
            "percentage": percentage,
            "level": level,
            "message": LEVEL_MESSAGES[level],
        }

    return analysis
