import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.database import get_db
from app.schemas.common import DSLDIngestRequest, DSLDIngestResponse
from app.services.ingest_service import IngestService
from app.services.category_loader import load_categories_from_yaml
from app.models.entities import MarketReport

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/dsld", response_model=DSLDIngestResponse)
async def ingest_dsld(req: DSLDIngestRequest, db: AsyncSession = Depends(get_db)):
    await load_categories_from_yaml(db)
    svc = IngestService(db)
    imported, skipped = await svc.ingest_dsld(req.keyword, req.limit)
    return DSLDIngestResponse(imported=imported, skipped=skipped, keyword=req.keyword)

@router.post("/report")
async def ingest_report(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files supported in MVP")
    content = (await file.read()).decode("utf-8", errors="replace")
    svc = IngestService(db)
    updated = await svc.ingest_report_csv(content)
    report = MarketReport(filename=file.filename, row_count=updated)
    db.add(report)
    await db.commit()
    return {"updated_products": updated, "filename": file.filename}

@router.post("/images/{product_id}")
async def upload_image(product_id: int, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename or "img.jpg").suffix or ".jpg"
    safe_name = f"{product_id}_{uuid.uuid4().hex}{ext}"
    dest = upload_dir / safe_name
    data = await file.read()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(400, "Image too large (max 10MB)")
    dest.write_bytes(data)
    from app.models.entities import PackagingImage
    img = PackagingImage(product_id=product_id, storage_path=str(dest), source="upload")
    db.add(img)
    await db.commit()
    return {"product_id": product_id, "path": str(dest)}
