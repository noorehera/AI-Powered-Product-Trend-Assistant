# Proposal Rationale

**Project:** AI-Powered Market Product Trend Assistant  
**Name:** [Noore Hera] | **Date:** [05/07/2026]

---

### How I structured the deck

I followed Problem → Solution → Business Value → Roadmap because that’s how I’d want someone to pitch this to me if I only had ten minutes.

I didn’t want to open with “we built five AI agents.” The brief makes it clear the real issue is time—200 hours for one full analysis, then 800–1,000 hours a year just keeping things updated. That’s what gets attention on slide 2. Once that’s on the table, the solution slides feel justified instead of like a tech demo.

Solution comes next, but I tried not to drown the reader in architecture. The brief already defines the agents; my job was to show how they replace steps the commercial team does by hand today. Value and ROI get their own moment because “we automated something” isn’t enough—the client needs to see hours back and faster decisions. The roadmap is last so it answers “okay, but how long and what do we get each week?” without front-loading project management detail.

I deliberately didn’t lead with OCR, LLMs, or agent names. Those matter for implementation, not for a first conversation with leadership.

---

### Decisions I had to make (and what I traded off)

The biggest call was sticking to Phase 1 as “automate what they already do.” The brief is explicit that social listening, patents, and scientific literature are later. I kept pointing back to that so the deck doesn’t read like we’re promising a full market research platform in eight weeks.

Packaging images over website copy was an easy yes—the brief already made that call. Claims on the label are what the team actually uses for positioning.

I kept benefit categories under human control. Auto-generating a new taxonomy sounds impressive but it fights how the client works today; their categories came from prior research and don’t change often.

The template only has four feature boxes but the brief lists five agents. I paired revenue attribution with market matching (both are “analytics”), and put the orchestrator with dashboard and governance (querying + overrides belong together). Not perfect, but it fit the layout without cramming text.

Traceability, audit logging, and human overrides went in Phase 1, not “phase 2,” because the brief treats explainability as core. A black-box trend tool would be hard to sell to this audience.

On data: I leaned on report uploads and the NIH DSLD API instead of aggressive scraping. The brief warns that APIs may be missing and public scraping can be blocked—I didn’t want the proposal to depend on something fragile.

For ROI I used hours saved (roughly 700–900/year against the 800–1,000 in the brief) rather than model accuracy. Executives in the assignment context care about labor and speed, not F1 scores.

In the roadmap I put revenue weighting validation around Week 4. Success criterion #4 asks for proven weighting logic; UI polish can wait until the math is trusted.

---

### What I left out or merged

I didn’t give social listening, patents, or literature their own slides—they’re future scope and would pull focus from the main workflow.

Technical stack (FastAPI, Postgres, etc.) stays in the repo and README, not the deck. Wrong audience.

I merged five pain points into one problem paragraph. The template doesn’t have room for five bullets, and the themes overlap anyway (manual work, stale data, fragmented files).

Constraints and success criteria don’t have a dedicated slide, so I worked them into speaker notes and the value/roadmap slides. Same information, less slide real estate.

I also skipped vendor branding per the assignment rules.

---

**Bottom line:** I wanted the deck to read like “here’s what’s broken, here’s the fix, here’s what you save, here’s the plan”—without promising features the brief already marks as out of scope. Tweak wording above so it sounds like you; this is a starting point, not a final submit.
