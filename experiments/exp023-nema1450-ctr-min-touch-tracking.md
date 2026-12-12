# EXP-023 — nema-14-50-ev-charger-guide — tracking

**Type:** CONVERSION_CTR_MINIMUM_TOUCH
**Push:** 2026-12-12T11:45:37Z
**Live:** https://www.wenstormcharge.com/blogs/guides/nema-14-50-ev-charger-guide
**article_id:** 690586943777  **blog_id:** 121570885921

## Primary buying question
Already have a NEMA 14-50 outlet — do I buy a complete portable Level 2 charger, or a Tesla NEMA 14-50 adapter if I already own a Tesla Mobile Connector?

## Changes
1. **Meta description** (via global.description_tag metafield id=46052928618785): previously 214 chars, now 155 chars — *"Charging your EV with a NEMA 14-50 outlet? Compare portable Level 2 chargers and Tesla Mobile Connector adapters, charging speeds and compatibility."* `summary_html` intentionally untouched.
2. **32A wording** clarified to match owner-approved phrasing (removes self-contradictory "fixed maximum" + "can draw less" pattern).
3. **3 generic Level 2 mi/hr claims** aligned with 25-35 canonical per 2026-12-12 PDP update.
4. **6 "mph" cells** in comparison table rewritten as "miles per charging hour" (per-amperage NUMBERS preserved as legit different-class calculations).
5. **NO UTM additions** — organic attribution preserved per owner directive.
6. **NO scenario preface** — existing scenario split sufficient.

## Preserved (byte-identical)
URL, handle, H1, all 15 H2s, TL;DR (49 words), both buy-box scenarios + their 5 product CTAs, images, author byline, article excerpt (summary_html).

## Keyword preservation (Rule 6, v2.2)
0 HARD FLAGS. All 5 primary keywords at identical count:
- NEMA 14-50: 60 → 60
- 14-50: 69 → 69
- 14-50 outlet: 14 → 14
- EV charger: 11 → 11
- EV charging: 17 → 17

Intentional substitutions logged: mph (7→0), mi/hr (1→0), "25 mph" (1→0). Replacements: "miles per charging hour" (0→7), "25–35" (0→3). See `blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.meta.md` for full table.

## Baseline (28-day window ending 2026-12-09)

| Metric | Value | Status |
|---|---|---|
| GSC impressions | 13,530 | Verified |
| GSC clicks | 30 | Verified |
| Organic CTR | 0.22% | Verified — **optimization target** |
| Avg search position | 9.8 | Verified |
| GA4 organic landing sessions | 35 | Verified |
| Product CTA clicks | unverified | Pending GA4 event setup |
| Add-to-cart events | unverified | Pending Shopify attribution validation |
| Attributed purchases | 0 | Verified |
| Attributed revenue | $0 | Verified |

## Review dates
- **T+7: 2026-12-19** — CTR verdict (meta description is isolatable — if CTR lifts it's attributable)
- **T+14: 2026-12-26** — early cart-add trend
- **T+30: 2027-01-11** — multi-factor conversion review

## Known confounds
See `seo_experiment_registry.csv` row for EXP-023 — PDP same-day update, EXP-022 same-day, holiday season, missing click tracking.

## Primary hypothesis
Adding an owner-approved meta description to a previously-descriptionless article lifts organic CTR from 0.22% to 0.8-1.5% range without changing ranking signals. Keyword preservation table confirms zero primary-keyword loss. If CTR doesn't lift by T+7, the hypothesis is wrong AND the next revision should examine the title tag + GSC query-specific ranking signals.

## Analytics gap (separate backlog item)
Proposed reusable `blog_product_click` GA4 event implementation via `snippets/blog-buy-card.liquid` theme edit. Not implemented in this push — would enable per-article conversion attribution for future experiments. See EXP-023 push script output for the proposed implementation.

## Rollback
```
cp scripts/blog-schema-patch/rollback/nema1450-pre-min-touch-20261212-113353.html /tmp/rollback.html
# Then push /tmp/rollback.html via the same revise script in --push mode after inverting the anchor replacements,
# OR via a direct api_put with the file content.
```
