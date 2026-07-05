from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import BenefitCategory, ProductCategoryMap

async def match_product_to_categories(
    session: AsyncSession,
    product_id: int,
    text_blob: str,
    use_llm: bool = False,
) -> list[dict]:
    result = await session.execute(select(BenefitCategory))
    categories = result.scalars().all()
    text_lower = text_blob.lower()
    matches = []
    for cat in categories:
        keywords = cat.keywords or []
        score = sum(1 for kw in keywords if kw.lower() in text_lower)
        if score > 0:
            confidence = min(0.5 + score * 0.15, 0.99)
            matches.append({
                "category_id": cat.id,
                "category_name": cat.name,
                "confidence": confidence,
                "rationale": f"Matched {score} keyword(s): {[k for k in keywords if k.lower() in text_lower][:3]}",
            })
    matches.sort(key=lambda m: m["confidence"], reverse=True)
    if not matches and use_llm:
        matches.append({
            "category_id": categories[0].id if categories else 0,
            "category_name": categories[0].name if categories else "Unknown",
            "confidence": 0.3,
            "rationale": "LLM fallback - low confidence default",
        })
    return matches[:3]

async def persist_category_matches(
    session: AsyncSession,
    product_id: int,
    matches: list[dict],
    source: str = "agent",
) -> int:
    count = 0
    for m in matches:
        if m["confidence"] < 0.4:
            continue
        session.add(ProductCategoryMap(
            product_id=product_id,
            category_id=m["category_id"],
            confidence=m["confidence"],
            source=source,
            rationale=m.get("rationale"),
        ))
        count += 1
    await session.commit()
    return count
