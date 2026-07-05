# AI-Powered Market Product Trend Assistant

An AI-driven market intelligence platform for the **health & wellness supplements** industry. It ingests product data from the NIH DSLD API, runs a multi-agent analysis pipeline (claims, ingredients, revenue attribution, category matching), and exposes results through a dashboard with conversational querying.

Built for the [Proposal Writer Take-Home Assignment](Proposal%20Writer%20%20Take%20home%20Assignment.pdf).

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.11+ | Backend API |
| Node.js | 20+ | Frontend dashboard |
| PostgreSQL | 16+ | Local install or Docker |
| pip / npm | — | Dependency managers |

**One-time database setup** (if not already done):

```bash
psql -h localhost -d postgres -c "CREATE USER trend_user WITH PASSWORD 'trend_pass';"
psql -h localhost -d postgres -c "CREATE DATABASE trend_assistant OWNER trend_user;"
psql -h localhost -d postgres -c "GRANT ALL PRIVILEGES ON DATABASE trend_assistant TO trend_user;"
```

Copy environment config:

```bash
cp .env.example .env
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
cd frontend && npm install
```

---

## How to Run the Application

You need **two terminals** running at the same time.

### Terminal 1 — Backend API

```bash
cd backend
PYTHONPATH=. uvicorn app.main:app --port 8000
```

Expected output:

```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

Verify: open http://localhost:8000/api/health — should return `{"status":"ok","environment":"development"}`.

### Terminal 2 — Frontend Dashboard

```bash
cd frontend
npm run dev
```

Expected output:

```
▲ Next.js 15.x
- Local: http://localhost:3000
```

Open **http://localhost:3000** in your browser.

> **Important:** The dashboard will show `Failed to fetch` if the backend is not running. Always start the backend first.

### Alternative: Docker Compose

If Docker Desktop is running:

```bash
docker compose up --build
```

This starts Postgres, Redis, backend, worker, and frontend together.

---

## How to Use the App

### Dashboard overview

The home page has five sections:

1. **KPI cards** — total products, fully analyzed count, completeness %
2. **Data Ingestion** — import from DSLD and run the analysis pipeline
3. **Ask Assistant** — natural-language queries with trace IDs
4. **Products table** — imported products and revenue
5. **Audit Log** — human override history (empty until overrides are made)

### Step-by-step demo workflow

#### 1. Import products from NIH DSLD

1. In **Data Ingestion**, enter a keyword (e.g. `Vitamin D`, `Probiotic`, `Collagen`).
2. Click **Import from DSLD**.
3. An alert shows how many products were imported vs skipped.
4. The **Products** table and KPI cards update.

You can repeat with different keywords to build a larger dataset.

#### 2. Upload revenue data (API — no UI yet)

Revenue is joined from a CSV market report. Use the sample file or your own:

```bash
curl -X POST http://localhost:8000/api/ingest/report \
  -F "file=@data/samples/market_report.csv"
```

CSV format:

```csv
sku,brand,product_name,revenue,category
12345,Nature Made,Vitamin D3 2000 IU,1500000,Immune Support
```

Or use the interactive docs at http://localhost:8000/docs → `POST /api/ingest/report`.

#### 3. Run the analysis pipeline

1. Click **Run Analysis Pipeline**.
2. This runs on the first 10 products:
   - **Claims extraction** — marketing claims from product text
   - **Hero ingredient extraction** — top active ingredients
   - **Category matching** — maps products to benefit categories
   - **Revenue attribution** — splits revenue across claims
3. Refresh KPIs; **Completeness** should increase.

#### 4. Ask the assistant

Type a question and click **Ask** (or press Enter). Example prompts:

| Question | What it returns |
|----------|-----------------|
| `What are the top hero ingredients?` | Ingredient frequency across products |
| `Show revenue by category` | Revenue grouped by benefit category |
| `What are the trending claims?` | Most common product claims |
| `Hello` | Overview + suggested questions |

Each answer includes a **Trace ID** (e.g. `run-3`) for provenance. View full trace:

```
http://localhost:8000/api/insights/3/trace
```

#### 5. Human overrides (API)

Overrides are not in the dashboard UI yet. Use the API:

```bash
curl -X PATCH http://localhost:8000/api/overrides \
  -H "Content-Type: application/json" \
  -d '{
    "entity_type": "claim",
    "entity_id": 1,
    "field": "claim_text",
    "new_value": "Supports daily immune function",
    "reason": "Corrected OCR misread",
    "user": "analyst"
  }'
```

Check the audit log in the dashboard or via `GET /api/audit`.

#### 6. CLI seed script (optional)

```bash
python scripts/seed_dsld.py --keyword "Vitamin D" --limit 20
```

---

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/health/completeness` | GET | Analysis completeness metrics |
| `/api/ingest/dsld` | POST | Import from NIH DSLD (`{"keyword":"...", "limit":20}`) |
| `/api/ingest/report` | POST | Upload revenue CSV |
| `/api/ingest/images/{product_id}` | POST | Upload packaging image |
| `/api/agents/extract/{product_id}` | POST | Extract claims + ingredients |
| `/api/agents/attribute-revenue` | POST | Run revenue attribution batch |
| `/api/agents/match-categories` | POST | Run category matching batch |
| `/api/query` | POST | Conversational query (`{"question":"..."}`) |
| `/api/products` | GET | List products |
| `/api/products/{id}` | GET | Product detail with claims/ingredients |
| `/api/insights/{run_id}/trace` | GET | Provenance for a query response |
| `/api/overrides` | PATCH | Human-in-the-loop correction |
| `/api/audit` | GET | Audit log |
| `/api/refresh` | POST | Trigger data refresh |

