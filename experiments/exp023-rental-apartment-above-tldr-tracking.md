# EXP-023 — Rental/Apartment Charging Guide: Above-TL;DR Buy-Box + Scenario A Link + L1 Neutralization

**Article:** `/blogs/guides/how-to-charge-ev-at-rental-home-apartment-2026-us` (article_id 693388837153)
**Experiment type:** conversion + safety — buy-box placement, missing-link fix, L1 claim neutralization
**Launched:** 2026-11-08T00:09:37-05:00
**Hypothesis:** Moving an image-led L2 buy-box above the TL;DR and fixing Scenario A's missing product link will raise article → ATC from the current 0% (73 landing sessions / 0 ATC / 0 checkouts over the trailing 90 days per owner's audit). Dual-connector presentation (J1772 + NACS) avoids defaulting all readers to NACS.

## Variables changed in Phase 1

Phase 1 bundles **three** related changes:
1. Above-TL;DR dual-connector buy-box injected (image + copy + separate NACS/J1772 CTAs)
2. Scenario A's existing WenStorm recommendation gets its missing product link (bug fix, not a redesign)
3. L1 product promotions removed (2 renter-kit cards + "16A Level 1" naming defense + closing kit-upsell paragraph) — safety neutralization, not a conversion variable

The confound: a lift in ATC can't be cleanly attributed to #1 alone. The L1 removal is a safety imperative, not a conversion experiment, so its trade-off vs any L1 ATC lift (which was zero per baseline) is accepted.

## UTM attribution

Three distinct UTM content tags enable funnel separation:
- `utm_content=rental-above-tldr-v1-nacs` — above-TL;DR NACS CTA
- `utm_content=rental-above-tldr-v1-j1772` — above-TL;DR J1772 CTA
- `utm_content=rental-scenario-a-fix-v1` — Scenario A link (was previously plain text; new attribution)

Common campaign tag: `utm_campaign=rental-apartment-guide`

## Baseline (owner's Shopify audit, 2026-11-07)

- **30-day window (Oct 8 – Nov 7, 2026):** 22 landing sessions · 100% bounce · 0 add-to-cart sessions
- **90-day window:** 73 landing sessions · 69 bounces · 0 ATC · 0 completed checkouts
- **Traffic source split:** 36 search / 37 direct (90-day)
- **Interpretation:** 100% bounce / 0 session duration warrants a tracking integrity check before concluding content is the sole lever. Still, 0 ATC over 90 days with 73 sessions is a real observation.

## L1 safety context (owner-directed, 2026-11-07)

Pre-existing memory `project_wenstorm_l1_charger_facts` flags WenStorm's L1 product's "16A on NEMA 5-15" claim as requiring engineering confirmation (a standard 15A circuit only permits 12A continuous per NEC 625.42 / NEC 210). Owner chose option (b): remove both L1 renter-kit purchase recommendations entirely from this article. General L1 charging education (12A continuous on 15A circuit, 2–5 mi/hr range, DOE references) is preserved — only the WenStorm-branded L1 product recommendations are gone. Reinstate only after engineering verification of actual current-limiting, plug rating, and certification.

## Changes removed from body

- `<a href="/products/j1772-renter-ev-charging-kit">` and its full product card (Scenario C)
- `<a href="/products/tesla-nacs-renter-ev-charging-kit">` and its full product card (Scenario C)
- Paragraph defending the "16A Level 1" model designation
- Closing "Both variants pair a portable Level 1 charger..." paragraph

## Pre/post snapshots

- Pre-edit: `/tmp/rental_apt_PRE.html` (35,810 chars) — captured 2026-11-07 pre-push
- Post-edit: `/tmp/rental_apt_POST.html` (35,852 chars local / 35,896 live after Shopify HTML normalization)

## Checkpoint cadence

