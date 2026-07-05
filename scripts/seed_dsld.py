#!/usr/bin/env python3
"""Seed products from NIH DSLD API."""
import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.core.database import async_session, init_db
from app.services.ingest_service import IngestService
from app.services.category_loader import load_categories_from_yaml

async def main(keyword: str, limit: int) -> None:
    await init_db()
    async with async_session() as session:
        await load_categories_from_yaml(session)
        svc = IngestService(session)
        imported, skipped = await svc.ingest_dsld(keyword, limit)
        print(f"Imported {imported}, skipped {skipped} for keyword '{keyword}'")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyword", default="Vitamin D")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    asyncio.run(main(args.keyword, args.limit))
