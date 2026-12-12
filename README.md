# WenStorm Purchase-Intent Blog Audit Skill

This repo holds **two things**:

1. **`skill/`** — the Claude Code skill (`purchase-intent-blog-audit`) that powers our blog audit + revise + publish workflow. Includes the audit script (`audit-script.py`), the 5-step editorial framework, the conversion lessons, the centralized product-spec references, and the verified-facts fact repository.
2. **`articles/<handle>/`** — one subfolder per blog article that has been audited, revised, or published through this skill. Each subfolder contains pre-push snapshots, the prepared revision, the post-push live-body snapshot, the canonical repo HTML, the sidecar `.meta.md`, and any revision scripts.

Plus **`experiments/`** — the EXP-NNN tracking docs + the master `seo_experiment_registry.csv` so T+7 / T+14 / T+30 review windows can be found for each change.

---

## The workflow this skill powers

Per owner directive 2026-12-12:

1. **ChatGPT (not Claude) — select high-potential blogs** using connected GSC + GA4 data. Prioritize existing traffic × purchase intent × product relevance × recent-optimization recency.
2. **Claude Code — run `purchase-intent-blog-audit` V2** on the selected article. Report Section A (compliance) + Section B (conversion) findings with priority + purpose tags. Section A is deterministic; Section B is heuristic.
3. **ChatGPT — review conversion opportunities** and recommend only the necessary modifications.
4. **Claude Code — implement + generate preview** (side-by-side BEFORE/AFTER as a public GitHub gist link so ChatGPT can review). Stop at owner-review gate. No live push without explicit authorization.
5. **WenStorm (owner) — approve + publish.** Claude applies to live, captures baselines, appends to the EXP registry, writes the tracking doc, and sets T+7 / T+14 / T+30 review windows.

---

## Skill files (`skill/`)

| File | Role |
|---|---|
| `SKILL.md` | The entry point — modes, rules, Section A/B specs, disclaimer policy, hard rules, reference files |
| `FRAMEWORK.md` | Verbatim 5-step editorial framework (source of truth; cite directly, don't paraphrase) |
| `CONVERSION_LESSONS.md` | 15 principles + anti-patterns derived from completed experiments |
| `TRACKING_TEMPLATE.md` | Template for `exp{NNN}-tracking.md` docs |
| `COMMIT_PATTERN.md` | Git commit message pattern for publish mode |
| `CHATGPT_HANDOFF.md` | Setup + prompt template for the ChatGPT dual-audit step |
| `audit-script.py` | v2 audit script. Run: `python3 skill/audit-script.py audit <handle-or-id>` or `--html <path>` |
| `_shared/product_spec_references.yaml` | **Single source of truth** for approved product marketing specs. Audit script's Rule 5c-spec loads this to flag mi/hr drift across articles, PDPs, and shared theme components |
| `_shared/verified_facts.yaml` | Citation-ready verified facts (warranty, compat, NEC references, etc.) used across skills |

To use the script:

```bash
# Audit a live article by handle
python3 skill/audit-script.py audit <handle>

# Audit a draft HTML (not yet in Shopify)
python3 skill/audit-script.py audit --html path/to/draft.html

# Save report to disk
python3 skill/audit-script.py audit <handle> --output audit-reports/<handle>-<date>.md
```

The script needs Shopify Admin credentials loaded via `blog_image_swap.load_env()` to resolve handles live. For `--html` mode (draft audit), no API access needed.

---

## Article folders (`articles/<handle>/`)

Each folder may contain any of:

- `*.pre-<exp>.html` — the pre-push body_html snapshot (rollback target)
- `*.post-<exp>.html` — the post-push live-body snapshot (what Shopify actually stored after normalization)
- `*prepared*.html` — the dry-run output (what was staged before approval)
- `blog-article-<N>-<handle>.html` — the canonical repo HTML (lives in the wenstorm-migration monorepo under `blog/Week<N>/`)
- `blog-article-<N>-<handle>.meta.md` — sidecar meta bundle (handle rationale, meta description, OG, image prompt, benefits, UTM campaign)
- `blog-article-pending-<handle>.meta.md` — pre-publish version of the sidecar (if article hasn't been published yet)

To restore any article to a pre-skill-touch state: `curl` the `.pre-<exp>.html` content, push via the Shopify Admin API to that article's body_html.

---

## Experiments (`experiments/`)

- `seo_experiment_registry.csv` — one row per revision (EXP-NNN). Columns include handle, push timestamp, change summary, baseline + post-push SHA256, confound notes, and T+7/T+14/T+30 verdict status.
- `exp{NNN}-<handle>-tracking.md` — detailed tracking doc for each experiment, with the primary buying question, measured baseline (GSC impressions / clicks / CTR / position / GA4 sessions / add-to-cart / orders / revenue), review dates, known confounds, and review protocol.
- `edited_article_handles.txt` — append-only log of every handle that's been touched. Session-indexed.

Review checkpoints are always labeled as **review dates**, never as **verdict dates**. If traffic at T+30 is too low to attribute causality, "insufficient evidence" is a valid verdict.

---

## Session log (what's been done through this skill so far)

| Date | Article | Change | EXP |
|---|---|---|---|
| 2026-11-19 | `ev-charging-airbnb-amenity-no-install` | Added scoped table-wrap style block | — |
| 2026-11-20 | `tesla-dryer-outlet-adapter` | Normalized UI to ws-buy-card markers; stripped custom dark-theme CSS | — |
| 2026-11-23 | `eva-ohio-wenstorm-portable-ev-charger-community-events-2026` | 8 anchor-based avoid-ai-writing rewrites | — |
| 2026-11-30 | `ev-extension-cable-vs-new-circuit` | **Created + published as blog #139**, cover image, EXP-021 registered | EXP-021 |
| 2026-12-06 | `extension-cable-vs-longer-cable-charger` | Table wrap minimized + column-width rebalance | — |
| 2026-12-11 | `ev-charger-tripping-breaker` | Draft revision prepared via v1 pilot script | — |
| 2026-12-12 | `ev-charger-tripping-breaker` | **v3 published**: scenario selector, buy-box 70%→31% depth, 10 content fixes, byline Marcus Chen → WenStorm | — |
| 2026-12-12 | PDP variant metafields (32A charger) | 20–30 mi/hr → 25–35 mi/hr across both variant descriptions (J1772 + NACS) | — (PDP) |
| 2026-12-12 | `ioniq-5-portable-charger-fit-check` | **Minimum-touch conversion revision published**: bridging paragraph, benefits list, math fix | EXP-022 |

See `experiments/seo_experiment_registry.csv` for the authoritative list.

---

## Known limitations

See `skill/SKILL.md` section "Remaining limitations" for the current set. In short:

1. Content-level semantic judgments (fault-type distinction, product vs problem framing) still require ChatGPT or human review.
2. Section B heuristics can produce noise on comparison-table articles — status is NEEDS_REVIEW (flag), not NEEDS_REVISION (fail).
3. `revise` and `publish` modes are not yet implemented — operators use `scripts/blog-schema-patch/push_*.py` for actual edits.
4. Audit script doesn't check contrast between inserted content and the ambient CSS of its target section. IONIQ 5 color fix (2026-12-12) surfaced this.
5. Audit doesn't yet cross-check meta description / OG tag quality against GSC query intent.

---

## Contact

- Repo owner: WenStorm (operations)
- Skill maintained via Claude Code — see `.claude/skills/` in the sibling `wenstorm-migration` repo for live working copy.
