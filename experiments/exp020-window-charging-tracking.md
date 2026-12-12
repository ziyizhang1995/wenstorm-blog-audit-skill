# EXP-020 — Tracking Doc

**Article:** [`/blogs/guides/how-to-safely-run-ev-charger-through-window`](https://www.wenstormcharge.com/blogs/guides/how-to-safely-run-ev-charger-through-window)
**Shopify article_id:** `692562362657`
**Experiment ID:** `EXP-020` (`CONVERSION_UI_RESTRUCTURE`)
**Push series:** 2026-11-05 → 2026-11-06 (multi-step edits)
**Push timestamp (image-first selector, the primary conversion change):** 2026-11-06T08:14:58-05:00 (13:14:58 UTC)

---

## Pre-redesign baseline (owner-audited)

From owner's Shopify Analytics review on 2026-11-06, before the image-first selector was pushed:

| Metric | Pre-EXP-020 baseline |
|---|---:|
| Landing-page sessions | 142 |
| Bounce rate | 87.3% |
| Sessions with cart additions | 0 |
| Sessions reaching checkout | 0 |
| Sessions completing checkout | 0 |

Measurement window not stated; treat as "recent trailing window ending on the day of the owner audit."

---

## What changed (11 sequential edits over 48h)

| # | Change | When |
|---|---|---|
| 1 | Deleted 3-paragraph intro ("If you rent and park outside… Thousands of apartment renters do it every night") | 2026-11-06 |
| 2 | Removed mid-article `<!-- ws-buy-card: level-2 -->` marker | 2026-11-06 |
| 3 | **Text-heavy outlet selector inserted after TL;DR** — routes 120V to the two Renter Kits, 240V to L2 (ghost CTA) | 2026-11-06 |
| 4 | Step 1 weight paragraph condensed (2 paragraphs → 1); removed unverified "Less heat buildup at the plug connection" bullet | 2026-11-06 |
| 5 | "Right Charger for Window Charging" H2 trimmed — L2 text-link + Solution Finder replaced with back-to-top link | 2026-11-06 |
| 6 | Deleted entire "Which charging port does your EV have?" H2 section (5,164 chars — dual renter-kit cards consolidated into the top selector) | 2026-11-06 |
| 7 | Deleted final article-bottom L2 text-link | 2026-11-06 |
| 8 | **Text-heavy selector REPLACED with image-first design** — 2 product-photo cards using real Shopify CDN URLs, 4:3 aspect, whole card clickable, big prices ($269.98 / $305.98), filled blue CTAs | 2026-11-06T08:14:58-05:00 |
| 9 | "Already have an outlet within reach? Shop portable chargers only" ghost-button to `/collections/portable-ev-charger/region-us` added | 2026-11-06 |
| 10 | L2 edge-case section demoted to `<h3>` with a text link (not a card) | 2026-11-06 |
| 11 | Safety footnote under the cards deleted (owner follow-up) | 2026-11-06 |

Baseline body: 32,986 chars → final: 32,402 chars.

**NOT a clean single-variable experiment.** T+30 cannot isolate which of the 11 edits drove any observed delta. Primary measurement intent is "did the aggregate redesign improve the 142-session / 87.3% bounce / 0-ATC baseline the owner audited."

---

## Comparison template

### T+7 (2026-11-13)

Pull same metrics as baseline. GSC data via Admin API; Shopify data via ShopifyQL (same pull path the owner used for EXP-009 T+7).

| Metric | Pre-EXP-020 baseline | T+7 (28-d) | Δ | Notes |
|---|---:|---:|---:|---|
| Landing-page sessions | 142 | | | |
| Human sessions | — | | | New — bot-filter Shopify segmentation |
| Bounce rate | 87.3% | | | Goal: ≥5pp drop |
| Avg session duration | — | | | Should grow — image-first card adds scroll depth |
| Sessions with cart additions | 0 | | | Even 1 is directionally meaningful |
| Sessions reaching checkout | 0 | | | |
| Sessions completing checkout | 0 | | | |
| GSC impressions, 28-d | — | | | Owner to cross-check against sitewide GSC pull |
| GSC clicks, 28-d | — | | | |
| GSC avg position | — | | | |
| **Sibling cannibalization — apartment cluster** | — | | | Check `/apartment-charging`, `/apartment-ev-charging`, `/how-to-charge-ev-at-rental-home-apartment-2026-us`, `/ev-charging-stations-for-apartments-complete-guide-2026` — if any dropped while EXP-020 gained, flag |

### T+14 (2026-11-20)

Repeat. Cannibalization gate: if the 4 apartment-cluster siblings dropped in impressions while EXP-020 gained, note redistribution; only flag concern if TOTAL cluster clicks fell.

### T+30 verdict (2026-12-06)

Pass criteria (set in advance so they can't drift):

- **Pass:** landing sessions flat or up vs the 142-baseline AND bounce rate drops ≥5pp, OR ≥1 attributable cart-add from the new selector CTAs
- **Fail:** sessions ≥20% below the 142-baseline AND bounce rate unchanged or worse, with 0 cart-adds through T+30
- **Inconclusive:** anything in between

---

## Known measurement gaps / confounds

1. **Not a single-variable experiment.** 11 sequential edits in 48h. The image-first selector (edit #8) is the biggest-leverage change but the other 10 compound. Treat the verdict as "did the aggregate redesign help," not "did the image-first selector specifically help."
2. **L1 PDP 16A claim still unverified** (`project_wenstorm_l1_charger_facts`). The two Renter Kits bundle this L1. If engineering ships a PDP correction mid-measurement, that's a new confound — note the date in the T+14 or T+30 column.
3. **Product-level cart-add attribution requires ShopifyQL** (same gap documented in EXP-009 T+7). The per-SKU cart-add count for J1772 Renter Kit / Tesla-NACS Renter Kit / L2 Portable cannot be pulled programmatically from this session — owner-manual pull via ShopifyQL (same path used for EXP-009) is the current path.
4. **The prior 142-session baseline window** isn't stated precisely. Treat the T+7 / T+14 / T+30 comparisons as "trailing 28-d after push" vs "owner-cited 142-session reference."

---

## Rollback

Pre-EXP-020 snapshot to be committed to `baselines/article-snapshots/` at first checkpoint. If T+30 verdict is Fail and we decide to revert:

```bash
# Fetch the pre-EXP-020 baseline
curl -L -o /tmp/rollback.html https://raw.githubusercontent.com/ziyizhang1995/wenstorm-migration/baselines/article-snapshots/baselines/article-snapshots/how-to-safely-run-ev-charger-through-window.pre-exp020.html

# Push via Admin API
python3 scripts/blog-schema-patch/push_body_html.py \
  --article-id 692562362657 \
  --body-file /tmp/rollback.html
```

A partial rollback (keep the image-first selector, revert other edits) is also possible if a specific section is identified as the regression driver.

---

## Checkpoints — calendar + scheduled prompts

| Date | Milestone | Cron fires at |
|---|---|---|
| **2026-11-13 (T+7)** | Indexing + early conversion signal | 09:17 local |
| **2026-11-20 (T+14)** | Early signal + cannibalization gate | 09:17 local |
| **2026-12-06 (T+30)** | Verdict | 09:17 local |

Durable one-shot crons scheduled via CronCreate in this session.
ICS: `reports/seo_experiments/exp020-checkpoints.ics` — import into any calendar.

---

## T+7 checkpoint — DATA APPENDED (recorded 2026-11-14, 1 day late vs 2026-11-13 due)

**GSC window:** 28-d ending 2026-11-11 (3-day freshness buffer). Push date was 2026-11-06, so ~5 days of post-push signal in the window, 23 days pre-push. Raw JSON: `output/gsc_exp020_t7_2026-11-14.json`.

### Target performance

| Metric | Pre-EXP-020 baseline (Shopify sessions) | T+7 GSC (28-d) | Notes |
|---|---:|---:|---|
| **Impressions** | — | **1,516** | Strong visibility |
| **Clicks** | — | **79** | Highest-click cluster article |
| **CTR** | — | **5.21%** | Exceptional — more than 2× the typical page-1 CTR |
| **Avg position** | — | **4.31** | Top-5 page-1 ranking |

### Cluster + cannibalization gate

| URL | T+7 impressions | T+7 clicks | Pos | Notes |
|---|---:|---:|---:|---|
| **Target: `/how-to-safely-run-ev-charger-through-window`** | **1,516** | **79** | 4.31 | Carries 72% of cluster impressions, 95% of cluster clicks |
| Sibling: `/apartment-charging` | 155 | 0 | 7.92 | |
| Sibling: `/apartment-ev-charging` | 0 | 0 | — | 0 impressions — either not indexed or deindexed; needs investigation |
| Sibling: `/how-to-charge-ev-at-rental-home-apartment-2026-us` | 379 | 4 | 8.59 | |
| Sibling: `/ev-charging-stations-for-apartments-complete-guide-2026` | 50 | 0 | 10.12 | |
| **CLUSTER TOTAL (5 URLs)** | **2,100** | **83** | | |

**Cannibalization gate: NO CONCERN.** Target doesn't compete with the apartment-cluster siblings on query-level data; the siblings serve different informational intent ("can I charge in my apartment" vs "how do I run a cord through my window"). The `/apartment-ev-charging` 0-impression state is a separate indexing concern unrelated to EXP-020 — flag for a sitewide GSC audit, not as cannibalization.

### Tracked-query gap (same pattern as EXP-008 / EXP-019)

All 6 tracked queries from the tracking doc baseline show 0 impressions on the target:

| Tracked query | Impressions |
|---|---:|
| `ev charger through window` | 0 |
| `charge ev through window` | 0 |
| `window ev charger` | 0 |
| `run ev charger through window` | 0 |
| `apartment window ev charger` | 0 |
| `ev charging through window` | 0 |

**Actual top queries driving the 1,516 impressions** (long-tail, none matching the tracked vocabulary):

| Query | Impressions | Clicks | Position |
|---|---:|---:|---:|
| `car window cable pass through` | 6 | 1 | 5.3 |
| `window` | 2 | 0 | 4.0 |
| `casement window` | 1 | 1 | 4.0 |
| `front door` | 1 | 1 | 5.0 |
| `an open window` | 1 | 0 | 3.0 |
| `ev charger wall pass through` | 1 | 0 | 11.0 |
| `ev charging cable pass through` | 1 | 0 | 9.0 |
| (bulk from unlisted long-tail queries) | ~1,500 | ~75 | |

The article is clearly winning (1,516 imp / 79 clk / pos 4.31 / 5.21% CTR is excellent) but the win is spread across a long tail of "pass through" and "window + charging" variants, not the tracked 6-query list. Same lesson as EXP-008 and EXP-019: the pre-push tracked query list often doesn't survive contact with actual searcher vocabulary.

### Shopify Analytics (owner must pull — not programmatically accessible)

Pre-push baseline was: **142 sessions / 87.3% bounce / 0 cart additions / 0 checkouts** over an unstated window.

Owner to pull the same metrics for the 5-day post-push window (2026-11-06 → 2026-11-11) OR the 8-day post-push window (2026-11-06 → 2026-11-14) and append to the T+7 table. Decision rules at T+14 / T+30 depend on bounce/duration/ATC movement, not GSC alone — GSC is strong but we cannot attribute conversions from this session.

### Interpretation

**Positive signal on visibility:** 1,516 impressions in a 28-d window (mostly pre-push) with a top-5 position and 5.21% CTR is an exceptional ranking profile. The post-push window is too small (5 days) to distinguish pre vs post contribution — T+14 (2026-11-20) will be the first clean read with ~2 weeks of post-push data dominating the window.

**Action before T+14:** owner to pull Shopify for the 8-day post-push window so we can see if the 87.3% bounce is improving. Without that number the GSC signal alone can't tell us whether the redesign changed reader behavior — only that the article is getting found.
