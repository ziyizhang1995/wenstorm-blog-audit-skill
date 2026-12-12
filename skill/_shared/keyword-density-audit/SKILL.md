---
name: blog-keyword-density-audit
description: Protect SEO performance on live WenStorm blog revisions by measuring per-blog keyword density, placement, and search-intent coverage against a frozen per-article profile. Discovers keywords from GSC, maintains a YAML registry per handle, and produces a before/after comparison the purchase-intent-blog-audit skill consumes.
when_to_use: >
  When the user asks to "check keyword density", "run a density audit", "audit SEO keywords", or references Rule 6 — Keyword Preservation on a live article.
  As a pre/post hook from the purchase-intent-blog-audit skill around every `revise` of a live article with GSC traffic.
  When the user asks to generate or refresh a keyword profile for a blog handle.
---

# blog-keyword-density-audit

Deterministic keyword-density auditor for WenStorm blog articles. Measures editorial content only (excludes buy-boxes, nav, footer, JSON-LD, theme product cards). Maintains one frozen keyword profile per Shopify blog handle.

## Why a separate skill

The sibling `purchase-intent-blog-audit` skill is about **improving purchase conversion**. This skill is about **protecting existing organic reach** while that happens. A conversion-focused rewrite can net-negative a page if it strips the exact phrases that currently rank — this skill makes that visible before publish.

The counting logic lives here only. Do not duplicate it elsewhere.

## Four modes

| Mode | Purpose | Reads | Writes |
|---|---|---|---|
| `discover` | Generate or refresh a blog's keyword profile from GSC + article content | GSC 28d + 90d page-filtered; article HTML | `data/keyword_profiles/<handle>.yml` |
| `audit` | Measure the current article against its profile (density, placement, cluster coverage) | Profile + article HTML | `reports/keyword_density/<handle>/audit_<date>/` |
| `compare` | Before/after comparison against a frozen profile for a revision | Profile + BEFORE HTML + AFTER HTML | `reports/keyword_density/<handle>/compare_<date>/` |
| `bulk` | Run `audit` across every blog with an existing profile | All profiles + Shopify article bodies | `reports/keyword_density/bulk_<date>/` |

All modes are **read-only with respect to Shopify.** Nothing here pushes, commits, or edits live content.

## The keyword profile

One YAML per canonical blog URL at `data/keyword_profiles/<handle>.yml`:

```yaml
handle: nema-14-50-ev-charger-guide
url: /blogs/guides/nema-14-50-ev-charger-guide
market: US
intent: "home NEMA 14-50 install for Level 2 charging"
profile_version: 1
frozen: false              # when true, discover will not overwrite keywords
primary:
  keyword: "NEMA 14-50 EV charger"
  variants: ["NEMA 14-50", "NEMA 14–50", "NEMA 1450"]
secondary:
  - keyword: "NEMA 14-50 outlet"
    variants: ["14-50 outlet", "14–50 receptacle"]
  - keyword: "240V EV charging"
commercial:
  - keyword: "Tesla NEMA 14-50 adapter"
gsc:
  last_pulled_utc: 2026-11-19
  window_28d: {impressions: 2410, clicks: 48, top_queries: [...]}
  window_90d: {impressions: 7120, clicks: 134, top_queries: [...]}
baseline:
  snapshot_sha256: a1b2c3…
  snapshot_path: baselines/article-snapshots/nema-14-50-ev-charger-guide.pre-min-touch-20261212.html
  editorial_word_count: 2847
  primary_density_pct: 1.9
  placements:
    primary_in_h1: true
    primary_in_meta_title: true
    primary_in_meta_description: true
    primary_in_tldr: true
    primary_in_h2_count: 4
    primary_in_first_100w: true
```

**Freezing:** before any `revise` of a live article, call `discover --freeze` to lock the profile. The `compare` mode refuses to run unless the profile is frozen (so counts stay apples-to-apples).

## Keyword counting — the exact algorithm

1. Parse article HTML with BeautifulSoup + lxml.
2. Strip non-editorial content via `scripts/blog_keyword_density_v2.py::extract_article_dom` (buy-card markers, JSON-LD, theme product cards, author bio, TOC, Related sections, nav/footer when fetching live).
3. Prepend the article title (H1 is typically rendered by the theme, not in body_html).
4. Tokenize editorial text with `[a-z0-9]+` (hyphens → word separator). "NEMA 14-50" → `[nema, 14, 50]`.
5. For each keyword, normalize the phrase through the same tokenizer → produce an n-gram target.
6. For a **keyword family** (primary + its `variants[]`), count the UNION of n-gram matches across the family, with **positional deduplication** so an occurrence at position i counted for variant A is NOT also counted for variant B.
7. Density % = occurrences ÷ editorial word count × 100. Also report per-1000-words.
8. Placement scan is run on structured nodes (`<h1>`, `<h2>`, `<h3>`, TL;DR paragraph, first 100 editorial words) + the `.meta.md` sidecar (meta title, meta description).

**What counts as editorial:** H1-H6, paragraphs, lists, tables, FAQ items, captions. **What does NOT count:** scripts, styles, HTML comments, nav, footer, JSON-LD, ws-buy-card / ws-ad-card expansion, author-bio paragraphs starting "Written by", Table of Contents section, Related Articles section, "About this guide + sources" attribution block.

