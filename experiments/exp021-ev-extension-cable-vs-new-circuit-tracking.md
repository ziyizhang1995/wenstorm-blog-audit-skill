# EXP-021 — ev-extension-cable-vs-new-circuit — tracking

**Experiment type:** CONTENT (new article from zero)
**Push:** 2026-11-30T08:17:30Z
**Article:** https://www.wenstormcharge.com/blogs/guides/ev-extension-cable-vs-new-circuit
**Shopify article_id:** 695669096737
**Blog_id:** 121570885921

## Primary buying question

> My electrical panel is far from where I park. Should I buy a long EV extension cable or pay an electrician to install a new 240V circuit?

## Primary SKU recommendation

- `j1772-ev-extension-cable-level-2` — only recommended for routed distances ≤50 ft
- Beyond 50 ft, article recommends licensed electrician + new 240V circuit (trust-building; does not force-fit the SKU)

## Target query cluster

```
ev extension cable vs new circuit
outlet too far from ev charger
panel far from garage ev
extension or install new circuit
40 ft extension ev charger vs new outlet
```

## Baseline snapshots

- Pre-push (draft body): `baselines/article-snapshots/ev-extension-cable-vs-new-circuit.pre-exp021-draft.html` sha256 `b133e6d81429b313e963c7f8efeb0a909a4b4276dd245cae2dd4716cf1744a91`
- Post-push (live body): `baselines/article-snapshots/ev-extension-cable-vs-new-circuit.post-exp021.html` sha256 `b133e6d81429b313e963c7f8efeb0a909a4b4276dd245cae2dd4716cf1744a91`
- Draft HTML source: `blog/Week17/blog-article-139-ev-extension-cable-vs-new-circuit.html`
- Meta sidecar: `blog/Week17/blog-article-139-ev-extension-cable-vs-new-circuit.meta.md`
- Cover image: `blog/Week17/blog-article-139-ev-extension-cable-vs-new-circuit-cover.jpg` (285,921 bytes, 1672×941)

## Audit results (at draft creation)

- Structural: 21 PASS / 0 NEEDS_REVISION / 3 UNDETERMINED (relevance) / 2 N/A
- avoid-ai-writing: not run against this article
- citation-check: Rule 3c PASS (6 primary-source links — NFPA, DOE AFDC, NHTSA)
- Rule 5b-schema: PASS (1 ws-buy-card marker)
- Rule 3b-wrap: PASS (32/32 cells have overflow-wrap)

## Review dates

- T+7: 2026-12-07 — initial indexing, first GSC impressions
- T+14: 2026-12-14 — early ranking signal, cannibalization vs EXP-008/013 check
- T+30: 2026-12-30 — cluster impression share + cannibalization verdict

## Known confounds

NEW_URL CONTENT experiment with no prior GSC baseline. Sibling article EXP-013 (j1772-extension-cable-fit-guide) + umbrella EXP-008 (ev-extension-cable-buyers-guide) could cannibalize or be cannibalized by this decision-fork URL. T+30 attribution requires comparing impression share across all three.

## Review protocol

At each checkpoint, check:
1. GSC: impressions, avg position, CTR for the target query cluster above
2. GSC overlap: impressions change for `/blogs/guides/ev-extension-cable-buyers-guide` and `/blogs/guides/j1772-extension-cable-fit-guide` (sibling URLs — did this URL cannibalize?)
3. GA4: sessions, bounce rate, avg time on page
4. Shopify: add-to-cart for `j1772-ev-extension-cable-level-2` attributed to this article (via UTM in the ws-buy-card CTA)

## Primary hypothesis

- Decision-fork framing ("$150 cable vs $3k+ install") converts higher than product-only buyer's guides for this cluster
- No competitor owns the extension-vs-install decision — clean SERP lane
- Trust-building "sometimes install is right" posture increases perceived credibility vs force-fit SKU recommendation
