# EXP-022 — ioniq-5-portable-charger-fit-check — tracking

**Experiment type:** CONVERSION_MINIMUM_TOUCH (existing article, 3 targeted edits)
**Push timestamp:** 2026-12-12T05:44:11-05:00
**Live URL:** https://www.wenstormcharge.com/blogs/guides/ioniq-5-portable-charger-fit-check
**Shopify article_id:** 695410688289
**Blog_id:** 121570885921

## Primary buying question

> Which WenStorm portable charger fits my IONIQ 5 model year?

## Changes in this revision

1. **Bridging paragraph added** before product cards (user-approved exact copy): *"Already have a suitable NEMA 14-50 outlet on a dedicated 50A circuit? Charge your IONIQ 5 at home with a portable 32A Level 2 charger, without installing a permanent wall charger."*
2. **Benefits list** replaces single-line note under product cards:
   - No permanent wall-charger installation when a suitable circuit already exists
   - 32A continuous, up to 7.7 kW on a dedicated 50A NEMA 14-50 circuit
   - 25 ft cable
   - Boxless portable design (control electronics in the handle; no in-line brick)
   - Two-year WenStorm warranty
3. **Math correction** in "Why the IONIQ 5's onboard charger matters" section: "about 50% more power delivered per hour" → "approximately 42% more power delivered per hour (10.9 kW ÷ 7.68 kW = 1.42)". 10.9 / 7.68 = 1.419 = +41.9%, so 50% was wrong by ~8 percentage points.

## Preserved (byte-identical)

- TL;DR (17 words)
- Model-year compatibility: 2022–2024 IONIQ 5 → J1772; 2025 IONIQ 5 (except N) → NACS; 2025 IONIQ 5 N → J1772; 2026 IONIQ 5 (including N) → NACS
- Both product cards' variant-specific `?variant=` URLs:
  - J1772: variant=53041947377953
  - NACS: variant=53041947410721
- All UTM tagging (utm_source=blog, utm_campaign=ioniq-5-portable-charger-fit-check, utm_content=i5-j1772-first-buy / i5-nacs-first-buy)
- All other article sections, URL, byline, images, 5 internal links

## Pre-publish conversion baseline (28-day window ending 2026-12-09)

Source: owner-supplied GSC + GA4 report via ChatGPT triage.

| Metric | Value | Status |
|---|---|---|
| GSC impressions | 4,038 | Verified |
| GSC clicks | 48 | Verified |
| Organic CTR | 1.19% | Verified |
| Average search position | 7.4 | Verified |
| GA4 organic landing sessions | 51 | Verified |
| Product CTA clicks | *unverified* | Pending GA4 event setup |
| Add-to-cart events (variant-attributed) | *unverified* | Pending Shopify attribution validation |
| Attributed Shopify orders | 0 | Verified |
| Attributed revenue | $0 | Verified |

Top queries + position:
- IONIQ 5 portable charger (pos 6.9)
- Hyundai IONIQ 5 charger type (pos 8.9)
- 2024 Hyundai IONIQ 5 charger type (pos 3.2)
- Hyundai IONIQ 5 chargers (pos 17.6)
- IONIQ 5 home charger (pos 28.7)

## Review dates

- **T+7: 2026-12-19** — initial signal (cart-add trend after 1 week of exposure)
- **T+14: 2026-12-26** — cart-add + order attribution
- **T+30: 2027-01-11** — verdict window; compare against baseline on the same metrics

At each checkpoint: report **observed changes** vs the baseline above. Do NOT force a verdict if traffic is below the attribution-confidence threshold. "Insufficient evidence" is a valid outcome.

## Baselines

- Pre-push body snapshot: `baselines/article-snapshots/ioniq-5-portable-charger-fit-check.pre-exp022.html` sha256 `c51dd952f36ee4c7c17d50f3a148ba4905b7fce86ddf9282a7ebbdf02a8a6ab5`
- Post-push body snapshot: `baselines/article-snapshots/ioniq-5-portable-charger-fit-check.post-exp022.html` sha256 `c7f8a1c3cd27d38023a2d2662f438d703f8585202694055305d9fd4aaa04f9e7`
- Draft/prepared body in rollback dir: `scripts/blog-schema-patch/rollback/ioniq5-prepared-min-touch-*.html`
- Preview URL shared for ChatGPT review (gist): `https://gist.github.com/ziyizhang1995/fde230ce6d5afcffcb90e024de8c135d`

## Known confounds

CONVERSION experiment on existing article. Baseline is 0 attributed purchases on 51 sessions over Nov 12 - Dec 9 2026 (28 days) per owner-supplied GSC+GA4 report. Three concurrent factors to isolate at T+30: (a) Nov 12-Dec 12 PDP variant_description rewrite to 25-35 mph canonical (pushed 2026-12-12 ~09:47 ET; affects referred PDP conversion), (b) general Dec traffic patterns around holiday season, (c) any Hyundai IONIQ 5 marketing or promo activity affecting search intent. Primary attribution signal: cart-add rate on /products/level-2-portable-ev-charger-...-j1772-nacs from utm_source=blog&utm_campaign=ioniq-5-portable-charger-fit-check sessions.

## Review protocol

At each checkpoint, check:

1. **GSC** — impressions / clicks / CTR / avg position for the 5 target queries above. Any movement > 20% from baseline gets flagged.
2. **GA4** — organic landing sessions on this URL; event flow from URL → /products/level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs with utm_campaign=ioniq-5-portable-charger-fit-check.
3. **Shopify** — cart-add events + completed orders attributed to this article's UTM campaign.
4. **Qualitative** — sample of 5-10 live user sessions via session recording if available.

## Primary hypothesis

Three minimum-touch edits (bridging paragraph + benefits list + math fix) will measurably increase add-to-cart rate from the IONIQ 5 article's organic traffic WITHOUT changing the article's URL, design, or variant-specific purchase journey. If T+30 shows zero cart-adds, the conclusion is the hypothesis is wrong AND the next revision should consider larger structural changes (ws-buy-card migration with variant-URL preservation requires theme-side snippet extension; inline Product JSON-LD).
