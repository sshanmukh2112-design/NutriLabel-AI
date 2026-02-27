from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.allergens import detect_allergens
from backend.calculator import calculate_recipe
from backend.compliance import check_compliance
from backend.models import NutritionResponse, RecipeInput
from backend.rda import calculate_rda_percentages
from backend.rda_analysis import analyze_rda


app = FastAPI(title="NutriLabel AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _compute_per_serving(
    nutrition_per_100g: dict,
    total_weight: float,
    servings: int | None,
    serving_size_g: float | None,
) -> dict | None:
    if total_weight <= 0:
        return None

    if servings:
        factor = 1.0 / float(servings)
    elif serving_size_g:
        factor = float(serving_size_g) / float(total_weight)
    else:
        return None

    total_nutrition = {
        key: (float(value) * float(total_weight) / 100.0)
        for key, value in nutrition_per_100g.items()
    }

    return {key: round(value * factor, 2) for key, value in total_nutrition.items()}


@app.post("/calculate", response_model=NutritionResponse, response_model_exclude_none=True)
def calculate(recipe: RecipeInput) -> NutritionResponse:
    try:
        result = calculate_recipe(recipe)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    rda_percentages = calculate_rda_percentages(result["nutrition_per_100g"])
    rda_analysis = analyze_rda(rda_percentages)
    compliance_result = check_compliance(result["nutrition_per_100g"])
    ingredient_names = [item.name for item in recipe.ingredients]
    allergen_info = detect_allergens(ingredient_names)
    per_serving = _compute_per_serving(
        result["nutrition_per_100g"],
        result["total_weight"],
        recipe.servings,
        recipe.serving_size_g,
    )

    return NutritionResponse(
        recipe_name=result["recipe_name"],
        total_weight=result["total_weight"],
        nutrition_per_100g=result["nutrition_per_100g"],
        per_serving=per_serving,
        rda_percentages=rda_percentages,
        rda_analysis=rda_analysis,
        allergens=result["allergens"],
        compliance=compliance_result,
        allergen_info=allergen_info,
    )
