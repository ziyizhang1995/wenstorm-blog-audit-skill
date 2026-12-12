# EXP-025 — can-you-use-extension-cord-ev-charger — Option B conversion + byline

## Metadata

| Field | Value |
|---|---|
| Experiment ID | EXP-025 |
| Article handle | `can-you-use-extension-cord-ev-charger` |
| Live URL | https://www.wenstormcharge.com/blogs/guides/can-you-use-extension-cord-ev-charger |
| Shopify article_id | 694593519905 |
| Shopify blog_id | 121570885921 |
| Experiment type | CONVERSION_SCENARIO_PREFIX_PLUS_BYLINE |
| Final push timestamp (UTC) | 2026-12-12T14:04:48Z |
| Byline (new) | WenStorm (safety-adjacent carve-out) |
| Byline (old) | `article.author`: Johnny Yao · `custom.author_name`: Erik Nyholm · in-body bio: Erik Nyholm |

## Why this experiment

Last article in the 5-URL pilot batch of the v2.2 purchase-intent-blog-audit skill. Audit returned:
- Section A: 21 PASS / 0 NEEDS_REVISION / 1 NEEDS_REVIEW (false neg) / 1 N/A — **clean**
- Section B: 3 PASS / 1 P1 NEEDS_REVISION / 2 NEEDS_REVIEW — **long path to first buy-box + no scenario copy around either marker**

Plus a byline cleanup issue surfaced outside the Section A/B framework:
- `article.author` field held `Johnny Yao` (not one of the 5 approved personas; appears to be author-account name leak into the Shopify article record)
- `custom.author_name` metafield held `Erik Nyholm` (approved persona) — but this is safety-adjacent electrical-code content, which the 2026-12-11 revised `[[feedback_never_team_author_byline]]` policy routes to the `WenStorm` brand byline instead of a persona
- In-body hard-coded author bio at 98% depth also attributed to Erik Nyholm with schema.org/Person markup

Option B was chosen (byline + scenario-prefix + safety notice; no re-architecture, no body-content trimming). The P1 long-path-to-buy-box finding was NOT addressed by moving a buy-box earlier because that would violate the article's safety editorial intent (reader needs the risk explanation before the purchase path).

## Changes applied

### Push 1 — 2026-12-12T14:01:35Z

1. `article.author` field: `Johnny Yao` → `WenStorm` (closes the JSON-LD author.name leak)
2. `custom.author_name` metafield (id=49741103235361): `Erik Nyholm` → `WenStorm`
3. Scenario-specific safety notice added below TL;DR (~390 chars, amber callout box):
   > **Safety notice:** wall-side extension cords between a household outlet and an EV charger can overheat under 12–40A continuous load. If you are considering that arrangement, read your EVSE manufacturer's instructions first — the manufacturer's position is what matters for warranty and insurance, not general internet advice.
4. Scenario-tagged intro paragraph added before `j1772-ev-extension-cable-level-2` buy-box:
   > **If you need a J1772 vehicle-side extension** — EVSE connector to car inlet, for any non-Tesla EV or any J1772-equipped Tesla via adapter — this is the WenStorm option:
5. Scenario-tagged intro paragraph added before `tesla-nacs-extension-cord-50a-240v` buy-box:
   > **If you need a NACS / Tesla vehicle-side extension** — Tesla Mobile Connector output or NACS DC cable to car inlet — this is the WenStorm option:

### Push 2 — 2026-12-12T14:04:48Z (bio-block addendum)

6. In-body author bio block at 98% depth: `schema.org/Person` + "Written by **Erik Nyholm**, EV Charging Specialist at WenStorm..." → `schema.org/Organization` + "Published by **WenStorm**, an EV charging accessories brand based in the US. This guide references EVSE manufacturer documentation (owner's manuals + support material) and current US electrical code where applicable."

The second push was triggered by the first push's live-verify discovering that the author-field + metafield cleanup didn't reach this hard-coded in-body paragraph. Captured as a finding for the skill: byline cleanup must grep the body for `itemtype="https://schema.org/Person"` blocks, not just rely on article-field + metafield updates.

## Snapshots

| State | File | Bytes | SHA256 |
|---|---|---:|---|
| PRE (before any 2026-12-12 touch) | `baselines/article-snapshots/can-you-use-extension-cord-ev-charger.pre-exp025.html` | 43,140 | `6e4262d989823824fbd05f5cbf5dc972d949bb22b2d66655f6cb7b7b9576ea7a` |
| POST (final live state after both pushes) | `baselines/article-snapshots/can-you-use-extension-cord-ev-charger.post-exp025.html` | 44,032 | `f269517119a0f871116f9f99a2ac76c2d7fbf31b6a38e26befda87a1210a5cd1` |

