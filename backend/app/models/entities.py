import enum
from datetime import datetime
from sqlalchemy import String, Float, Integer, Text, DateTime, ForeignKey, JSON, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class SourceType(str, enum.Enum):
    DSLD = "dsld"
    REPORT = "report"
    UPLOAD = "upload"
    SCRAPE = "scrape"

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str | None] = mapped_column(String(128), index=True)
    brand: Mapped[str | None] = mapped_column(String(256))
    name: Mapped[str] = mapped_column(String(512))
    revenue: Mapped[float | None] = mapped_column(Float)
    dsld_id: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(1024))
    source: Mapped[str] = mapped_column(String(32), default=SourceType.DSLD.value)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    claims: Mapped[list["ExtractedClaim"]] = relationship(back_populates="product")
    ingredients: Mapped[list["HeroIngredient"]] = relationship(back_populates="product")
    category_maps: Mapped[list["ProductCategoryMap"]] = relationship(back_populates="product")

class PackagingImage(Base):
    __tablename__ = "packaging_images"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    storage_path: Mapped[str] = mapped_column(String(1024))
    source: Mapped[str] = mapped_column(String(32))
    capture_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class ExtractedClaim(Base):
    __tablename__ = "extracted_claims"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    claim_text: Mapped[str] = mapped_column(Text)
    claim_type: Mapped[str | None] = mapped_column(String(128))
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    agent_version: Mapped[str] = mapped_column(String(32), default="v1")
    is_human_override: Mapped[bool] = mapped_column(Boolean, default=False)
    product: Mapped["Product"] = relationship(back_populates="claims")

class HeroIngredient(Base):
    __tablename__ = "hero_ingredients"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    ingredient_name: Mapped[str] = mapped_column(String(256))
    dosage: Mapped[str | None] = mapped_column(String(128))
    rank: Mapped[int] = mapped_column(Integer, default=1)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    product: Mapped["Product"] = relationship(back_populates="ingredients")

class BenefitCategory(Base):
    __tablename__ = "benefit_categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(128))
    keywords: Mapped[dict | None] = mapped_column(JSON)

class ProductCategoryMap(Base):
    __tablename__ = "product_category_map"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("benefit_categories.id"))
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(32), default="agent")
    rationale: Mapped[str | None] = mapped_column(Text)
    product: Mapped["Product"] = relationship(back_populates="category_maps")

class RevenueAttribution(Base):
    __tablename__ = "revenue_attributions"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    claim_id: Mapped[int | None] = mapped_column(ForeignKey("extracted_claims.id"), nullable=True)
    weight: Mapped[float] = mapped_column(Float)
    attributed_revenue: Mapped[float] = mapped_column(Float)
    method: Mapped[str] = mapped_column(String(64), default="proportional")

class MarketReport(Base):
    __tablename__ = "market_reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(512))
    row_count: Mapped[int] = mapped_column(Integer, default=0)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(64))
    entity_id: Mapped[int] = mapped_column(Integer)
    field: Mapped[str] = mapped_column(String(128))
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)
    user: Mapped[str] = mapped_column(String(128), default="analyst")
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AgentRun(Base):
    __tablename__ = "agent_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    query: Mapped[str | None] = mapped_column(Text)
    agent_name: Mapped[str] = mapped_column(String(64))
    steps_json: Mapped[dict | None] = mapped_column(JSON)
    sources: Mapped[dict | None] = mapped_column(JSON)
    response: Mapped[str | None] = mapped_column(Text)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
