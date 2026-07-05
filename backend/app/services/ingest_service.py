from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Product, ExtractedClaim, HeroIngredient
from app.services.dsld_client import DSLDClient

def _format_ingredient_dosage(ing: dict) -> str:
    quantities = ing.get("quantity") or []
    if isinstance(quantities, list) and quantities:
        q = quantities[0]
        if isinstance(q, dict):
            amount = q.get("quantity", "")
            unit = q.get("unit", "")
            return f"{amount} {unit}".strip()
    return str(ing.get("notes") or "")

class IngestService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.dsld = DSLDClient()

    async def ingest_dsld(self, keyword: str, limit: int = 50) -> tuple[int, int]:
        hits = await self.dsld.browse_products(keyword, size=limit)
        imported, skipped = 0, 0
        for hit in hits:
            dsld_id = hit.get("dsld_id", "")
            if not dsld_id:
                skipped += 1
                continue
            existing = await self.session.execute(
                select(Product).where(Product.dsld_id == dsld_id)
            )
            if existing.scalar_one_or_none():
                skipped += 1
                continue
            try:
                label = await self.dsld.get_label(dsld_id)
            except Exception:
                skipped += 1
                continue
            brand = label.get("brandName") or hit.get("brand") or ""
            name = label.get("fullName") or hit.get("name") or "Unknown"
            product = Product(
                dsld_id=dsld_id,
                brand=brand,
                name=name,
                sku=dsld_id,
                source="dsld",
            )
            self.session.add(product)
            await self.session.flush()
            for stmt in label.get("statements", []):
                notes = stmt.get("notes", "")
                if notes and len(notes) > 5:
                    self.session.add(ExtractedClaim(
                        product_id=product.id,
                        claim_text=notes[:1000],
                        claim_type=stmt.get("type", "label_statement"),
                        confidence=0.95,
                        agent_version="dsld_import",
                    ))
            for idx, ing in enumerate(label.get("ingredientRows", [])[:3]):
                ing_name = ing.get("name") or ing.get("ingredientName") or ""
                if ing_name:
                    self.session.add(HeroIngredient(
                        product_id=product.id,
                        ingredient_name=ing_name,
                        dosage=_format_ingredient_dosage(ing),
                        rank=idx + 1,
                        confidence=0.95,
                    ))
            imported += 1
        await self.session.commit()
        return imported, skipped

    async def ingest_report_csv(self, content: str) -> int:
        import csv, io
        reader = csv.DictReader(io.StringIO(content))
        updated = 0
        for row in reader:
            sku = row.get("sku", "").strip()
            brand = row.get("brand", "").strip()
            name = row.get("product_name", "").strip()
            revenue_str = row.get("revenue", "0").replace(",", "").strip()
            try:
                revenue = float(revenue_str)
            except ValueError:
                continue
            product = None
            if sku:
                result = await self.session.execute(select(Product).where(Product.sku == sku))
                product = result.scalar_one_or_none()
            if not product and brand and name:
                result = await self.session.execute(
                    select(Product).where(Product.brand.ilike(f"%{brand}%"), Product.name.ilike(f"%{name}%"))
                )
                product = result.scalars().first()
            if product:
                product.revenue = revenue
                if not product.sku and sku:
                    product.sku = sku
                updated += 1
        await self.session.commit()
        return updated
