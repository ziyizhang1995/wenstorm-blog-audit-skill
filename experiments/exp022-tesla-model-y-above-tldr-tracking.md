# EXP-022 — Tesla Model Y Guide: Above-TL;DR Buy-Box + NACS Deeplink

**Article:** `/blogs/guides/tesla-model-y-home-charging-guide` (article_id 693583282465)
**Experiment type:** conversion — buy-box placement + variant-preselection deeplink
**Launched:** 2026-11-07T12:05:00-05:00
**Hypothesis:** Moving the product card above-the-fold (immediately after TL;DR) and deeplinking to the NACS variant will raise the article → add-to-cart rate from the current 0% (65 landing sessions / 0 ATC over the trailing 90 days per owner's Shopify audit on 2026-11-07).

## Variables changed (single-variable discipline flagged below)

Phase 1 intentionally bundles **three** changes rather than one:
1. Buy-box moved from mid-article to directly below the TL;DR
2. CTA URL swapped from the generic PDP to a variant-preselected deeplink (`?variant=53041947410721`)
3. TL;DR tightened from 123 words to 84 words (verdict-structure)

The redesign confound: a lift in ATC can't be cleanly attributed to any one of the three. If this experiment reads strongly positive, a follow-up should isolate the dominant driver (most likely the placement move, per the owner's audit).

## UTM attribution

Both card anchors now carry:
```
utm_source=blog
utm_medium=article
utm_campaign=tesla-model-y-home-charging-guide
utm_content=above-tldr-v1
```

The `utm_content=above-tldr-v1` tag separates post-edit sessions from pre-edit sessions in Shopify + GA4. Pre-edit card had no UTM, so clicks before 2026-11-07 are untagged.

## Baseline (owner's Shopify audit, 2026-11-07)

- **30-day window (Oct 8 – Nov 7, 2026):** 38 landing sessions · 92.1% bounce · 0 add-to-cart sessions
- **90-day window:** 65 landing sessions · 0 add-to-cart sessions · 0 completed checkouts
- **Interpretation:** this is small-sample data. A ≥2 ATC in a 2-week window would be meaningful lift given the 0-baseline.

## Pre/post snapshots

- Pre-edit: `/tmp/model_y_PRE.html` (29,158 chars) — captured at 2026-11-07T11:05:29-05:00 pre-push
- Post-edit: `/tmp/model_y_POST.html` (29,170 chars local / 29,202 live after Shopify HTML normalization)

## Checkpoint cadence

| Date | Milestone | Data to pull |
|---|---|---|
| 2026-11-14 | **T+7 early read** | Shopify landing sessions since 2026-11-07, ATC count, GSC impressions/clicks delta |
| 2026-11-21 | **T+14 primary read** | Same + funnel attribution with `utm_content=above-tldr-v1` |
| 2026-12-07 | **T+30 stabilized read** | Verdict on lift; decide whether to run Phase 2 (combine 32A/48A sections, touchscreen-amperage consistency fix, L1 safety claim audit) |

## Decision rules

