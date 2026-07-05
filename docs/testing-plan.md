# Testing Plan — AI-Powered Market Product Trend Assistant

## 1. Objectives

| Objective | Success Signal |
|-----------|----------------|
| Replicate manual analysis outputs | Dashboard totals match golden spreadsheet within 2% |
| Agent accuracy | Claims F1 ≥ 0.80; ingredient exact-match ≥ 0.75 |
| Weighting correctness | 100% pass on 10 hand-calculated revenue cases |
| Traceability | Every chat answer links to ≥ 1 source record |
| Governance | Overrides persist, audit log updated, charts reflect changes |
| Refresh reliability | Re-ingestion without duplicates or broken joins |
| Assignment readiness | Deck content matches live demo capabilities |

## 2. Test Pyramid

| Layer | Share | Tools |
|-------|-------|-------|
| Unit | 40% | pytest |
| Integration | 30% | pytest + Testcontainers |
| E2E | 20% | Playwright |
| Manual UAT | 10% | UAT script + demo runbook |

## 3. Test Data Fixtures

| Fixture | Path | Purpose |
|---------|------|---------|
| Golden analysis baseline | `data/eval/golden_analysis.xlsx` | Manual analysis comparison |
| Labeled OCR images (n=30) | `data/eval/images/` + `labels.json` | Claims/ingredient eval |
| Synthetic market report | `data/samples/market_report.csv` | Revenue join tests |
| DSLD snapshot | `data/samples/dsld_snapshot.json` | Frozen API responses |
| Category taxonomy | `config/benefit_categories.yaml` | Matching regression |
| Edge cases | `data/eval/edge_cases/` | Low-res, missing revenue |

## 4. Agent Test Cases

### Product Claims Agent
- Extracts marketing claims from front-panel text
- Ignores barcode/nutrition table noise
- Flags confidence < 0.6 for human review
- Idempotent re-run (no duplicate claims)

### Hero Ingredient Extractor
- Parses "Magnesium (as Magnesium Glycinate) 200 mg"
- Ranks top-3 by label prominence
- Normalizes DSLD ingredient aliases

### Revenue Attribution Agent
- 10 golden cases: equal split, weighted, single-claim SKU
- Zero-revenue SKU handled gracefully
- Human override recalculates totals

### Market Matching Agent
- Rule: "probiotic" → Gut Health
- LLM fallback with logged rationale
- Human override wins over agent classification

### Orchestrator Agent
- Routes compound queries to correct agents
- Returns citation IDs for numeric claims
- "Insufficient data" when no matching records

## 5. API Test Matrix

| Endpoint | Happy Path | Error Cases |
|----------|------------|-------------|
| `POST /api/ingest/dsld` | Import 100 products | Invalid keyword, timeout, duplicate |
| `POST /api/ingest/report` | CSV 50 rows | Malformed CSV, missing SKU |
| `POST /api/ingest/images` | 5 JPEGs | Oversized, wrong MIME |
| `POST /api/query` | Category revenue Q | Empty query, no data |
| `PATCH /api/overrides/*` | Analyst updates | Unauthorized, missing reason |
| `POST /api/refresh` | Full refresh | Concurrent lock, partial failure |
| `GET /api/insights/{id}/trace` | Full chain | Invalid ID |

## 6. Frontend E2E Scenarios (Playwright)

1. Overview KPIs render after seed
2. Upload CSV report → revenue appears
3. Run extraction → claims on product detail
4. Category drill-down navigation
5. Chat query with clickable citation
6. Human override → audit log entry
7. Refresh cycle → updated timestamp

## 7. Phase Gate Criteria

| Phase | Gate |
|-------|------|
| 1 | DSLD import idempotent; CSV parser 100% on sample |
| 2 | OCR F1 ≥ 0.75 on 30 images |
| 3 | 10/10 weighting cases; category match ≥ 0.85 on 20 SKUs |
| 4 | 5 orchestrator scenarios with citations |
| 5 | 7/7 Playwright E2E pass |
| 6 | Deck-demo parity verified |
| 7 | CI green; auth blocks unauthorized override |

## 8. CI Pipeline

```yaml
# .github/workflows/ci.yml
jobs:
  backend-unit:        pytest tests/unit --cov-fail-under=80
  backend-integration: pytest tests/integration
  backend-security:    bandit -r app/
  frontend-unit:       npm test
  e2e-nightly:         playwright test (scheduled)
  ocr-eval-nightly:    python scripts/run_eval.py --fail-under 0.75
```

## 9. Manual UAT Script

1. Import DSLD for "Vitamin D" and "Probiotic"
2. Upload `data/samples/market_report.csv`
3. Run extraction on 10 products; spot-check 3 vs DSLD
4. Verify category explorer revenue-by-claim chart
5. Ask: "What are the top 3 hero ingredients in gut health?"
6. Override a misclassified category; confirm audit entry
7. Trigger refresh; confirm no duplicates
8. Walk proposal deck alongside live demo

## 10. Proposal Deck QA Checklist

- [ ] Uses provided Google Slides template
- [ ] Storyline: Problem → Solution → Value → Roadmap
- [ ] Speaker notes on every slide
- [ ] Roadmap aligns with implementation phases
- [ ] ROI figures match README metrics
- [ ] Phase 1 vs future scope clearly labeled
- [ ] No external client branding
- [ ] Rationale doc human-written
- [ ] Research notes include WIP screenshots

## 11. Non-Functional Tests

| Type | Target | Method |
|------|--------|--------|
| Query latency | p95 < 8s (local LLM) | locust smoke |
| OCR batch | 50 images < 15 min | Celery timing |
| Security | No secrets in repo | gitleaks CI |
| Input validation | All upload endpoints | pytest malicious inputs |
| Accessibility | Keyboard navigable | axe-playwright |
