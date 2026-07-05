from dataclasses import dataclass

@dataclass
class AttributionResult:
    product_id: int
    claim_id: int | None
    weight: float
    attributed_revenue: float
    method: str

def attribute_revenue_proportional(
    product_id: int,
    revenue: float,
    claims: list[dict],
    weights: dict[str, float] | None = None,
) -> list[AttributionResult]:
    if revenue <= 0 or not claims:
        return []
    if weights:
        total_w = sum(weights.get(str(c.get("id", i)), 1.0) for i, c in enumerate(claims))
        results = []
        for i, claim in enumerate(claims):
            w = weights.get(str(claim.get("id", i)), 1.0)
            share = w / total_w if total_w else 0
            results.append(AttributionResult(
                product_id=product_id,
                claim_id=claim.get("id"),
                weight=share,
                attributed_revenue=round(revenue * share, 2),
                method="weighted",
            ))
        return results
    share = 1.0 / len(claims)
    return [
        AttributionResult(
            product_id=product_id,
            claim_id=c.get("id"),
            weight=share,
            attributed_revenue=round(revenue * share, 2),
            method="proportional",
        )
        for c in claims
    ]
