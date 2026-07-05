from app.agents.claims_agent import extract_claims_from_text

def test_extracts_support_claim():
    text = "Supports immune health\nGluten Free\nshort"
    claims = extract_claims_from_text(text)
    assert any("immune" in c["claim_text"].lower() for c in claims)

def test_ignores_short_lines():
    claims = extract_claims_from_text("ok\nhi")
    assert len(claims) == 0
