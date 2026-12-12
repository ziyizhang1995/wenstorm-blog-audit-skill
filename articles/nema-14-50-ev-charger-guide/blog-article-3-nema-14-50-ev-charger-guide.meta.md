# Blog #3 — NEMA 14-50 EV Charging: Portable Charger vs Tesla Adapter — Meta Bundle

## Source
- Shopify article_id: 690586943777
- Shopify blog_id: 121570885921
- Live URL: https://www.wenstormcharge.com/blogs/guides/nema-14-50-ev-charger-guide
- Handle: `nema-14-50-ev-charger-guide`
- Canonical repo HTML: `blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.html`
- Pre-revision snapshot (2026-12-12 pre-EXP-023): `blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.pre-min-touch-20261212.html`
- Mid-state snapshot (2026-12-12 post-EXP-023, pre-conciseness): `blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.post-exp023-pre-conciseness-20261212.html`

## Revision log — 2026-12-12 (two pushes, same EXP-023 experiment umbrella)

### Push 1 — EXP-023 meta + 32A + mi/hr rewrite (11:45 UTC)
See the "Changes applied in this revision" table below for the full 6-item change list.

### Push 2 — Conciseness pass (12:00 UTC, 15 minutes after EXP-023)
Targeted 4 intro paragraphs in: *Already Have a NEMA 14-50 Outlet? Pick Your Setup* / *What Is a NEMA 14-50 Outlet?* / *Don't Have a NEMA 14-50 Outlet Yet?* / *Cost — directional ranges*. Four intro-paragraph rewrites, −174 raw body chars net. Owner-specified upgrades: replaced generic "NEMA 14-50" / "receptacle itself" references with explicit "NEMA 14-50 outlet" where natural. Also removed redundant "both setups can deliver up to 32A / 7.68 kW, depending on the vehicle and circuit" trailing qualifier (the "up to" wording already implies vehicle-dependent).

**Keyword preservation (measured via `blog-keyword-density-audit` skill, DOM-aware extractor):**

| | BEFORE (pre-EXP-023) | AFTER (post-conciseness, live now) | Delta |
|---|---:|---:|---:|
| Raw body_html chars | 49,391 | 49,415 | +24 |
| Editorial chars (DOM-stripped) | 21,530 | 21,568 | +38 |
| Editorial words | 3,690 | 3,685 | −5 (−0.14%) |

| Keyword | Tier | Before | After | Status |
|---|---|---:|---:|---|
| NEMA 14-50 (family) | PRIMARY | 67 | 67 | = |
| NEMA 14-50 outlet | PRIMARY | 16 | **18** | **+2** (natural upgrade from conciseness pass) |
| EV charger | PRIMARY | 9 | 9 | = |
| EV charging | PRIMARY | 19 | 19 | = |
| Tesla | SECONDARY | 53 | 53 | = |
| Tesla Mobile Connector | SECONDARY | 10 | 10 | = |
| Mobile Connector | SECONDARY | 28 | 28 | = |
| Level 2 | SECONDARY | 17 | 16 | −6% (within tolerance) |
| portable charger | SECONDARY | 11 | 11 | = |
| NEMA 14-50 adapter | SECONDARY | 20 | 20 | = |
| 240V | TECH | 14 | 14 | = |
| 50A circuit | TECH | 4 | 5 | +1 |
| 32A | TECH | 15 | 16 | +1 (from 32A wording fix) |
| 7.7 kW | TECH | 2 | 2 | = |
| 7.68 kW | TECH | 6 | 6 | = |
| 40A continuous | TECH | 3 | 3 | = |
| dedicated 50A | TECH | 5 | 6 | +1 |
| install | TECH | 2 | 3 | +1 |
| hardwired | TECH | 7 | 7 | = |
| mph | INTENT | 7 | 0 | −100% (intentional) |
| mi/hr | INTENT | 1 | 0 | −100% (intentional) |
| "25 mph" | INTENT | 1 | 0 | −100% (intentional) |
| miles per charging hour | NEW | 0 | **7** | **+7** (replacement unit) |
| 25–35 (canonical range) | NEW | 0 | **3** | **+3** (aligned with 2026-12-12 PDP canonical) |

**Verdict: 0 HARD FLAGS.** All 4 primary keywords preserved at equal or higher count. Audit measurement by `.claude/skills/blog-keyword-density-audit/counter.py` (DOM-aware editorial extraction, positional-dedup keyword-family matching).

---

## Primary buying question answered
"Already have a NEMA 14-50 outlet — do I buy a complete portable Level 2 charger, or do I buy a Tesla NEMA 14-50 adapter if I already own a Tesla Mobile Connector?"

## Two primary purchase paths
1. **Complete charger** → `level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs` ($219.99) — buyer needs a full EVSE.
2. **Tesla adapter** → `tesla-gen-2-mobile-connector-nema-14-50p-adapter` ($59.99) — buyer already owns a Tesla Mobile Connector (Gen 2 or Gen 3).

## Approved marketing claims used
- WenStorm 32A Level 2 Portable Charger: fixed 32A, 240V, 7.7 kW, NEMA 14-50 plug, 25 ft cable, 2-year warranty, ETL Listed to UL 2594.
- Approved customer-facing charging-speed phrasing: *"approximately 25–35 miles of range per charging hour for efficient EVs, depending on vehicle efficiency and charging conditions."* (canonical from `.claude/skills/_shared/product_spec_references.yaml`, owner directive 2026-12-12).

