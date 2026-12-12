## v2.2 — 2026-12-12 (Keyword Preservation Rule + blog-keyword-density-audit integration)

**Added**
- **Rule 6 — Keyword Preservation** permanently added to `skill/SKILL.md`. Mandatory for every `revise` of a live article with GSC traffic. Requires before/after keyword-frequency + density comparison, preserves primary keyword count + placement, flags any primary keyword drop ≥10% as HARD FLAG. Explicitly bans keyword stuffing for the audit.
- `skill/keyword_preservation_check.py` — reusable helper that produces the comparison table (--before / --after / --keywords / optional --intentional-loss). Exit 1 on any HARD FLAG.
- `skill/_shared/keyword-density-audit/` — snapshot of the sibling `blog-keyword-density-audit` skill (SKILL.md + counter.py + blog_keyword_density_v2.py). The skill provides the DOM-aware editorial extractor + positional-dedup keyword-family matching that Rule 6 relies on.

**Session articles (through 2026-12-12 15:00 UTC)**
- EXP-021 blog #139 ev-extension-cable-vs-new-circuit (new URL, published 2026-11-30)
- EXP-022 ioniq-5-portable-charger-fit-check (min-touch conversion, published 2026-12-12 10:47 UTC)
- EXP-023 nema-14-50-ev-charger-guide (CTR + conversion min-touch revision + conciseness pass, published 2026-12-12 11:45 UTC + 12:00 UTC — two pushes, same experiment umbrella)

## v2.1 — 2026-12-12 (centralized product-spec reference)
(unchanged from v2.1 entry below)
# Changelog

Version numbers here track the SKILL's capability (not the articles).

## v2.1 — 2026-12-12 (centralized product-spec reference)

**Added**
- `skill/_shared/product_spec_references.yaml` — single source of truth, keyed by Shopify product handle.
- Audit script Rule 5c-spec — cross-asset product-spec consistency check. Loads the YAML, scans for mi/hr drift near product mentions, exempts vehicle-specific manufacturer citations + labelled calculations + different-product-class attributions.
- Owner-approved canonical for 32A Level 2 Portable charger: "Adds approximately 25–35 miles of range per charging hour for efficient EVs, depending on vehicle efficiency and charging conditions."

**Changed**
- `skill/SKILL.md` — new Rule 5c-spec section, Hard Rules table expanded, Reference Files list expanded.
- `skill/_shared/verified_facts.yaml` — new `wenstorm-portable-l2-range-per-hour` entry; existing amperage fact bumped to 7.7 kW.

## v2.0 — 2026-12-11 (Section A/B split + disclaimer policy change)

**Changed**
- Audit output now has TWO sections (A: compliance, B: conversion). A technically compliant article does not automatically receive a high conversion rating.
- Every finding now carries priority (P0/P1/P2) + purpose (safety/seo/ai_visibility/user_experience/conversion/compliance).

**Added**
- Section B checks: visitor intent, product relevance, buy-box placement/quality, purchase journey.
- Rule 2+ — flags lengthy generic editorial disclaimers at article top (NEW: previously required, now FLAGGED).
- Rule 5c-spec product-spec consistency check (fully specified in v2.1).

**Fixed**
- `fetch_all_handles()` — full REST pagination via Link header (was capped at 250, caused false-positive "broken link" findings).
- Scoped-CSS table wrap recognized as valid (previously only inline-style cells counted).
- Primary-source hyperlinks deduplicated by host (was counting raw occurrences).
- Internal-link check distinguishes ok / redirect / broken / unreachable.
- TL;DR-heading-is-question regex tightened (was false-positive across FAQ H3s).

**Removed**
- Mandatory "lengthy editorial disclaimer" at article top. New policy: scenario-specific safety notice below TL;DR, not boilerplate preamble. See `feedback_never_team_author_byline` memory for safety-adjacent carve-out.

## v1.0 — 2026-10-29 (initial)

- 5-step editorial framework captured.
- Audit script with 4-status output (PASS / NEEDS_REVISION / EVIDENCE_MISSING / UNDETERMINED).
- Modes: audit / revise / publish (revise + publish still mark as "not yet implemented").