- **≥2 ATCs attributed to `utm_content=above-tldr-v1` by T+14** → lift confirmed, proceed to Phase 2
- **0 ATCs at T+14 AND landing sessions ≥ pre-edit baseline** → placement + deeplink are insufficient; investigate traffic-intent split (informational vs purchase)
- **Sessions down vs pre-edit baseline** → check Core Web Vitals (card above-the-fold shouldn't hurt LCP since image already had lazy-load; but verify)

## Out of scope (deferred to Phase 2+)

Per owner's section-6 framing: Phase 1 is one focused experiment. The following owner-identified improvements are deferred until Phase 1 has 2–3 weeks of data:
- Combine overlapping sections "How to Know Your Model Y's Maximum AC Amperage" and "Why Some Model Y Vehicles Charge at 32A and Others at 48A"
- Correct the touchscreen-amperage definitiveness inconsistency
- Trim FAQ 32A/48A repetition
- Replace detailed decision table with a shorter table
- De-emphasize charging theory, highlight WenStorm advantages (25 ft cable vs Tesla's 20 ft, ETL UL 2594, IP55, 2-yr warranty)

## Related safety flag (unchanged this push)

Owner's audit raised a pre-existing memory-tracked issue: WenStorm's L1 product listing advertises 16A continuous on NEMA 5-15, but a standard 15A circuit allows only 12A continuous. The L1 Portable is referenced in this article at offset ~18,869 as "consider the WenStorm Level 1 Portable (16A rating, standard NEMA 5-15)." Per memory `project_wenstorm_l1_charger_facts`, engineering must confirm auto-derating behavior before this specific claim can be promoted. **Left unchanged in Phase 1** to preserve single-variable experiment integrity; flag for engineering review on the product-page side.

## Experiment ID lineage

- **EXP-010** (2026-10-29) was a prior Model Y revision. This replaces that experiment's tracking as the post-image-fix baseline.

---

## T+7 checkpoint — DATA APPENDED (recorded 2026-11-15, 1 day late vs 2026-11-14 due)

### Target GSC — anomalous finding

| Metric | Pre-push baseline (owner audit) | T+7 (28-d → 2026-11-12) | Post-push-only (2026-11-07 → 2026-11-12) |
|---|---:|---:|---:|
| Shopify landing sessions | 38 | _owner to pull_ | _owner to pull_ |
| Shopify bounce | 92.1% | _owner to pull_ | _owner to pull_ |
| Shopify ATC | 0 | _owner to pull_ | _owner to pull_ |
| **GSC impressions** | _not captured at T+0_ | **0** | **0** |
| **GSC clicks** | _not captured at T+0_ | **0** | **0** |
| **GSC CTR** | _not captured at T+0_ | — | — |
| **GSC avg position** | _not captured at T+0_ | — | — |

### Anomaly flagged — zero GSC impressions in any window

**Finding:** Google Search Console returns **zero impressions, zero clicks** for the Tesla Model Y guide URL across 7-day, 28-day, AND 90-day windows, and across both `https://www.wenstormcharge.com/...` and `https://wenstormcharge.com/...` URL forms. A sitewide `contains` filter for `tesla-model-y-home-charging-guide` also returns no rows.

**This is NOT a URL-matching issue** — the identical GSC filter pattern has worked for every other EXP-### T+7/T+14 pull in this session (EXP-008, EXP-009, EXP-019, EXP-020, EXP-023, EXP-025).

**The article IS live and properly configured:**
- HTTP 200 on direct fetch
- `<link rel="canonical" href="https://www.wenstormcharge.com/blogs/guides/tesla-model-y-home-charging-guide">` — self-canonical, correct
- `<meta name="robots" content="max-snippet:-1, max-image-preview:large, max-video-preview:-1">` — allows indexing (these are display-control directives, not `noindex`)
- `<meta property="og:url">` matches canonical
- Published 2026-07-30 (~15 weeks ago); updated 2026-11-08 (buy-box image edit)

### Possible root causes (ordered by plausibility)

1. **Google crawled but chose not to index.** Common for low-authority pages on small sites with limited inbound links. Google can serve 0 impressions indefinitely even when the page is technically indexable.
2. **Recent major-edit triggered a recrawl event and the URL is in indexing limbo.** The 2026-11-07 EXP-022 push + the 2026-11-08 buy-box edit are both recent; Google may have temporarily removed from the index pending re-evaluation.
3. **Sitewide indexing pattern — this is NOT isolated to Model Y.** EXP-020 T+7 (2026-11-14 append) flagged the SAME anomaly for `/apartment-ev-charging` — 0 impressions in the same 28-d window. Two unrelated articles showing 0 impressions is a yellow flag for a larger indexing problem.
4. **Crawl budget starved.** If the WenStorm site publishes many new articles faster than Google re-crawls, newer articles can go unindexed while older ones dominate the budget.

### Verdict at T+7

**INCONCLUSIVE — but for reasons NOT caused by EXP-022.** The buy-box placement + NACS deeplink + UTM changes cannot be validated or invalidated by GSC data that doesn't exist. Shopify data (which Google-Analytics-adjacent tooling can capture independently of GSC indexing) is the only measurable signal right now and depends on the owner's manual pull.

### Recommended follow-up actions (owner-directed, NOT in EXP-022's scope)

1. **Run a sitewide indexing audit.** Query GSC's URL Inspection API (or the Search Console UI) for the Model Y article URL to see the specific "Not indexed" reason (if any). Candidates: `Duplicate without user-selected canonical`, `Discovered - currently not indexed`, `Crawled - currently not indexed`.
2. **Count how many WenStorm blog URLs have 0 GSC impressions over 28 days.** If >10% of the blog corpus shows 0 impressions, this is a sitewide indexing problem that needs addressing (XML sitemap freshness, internal-link density, recrawl requests).
3. **Owner to pull Shopify analytics for the same 7-day window** so EXP-022's UTM attribution (if any sessions did land via `utm_content=above-tldr-v1`) can be isolated from the GSC-indexing issue.

### What this means for the T+7 decision rule

The pre-defined rule was: "≥2 ATCs attributed to the tag" = flag early-signal-positive. That rule assumed GSC data existed to cross-check sessions. Without Shopify data (owner-pull pending) AND with zero GSC impressions, no tag-attributable ATC signal can be measured yet.

**Not flagging early-signal-positive. Not flagging negative. Waiting for (a) owner's Shopify pull, (b) resolution of the GSC-indexing anomaly, both before T+14 (2026-11-21).**

**Raw JSON:** `output/gsc_exp022_t7_2026-11-15.json`