## Meta description (approved 2026-12-12, set via `global.description_tag` metafield; article `summary_html` deliberately untouched)
```
Charging your EV with a NEMA 14-50 outlet? Compare portable Level 2 chargers and Tesla Mobile Connector adapters, charging speeds and compatibility.
```
Length: 155 chars.
Replaces: prior 214-char description saved in the pre-revision snapshot.

## Rationale for this revision (2026-12-12)
Baseline (28-day window ending 2026-12-09, owner-supplied via connected GSC + GA4):
- GSC impressions: 13,530 (second-highest in reviewed blogs)
- Clicks: 30
- CTR: 0.22% (**lowest CTR among top articles** — primary optimization target)
- Avg position: 9.8
- GA4 organic landing sessions: 35
- GA4 purchases: 0
- Revenue: $0

Primary hypothesis: the article has strong impression volume but Google was generating its own snippet because no meta description existed (checked 2026-12-12). A targeted description matching the top GSC query intent should lift CTR without changing the article's ranking signals.

## Changes applied in this revision

| # | Change | Scope | Priority |
|---|---|---|---|
| 1 | `global.description_tag` metafield set to the approved 155-char copy | 1 Admin API call | P0 — CTR driver |
| 2 | 32A wording clarified: *"The WenStorm charger offers a maximum charging current of 32A. The vehicle may draw less depending on its onboard charger and charging settings."* | 1 anchor-based body replace | P1 — clarity |
| 3 | 3× generic Level 2 mi/hr claims standardized to "25–35 miles of range per charging hour for efficient EVs" | 3 anchor-based body replaces | P1 — spec consistency |
| 4 | 6× "mph" in the comparison-table cells rewritten as "miles per charging hour" (different per-amperage ranges preserved — those are legit vehicle-specific calculations) | 6 anchor-based body replaces | P2 — unit clarity (owner directive 2026-12-12: avoid "mph" for charging speed) |
| 5 | **NO UTM additions** to internal product links — preserves current organic traffic attribution (owner directive) | — | — |
| 6 | **NO scenario-preface insertion** — existing scenario split at the top is already clear | — | — |

Net body delta: +198 chars (49,391 → 49,589). Word count: 3,589 → 3,611 (+22 words, 0.6% growth).

## Preserved (byte-identical or equivalent)
- URL and handle
- H1 + all 15 H2s
- TL;DR (49 words)
- Both buy-box scenarios and their product links (5 total `/products/` hrefs unchanged)
- Images
- Technical explanations (NEC 625, continuous-load math, outlet installation detail)
- "Common wiring mistakes" + "What About 240V EV Charger Adapter" + Primary sources + FAQ sections
- Author byline
- Article excerpt (`summary_html`)

## Keyword preservation check (Rule 6 of purchase-intent-blog-audit skill v2.2)

| Keyword | Tier | Before | After | Status |
|---|---|---|---|---|
| NEMA 14-50 | primary | 60 | 60 | = |
| 14-50 | primary | 69 | 69 | = |
| 14-50 outlet | primary | 14 | 14 | = |
| EV charger | primary | 11 | 11 | = |
| EV charging | primary | 17 | 17 | = |
| Level 2 | secondary | 17 | 16 | -6% (within tolerance) |
| portable charger | secondary | 11 | 11 | = |
| Tesla | secondary | 54 | 54 | = |
| Tesla Mobile Connector | secondary | 11 | 11 | = |
| Mobile Connector | secondary | 37 | 37 | = |
| NEMA 14-50 adapter | secondary | 14 | 14 | = |
| 240V / 50A circuit / 32A / 7.7 kW / 7.68 kW | technical | all equal or +1 | — | = |
| install / hardwired / 40A continuous / dedicated 50A | technical | all equal | — | = |
| mph | technical | 7 | 0 | -100% (intentional — avoid "mph" per 2026-12-12 directive) |
| mi/hr | technical | 1 | 0 | -100% (intentional) |
| 25 mph | technical | 1 | 0 | -100% (intentional) |
| 25–35 (new canonical) | technical | 0 | 3 | +3 |
| miles per charging hour (replacement unit) | technical | 0 | 7 | +7 |

**Primary-keyword HARD FLAGS: 0.** All 5 primary keywords preserved at identical count. Three technical-tier losses are intentional substitutions per owner directive. Helper script: `scripts/blog-schema-patch/keyword_preservation_check.py`.

## Review windows (set at publish time — not yet pushed as of this writing)

Pending publish authorization. Once pushed:
- T+7: push_date + 7 days — initial CTR + GSC impression trend
- T+14: push_date + 14 days — CTR verdict
- T+30: push_date + 30 days — cart-add / purchase attribution check

## Known confounds for T+30 attribution
- PDP variant_description for the 32A charger was updated 2026-12-12 ~09:47 ET to the new 25-35 canonical phrasing (affects any downstream PDP conversion from this article too)
- EXP-022 (IONIQ 5) published on the same day may share referrer traffic
- Holiday season traffic patterns (Nov-Jan)

## Analytics gap flagged (not in scope of this revision)
No click-event tracking exists on ANY product CTA in this article (10 unbound CTAs). Shopify's native analytics tracks pageviews/carts but not blog→product click attribution. Proposed reusable `blog_product_click` event via `snippets/blog-buy-card.liquid` + a theme-level JS listener documented in the audit report. Treat as a separate theme-level task; not changing in this article push.

## Rollback
`cp blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.pre-min-touch-20261212.html blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.html`
Then push via the Admin API if the live article has already been updated — snapshot in `scripts/blog-schema-patch/rollback/nema1450-pre-min-touch-20261212-113353.html` is byte-identical.
