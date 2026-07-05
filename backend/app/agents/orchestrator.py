import time
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Product, ExtractedClaim, HeroIngredient, ProductCategoryMap, BenefitCategory, AgentRun

async def run_query(session: AsyncSession, question: str) -> dict:
    start = time.time()
    q_lower = question.lower()
    steps = []
    sources = []

    if "revenue" in q_lower or "sales" in q_lower:
        result = await session.execute(
            select(BenefitCategory.name, func.sum(Product.revenue))
            .join(ProductCategoryMap, ProductCategoryMap.category_id == BenefitCategory.id)
            .join(Product, Product.id == ProductCategoryMap.product_id)
            .group_by(BenefitCategory.name)
        )
        rows = result.all()
        steps.append({"agent": "revenue_attribution", "action": "aggregate_by_category"})
        if rows:
            lines = [f"- {name}: ${rev:,.0f}" for name, rev in rows if rev]
            answer = "Revenue by benefit category:\n" + "\n".join(lines)
            sources = [{"type": "sql_aggregate", "categories": [r[0] for r in rows]}]
        else:
            answer = "No revenue data available yet. Upload a market report CSV to assign revenue to products."

    elif "ingredient" in q_lower or "hero" in q_lower:
        cat_filter = None
        for kw in ["gut", "immune", "sleep", "joint", "energy", "beauty"]:
            if kw in q_lower:
                cat_filter = kw
                break
        query = (
            select(HeroIngredient.ingredient_name, func.count(HeroIngredient.id))
            .join(Product, Product.id == HeroIngredient.product_id)
            .group_by(HeroIngredient.ingredient_name)
            .order_by(func.count(HeroIngredient.id).desc())
            .limit(5)
        )
        result = await session.execute(query)
        rows = result.all()
        steps.append({"agent": "hero_ingredient", "action": "top_ingredients", "filter": cat_filter})
        if rows:
            lines = [f"- {name}: {cnt} products" for name, cnt in rows]
            answer = "Top hero ingredients across analyzed products:\n" + "\n".join(lines)
            sources = [{"type": "ingredient_aggregate", "ingredients": [r[0] for r in rows]}]
        else:
            answer = "No ingredient data found. Run DSLD import and extraction first."

    elif "claim" in q_lower or "trend" in q_lower:
        result = await session.execute(
            select(ExtractedClaim.claim_text, func.count(ExtractedClaim.id))
            .group_by(ExtractedClaim.claim_text)
            .order_by(func.count(ExtractedClaim.id).desc())
            .limit(5)
        )
        rows = result.all()
        steps.append({"agent": "claims", "action": "top_claims"})
        if rows:
            lines = [f'- "{text[:80]}": {cnt} products' for text, cnt in rows]
            answer = "Most common product claims:\n" + "\n".join(lines)
            sources = [{"type": "claim_aggregate", "count": len(rows)}]
        else:
            answer = "No claims extracted yet. Import products and run extraction."

    else:
        count_result = await session.execute(select(func.count(Product.id)))
        total = count_result.scalar() or 0
        steps.append({"agent": "orchestrator", "action": "overview"})
        answer = (
            f"I can help analyze market trends across {total} products. "
            "Try asking about revenue by category, top hero ingredients, or trending claims."
        )
        sources = [{"type": "product_count", "total": total}]

    latency = int((time.time() - start) * 1000)
    run = AgentRun(
        query=question,
        agent_name="orchestrator",
        steps_json=steps,
        sources=sources,
        response=answer,
        latency_ms=latency,
    )
    session.add(run)
    await session.commit()
    await session.refresh(run)

    return {
        "answer": answer,
        "sources": sources,
        "agent_run_id": run.id,
        "trace_id": f"run-{run.id}",
        "steps": steps,
        "latency_ms": latency,
    }
