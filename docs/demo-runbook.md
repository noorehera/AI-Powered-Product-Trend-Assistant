# Demo Runbook (15 min)

1. Start: `docker compose up --build`
2. Seed: `python scripts/seed_dsld.py --keyword "Probiotic" --limit 20`
3. Upload `data/samples/market_report.csv` via API or UI
4. Run agents: extract, attribute-revenue, match-categories
5. Open dashboard at http://localhost:3000
6. Ask: "What are the top hero ingredients?"
7. Show category drill-down and product detail
8. Demo human override + audit log
