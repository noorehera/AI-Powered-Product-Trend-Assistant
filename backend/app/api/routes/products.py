from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.models.entities import Product, ExtractedClaim, HeroIngredient, ProductCategoryMap, BenefitCategory, AgentRun
from app.schemas.common import ProductOut, ProductDetailOut, ClaimOut, IngredientOut

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=list[ProductOut])
async def list_products(limit: int = 50, offset: int = 0, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).offset(offset).limit(min(limit, 200)))
    return result.scalars().all()

@router.get("/{product_id}", response_model=ProductDetailOut)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product).where(Product.id == product_id)
        .options(selectinload(Product.claims), selectinload(Product.ingredients), selectinload(Product.category_maps))
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found")
    cat_names = []
    for cm in product.category_maps:
        cat_r = await db.execute(select(BenefitCategory).where(BenefitCategory.id == cm.category_id))
        cat = cat_r.scalar_one_or_none()
        if cat:
            cat_names.append(cat.name)
    return ProductDetailOut(
        id=product.id, sku=product.sku, brand=product.brand, name=product.name,
        revenue=product.revenue, dsld_id=product.dsld_id, image_url=product.image_url,
        claims=[ClaimOut.model_validate(c) for c in product.claims],
        ingredients=[IngredientOut.model_validate(i) for i in product.ingredients],
        categories=cat_names,
    )
