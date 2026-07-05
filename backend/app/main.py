from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.services.category_loader import load_categories_from_yaml
from app.core.database import async_session
from app.api.routes import health, ingest, agents, query, products, governance

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with async_session() as session:
        await load_categories_from_yaml(session)
    yield

app = FastAPI(
    title="Market Product Trend Assistant",
    description="AI-powered market intelligence for health & wellness supplements",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(ingest.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(query.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(governance.router, prefix="/api")