Full interactive docs: **http://localhost:8000/docs**

---

## Benefit Categories

Top-level categories are manually controlled in [`config/benefit_categories.yaml`](config/benefit_categories.yaml):

- Immune Support
- Gut Health
- Energy
- Sleep
- Joint Health
- Beauty-from-within

Edit this file and restart the backend to change the taxonomy.

---

## Running Tests

```bash
cd backend
PYTHONPATH=. pytest tests/unit -v
```

See [docs/testing-plan.md](docs/testing-plan.md) for the full test matrix.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Failed to fetch` in browser | Start backend: `cd backend && PYTHONPATH=. uvicorn app.main:app --port 8000` |
| `connection refused` on port 5432 | Start PostgreSQL or run `docker compose up postgres -d` |
| DSLD import returns 0 imported | Try a different keyword; check internet access to `api.ods.od.nih.gov` |
| Revenue shows `—` in table | Upload `data/samples/market_report.csv` via API |
| Next.js lockfile warning | Harmless; or set `outputFileTracingRoot` in `frontend/next.config.ts` |

---

## Pending Manual Work (Deliverables Checklist)

Use this checklist before submitting the assignment or demoing to stakeholders.

### Assignment submission (required — manual work)

- [ ] **Executive proposal deck** — Copy the [Google Slides template](https://docs.google.com/presentation/d/1_r_Dm4ivFFWM7LYGGqiMkYaSiY1wUVfetFLoAANAsdM/edit?usp=sharing) into your Drive. Do **not** use AI presentation tools (assignment rule).
- [ ] **Speaker notes** — Add concise notes on every slide.
- [ ] **One-page rationale document** — Write yourself (not AI-generated): narrative structure, prioritization decisions, what you excluded and why.
- [ ] **Research & working notes** — References, assumptions, AI tools used, WIP screenshots showing slide evolution.
- [ ] **Email submission** — Send deck + resume to `madhav@techolution.com` with subject: `<Your Name> - AI Solutions & Proposal Strategy Intern - Take-Home Assignment`
- [ ] **Deck–demo parity** — Walk the live app while presenting; only claim features that work in the MVP.

### Software MVP gaps (optional but strengthens demo)

- [ ] **Revenue CSV upload in UI** — Currently API-only (`POST /api/ingest/report`)
- [ ] **Human override UI** — Currently API-only (`PATCH /api/overrides`)
- [ ] **Product detail page** — Stub at `/products/[id]`; expand with claims, ingredients, image
- [ ] **Category explorer charts** — Drill-down charts not yet in dashboard
- [ ] **PaddleOCR-VL integration** — Packaging OCR uses rule-based extraction today
- [ ] **OCR eval dataset** — Create `data/eval/labels.json` + 30 labeled images per testing plan
- [ ] **Golden analysis spreadsheet** — `data/eval/golden_analysis.xlsx` for ROI validation
- [ ] **Celery worker** — Async jobs scaffolded but not required for local demo
- [ ] **Auth / RBAC** — No login; overrides accept any user string
- [ ] **PDF report parsing** — CSV only for market reports
- [ ] **Docker end-to-end test** — Verify `docker compose up --build` on a clean machine

### Proposal deck content to align with MVP

When building slides, map features to implementation status:

| Slide topic | MVP status |
|-------------|------------|
| Problem / pain points | Ready (from assignment brief) |
| Solution architecture | Ready (see [docs/architecture.md](docs/architecture.md)) |
| Live dashboard demo | Ready (DSLD import, pipeline, chat) |
| ROI (800–1000 hrs saved) | Narrative ready; validate with demo metrics |
| 8-week roadmap | Phases 0–5 done; 6–7 pending |
| Future scope (social, patents) | Out of scope — label clearly on slide |

---

## Project Structure

```
AI-Powered-Product-Trend-Assistant/
├── backend/              # FastAPI, agents, PostgreSQL models
├── frontend/             # Next.js dashboard (localhost:3000)
├── config/               # Benefit category taxonomy
├── data/samples/         # Demo market report CSV
├── scripts/              # seed_dsld.py
├── docs/                 # testing-plan, architecture, UAT, demo-runbook
├── docker-compose.yml
└── .env.example
```

---

## References

- [Assignment Brief](Proposal%20Writer%20%20Take%20home%20Assignment.pdf)
- [Proposal Template](https://docs.google.com/presentation/d/1_r_Dm4ivFFWM7LYGGqiMkYaSiY1wUVfetFLoAANAsdM/edit?usp=sharing)
- [NIH DSLD API](https://api.ods.od.nih.gov/dsld/v9/)
- [Testing Plan](docs/testing-plan.md)
- [Demo Runbook](docs/demo-runbook.md)

---

## License

MIT
