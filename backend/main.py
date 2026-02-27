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


@app.post("/calculate", response_model=NutritionResponse)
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

    return NutritionResponse(
        recipe_name=result["recipe_name"],
        total_weight=result["total_weight"],
        nutrition_per_100g=result["nutrition_per_100g"],
        rda_percentages=rda_percentages,
        rda_analysis=rda_analysis,
        allergens=result["allergens"],
        compliance=compliance_result,
        allergen_info=allergen_info,
    )
