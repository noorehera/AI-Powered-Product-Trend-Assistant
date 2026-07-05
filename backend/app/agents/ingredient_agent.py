import re

DOSAGE_RE = re.compile(
    r"([A-Za-z][A-Za-z0-9\s\-\(\)]+?)\s+(\d+(?:\.\d+)?\s*(?:mg|mcg|g|IU|CFU|billion)?)",
    re.IGNORECASE,
)

def extract_hero_ingredients(text: str, max_rank: int = 3) -> list[dict]:
    ingredients = []
    seen = set()
    for match in DOSAGE_RE.finditer(text):
        name = match.group(1).strip()
        dosage = match.group(2).strip()
        key = name.lower()
        if key in seen or len(name) < 3:
            continue
        seen.add(key)
        ingredients.append({
            "ingredient_name": name,
            "dosage": dosage,
            "rank": len(ingredients) + 1,
            "confidence": 0.8,
        })
        if len(ingredients) >= max_rank:
            break
    if not ingredients:
        for word in ["Vitamin D", "Probiotic", "Magnesium", "Zinc", "Collagen", "Omega-3"]:
            if word.lower() in text.lower():
                ingredients.append({
                    "ingredient_name": word,
                    "dosage": None,
                    "rank": len(ingredients) + 1,
                    "confidence": 0.65,
                })
                if len(ingredients) >= max_rank:
                    break
    return ingredients
