from pydantic import BaseModel, Field
from datetime import datetime

class HealthResponse(BaseModel):
    status: str
    environment: str

class DSLDIngestRequest(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=100)
    limit: int = Field(default=50, ge=1, le=500)

class DSLDIngestResponse(BaseModel):
    imported: int
    skipped: int
    keyword: str

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)

class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]
    agent_run_id: int
    trace_id: str

class OverrideRequest(BaseModel):
    entity_type: str
    entity_id: int
    field: str
    new_value: str
    reason: str = Field(..., min_length=3, max_length=500)
    user: str = "analyst"

class ProductOut(BaseModel):
    id: int
    sku: str | None
    brand: str | None
    name: str
    revenue: float | None
    dsld_id: str | None
    image_url: str | None
    model_config = {"from_attributes": True}

class ClaimOut(BaseModel):
    id: int
    claim_text: str
    claim_type: str | None
    confidence: float
    is_human_override: bool
    model_config = {"from_attributes": True}

class IngredientOut(BaseModel):
    id: int
    ingredient_name: str
    dosage: str | None
    rank: int
    model_config = {"from_attributes": True}

class ProductDetailOut(ProductOut):
    claims: list[ClaimOut] = []
    ingredients: list[IngredientOut] = []
    categories: list[str] = []

class AuditEventOut(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    field: str
    old_value: str | None
    new_value: str | None
    user: str
    reason: str | None
    created_at: datetime
    model_config = {"from_attributes": True}

class CompletenessResponse(BaseModel):
    total_products: int
    fully_analyzed: int
    completeness_pct: float
    by_category: dict[str, float]