| Date | Milestone | Data to pull |
|---|---|---|
| 2026-11-15 | **T+7 early read** | Shopify landing sessions since 2026-11-08, ATC count split by 3 UTM tags, GSC impressions/clicks delta |
| 2026-11-22 | **T+14 primary read** | Full 14-day funnel per UTM; decide whether above-TL;DR or Scenario A link is pulling clicks |
| 2026-12-08 | **T+30 stabilized read** | Verdict on Phase 1; decide Phase 2 scope (potentially: combine Outlet Audit + Portable Fit sections, trim the 4,400-word article toward the owner's proposed 7-step order) |

## Decision rules

- **≥2 ATCs attributed to any `rental-above-tldr-v1-*` tag by T+14** → above-TL;DR placement wins; keep + move to Phase 2 restructure
- **≥2 ATCs to `rental-scenario-a-fix-v1` but 0 at above-TL;DR** → readers are scroll-deep; investigate whether above-TL;DR is being bounced (CWV check) or whether information intent dominates
- **0 ATCs across all tags at T+14** → investigate traffic-intent split (informational vs purchase) + GSC reconciliation + tracking integrity

## Out of scope (deferred to Phase 2+)

Per owner's section-3 framing (one focused experiment first):
- Reorganize article into proposed 7-step order (TL;DR → outlet decision + product → outlet identification → landlord → scenarios → state laws → FAQ)
- Shorten overlapping "Start With an Outlet Audit", "When a Portable Charger Is the Right Fit", and "Our Take" sections
- GSC vs Shopify session reconciliation + tracking integrity audit

## Open engineering + product-catalog action items (NOT this article's scope)

Per owner's framing: "Treat the Level 1 specification discrepancy as a separate engineering and product-catalog issue requiring resolution — not merely a blog-copy issue."

- [ ] Engineering to verify WenStorm L1 charger's actual continuous-current ceiling under sustained EV load
- [ ] Engineering to confirm the plug rating (NEMA 5-15 vs 5-20) and compatible circuits
- [ ] Product catalog: update the `/products/j1772-renter-ev-charging-kit` and `/products/tesla-nacs-renter-ev-charging-kit` PDPs if the 16A claim is unsupported — these kits are still buyable at their PDP, they're just no longer recommended from this article
- [ ] After engineering sign-off, re-evaluate whether the L1 renter kits should return to the rental/apartment article with a qualified recommendation

Blog copy will remain product-neutral on L1 until catalog resolves.

---

## T+7 checkpoint — DATA APPENDED (recorded 2026-11-16, 1 day late vs 2026-11-15 due)

**GSC window:** 28-d ending 2026-11-13 (3-day freshness buffer). Push date was 2026-11-08, so ~5 days of post-push signal in the window, 23 days pre-push. Raw JSON: `output/gsc_exp023_t7_2026-11-16.json`.

### Movement vs the first pull (prior entry above, window ending 2026-11-11)

| URL | T+7 first pull (→ 2026-11-11) | T+7 (→ 2026-11-13) | Δ | Notes |
|---|---:|---:|---:|---|
| Target: `how-to-charge-ev-at-rental-home-apartment-2026-us` | — | **423 imp / 5 clk / 1.18% / pos 8.70** | first ever recorded for this URL | Target has indexed cleanly — strong impression base |
| Sibling: `/apartment-charging` | — | 138 imp / 0 clk / pos 8.03 | — | |
| Sibling: `/apartment-ev-charging` | 0 | **0 imp** | flat | Still deindexed-looking; same anomaly flagged on EXP-020 T+7 and EXP-022 T+7 |
| Sibling: `/ev-charging-stations-for-apartments-complete-guide-2026` | — | 53 imp / 0 clk / pos 9.96 | — | |
| **Cluster total** | — | **614 imp / 5 clk** | | Target carries 69% of cluster impressions, 100% of cluster clicks |

### Target top-10 queries (all driving the 423 impressions)

| Query | Impressions | Clicks | Position |
|---|---:|---:|---:|
| `level 2 charging rental` | 10 | 0 | 25.9 |
| `charging included rental` | 8 | 0 | 35.6 |
| `siemens level 2 charger rental` | 4 | 0 | 17.8 |
| `inadequate charging outlets in short term rentals` | 2 | 0 | 11.5 |
| `can i install an ev charger in a rental property` | 1 | 0 | 10.0 |
| `ev charging for rental properties` | 1 | 0 | 29.0 |
| `ev charging maintenance for vacation rentals` | 1 | 0 | 23.0 |
| `ev charging repairs for vacation rentals` | 1 | 0 | 13.0 |
| `how do people charge an ev in an apartment or condo` | 1 | 0 | 4.0 |
| `rentals with ev charger` | 1 | 0 | 40.0 |

The top-10 accounts for only 30 of 423 impressions — the remaining 393 are long-tail queries each under 1 impression. The article is finding a wide fan of rental-and-apartment-charging reader intents.

### UTM-tagged ATC attribution (Shopify — owner must pull)

The 3 UTM tags from the EXP-023 push are:
- `utm_content=rental-above-tldr-v1-nacs` — above-TL;DR card, NACS CTA
- `utm_content=rental-above-tldr-v1-j1772` — above-TL;DR card, J1772 CTA
- `utm_content=rental-scenario-a-fix-v1` — Scenario A inline product link

**Not programmatically accessible from this session.** Owner to pull from Shopify Admin:
1. Sessions landing on `/blogs/guides/how-to-charge-ev-at-rental-home-apartment-2026-us` with each `utm_content` value above since 2026-11-08
2. Cart-adds on `level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs` (both variants) attributable to the article
3. Bounce rate + avg session duration for the same cluster of sessions

### Decision rule at T+7

Pre-defined rule: **≥2 ATCs attributed to any above-tldr tag = flag early-signal-positive.**

- GSC side: **Cannot evaluate yet.** Target has 5 clicks across the 28-d window but no attribution between pre-push and post-push slices without Shopify data.
- Shopify side: **Owner pull pending.**

**Status: INCONCLUSIVE — awaiting Shopify UTM pull.** The GSC side is encouraging (strong impression base, long-tail reader-fan, no cluster cannibalization) but the conversion signal (the actual ATC count attributable to the new UTM tags) is the deciding factor for the early-signal-positive flag.

### Cannibalization gate

**No concern.** Target carries 69% of cluster impressions and 100% of cluster clicks. Siblings are not losing to the target — they're just low-traffic independently. The `/apartment-ev-charging` 0-impression state persists across all three T+7 checkpoints I've pulled this week (EXP-020, EXP-022, EXP-023) — this is a sitewide indexing anomaly, not a cannibalization effect caused by EXP-023.

### Action before T+14 (2026-11-22)

1. **Owner to pull Shopify UTM data** for the 3 tags above so the early-signal-positive rule can be evaluated.
2. **Owner to consider a sitewide indexing audit** on `/apartment-ev-charging` (and any other URLs showing 0 impressions in a 28-d GSC window). The recurring 0-impression finding across 3 unrelated articles is the strongest signal we've seen this week that something needs attention.

**Raw JSON:** `output/gsc_exp023_t7_2026-11-16.json`
