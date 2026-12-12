# EXP-025 — Honda Prologue ADBUV Revision Tracking

**Article:** [`/blogs/guides/honda-prologue-home-charging-guide`](https://www.wenstormcharge.com/blogs/guides/honda-prologue-home-charging-guide)
**Shopify article_id:** `695412916513`
**Experiment ID:** `EXP-025` (`CONTENT_RESTRUCTURE_ADBUV`)
**Push:** 2026-11-15T04:06:30-05:00
**Pre-push snapshot:** `baselines/article-snapshots/honda-prologue-home-charging-guide.pre-exp025.html` (16,627 chars)
**Post-push live:** 24,717 chars
**Audit scorecard:** 7.5/10 (pre-revision) → target 10/10 (post-revision)

## Reference artifacts

- Reference spec: `baselines/adbuv-reference-hummer-ev.md`
- Audit: `drafts/honda-prologue-adbuv-audit.md`
- Revised draft: `drafts/honda-prologue-adbuv-revision.html`
- GSC baseline JSON: `output/gsc_exp025_baseline_2026-11-15.json`

---

## What changed (summary)

The Honda Prologue home-charging article was restructured to follow the ADBUV formula (Answer → Decide → Understand → Buy → Verify) codified in `feedback_adbuv_structure_default`. The pilot test of the owner-approved workflow for applying the Hummer EV reference pattern to other vehicle-specific guides.

### Structural changes (4)

| # | Change | Why |
|---|---|---|
| 1 | **TL;DR expanded to 3 paragraphs.** Added inverse-condition paragraph: "When is hardwired charging worth considering?" with Honda's 11.5 kW / 48A / 34.1 mi/hr / 8.9-hour specs. | Row #2 of ADBUV scorecard — inverse condition was missing from the live article's TL;DR. |
| 2 | **Situation selector expanded 5 → 6 rows.** Added "Daily driving 100+ miles OR near-empty-to-full overnight" row that routes to Honda's 11.5 kW hardwired option. Reworded row #1 from "Keep using it" to "Verify its rating and keep using it" (action, not restatement). | Row #3 — 3 of 5 original rows were deflationary "keep what you have." Added purchase-direction row for the fast-charging scenario. |
| 3 | **NEW H2: "Why charging speed matters for the Prologue"** with 4 H3 subsections (32A portable / 11.5 kW hardwired / Level 1 / DC fast charging). All numbers Honda-attributed. | Row #4 — the pre-revision article had NO technical evidence section. Honda's own 13.1-hr @ 32A, 8.9-hr @ 48A, 34.1 mi/hr @ 48A, and 4 mi/hr @ L1 figures are all cited verbatim with "per Honda" attribution. |
| 4 | **Product recommendation section expanded** from 1 paragraph to 2. Added DC-adapter wrong-SKU preemption adjacent to the buy-box ("Don't use the Honda NACS-to-CCS adapter for home charging..."). | Row #5 — scopes the recommendation and preempts the most common wrong-SKU click. |

### Content preserved (unchanged)

- All Honda connector-truth statements (2024–2026 US Prologue = CCS1 with J1772 for AC)
- The 2026 Portable Charging Kit inclusion
- The Honda NACS-to-CCS = DC-fast-only disclosure
- The "When NOT to buy" 6-bullet section
- The 3-link Related Reading cluster
- The 4 FAQ questions (preserved) + 1 added Q ("Can I get faster than 32A for the Prologue?")
- ws-buy-card marker (Variant D, unchanged) + the ws-buybox CSS block

### New verified facts added (Honda sources)

1. **85 kWh battery capacity** — Honda Info Center 2026 Prologue specs
2. **11.5 kW onboard AC charger ceiling** — Honda Home Charging Station 48 product guide
3. **Honda Home Charging Station 48** — 11.5 kW, 48A, 240V, 25-ft cord, hardwired, 60A circuit, up to 34.1 mi/hr on Prologue, 8.9-hour 0-100%

### Image placeholders inserted (3) — awaiting generation

Placeholders are `<figure data-img-prompt="N">` blocks with dark-background placeholder divs. Prompts, placements, and alt text are in `drafts/honda-prologue-adbuv-audit.md` § "Image plan":

- **Image 1** (hero): Prologue + WenStorm 32A J1772 at dusk — after TL;DR
- **Image 2** (decision visual): Level 1 vs 32A L2 vs 48A hardwired charging-speed comparison — inside new technical H2
- **Image 3** (disqualification visual): "You already have what you need" vs "Consider alternatives" — in "When NOT to buy" H2

---

## Pre-push GSC baseline (28-d window 2026-10-15 → 2026-11-12, captured 2026-11-15)

| URL | Impressions | Clicks | CTR | Avg Pos |
|---|---:|---:|---:|---:|
| **Target: `/blogs/guides/honda-prologue-home-charging-guide`** | **268** | **2** | 0.75% | 9.10 |
| Sibling: `/chevrolet-equinox-ev-home-charging-guide` | 260 | 1 | 0.38% | 10.46 |
| Sibling: `/switching-j1772-to-tesla-nacs-ev` | 48 | 0 | 0% | 7.75 |
| Sibling: `/first-ev-essential-charging-kit` | 20 | 1 | 5.00% | 6.85 |

### Target top-12 queries at baseline (by impressions)

| Query | Impressions | Clicks | Position |
|---|---:|---:|---:|
| `2026 honda prologue charging` | 8 | 0 | 63.9 |
| `honda prologue charger type` | 6 | 0 | 9.3 |
| `honda portable charger` | 5 | 0 | 7.6 |
| `honda portable charger review 2024` | 5 | 0 | 2.6 |
| `honda portable charger review 2026` | 4 | 0 | 4.5 |
| `honda prologue ev charger` | 2 | 0 | 15.0 |
| `¿qué opciones de carga ofrece honda para sus autos eléctricos en el hogar?` | 2 | 0 | 5.5 |
| `2024 honda prologue` | 1 | 1 | 2.0 |
| `honda prologue home charger` | 1 | 0 | 13.0 |
| `honda prologue portable charging kit` | 1 | 0 | 23.0 |
| `how to charge honda prologue at home` | 1 | 0 | 19.0 |
| `i have a honda prologue` | 1 | 0 | 8.0 |

**Interpretation:** the pre-revision article is being found by ~12 identifiable Honda-Prologue-related queries plus a long tail (232 impressions unaccounted for in the top 12). Only one click converted at baseline, and at a very high position (2.0 for `2024 honda prologue`). The ADBUV revision adds a technical evidence section targeting the specific "charging speed / 32A vs 48A / 11.5 kW" vocabulary that was absent from the pre-revision article — expect new impression surface area on queries like "honda prologue charging speed", "honda prologue 11.5 kw", "honda prologue 48 amp", "honda home charging station 48", "honda prologue charging time".

### Shopify Analytics baseline (owner to pull)

Not programmatically accessible from this session. Owner to pull 28-d landing-page metrics for `/blogs/guides/honda-prologue-home-charging-guide` from Shopify Admin (same window as GSC above):
- Landing-page sessions
- Bounce rate
- Avg session duration
- Sessions reaching cart
- Completed orders

Append to the T+7 comparison table below once captured.

---

## Comparison templates

### T+7 (2026-11-22)

| Metric | Pre-EXP-025 baseline | T+7 (28-d → 2026-11-19) | Δ | Notes |
|---|---:|---:|---:|---|
| GSC impressions, 28-d | 268 | | | |
| GSC clicks, 28-d | 2 | | | |
| GSC avg position | 9.10 | | | |
| GSC CTR | 0.75% | | | |
| Impressions on `honda prologue charging speed` | 0 | | | NEW query — expect positive movement from the new technical H2 |
| Impressions on `honda prologue 11.5 kw` | 0 | | | NEW query |
| Impressions on `honda prologue 48 amp` | 0 | | | NEW query |
| Impressions on `honda home charging station 48` | 0 | | | NEW query |
| Impressions on `honda prologue charging time` | 0 | | | NEW query |
| Impressions on `2026 honda prologue charging` | 8 (pos 63.9) | | | Existing query — target page-1 position movement |
| Shopify landing sessions | — | | | Owner to capture |
| Shopify bounce rate | — | | | Owner to capture |
| Shopify avg session duration | — | | | Owner to capture |
| Shopify cart adds (L2 Portable J1772 variant) | — | | | Owner to capture — no article-level UTM, attribution via landing-page |
| Shopify completed orders attributable | — | | | Owner to capture |
| **Sibling cannibalization — Equinox EV** | 260 | | | Shared Ultium platform, adjacent Honda/GM EV queries |

### T+14 (2026-11-29)

Repeat T+7 pull. Cannibalization gate: if sibling URLs lost impressions on queries where EXP-025 gained, note redistribution; only flag concern if TOTAL cluster (target + 3 siblings) clicks fell.

### T+30 verdict (2026-12-15)

Pass criteria (set in advance so they can't drift):
- **Pass:** target GSC impressions ≥ 300 (vs 268 baseline, +12% minimum signal), AND Shopify landing sessions ≥ baseline, AND ≥1 attributable cart-add (requires landing-page Shopify attribution).
- **Fail:** target impressions ≥20% below baseline OR cluster clicks fell more than 20% from baseline.
- **Inconclusive:** anything in between.

---

## Related memories consulted / applied

- `feedback_adbuv_structure_default` — the ADBUV formula being piloted
- `feedback_citation_architecture_formula` — 8-element answer object; TL;DR verdict + evidence + condition hit
- `feedback_tldr_verdict_structure` — bolded verdict first clause maintained
- `feedback_buy_box_schema_required` — ws-buy-card marker retained (Variant D)
- `feedback_image_decision_value_gate` + `feedback_image_prompt_physical_plausibility` — image prompts gated by decision value and plausibility
- `project_ev_electrical_nuances` — manufacturer mi/hr preferred over derived math (Honda's 34.1 mi/hr cited, not derived)
- `project_wenstorm_product_verified_facts` — WenStorm L2 Portable 32A / $219.99 / 2-yr / 25-ft all verified
- `project_wenstorm_l1_charger_facts` — L1 product NOT reinstated in the revision (neutrality preserved)

## Known measurement gaps / confounds

1. **No internal UTM parameters** per owner's directive #5 — attribution relies on landing-page Shopify metrics + existing acquisition tracking. No post-article-click product attribution without GTM wiring.
2. **Image placeholders live for N days** — the 3 placeholder `<figure>` blocks ship with dark backgrounds + prompt-reminder text until owner inserts real images. Readers will see these placeholders during the measurement window. This is a confound — the T+7 bounce rate may be inflated vs a version with real images in place.
3. **Honda 11.5 kW / 34.1 mi/hr spec confidence:** derived from Honda Info Center + Home Charging Station 48 product guide (both Honda-owned domains). Direct brochure PDF returned 403; if a factual correction is needed later, pull from `hondainfocenter.com/2026/Prologue/Feature-Guide/Specifications/`.

## Rollback

If T+30 verdict is Fail, revert via:
```
python3 -c "
import sys; sys.path.insert(0, 'scripts/blog-image-swap')
from blog_image_swap import load_env, get_config, api_put
load_env(); store, token = get_config()
body = open('baselines/article-snapshots/honda-prologue-home-charging-guide.pre-exp025.html').read()
api_put(store, token, 'articles/695412916513.json', {'article': {'id': 695412916513, 'body_html': body}})
"
```
