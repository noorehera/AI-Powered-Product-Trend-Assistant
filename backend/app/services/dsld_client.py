import httpx
from app.core.config import settings

class DSLDClient:
    """Client for NIH Dietary Supplement Label Database API."""

    def __init__(self) -> None:
        self.base_url = settings.dsld_api_base_url.rstrip("/")

    def _normalize_hits(self, raw_hits: list) -> list[dict]:
        """Convert Elasticsearch-style hits to flat product dicts."""
        normalized = []
        for hit in raw_hits:
            if not isinstance(hit, dict):
                continue
            source = hit.get("_source", {})
            dsld_id = str(hit.get("_id") or source.get("id") or "")
            if not dsld_id:
                continue
            normalized.append({
                "dsld_id": dsld_id,
                "brand": source.get("brandName") or source.get("brand") or "",
                "name": source.get("fullName") or source.get("productName") or "Unknown",
                "upc": source.get("upcSku"),
            })
        return normalized

    async def browse_products(self, keyword: str, size: int = 50) -> list[dict]:
        url = f"{self.base_url}/browse-products/"
        params = {"method": "by_keyword", "q": keyword, "size": size}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            raw_hits = data.get("hits", []) if isinstance(data, dict) else data
            if not isinstance(raw_hits, list):
                return []
            return self._normalize_hits(raw_hits)

    async def get_label(self, dsld_id: str) -> dict:
        url = f"{self.base_url}/label/{dsld_id}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, params={"size": 1})
            resp.raise_for_status()
            return resp.json()

    async def health_check(self) -> dict:
        """Verify API connectivity."""
        url = f"{self.base_url}/browse-products/"
        params = {"method": "by_keyword", "q": "vitamin", "size": 1}
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            total = data.get("total", {}).get("value", 0) if isinstance(data, dict) else 0
            return {"reachable": True, "status_code": resp.status_code, "sample_total": total}