## GSC auto-pull

Service-account auth reuses the pattern from `scripts/fetch_sitewide_gsc_90d.py` (`GOOGLE_CREDS_PATH` env var, `webmasters.readonly` scope). The skill queries two windows per URL — the last 28 days and the last 90 days — grouped by query dimension and filtered by the exact page URL. If credentials are missing, `discover` falls back to a provisional profile derived from article content; the YAML is marked `provisional: true`.

**GSC impressions never become the primary keyword unilaterally.** Ambiguous short queries (e.g. "14/50") can out-impression the article's actual topic. The classifier in `gsc_queries.py` groups queries into clusters, filters nonsense, and surfaces candidates — a human (or the `discover` output's `candidate_queries` block) picks the primary. Freezing is explicit.

## Preservation thresholds (editorial review triggers, not ranking requirements)

- Primary keyword family density drops > **10%** relative to baseline → `HARD FLAG` (owner review required)
- Primary keyword removed from any of {H1, meta title, meta description, TL;DR} → `HARD FLAG`
- Secondary/commercial keyword drops > **25%** relative to baseline → `REVIEW`
- Any secondary keyword cluster that previously had coverage disappears entirely → `REVIEW`
- Editorial word count changes by more than ±30% → `REVIEW` (large rewrite warning)

These are editorial review triggers. An explained drop (e.g. "replaced generic marketing word with specific product spec") is acceptable — the comparison report just asks the owner to confirm.

## File layout

```
.claude/skills/blog-keyword-density-audit/
├── SKILL.md                    this file
├── density_audit.py            CLI entrypoint (discover / audit / compare / bulk)
├── counter.py                  DOM extraction + keyword family matching + placement
├── gsc_queries.py              per-page GSC pull + query clustering
├── profile.py                  YAML load/save/freeze
├── report.py                   markdown + JSON report generation
└── tests/
    └── test_density_audit.py   regression tests

scripts/keyword_preservation_check.py    thin wrapper the sibling skill calls

data/keyword_profiles/<handle>.yml        per-blog keyword registry
reports/keyword_density/<handle>/         audit + comparison outputs
```

## CLI usage

```bash
# Generate (or refresh) a profile from GSC + local HTML
python3 .claude/skills/blog-keyword-density-audit/density_audit.py discover \
    --handle nema-14-50-ev-charger-guide \
    --html blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.html

# Freeze the profile before a revise cycle
python3 .claude/skills/blog-keyword-density-audit/density_audit.py discover \
    --handle nema-14-50-ev-charger-guide --freeze

# Audit current state against the frozen profile
python3 .claude/skills/blog-keyword-density-audit/density_audit.py audit \
    --handle nema-14-50-ev-charger-guide

# Compare BEFORE vs AFTER HTML for a revision
python3 .claude/skills/blog-keyword-density-audit/density_audit.py compare \
    --handle nema-14-50-ev-charger-guide \
    --before baselines/article-snapshots/nema-14-50.pre-min-touch-20261212.html \
    --after  blog/Week1/blog-article-3-nema-14-50-ev-charger-guide.html

# Bulk audit every blog with a profile
python3 .claude/skills/blog-keyword-density-audit/density_audit.py bulk
```

## Integration with purchase-intent-blog-audit

`scripts/keyword_preservation_check.py` is the explicit hook. Call it from a `revise` flow:

```bash
# Before any revision: freeze the profile + snapshot baseline
python3 scripts/keyword_preservation_check.py freeze --handle <handle>

# After revised body is prepared: produce Rule 6 comparison table
python3 scripts/keyword_preservation_check.py compare --handle <handle> \
    --before <baseline.html> --after <revised.html>
```

The sibling skill's SKILL.md Rule 6 section documents the invocation and the table format it expects.

## Hard rules

| Rule | Reason |
|---|---|
| Never overwrite a `frozen: true` profile's keyword lists via `discover` | Comparison validity — frozen state is the contract for the before/after measurement |
| Never pick a primary keyword on GSC impressions alone | Ambiguous/accidental queries out-impression topic queries (e.g. "14/50" case) |
| Never count theme-generated product-card copy | A buy-box swap would artificially change density across every article using it |
| Never modify the article HTML in any mode | Fixes belong to purchase-intent-blog-audit's `revise` mode |
| Never recommend keyword stuffing to pass the audit | Framework rule: natural coverage > arbitrary target density |
| Use the SAME extractor + tokenizer for before and after | Apples-to-apples is the whole point |
| Mark missing GSC data as `provisional`, not 0 | Honesty |

## References

- `scripts/blog_keyword_density_v2.py` — DOM extractor (reused by this skill's counter)
- `scripts/fetch_sitewide_gsc_90d.py` — GSC auth pattern (reused)
- `data/keyword_density_targets.csv` — owner-approved pilot targets (1–8 rows, 2026-10-21)
- `data/density_before_after_report.csv` — existing pilot comparison log
- `.claude/skills/purchase-intent-blog-audit/SKILL.md` — Rule 6 — Keyword Preservation (consumes this skill)
