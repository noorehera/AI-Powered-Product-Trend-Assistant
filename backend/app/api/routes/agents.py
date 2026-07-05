from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.entities import Product, ExtractedClaim, HeroIngredient, RevenueAttribution
from app.agents.claims_agent import extract_claims_from_text
from app.agents.ingredient_agent import extract_hero_ingredients
from app.agents.revenue_agent import attribute_revenue_proportional
from app.agents.matching_agent import match_product_to_categories, persist_category_matches

router = APIRouter(prefix="/agents", tags=["agents"])

@router.post("/extract/{product_id}")
async def extract_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found")
    text_blob = f"{product.name} {product.brand or ''}"
    claims_data = extract_claims_from_text(text_blob)
    for c in claims_data:
        db.add(ExtractedClaim(product_id=product_id, **c, agent_version="v1"))
    ingredients_data = extract_hero_ingredients(text_blob)
    for ing in ingredients_data:
        db.add(HeroIngredient(product_id=product_id, **ing))
    await db.commit()
    return {"product_id": product_id, "claims": len(claims_data), "ingredients": len(ingredients_data)}

@router.post("/attribute-revenue")
async def attribute_revenue(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.revenue.isnot(None)))
    products = result.scalars().all()
    total_attr = 0
    for product in products:
        claims_r = await db.execute(select(ExtractedClaim).where(ExtractedClaim.product_id == product.id))
        claims = [{"id": c.id, "claim_text": c.claim_text} for c in claims_r.scalars().all()]
        if not claims or not product.revenue:
            continue
        attrs = attribute_revenue_proportional(product.id, product.revenue, claims)
        for a in attrs:
            db.add(RevenueAttribution(
                product_id=a.product_id, claim_id=a.claim_id,
                weight=a.weight, attributed_revenue=a.attributed_revenue, method=a.method,
            ))
            total_attr += 1
    await db.commit()
    return {"attributions_created": total_attr}

@router.post("/match-categories")
async def match_categories(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product))
    products = result.scalars().all()
    matched = 0
    for product in products:
        claims_r = await db.execute(select(ExtractedClaim).where(ExtractedClaim.product_id == product.id))
        claims_text = " ".join(c.claim_text for c in claims_r.scalars().all())
        text_blob = f"{product.name} {product.brand or ''} {claims_text}"
        matches = await match_product_to_categories(db, product.id, text_blob)
        matched += await persist_category_matches(db, product.id, matches)
    return {"mappings_created": matched}
