# Architecture

See README.md for the high-level diagram.

## Agents

| Agent | Input | Output |
|-------|-------|--------|
| Orchestrator | Natural language query | Routed answer + citations |
| Claims | Packaging text/OCR | Structured claims |
| Hero Ingredient | Supplement facts text | Top 1-3 ingredients |
| Revenue Attribution | Revenue + claims | Weighted attribution |
| Market Matching | Product text + taxonomy | Category mappings |

## Data Flow

1. Ingest from DSLD API, CSV reports, image uploads
2. Extract claims and ingredients per product
3. Match to benefit categories
4. Attribute revenue proportionally to claims
5. Serve insights via dashboard and conversational query
