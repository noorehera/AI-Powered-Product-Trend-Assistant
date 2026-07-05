from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.database import get_db
from app.models.entities import Product, ExtractedClaim, ProductCategoryMap
from app.schemas.common import HealthResponse, CompletenessResponse

router = APIRouter(tags=["health"])

from app.services.dsld_client import DSLDClient

@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok", environment=settings.app_env)

@router.get("/health/completeness", response_model=CompletenessResponse)
async def completeness(db: AsyncSession = Depends(get_db)):
    total_r = await db.execute(select(func.count(Product.id)))
    total = total_r.scalar() or 0
    with_claims = await db.execute(
        select(func.count(func.distinct(ExtractedClaim.product_id)))
    )
    with_cat = await db.execute(
        select(func.count(func.distinct(ProductCategoryMap.product_id)))
    )
    claims_n = with_claims.scalar() or 0
    cat_n = with_cat.scalar() or 0
    fully = min(claims_n, cat_n)
    pct = (fully / total * 100) if total else 0.0
    return CompletenessResponse(
        total_products=total,
        fully_analyzed=fully,
        completeness_pct=round(pct, 1),
        by_category={},
    )


@router.get("/health/dsld")
async def dsld_health():
    client = DSLDClient()
    try:
        return await client.health_check()
    except Exception as exc:
        return {"reachable": False, "error": str(exc)}
