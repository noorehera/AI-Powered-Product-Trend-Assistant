# Proposal Reflection & Decision Journal (Mandatory)

**Candidate:** Noore Hera  
**Project:** AI-Powered Market Product Trend Assistant  
**Date range:** [Start date] – 05 July 2026  
**Submission:** AI Solutions & Proposal Strategy Intern — Take-Home Assignment

> This journal records how the proposal evolved—not just what ended up on the slides. Edit any section so it reflects what you actually did.

---

## 1. Starting point

I received the take-home brief and the Google Slides template. First read-through: the client is in health & wellness supplements, spends ~200 hours per full market analysis and 800–1,000 hours/year maintaining it, and wants an AI system with five agents plus a dashboard—not a slide deck about AI in general.

My first instinct was to list all five agents on slide 2. I dropped that after re-reading the evaluation criteria (executive storytelling, business value over feature listing).

---

## 2. Narrative structure — decision log

| When | Decision | Why | Alternative I rejected |
|------|----------|-----|----------------------|
| Draft 1 | Open with technology / agent architecture | Felt “complete” | Leadership wouldn’t know why they should care yet |
| Draft 2 | **Problem → Solution → Value → Roadmap** | Matches assignment storyline; mirrors how I’d pitch in 10 min | “Solution-first” deck (looks like a product brochure) |
| Final | Keep ROI on its own slide (7) + costing (9) | Hours saved is the primary ROI in the brief | Folding ROI only into executive summary (too easy to miss) |

**Reflection:** The template’s Lorem ipsum boxes forced me to shorten copy. That helped—I was overwriting slide 2 and the feature slide at first.

---

## 3. Prioritization decisions

### Phase 1 scope
- **Chose:** Automate the existing workflow (ingest → extract → attribute → match → query).
- **Deferred:** Social listening, patents, scientific literature (called out in brief as future).
- **Reason:** Credibility. An 8-week plan that includes patent mining would not hold up in Q&A.

### Packaging vs website copy
- **Chose:** Packaging / label imagery as primary (OCR + CV).
- **Reason:** Explicit strategic decision in the brief; on-pack claims are what commercial teams use.

### Benefit categories
- **Chose:** Human-controlled taxonomy (`config/benefit_categories.yaml`), not auto-generated clusters.
- **Reason:** Brief says categories were built manually over time and update infrequently.

### Data sourcing
- **Chose:** NIH DSLD API + manual report/image upload.
- **Deferred:** Large-scale retailer scraping.
- **Reason:** Brief flags API gaps and scraping restrictions; I didn’t want the proposal to depend on brittle access.

### Explainability
- **Chose:** Traceability, audit log, human-in-the-loop in Phase 1.
- **Reason:** Success criteria and constraints both point to governance—not optional polish.

### Template constraints
- **Chose:** Map five agents to **four** feature boxes (combined revenue + matching; orchestrator + dashboard/governance).
- **Reason:** Template layout; overcrowded slides failed the “executive-ready” bar in my own review.

### Roadmap Week 6
- **Chose:** Short label **“Dashboard UI”** in roadmap cells.
- **Reason:** Longer text (“interactive dashboard — drill-down, conversational UI…”) didn’t fit template boxes; detail moved to speaker notes.

---

## 4. What I excluded or consolidated

| Excluded or merged | Where it went instead |
|--------------------|------------------------|
| Five separate pain-point bullets | One problem paragraph (slide 2) |
| Full tech stack (FastAPI, Postgres, Celery, etc.) | README + working MVP repo, not slides |
| Constraints + success criteria | Speaker notes + value/roadmap slides (no dedicated template slide) |
| Vendor / external branding | Omitted per assignment rules |
| Model accuracy metrics (F1, etc.) | Replaced with hours-saved ROI for executive audience |

---

## 5. Slide-by-slide evolution (summary)

Use this table when attaching screenshots in the Research & Working Notes doc.

| Slide | Topic | Draft v1 (what changed) | Final intent |
|-------|--------|-------------------------|--------------|
| 1 | Title | Generic project title | Named assistant + client context |
| 2 | Problem | Bullet list of pain points | Single narrative tying hours + fragmentation + risk |
| 3 | Executive summary | Too long; three identical placeholders | Three distinct outcomes: platform, agents, time saved |
| 4 | Solution approach | Listed agents 1–5 | Three phases: ingest → extract/attribute → integrate/govern |
| 5 | Features | Five bullets (overflow) | Four tiles aligned to template |
| 6 | Roadmap | Verbose week labels | Short box labels + x marks; Week 6 shortened |
| 7 | Value | Missing “who/when” | Filled value outcome, timeline, stakeholders |
| 8 | Team | Empty x rows | Named roles and responsibilities |
| 9 | Costing | Placeholder Lorem | Phased investment vs business value quadrants |
| 10 | Q&A | Default template only | Speaker notes with demo + anticipated questions |

---

## 6. Working prototype influence on the proposal

Building a small MVP changed what I emphasized:

- **DSLD import bug** (API returns `_id` / `_source`, not `dsldId`) reinforced choosing reliable public API + upload paths in the deck—not over-promising scraping.
- **Dashboard demo** (import → pipeline → ask assistant) became the Q&A speaker-note walkthrough.
- Features still **API-only** (CSV revenue upload, overrides) were not claimed as full UI in the deck—only what’s demonstrable.

---

## 7. Self-check before submit

- [ ] Deck uses **only** the provided Google Slides template (no AI slide generator)
- [ ] Speaker notes on **every** slide
- [ ] No external client branding
- [ ] Storyline reads Problem → Solution → Value → Roadmap
- [ ] Reflection journal + research notes attached
- [ ] WIP screenshots per slide attached (see research doc)
- [ ] Resume emailed to madhav@techolution.com with correct subject line

---

## 8. One-paragraph closing reflection

I optimized for a reader who has ten minutes and a budget mindset: make the cost of the current process obvious, show a phased path that doesn’t over-promise, and tie every major feature back to something in the brief. The template constraints were annoying at first but actually improved the deck by forcing consolidation. The MVP helped me sanity-check what’s real vs aspirational before putting it in front of a C-suite audience.
