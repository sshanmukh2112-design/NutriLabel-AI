# backend/rda.py

"""
FSSAI / ICMR-NIN based reference values
General adult reference diet (~2000 kcal).
These are approximate Indian reference values.
"""

RDA_REFERENCE = {
    "energy_kcal": 2000.0,   # kcal
    "protein_g": 50.0,       # grams
    "fat_g": 67.0,           # grams (Indian reference)
    "carbs_g": 300.0,        # approx derived from energy distribution
}

RDA_LABELS = {
    "energy_kcal": "Energy",
    "protein_g": "Protein",
    "fat_g": "Fat",
    "carbs_g": "Carbohydrates",
}


def calculate_rda_percentages(nutrition_per_100g: dict) -> dict:
    percentages = {}

    for key, rda_value in RDA_REFERENCE.items():
        value = float(nutrition_per_100g.get(key, 0.0))
        percentages[RDA_LABELS[key]] = round((value / rda_value) * 100.0, 2)

    return percentages