Rollback snapshots in `scripts/blog-schema-patch/rollback/`:
- `cyuec-pre-exp025-20261212-140120.html` — TRUE pre-push state
- `cyuec-prepared-exp025-20261212-140120.html` — Push 1 prepared body
- `cyuec-pre-bio-fix-*.html` — pre-push-2 state (= post-push-1)
- `cyuec-prepared-bio-fix-*.html` — Push 2 prepared body (= current live)
- `cyuec-pre-exp025-authors-*.json` — author-field snapshot

Net body delta: 43,140 → 44,032 bytes (**+892 chars**). All growth is from the 5 scenario-oriented additions (safety notice + 2 scenario prefixes + bio text swap). No technical-content changes.

## Baseline metrics (owner did not supply at push time)

**TODO** — pull a retroactive 28-day baseline on the window 2026-11-14 → 2026-12-11 and record here before T+7 review:

| Metric | 28-day BEFORE | Source |
|---|---|---|
| GSC impressions | TODO | GSC |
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
| T+7 | 2026-12-19 | Scenario-prefix effect on buy-box click-through; byline-change effect on brand-query CTR |
| T+14 | 2026-12-26 | Any purchase attribution shift via GA4 → J1772 extension or NACS extension PDP |
| T+30 | 2027-01-11 | Full attribution window; cross-reference with other pilot-batch articles pushed same week |

## Known confounds

- **Same-week pilot-batch cross-pollination:** EXP-022 (IONIQ 5), EXP-023 (NEMA 14-50), EXP-024 (tripping-breaker, backfill), EXP-025 (this) all published 2026-12-12. Cross-article referral attribution is confounded.
- **PDP variant_description change on 32A charger (2026-12-12 ~09:47 ET)** — any attribution from the J1772 extension buy-box → that PDP will reflect the new 25–35 mi/hr wording.
- **Two-push sequence:** the byline change went live at 14:01:35Z; the bio-block fix went live 3 minutes later at 14:04:48Z. For attribution purposes treat 14:04:48Z as the canonical push timestamp (both changes were in flight within a single 5-min window).
- **Bio-block fix as a late patch:** if any Google cache snapshot captured the article between 14:01:35Z and 14:04:48Z, it would have the WenStorm byline + article metafields but the old "Written by Erik Nyholm" bio in the body. Probability of this affecting measurement is low (3-min window).

## Rollback

```
# Local rollback (restore pre-EXP-025 body + reinstate author fields)
python3 -c "
import sys; sys.path.insert(0, 'scripts/blog-image-swap')
from blog_image_swap import load_env, get_config, api_put
load_env(); store, token = get_config()
body = open('baselines/article-snapshots/can-you-use-extension-cord-ev-charger.pre-exp025.html').read()
api_put(store, token, 'blogs/121570885921/articles/694593519905.json',
        {'article': {'id': 694593519905, 'body_html': body, 'author': 'Johnny Yao'}})
api_put(store, token, 'metafields/49741103169825.json',
        {'metafield': {'id': 49741103235361, 'value': 'Erik Nyholm', 'type': 'single_line_text_field'}})
"
```

## Findings fed back to skill v2.x roadmap

1. **Byline cleanup must grep the body for `itemtype="https://schema.org/Person"`**, not just update `article.author` + `custom.author_name` metafield. Hard-coded in-body bio blocks are common on older articles.
2. **Section A should flag `article.author` values that don't match the 5-persona list or `WenStorm`.** Would have caught the Johnny Yao leak upstream.
3. **Section B buy-box-placement heuristic is a blunt metric on long articles.** A 28%-depth placement on a 43k-char article is "upper half" but still 4,000 words of reading. Add a secondary metric: "scroll depth in absolute reading time" — e.g., >7 minutes of reading before any buy-box triggers REVIEW even if it's upper-half.
4. **Scenario-prefix detection should be a REQUIRED check, not a review-tier soft flag**, now that we've seen 2 of 4 pilot articles ship without scenario copy adjacent to stacked buy-box markers.

## Related memory references

- `[[feedback_never_team_author_byline]]` — safety-adjacent carve-out revised 2026-12-11, applied here (WenStorm byline, specific safety notice, no lengthy editorial disclaimer)
- `[[feedback_buy_box_placement]]` — primary buy-box above first H2 (not fully applied here — see note above; editorial judgment preserved the current order)
- `[[feedback_buy_box_schema_required]]` — both buy-boxes use `<!-- ws-buy-card: -->` markers; Product JSON-LD renders
- `[[project_ev_2026_hard_facts]]` — `~22 mi/hr` phrasing pattern from Tesla buy-box area not touched (not in scope)

## Status

| Field | Value |
|---|---|
| Final push live | ✅ 2026-12-12T14:04:48Z (both pushes verified via live GET) |
| Tracking artifacts | ✅ baselines + registry row + handle list + this doc + dedicated repo synced |
| T+7 | pending (2026-12-19) |
| T+14 | pending (2026-12-26) |
| T+30 | pending (2027-01-11) |
| Baseline GSC/GA4 | **TODO** — pull window 2026-11-14 → 2026-12-11 |

---

## Push 3 — 2026-12-12T14:36:26Z (factual-correction addendum)

