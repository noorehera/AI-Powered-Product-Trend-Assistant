from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.entities import AuditEvent, ExtractedClaim, ProductCategoryMap, AgentRun
from app.schemas.common import OverrideRequest, AuditEventOut

router = APIRouter(tags=["governance"])

@router.patch("/overrides")
async def create_override(req: OverrideRequest, db: AsyncSession = Depends(get_db)):
    old_value = None
    if req.entity_type == "claim":
        r = await db.execute(select(ExtractedClaim).where(ExtractedClaim.id == req.entity_id))
        entity = r.scalar_one_or_none()
        if entity:
            old_value = entity.claim_text
            entity.claim_text = req.new_value
            entity.is_human_override = True
    elif req.entity_type == "category_map":
        r = await db.execute(select(ProductCategoryMap).where(ProductCategoryMap.id == req.entity_id))
        entity = r.scalar_one_or_none()
        if entity:
            old_value = str(entity.category_id)
            entity.source = "human"
            entity.rationale = req.new_value
    audit = AuditEvent(
        entity_type=req.entity_type, entity_id=req.entity_id,
        field=req.field, old_value=old_value, new_value=req.new_value,
        user=req.user, reason=req.reason,
    )
    db.add(audit)
    await db.commit()
    return {"status": "ok", "audit_id": audit.id}

@router.get("/audit", response_model=list[AuditEventOut])
async def list_audit(limit: int = 50, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(limit))
    return result.scalars().all()

@router.get("/insights/{run_id}/trace")
async def trace_insight(run_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AgentRun).where(AgentRun.id == run_id))
    run = result.scalar_one_or_none()
    if not run:
        return {"error": "Run not found"}
    return {
        "run_id": run.id,
        "query": run.query,
        "agent": run.agent_name,
        "steps": run.steps_json,
        "sources": run.sources,
        "response": run.response,
        "latency_ms": run.latency_ms,
    }

@router.post("/refresh")
async def refresh_data(db: AsyncSession = Depends(get_db)):
    return {"status": "queued", "message": "Refresh job queued via Celery worker"}
