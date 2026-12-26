# G3 — SEO Experiment Registry Schema Migration

**Phase 2 pre-work. Local branch: `blog-improvement/phase2-prep`. NOT pushed.**

## Decision

The canonical registry schema becomes the **operational repo's 36-col layout**.
The `wenstorm-blog-audit-skill` repo's 21-col registry is migrated forward by
appending 15 empty columns to every existing data row.

## Correction note (2026-12-26 — post Phase 3.1-prep)

An earlier draft of this document reported **37 columns**. Direct inspection of
`wenstorm-migration/.claude/skills/blog-authoring-v3/experiment_tracker.py` at
commit `b02ea32` confirms the actual count is **36** (v2 preserved 21 + v3
added 15). The 37 figure originated from an outdated comment in
`experiment_tracker.py:5-14`. The authoritative column list below is corrected.
The "prepend" wording was also wrong — the migration is an **append** to each
existing row (new cols 22-36 added at the end, not the start).

## Diff summary

| | Canonical repo (`wenstorm-blog-audit-skill/experiments/seo_experiment_registry.csv`) | Operational repo (`wenstorm-migration/data/seo_experiment_registry.csv`) |
|---|---|---|
| **HEAD SHA** | 5446871 (2026-12-12) | b02ea32 (2026-12-26) |
| **Column count** | 21 | 36 |
| **Experiment rows** | 20 (EXP-001…EXP-025, with gaps) | 35 (EXP-001…EXP-040, with gaps) |
| **Schema relationship** | Strict subset of operational | Pure superset of canonical |
| **Column renames** | None | None |
| **Column reorderings** | None | None |

**Cols 1–21 are byte-identical** between the two headers. No breaking change.

## New columns in the operational schema (22–36)

Each is appended; none alter the semantic meaning of cols 1–21.

| # | Column name | Source skill | Purpose |
|---|---|---|---|
| 22 | `intent_type` | `blog-authoring-v3/intent_classifier.py` | GSC + keyword 4-way classification (A/B/C/D) at push time |
| 23 | `baseline_impressions_28d` | `scripts/gsc_pages.py` via blog-authoring-v3 baseline | Correct page-dim baseline (fixes the Part-5 undercount) |
| 24 | `ai_citation_baseline` | `wenstorm-citation-experiment` | AI-engine citation state pre-change |
| 25 | `ai_citation_t7` | same | T+7 citation measurement |
| 26 | `ai_citation_t14` | same | T+14 citation measurement |
| 27 | `ai_citation_t30` | same | T+30 citation measurement |
| 28 | `rev_per_1k_impressions_baseline` | `blog-authoring-v3/experiment_tracker.py` | Commerce efficiency metric, pre-change |
| 29 | `rev_per_1k_impressions_t30` | same | Commerce efficiency metric, T+30 |
| 30 | `orders_per_1k_impressions_t30` | same | Orders-per-visit at T+30 |
| 31 | `control_url_set` | blog-authoring-v3 guardrails | Explicit control URL set (supersedes col 16 `control_candidates`, which stays for backward-compat) |
| 32 | `verdict_t7` | `evaluate_seo_experiments.py` | Verdict at T+7 (HIT/MOVING/REGRESSION/STABLE/TRACKING) — separate from in-progress `t7_status` |
| 33 | `verdict_t14` | same | Verdict at T+14 |
| 34 | `verdict_t30` | same | Verdict at T+30 |
| 35 | `findings_tier` | blog-authoring-v3 | Severity tier of what prompted the experiment |
| 36 | `confounders_present` | blog-authoring-v3 | Boolean — separate from col 20 `confound_notes` free text |
| 36 | `v3_tracking_doc_path` | blog-authoring-v3 | Pointer to `.claude/skills/blog-authoring-v3/reports/experiments/…` |

(Previously the table numbered this row 37 due to an off-by-one in the v3 column set. Verified column count at commit b02ea32 is 36.)

## Migration steps (deferred until owner approval)

Phase 2 pre-work STOPS here. Phase 3 (when approved) will execute:

1. **Append 15 empty cols to every data row** in
   `wenstorm-blog-audit-skill/experiments/seo_experiment_registry.csv`.
   20 rows × 15 cols = 300 new empty cells. No data loss. Append only; never
   prepend (would corrupt column indexes in historical row readers).
2. **Backfill from existing tracking docs** where values are already
   documented (e.g., `experiments/exp024-tripping-breaker-tracking.md` has
   baseline metrics in prose — extract to columns 23, 28).
3. **Consolidate data writers** so only one script writes to the registry.
   Candidates to consolidate:
   - `blog-authoring-v3/experiment_tracker.py`
   - `wenstorm-citation-experiment` registry writer
   - `purchase-intent-blog-audit` publish-and-track (stub; writes 21-col today)
4. **Reader-side normalization.** Any script that reads the registry must
   tolerate missing cols 22–37 on historical rows (treat as `null`/empty).
   Exhaustive reader list for Phase 3:
   - `scripts/evaluate_seo_experiments.py`
   - `workflows/weekly-blog-pipeline.js` (Measure phase)
   - `blog-authoring-v3/rollback_verifier.py`
   - any new `blog-improvement/` orchestrator

## Backward-compat guarantee

Historical rows from the canonical 21-col snapshot remain valid after
migration — their new columns are empty strings, which readers treat as
`null`. No row is rewritten semantically. No audit trail is broken.

## Writer contract (for the new `blog-improvement` skill)

The new skill MUST write 36-col rows. If `blog-authoring-v3` or
`wenstorm-citation-experiment` run on the same experiment later, they
may update cols 22–36 but must never modify cols 1–21 after the row is
written.

Row-write rule: one experiment_id, one row. Later T+7/T+14/T+30 updates
are in-place column writes, not new rows.