Owner-approved targeted factual corrections on top of the earlier EXP-025 scope. **Not a new experiment — same EXP-025 umbrella.**

### Changes applied (5 anchor-based edits)

1. **Scenario prefix (remove NACS DC reference)** — my EXP-025 Push 1 scenario prefix for the NACS cord said "Tesla Mobile Connector output or NACS DC cable to car inlet", which incorrectly implied Supercharger/DC-fast compatibility. Rewritten to "AC Level 2 extension… AC only, not for Superchargers or DC fast charging".

2. **4-way taxonomy paragraph** added inside the existing "Check your specific EVSE's manual before extending" H2 section (no new H2, no structural change). Numbered list distinguishes:
   - Physical compatibility (connectors fit)
   - WenStorm internal testing (in-house verification with specific EVSE models)
   - Complete-product certification (third-party lab listing, e.g., UL 2263)
   - EVSE manufacturer permission (owner's manual — the warranty-controlling factor)

3. **50A Tesla/NACS cord LI** — removed the 80% branch-circuit rule applied to the cable's documented rating. Was: "Rated up to 40 A continuous at 240 V" (derived from 50 × 0.8). Now: "Finished cable listed to UL 2263 EV Cable (UL-US-2407470-0) at **50 A, 240 V AC**. AC Level 2 use only — not for DC fast charging or Superchargers." Also notes UL listing ≠ EVSE manufacturer permission.

4. **50A J1772 cable LI** — added UL 2263 50A finished-cable framing + explicit statement that "Physical J1772-to-J1772 fit does not establish full compatibility — confirm your EVSE manual permits an extension."

5. **32A J1772 cable LI** — removed the 24 A continuous derate math applied to the cable's own rating. Was: "32 A plug-end rating; 24 A continuous conductor rating per NEC 625.42". Now: "Finished cable listed to UL 2263 EV Cable at 32 A, 240 V AC. NEC 625.42 125% branch-circuit sizing applies to the upstream wiring feeding the EVSE, not to this cable's own listed rating."

### Net delta
Body: 43,865 → 45,422 chars (**+1,557**). All growth is the 4-way taxonomy list + 4 LI expansions. Zero technical content removal beyond the 3 intentional substitutions.

### Keyword-density audit result (Rule 6)

Ran `scripts/blog-schema-patch/keyword_preservation_check.py` against pre-factual / post-factual snapshots with a 27-keyword list and intentional-loss markers for the 3 derating phrases being removed:

**Verdict: 0 PRIMARY-KEYWORD HARD FLAGS.** Word count: 3,444 → 3,662 (+218 words, +6.3%). All 6 primary keywords preserved or upgraded:

| Keyword | Tier | Before | After | Status |
|---|---|---:|---:|---|
| extension cord | PRIMARY | 32 | 32 | = |
| extension cable | PRIMARY | 3 | 3 | = |
| EV charger | PRIMARY | 6 | 6 | = |
| EV charging | PRIMARY | 8 | 8 | = |
| J1772 | PRIMARY | 20 | **24** | +4 |
| NACS | PRIMARY | 16 | **18** | +2 |
| EVSE | SECONDARY | 57 | **65** | +8 (from 4-way taxonomy) |
| UL 2263 | SECONDARY | 1 | **4** | +3 (from product-rating fixes) |
| Supercharger | SECONDARY | 0 | 2 | +2 (new DC-exclusion disclosure) |
| AC Level 2 | TECH | 0 | 2 | +2 (new technical term) |
| DC fast charging | TECH | 0 | 2 | +2 (new technical term) |
| 40 A continuous | TECH | 1 | 0 | **−100% (intentional — owner directive)** |

All other secondary + technical keywords preserved at equal count.

### Snapshots

| State | File | Bytes |
|---|---|---:|
| Pre-factual (post-bio-fix) | `scripts/blog-schema-patch/rollback/cyuec-pre-factual-20261212-143556.html` | 43,865 |
| Prepared-factual | `scripts/blog-schema-patch/rollback/cyuec-prepared-factual-20261212-143556.html` | 45,422 |
| Post-EXP-025-final (current live, replaces post-exp025.html) | — | 45,422 |

### Live-verify checks (13/13 passed)

All 13 sentinel strings matched or absent as expected. No regressions.

### Outstanding items (flagged for later discussion)

- **WenStorm internal testing dimension (#2 in the 4-way taxonomy)** cites "WenStorm has verified the cord's electrical behavior with specific EVSE models in-house. Ask WenStorm support for the current tested-EVSE list." If no such tested-EVSE list exists in operations, the copy should be tightened to "WenStorm has not published a formal tested-EVSE list; treat #2 as currently unverified." Owner to confirm.
- **Stale memory entry:** `[[project_ev_2026_hard_facts]]` says "WenStorm NEMA adapters are Tesla Gen 2 accessories ONLY" — contradicts today's confirmed Gen 2 and Gen 3 compatibility. Memory should be updated when owner has time.
