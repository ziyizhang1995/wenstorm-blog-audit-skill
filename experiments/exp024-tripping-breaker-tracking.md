# EXP-024 — ev-charger-tripping-breaker — Pilot of purchase-intent-blog-audit v2.0

> **Tracking backfilled 2026-12-12 12:22 UTC.** The push went live 2026-12-12T08:36:30Z, but the publish-and-track clerical steps (registry row, canonical baselines, tracking doc, handle-list append) never ran in the pilot session. This doc restores the audit trail.

## Metadata

| Field | Value |
|---|---|
| Experiment ID | EXP-024 |
| Article handle | `ev-charger-tripping-breaker` |
| Live URL | https://www.wenstormcharge.com/blogs/guides/ev-charger-tripping-breaker |
| Shopify article_id | 693565489441 |
| Shopify blog_id | 121570885921 |
| Experiment type | full-restructure-pilot (v2.0 skill shakedown) |
| Push timestamp (UTC) | 2026-12-12T08:36:30Z |
| Byline | WenStorm (safety-adjacent carve-out — electrical troubleshooting) |

## Context

This was the **first article published through the rewritten purchase-intent-blog-audit skill v2.0**. Two purposes bundled:
1. Apply the new framework to a real article the owner flagged as underperforming.
2. Pressure-test the skill — surface what v2.0 got right and what needed v2.1 / v2.2 adjustments.

The pilot drove the subsequent skill improvements:
- **v2.1** (same day) — centralized product-spec reference (`.claude/skills/_shared/product_spec_references.yaml`) after the pilot surfaced spec-drift risk across articles.
- **v2.2** (same day) — Rule 6 (Keyword Preservation) after the pilot's full restructure raised the question of how much keyword loss is acceptable on a 22% content reduction.

## Changes applied in this revision

Owner 8-point review drove a full restructure. Change summary:

1. **Scenario-first TL;DR** — leads with "Which of these three scenarios are you in?" instead of causal taxonomy.
2. **Decision tree before technical deep-dive** — most readers need the scenario-to-action mapping before they care about why.
3. **Section A/B conceptual split** — safety / electrical triage (A) ahead of product recommendation (B), reflecting the v2.0 output format.
4. **Stronger buy-box placement** — moved above the first H2 instead of mid-article, per `[[feedback_buy_box_placement]]`.
5. **Byline changed to WenStorm** — invoked the safety-adjacent carve-out per `[[feedback_never_team_author_byline]]` (electrical troubleshooting is safety-adjacent; persona byline removed).
6. **Lengthy editorial disclaimer removed** — the prior `<em>Educational content, not electrical or insurance advice. This article has not been reviewed by a licensed electrician…</em>` header is now a flagged pattern under the v2.0 Rule 2 disclaimer policy. Replaced with a scenario-specific safety notice below the TL;DR (per the v2.0 revised policy in `[[feedback_never_team_author_byline]]`).
7. **ws-buy-card markers for schema** — replaced any hand-authored inline buy-boxes with `<!-- ws-buy-card: HANDLE -->` markers so Product JSON-LD renders (per `[[feedback_buy_box_schema_required]]`).
8. **FAQ reorganized** to answer scenario-specific questions, not cause-specific questions.

Net body delta: **−5,458 chars (−22.4%)**. Removed length was mostly the heavy disclaimer header + duplicative electrical-code prose that the new structure made redundant.

## Snapshots

| State | File | Bytes | SHA256 |
|---|---|---:|---|
| Pre-pilot (TRUE baseline) | `baselines/article-snapshots/ev-charger-tripping-breaker.pre-exp024.html` | 24,332 | `dc9db9f61c5acc54ff5dad502495d7bc5664039e0052d9e71b6d3ca0eeac457b` |
| Post-push (live state) | `baselines/article-snapshots/ev-charger-tripping-breaker.post-exp024.html` | 18,874 | `a264110a1de56cd1c0172e7e1c75e6002ffc6279d2152bbe9592ce29cbdf2b0f` |

