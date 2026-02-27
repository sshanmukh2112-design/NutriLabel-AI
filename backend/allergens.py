ALLERGEN_KEYWORD_MAP = {
    "wheat": "Gluten",
    "maida": "Gluten",
    "atta": "Gluten",
    "barley": "Gluten",
    "milk": "Dairy",
    "curd": "Dairy",
    "paneer": "Dairy",
    "butter": "Dairy",
    "ghee": "Dairy",
    "peanut": "Nuts",
    "almond": "Nuts",
    "cashew": "Nuts",
    "soy": "Soy",
    "egg": "Egg",
}

ALLERGEN_ALTERNATIVES = {
    "Gluten": "Use millet or rice flour",
    "Dairy": "Use plant-based milk",
    "Nuts": "Use seeds like sunflower or pumpkin",
    "Soy": "Use lentil or chickpea alternatives",
    "Egg": "Use flaxseed or banana as binder",
}


def detect_allergens(ingredient_names: list[str]) -> dict:
    contains: list[str] = []
    seen: set[str] = set()

    for ingredient_name in ingredient_names:
        text = ingredient_name.lower()
        for keyword, allergen in ALLERGEN_KEYWORD_MAP.items():
            if keyword in text and allergen not in seen:
                seen.add(allergen)
                contains.append(allergen)

    suggested_alternatives = {
        allergen: ALLERGEN_ALTERNATIVES[allergen]
        for allergen in contains
        if allergen in ALLERGEN_ALTERNATIVES
    }

    return {
        "contains": contains,
        "suggested_alternatives": suggested_alternatives,
    }
