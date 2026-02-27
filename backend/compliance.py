COMPLIANCE_RULES = (
    {
        "nutrient": "energy_kcal",
        "threshold": 400.0,
        "warning": "High energy content (>400 kcal per 100g).",
    },
    {
        "nutrient": "fat_g",
        "threshold": 30.0,
        "warning": "High fat content (>30g per 100g).",
    },
    {
        "nutrient": "sodium_mg",
        "threshold": 600.0,
        "warning": "High sodium content (>600mg per 100g).",
    },
    {
        "nutrient": "sugar_g",
        "threshold": 22.5,
        "warning": "High sugar content (>22.5g per 100g).",
    },
)


def _to_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def check_compliance(nutrition_per_100g: dict) -> dict:
    warnings: list[str] = []

    for rule in COMPLIANCE_RULES:
        value = _to_float(nutrition_per_100g.get(rule["nutrient"], 0))
        if value > rule["threshold"]:
            warnings.append(rule["warning"])

    return {
        "status": "Review Recommended" if warnings else "Compliant",
        "warnings": warnings,
    }
