from backend.matcher import find_ingredient
from backend.models import RecipeInput


NUTRIENT_FIELDS = [
    "energy_kcal",
    "protein_g",
    "carbs_g",
    "fat_g",
    "fiber_g",
    "calcium_mg",
    "iron_mg",
]


def _compute_energy_if_missing(protein: float, carbs: float, fat: float, energy: float) -> float:
    """
    If energy is 0 or missing, compute it using:
    Energy (kcal) = (protein × 4) + (carbs × 4) + (fat × 9)
    """
    if energy and energy > 0:
        return energy

    return (protein * 4.0) + (carbs * 4.0) + (fat * 9.0)


def calculate_recipe(recipe: RecipeInput) -> dict:
    if not recipe.ingredients:
        raise ValueError("Recipe must include at least one ingredient.")

    totals = {field: 0.0 for field in NUTRIENT_FIELDS}
    total_weight = 0.0
    missing_ingredients = []

    for item in recipe.ingredients:
        ingredient = find_ingredient(item.name)

        if ingredient is None:
            missing_ingredients.append(item.name)
            continue

        factor = item.quantity / 100.0
        total_weight += item.quantity

        protein = float(ingredient["protein_g"] or 0.0)
        carbs = float(ingredient["carbs_g"] or 0.0)
        fat = float(ingredient["fat_g"] or 0.0)
        energy = float(ingredient["energy_kcal"] or 0.0)

        # Fix IFCT missing energy issue
        corrected_energy = _compute_energy_if_missing(protein, carbs, fat, energy)

        totals["energy_kcal"] += corrected_energy * factor
        totals["protein_g"] += protein * factor
        totals["carbs_g"] += carbs * factor
        totals["fat_g"] += fat * factor
        totals["fiber_g"] += float(ingredient["fiber_g"] or 0.0) * factor
        totals["calcium_mg"] += float(ingredient["calcium_mg"] or 0.0) * factor
        totals["iron_mg"] += float(ingredient["iron_mg"] or 0.0) * factor

    if missing_ingredients:
        raise ValueError(f"Ingredient(s) not found: {', '.join(missing_ingredients)}")

    if total_weight <= 0:
        raise ValueError("Total recipe weight must be greater than zero.")

    nutrition_per_100g = {
        field: round((totals[field] / total_weight) * 100.0, 2)
        for field in NUTRIENT_FIELDS
    }

    return {
        "recipe_name": recipe.recipe_name,
        "total_weight": round(total_weight, 2),
        "nutrition_per_100g": nutrition_per_100g,
        "allergens": []
    }