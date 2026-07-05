from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.common import QueryRequest, QueryResponse
from app.agents.orchestrator import run_query

router = APIRouter(tags=["query"])

@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest, db: AsyncSession = Depends(get_db)):
    result = await run_query(db, req.question)
    return QueryResponse(**result)
