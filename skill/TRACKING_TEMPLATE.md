# {EXPERIMENT_ID} — {HANDLE} — {DATE}

**Series:** {Series name — e.g. "Vehicle-specific blog series Phase 1 Article #N (of 10)"}
**Article:** [`/blogs/guides/{HANDLE}`](https://www.wenstormcharge.com/blogs/guides/{HANDLE})
**Shopify article_id:** `{ARTICLE_ID}`
**Experiment ID:** `{EXPERIMENT_ID}` (`{TYPE}`)
**Push:** {YYYY-MM-DDTHH:MM:SS-TZ} ({UTC equivalent})
**Baseline snapshot:** `baselines/article-snapshots/{HANDLE}.pre-{expXXX}.html` ({N} chars, SHA256 `{HASH[:16]}...`)
**Post-revision snapshot:** `baselines/article-snapshots/{HANDLE}.post-{expXXX}.html` ({N} chars, {+/-%} delta)

---

## Primary buying question answered

**"{Exact question this article answers}"**

Direct answer: {Short-form answer stated upfront in the article's TL;DR}

Main conditions that could change the answer: {Condition 1} · {Condition 2 if applicable}

## Changes applied

| # | Change | Why (framework rule or specific issue fixed) |
|---|---|---|
| 1 | {Describe the change} | {Framework rule reference or specific anti-pattern fixed} |
| … | … | … |

### Preserved (not changed)

{Load-bearing elements left intact: URL, H1, meta, technical content, source citations, etc.}

### NOT changed (per scope discipline)

{Any component-level issues flagged but intentionally not fixed because they would affect other articles. Reference STATE.md "Theme component bugs" section if applicable.}

### Post-publication revisions (updated as they happen)

| Date | Revision | Why |
|---|---|---|
| — | — | — |

---

## Evidence basis

### Manufacturer specifications cited

| Source | Model year/trim/market scope | What it supports | Last verified |
|---|---|---|---|
| {URL} | {e.g. "2022 Bolt EV, US"} | {Specific claim} | {YYYY-MM-DD} |
| … | … | … | … |

### WenStorm calculations shown

| Calculation | Inputs | Assumptions | Formula | Label used in article |
|---|---|---|---|---|
| {e.g. "voltage drop 50 ft @ 50A"} | {I=50A, L=50 ft one-way, R=0.628 Ω/kft} | {25°C ambient, 8 AWG Cu, round-trip 2 conductors} | V_drop = 2 × I × R × L / 1000 | "Calculated" or "estimate" |

### Owner accounts cited (if any)

| Account | Attribution | Context | NOT presented as |
|---|---|---|---|
| {Example} | {Name, source, date} | {Why it illustrates the decision} | WenStorm testing / proof of compatibility |

### `verified_facts.yaml` entries referenced

| Fact ID | Last_verified | Recheck trigger |
|---|---|---|
| {fact-id} | {YYYY-MM-DD} | {When should this be re-verified?} |

### Unresolved evidence gaps

1. **{Gap}** — {What's missing · how to resolve · impact on review interpretation}
2. …

---

## Checkpoints (review dates, NOT verdict dates)

### T+7 ({YYYY-MM-DD})

Observed changes:

| Metric | Pre-revision baseline | T+7 observed | Delta | Notes |
|---|---:|---:|---:|---|
| GSC impressions, 28-d | | | | |
| GSC clicks, 28-d | | | | |
| GSC avg position | | | | |
| Impressions on primary query | | | | |
| Shopify sessions, 28-d | | | | |
| Shopify cart adds on linked SKU | | | | |
| Sibling URL impressions (cannibalization reference) | | | | |

Observed interpretation (fill at review time, one of):
- [ ] **Observed improvement** — {metric} moved {direction} by {amount}; control URLs {show/do not show} similar movement
- [ ] **Observed regression** — {metric} fell by {amount}
- [ ] **Insufficient evidence** — traffic/sales too low to judge; extend monitoring OR accept this article may not get enough traffic for a measurable verdict
- [ ] **Confounded** — {simultaneous change} prevents attribution

### T+14 ({YYYY-MM-DD})

Repeat observations. At T+14 also check cannibalization: did sibling URLs lose impressions on queries where this experiment gained? If total cluster clicks stayed flat/grew, note as redistribution (benign). If total cluster clicks fell, flag.

### T+30 ({YYYY-MM-DD})

Final checkpoint. Report observed changes vs pre-revision baseline. Apply pre-registered thresholds as a STARTING POINT:
- Pre-registered pass threshold: {e.g. "cluster clicks flat or higher AND cart-adds within -20% of baseline"}
- Pre-registered fail threshold: {e.g. "cluster clicks -20%+ OR cart-adds -30%+"}

**If actual data volumes are too low to meet either threshold, the honest review is "insufficient evidence" — not a forced verdict.** Record this explicitly in the review notes rather than forcing a pass/fail.

Rollback path if needed: `baselines/article-snapshots/{HANDLE}.pre-{expXXX}.html`

---

## Tracking available + missing

**Available:** {What can be measured — GSC URL metrics; Shopify product-level sales for linked SKUs; Shopify sessions landing on article; any UTM-attributed sessions}

**Missing (flagged as missing, not zero):**
- {Specific gap — e.g., "UTM parameters not added to in-body CTAs on this article; article-level attribution unavailable in Shopify last-touch model"}
- {Specific gap — e.g., "Wrong-fit returns + support enquiries not tagged by article source; cannot measure buying-confusion reduction"}

**Causal conclusions require control-URL comparison + sufficient data volume. The checkpoint report distinguishes observations from causal attribution.**

---

## Rollback

If a review returns "observed regression" with sufficient evidence AND the user decides to revert:

```bash
# Reinstate the pre-revision baseline
python3 scripts/push_body_html.py --article-id {ARTICLE_ID} \
  --body-file baselines/article-snapshots/{HANDLE}.pre-{expXXX}.html
```

Document the rollback decision + the metric that triggered it in this file (add a "Rollback" section).

---

## Visual-quality notes (if article has images)

| Image | Purpose | Verified source | Mobile-readable | Alt text present | Caption distinguishes illustration vs real install |
|---|---|---|---|---|---|
| {URL or caption} | {Help identify equipment / understand decision / etc.} | {Shopify product primary / original photo / etc.} | ✓/✗ | ✓/✗ | ✓/✗ |