The three rollback snapshots in `scripts/blog-schema-patch/rollback/tripping-breaker-*` are preserved as-is for audit:
- `tripping-breaker-pre-pilot-20261212-081420.html` — captured 2026-12-12T08:14:20Z (dry-run #1)
- `tripping-breaker-pre-pilot-20261212-081527.html` — captured 2026-12-12T08:15:27Z (dry-run #2, duplicate content)
- `tripping-breaker-pre-v2-push-20261212-083413.html` — captured 2026-12-12T08:34:13Z (immediately before the final push)
- `tripping-breaker-prepared-20261212-081420.html` — v1 prepared body (never pushed — superseded by v2)
- `tripping-breaker-prepared-20261212-081527.html` — v1 prepared body re-attempt (never pushed)
- `tripping-breaker-prepared-v2-20261212-082651.html` — v2 prepared body (pushed; further 350-char tweak applied between this and the final live state at 08:36:30Z)

## Baseline metrics

**GSC / GA4 baselines were NOT captured at push time** (that's what this backfill is restoring). Pull a fresh 28-day baseline on the day this doc is read and record it below for retrospective comparison with T+7 / T+14 / T+30:

| Metric | 28-day BEFORE (pre-push window: 2026-11-14 → 2026-12-11) | Source |
|---|---|---|
| GSC impressions | TODO | GSC property https://www.wenstormcharge.com |
| GSC clicks | TODO | GSC |
| GSC CTR | TODO | GSC |
| GSC avg position | TODO | GSC |
| GA4 organic landing sessions | TODO | GA4 |
| GA4 engaged sessions | TODO | GA4 |
| GA4 purchases attributed | TODO | GA4 |
| GA4 revenue attributed | TODO | GA4 |

## Checkpoint windows (treat as review dates, NOT verdict dates)

| Checkpoint | Date (UTC) | Review focus |
|---|---|---|
| T+7 | 2026-12-19 | Initial impression / click trend; detect catastrophic ranking loss from the 22% content cut |
| T+14 | 2026-12-26 | CTR verdict; byline change impact on any brand-query CTR |
| T+30 | 2027-01-11 | Purchase attribution via GA4 (cross-reference with EXP-022 IONIQ 5 + EXP-023 NEMA 14-50 which published the same week) |

## Known confounds

- **Same-session confounds:** EXP-022 (IONIQ 5) published 2026-12-12 10:47 UTC and EXP-023 (NEMA 14-50) published 2026-12-12 11:45 UTC + 12:00 UTC. All three pushed in a 4-hour window. Cross-article referral attribution is confounded.
- **PDP spec change:** 32A Portable Charger variant_description metafields updated 2026-12-12 09:47 ET to new 25–35 canonical phrasing. Any attribution from this article → that PDP will reflect the new PDP wording.
- **Byline change confound:** the Marcus Chen → WenStorm byline change (via `custom.author_name` metafield id=48559696412961, same date) could independently affect brand-query CTR.
- **Content-cut magnitude:** −22% body size is large enough that Google may re-crawl aggressively before settling. Expect ranking noise in the first 7-10 days.
- **No pre-push GSC baseline:** this doc requests a retroactive 28-day pull. If the actual push traffic is already in the window, that will dilute the "before" measurement.

## Rollback

```
# Local rollback
cp baselines/article-snapshots/ev-charger-tripping-breaker.pre-exp024.html \
   scripts/blog-schema-patch/rollback/tripping-breaker-rollback-$(date -u +%Y%m%d-%H%M%S).html

# Push rollback via Admin API (adapted from revise_tdoa_gen3.py pattern):
python3 -c "
import sys; sys.path.insert(0, 'scripts/blog-image-swap')
from blog_image_swap import load_env, get_config, api_put
load_env(); store, token = get_config()
body = open('baselines/article-snapshots/ev-charger-tripping-breaker.pre-exp024.html').read()
print(api_put(store, token, 'blogs/121570885921/articles/693565489441.json',
              {'article': {'id': 693565489441, 'body_html': body}}))
"
```

## Related memory references

- `[[project_blog_keyword_density_audit_skill]]` — Rule 6 came out of this pilot
- `[[feedback_never_team_author_byline]]` — safety-adjacent exception revised 2026-12-11 (same day), the new policy applied here
- `[[feedback_buy_box_schema_required]]` — ws-buy-card marker requirement applied in step 7
- `[[feedback_buy_box_placement]]` — primary buy-box above first H2 applied in step 4

## Status

| Field | Value |
|---|---|
| T+7 | pending (2026-12-19) |
| T+14 | pending (2026-12-26) |
| T+30 | pending (2027-01-11) |
| Baseline GSC/GA4 | **TODO** — pull 28-day window ending 2026-12-11 and fill the metrics table above |
