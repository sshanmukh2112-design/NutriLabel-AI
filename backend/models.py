from pydantic import BaseModel, Field


class IngredientInput(BaseModel):
    name: str
    quantity: float = Field(gt=0)


class RecipeInput(BaseModel):
    recipe_name: str
    ingredients: list[IngredientInput]


class ComplianceResult(BaseModel):
    status: str = "Compliant"
    warnings: list[str] = Field(default_factory=list)


class AllergenInfo(BaseModel):
    contains: list[str] = Field(default_factory=list)
    suggested_alternatives: dict[str, str] = Field(default_factory=dict)


class NutritionResponse(BaseModel):
    recipe_name: str
    total_weight: float
    nutrition_per_100g: dict
    rda_percentages: dict
    rda_analysis: dict = Field(default_factory=dict)
    allergens: list[str]
    compliance: ComplianceResult = Field(default_factory=ComplianceResult)
    allergen_info: AllergenInfo = Field(default_factory=AllergenInfo)
