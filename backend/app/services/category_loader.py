import yaml
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import BenefitCategory

CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "benefit_categories.yaml"

async def load_categories_from_yaml(session: AsyncSession) -> int:
    if not CONFIG_PATH.exists():
        alt = Path("/app/config/benefit_categories.yaml")
        path = alt if alt.exists() else CONFIG_PATH
    else:
        path = CONFIG_PATH
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    count = 0
    for cat in data.get("categories", []):
        existing = await session.execute(
            select(BenefitCategory).where(BenefitCategory.external_id == cat["id"])
        )
        if existing.scalar_one_or_none():
            continue
        session.add(BenefitCategory(
            external_id=cat["id"],
            name=cat["name"],
            keywords=cat.get("keywords", []),
        ))
        count += 1
    await session.commit()
    return count
