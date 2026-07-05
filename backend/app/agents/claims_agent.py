import re
from app.core.config import settings

CLAIM_PATTERNS = [
    r"supports?\s+\w+",
    r"promotes?\s+\w+",
    r"helps?\s+\w+",
    r"boosts?\s+\w+",
    r"\d+\s*mg",
    r"clinically\s+studied",
    r"non-?gmo",
    r"gluten.?free",
]

def extract_claims_from_text(text: str) -> list[dict]:
    claims = []
    seen = set()
    for line in text.split(chr(10)):
        line = line.strip()
        if len(line) < 8 or len(line) > 300:
            continue
        for pattern in CLAIM_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                key = line.lower()[:80]
                if key not in seen:
                    seen.add(key)
                    claims.append({"claim_text": line, "claim_type": "marketing", "confidence": 0.75})
                break
    return claims[:10]

def extract_claims_from_ocr(ocr_text: str) -> list[dict]:
    claims = extract_claims_from_text(ocr_text)
    threshold = settings.ocr_confidence_threshold
    return [c for c in claims if c["confidence"] >= threshold] or claims
