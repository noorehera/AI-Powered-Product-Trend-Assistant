from app.agents.ingredient_agent import extract_hero_ingredients

def test_extracts_magnesium_dosage():
    text = "Magnesium Glycinate 200 mg per serving"
    ings = extract_hero_ingredients(text)
    assert len(ings) >= 1
    assert "magnesium" in ings[0]["ingredient_name"].lower()
