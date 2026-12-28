# Phase 1 Audit — Existing-Blog Improvement Skill

**Date:** 2026-12-26
**Author:** audit synthesis (3 parallel repo inspections + cross-repo diff)
**Status:** GATED — review required before any Phase 2 implementation starts

## G-decisions resolved (2026-12-26)

| | Owner decision |
|---|---|
| G1 | Forward-merge `CHATGPT_REVISION_HANDOFF.md` + `STATE.md` into canonical repo; delete `purchase-intent-blog-audit/` from suite repo. |
| **G2** | **OVERRIDE of my recommendation.** New skill lives in **its own private repo** — `wenstorm-blog-improvement-skill` — parallel to `wenstorm-blog-audit-skill`. Owner's reason: track every article modification + see whether the skill actually works in isolation. |
| G3 | Operational 37-col registry becomes canonical. Pure superset — no renames. |
| G4 | v3 = baseline producer, v2 = compliance checker, new skill = execution planner. They stack, not compete. |
| G5 | 6-field append-only `decisions.jsonl` at `data/decisions.jsonl` in the operational repo. |

Sections 4 and 5 below still describe the thin-orchestration architecture.
Only the LOCATION changes: `wenstorm-blog-improvement-skill/skill/` instead
of `wenstorm-blog-audit-skill/skill/blog-improvement/`.

---

## Executive summary

The spec proposes a seventh skill (`/blog-improvement`) with 7 action modes
(CTR_OPTIMIZE, ENRICH_EVIDENCE, CONVERSION_OPTIMIZE, TARGETED_REWRITE,
RECOVERY_AUDIT, ADD_CROSS_LINKS, EXPAND_MERGE). Audit finds:

- The **upstream pipeline integration contract exists** (`opportunity_schema.json`
  in `wenstorm-keyword-pipeline`) with 8 action verbs. Four of them are
  in-scope for existing-blog work (REWRITE, EXPAND_MERGE, ADD_CROSS_LINKS,
  SKIP); the others (NEW_ASSET, PRODUCT_FAQ, FORUM, TOOL_TABLE_CALCULATOR)
  belong to other skills and must be gracefully refused.
- **No consumer of that contract exists.** The downstream skill
  (`purchase-intent-blog-audit`) still has `revise` and `publish-and-track`
  as stub functions (literal `NotImplementedError`) in the canonical repo.
- **Three overlapping audit scopes already exist** (purchase-intent-blog-audit
  v2, blog-authoring-v3, blog-ai-citation-first). The spec's preferred
  architecture (extend v2) collides with v3, which already implements
  13-step EXISTING BLOG OPTIMIZATION with baseline + guardrails + experiment
  tracker.
- **I have unintentionally created a duplicate.** The newly-created
  `wenstorm-blog-skill-suite` repo (commit `a7f4b74`) contains a COPY of
  `purchase-intent-blog-audit/` whose canonical home is
  `wenstorm-blog-audit-skill`. The spec explicitly bans this. Must resolve
  before any further work.

The recommended architecture (detail in §4) is a **thin orchestration layer**
that:
1. Consumes `opportunity-backlog.json` from the keyword pipeline
2. Maps each in-scope action to the existing skill best suited for it
3. Implements the 7 spec-mandated modes as **decision filters on top of
   existing revise-mode handlers**, not as new audit/scoring engines
4. Preserves the pipeline's `id` field as the join key for round-trip
   feedback into the review-harness

---

## 1. Commit SHAs recorded

| Repo | Role | HEAD SHA | Last commit date |
|---|---|---|---|
| `wenstorm-blog-audit-skill` | Canonical home of purchase-intent-blog-audit + experiments | `5446871251df880fd93dbbbc504d661ada3b77d7` | 2026-12-12 |
| `wenstorm-keyword-pipeline` | Upstream research-brief producer (3 channels + decision engine + review harness) | `da30ecabc7822070a8deb33d2f9b23c23b2d465a` | 2026-10-09 |
| `wenstorm-migration` | Operational working repo (9 skills + workflows + 35-row experiment registry) | `b02ea32a84d7b288cf09991ac7c6a0fe80095e48` | 2026-12-26 |
| `wenstorm-blog-skill-suite` | My recently-created repo. **Contains duplicate of purchase-intent-blog-audit/** | `a7f4b74133209353ef72b70cf6b93ac358b94db4` | 2026-12-26 |

---

## 2. Capability matrix

For each capability the spec's 7 modes depend on, this table records:
existing implementation / owning location / operational status / what's
missing / proposed reuse.

### Pipeline ingestion

| Capability | Owning skill / file | Status | Missing | Proposed reuse |
|---|---|---|---|---|
| Opportunity schema (research brief) | `wenstorm-keyword-pipeline/decision-engine/schemas/opportunity_schema.json` | ✓ Works — 8 actions, 5 scoring dims, readiness enum, citation_asset type | No downstream consumer; no `id` preservation across skills | REUSE SCHEMA AS-IS. No second schema. |
| Decision-engine routing (A+B+C → action) | `wenstorm-keyword-pipeline/decision-engine/` | ✓ Works | Review-harness verdicts don't feed back into next run | Treat routing as authoritative; new skill never second-guesses the action |
| Weekly priorities report | `wenstorm-keyword-pipeline/decision-engine/outputs/weekly-priorities.md` + `opportunity-backlog.json` | ✓ Works | Not currently loaded by audit skill | Add as mandatory input |
| Round-trip feedback (opp_id → url_edited → T+28 verdict) | — | ✗ Does not exist | Decisions log (opp_id, action_taken, url, timestamp) + join back to review-harness | **NEW** — write `.wenstorm/decisions.jsonl` in operational repo |

### Action-mode implementations (the 7 spec modes)

| Spec mode | Nearest existing capability | Owning location | Operational? | Missing | Proposed reuse |
|---|---|---|---|---|---|
| **A. CTR_OPTIMIZE** (title/meta only) | purchase-intent-blog-audit SEARCH_INTENT experiment type + manual push scripts | wenstorm-blog-audit-skill + wenstorm-migration/scripts/blog-schema-patch/ | ✗ Not a skill mode — one-off manual scripts | Automated title/meta generator with evidence-gate (position + CTR-vs-expected-CTR for position + SERP feature check). Must NOT change body. | NEW mode handler. Reuses existing GSC fetch + Shopify push scripts. |
| **B. ENRICH_EVIDENCE** (additive evidence) | blog-authoring-v3 Driver 5 template + purchase-intent-blog-audit Rule 3c (public owner accounts) | wenstorm-migration/.claude/skills/blog-authoring-v3/templates/owner-evidence-block.html.tmpl | ✓ Template exists; verification is manual | Real-URL verification (curl + 200 check), structured attribution (vehicle/problem/action/outcome/URL/date), insertion planner | NEW mode handler. Reuses blog-authoring-v3 template + wenstorm-forum-mining (external). |
| **C. CONVERSION_OPTIMIZE** | purchase-intent-blog-audit Section B audit (5-step framework, buy-box placement checks) | wenstorm-blog-audit-skill/skill/audit-script.py:1070-1130 | ✓ AUDIT works; revise is stub | Revise action that moves/scopes CTAs without reordering educational content | REUSE Section B checks verbatim. NEW revise handler that respects the "buy-box follows decision-making, not char-count" rule. |
| **D. TARGETED_REWRITE** (section-level KEEP/ADD/UPDATE/REPLACE/REMOVE) | purchase-intent-blog-audit stub revise mode + blog-authoring-v3 13-step existing-blog mode | both | ✗ Stub (v2) / ✓ Partial (v3 but no section classification) | Section-level diffing engine with 5-way classifier. Explicit justification required for REPLACE/REMOVE. | NEW planner. Scoped by `--scope` string per v2's existing authorization model. |
| **E. RECOVERY_AUDIT** (investigation only, no edits) | blog-authoring-v3 visibility_guardrails.py (GREEN/YELLOW/RED/INCONCLUSIVE) + review-harness (upstream) | wenstorm-migration + wenstorm-keyword-pipeline/review-harness/ | ✓ Partial — guardrails classify; no causation analysis | Daily GSC series pull + algorithm-update overlay + active-experiment check + sibling-URL comparison | NEW investigation handler. Reuses `scripts/gsc_pages.py` + review-harness + experiment registry reader. |
| **F. ADD_CROSS_LINKS** | purchase-intent-blog-audit Rule 5 (link resolution: 200/301/404/unreachable) | wenstorm-blog-audit-skill/skill/audit-script.py:950-1000 | ✓ PARTIAL — validates existing links, doesn't propose new ones | Link-opportunity generator with query-overlap + buyer-stage check (preserves article independence) | NEW mode handler. Reuses link resolver for validation. |
| **G. EXPAND_MERGE** (consolidation assessment) | — | — | ✗ Does not exist anywhere | Duplication-detection + merge-proposal + ranking-risk assessment. **No auto-redirect ever.** | NEW planner. Produces proposal document, never executes. |

### Shared infrastructure (reuse-only — do not duplicate)

| Capability | Owning location | Reuse strategy |
|---|---|---|
| GSC page-level fetcher | `scripts/gsc_pages.py` (wenstorm-migration) + `channel-c-gsc-opportunities/gsc_opportunities.py` (pipeline) | REUSE AS-IS. Both are Part-5-compliant. |
| GSC regression test | `scripts/test_gsc_pages.py` | REUSE AS-IS. Add tests for new paths only. |
| Owner GSC audit extractor | `scripts/extract_owner_blog_audit.py` | REUSE AS-IS. |
| Keyword preservation (Rule 6) | `blog-keyword-density-audit/density_audit.py` + `keyword_preservation_check.py` | REUSE AS-IS. Call pre-revise + post-revise. |
| Product spec references | `.claude/skills/_shared/product_spec_references.yaml` | REUSE AS-IS. Single source of truth. |
| Verified facts | `.claude/skills/_shared/verified_facts.yaml` | REUSE AS-IS. Query before any factual claim. |
| SEO experiment registry | `data/seo_experiment_registry.csv` (wenstorm-migration, 37 cols, 35 rows) | REUSE AS-IS. Append only. **Do NOT fork the schema** — the canonical repo has 21 cols, migration has 37; reconcile before writing. |
| Experiment review harness | `scripts/evaluate_seo_experiments.py` + wenstorm-keyword-pipeline/review-harness/ | REUSE AS-IS. Currently all 35 rows are T+7/14/30 PENDING — the harness exists but hasn't been invoked. Separate issue. |
| Three-mode authorization (AUDIT/REVISE/PUBLISH) | `purchase-intent-blog-audit/SKILL.md:15-25` | REUSE THE MODEL VERBATIM. New modes become sub-modes of REVISE, scoped by `--scope`. |
| Pre/post Shopify snapshot | `baselines/article-snapshots/` folder convention | REUSE. Every publish writes pre-exp + post-exp HTML. |
| Shopify Admin push | `scripts/blog-image-swap/` + article folder `revise_*.py` scripts | REUSE Admin API auth. Extract a reusable helper if needed. |

### Red flags carried into the architecture decision

1. **Stub revise/publish in canonical repo.** The spec's "extend v2" preference
   is painful because there is nothing operational to extend — revise and
   publish-and-track are `NotImplementedError` placeholders. Extending a stub
   is the same as writing the thing fresh.
2. **v2 vs v3 overlap.** Both already audit existing articles via different
   scoring models with no documented conflict resolution. A new skill added
   on top creates a 3-way audit tower without a tie-breaker.
3. **Experiment registry drift.** Canonical repo = 21 cols; migration = 37.
   New skill must write to one schema. Reconciliation is pre-work.
4. **Pipeline review-harness has no feedback contract.** Verdicts never make
   it back into the decision-engine. The new skill is the only place this
   loop can be closed, but closing it requires inventing a decisions.jsonl
   contract (not yet specified).
5. **I created a duplicate (`wenstorm-blog-skill-suite`).** Contains a copy
   of purchase-intent-blog-audit. Must delete from the suite OR explicitly
   demote the canonical repo. Cannot keep both.
6. **Benchmark file for citation skills is missing.** Three skills (citation-audit,
   -optimize, -experiment) all require `benchmarks/wenstorm-ai-citation-benchmark-YYYY-MM-DD.md`
   which doesn't exist locally. Not blocking for this skill but a cross-skill issue.
7. **35 PENDING experiments.** The infrastructure to measure them exists;
   it hasn't been run. Any new skill that pushes revisions inherits this
   measurement debt.

---

## 3. Known gaps BEFORE any build begins

Must be answered by the owner, in order:

### G1. Duplicate repo resolution
`wenstorm-blog-skill-suite` (created 2026-12-26) contains a copy of
`purchase-intent-blog-audit/`. Three options:

| Option | What it means |
|---|---|
| **a. Delete duplicate from suite** | Suite becomes measurement-only (baseline + workflow + measurement). Skill stays single-source in wenstorm-blog-audit-skill. **Recommended.** |
| b. Make canonical repo a submodule in suite | Keeps both repos but with explicit dependency. Heavier. |
| c. Collapse into one repo | Rename suite → "wenstorm-blog-system" and move the canonical skill in. Largest change. |

### G2. Where does the new `/blog-improvement` skill live?

| Option | Tradeoff |
|---|---|
| a. Inside `wenstorm-blog-audit-skill` as a new `skill/blog-improvement/` subdir | Co-located with what it orchestrates. **Spec's preferred direction.** |
| b. In `wenstorm-migration/.claude/skills/blog-improvement/` | Lives beside the other operational skills. |
| c. Thin wrapper in `wenstorm-blog-skill-suite` that calls the two skill repos | Cleanest separation but adds a 3rd location. |

### G3. Experiment registry schema reconciliation
Canonical repo = 21 cols. Migration = 37 cols. New skill writes where?
(Recommend: migration's 37-col schema becomes canonical, old repo adopts it.)

### G4. v2/v3/new skill audit precedence
When three skills can audit the same article, who wins? (Recommend: v3 is
the baseline producer; v2 is the compliance checker; new skill is the
execution planner — they don't compete, they stack.)

### G5. Feedback-loop contract (decisions.jsonl)
What exact fields? Where does it live? Who reads it? (Recommend: one line
per decided opportunity, minimal — `opp_id, action_taken, scope, target_url,
pre_sha256, timestamp`. Written by new skill, read by review-harness.)

---

## 4. Proposed architecture

### Recommendation: thin orchestration layer with mode-handler plugins

```
                   wenstorm-keyword-pipeline
                   └── opportunity-backlog.json   ← PRIMARY INPUT
                                   │
                                   ▼
                       /blog-improvement
                       (new thin orchestration skill)
                                   │
          ┌────────────────────────┼────────────────────────┐
          │                        │                        │
   Pipeline-action           Pipeline-action           Pipeline-action
   = REWRITE                 = EXPAND_MERGE            = ADD_CROSS_LINKS
   = NEW_ASSET?no             (keep separate)           (preserves         
    (route elsewhere)         (NOT auto-merge)           article identity)  
          │                        │                        │
          ▼                        ▼                        ▼
   derive mode from           EXPAND_MERGE               ADD_CROSS_LINKS
   evidence:                  mode handler               mode handler
   - CTR_OPTIMIZE                 │                           │
   - ENRICH_EVIDENCE              │                           │
   - CONVERSION_OPTIMIZE          │                           │
   - TARGETED_REWRITE             │                           │
          │                        │                           │
          ├─ reuse: Section B audit (purchase-intent-blog-audit)
          ├─ reuse: baseline_report.py (blog-authoring-v3)
          ├─ reuse: visibility_guardrails.py (blog-authoring-v3)
          ├─ reuse: keyword_preservation_check.py (blog-keyword-density-audit)
          ├─ reuse: gsc_pages.py + extract_owner_blog_audit.py
          └─ reuse: _shared/verified_facts.yaml + _shared/product_spec_references.yaml
                                   │
                                   ▼
                          Scoped revision package
                          (Phase 7 deliverables)
                                   │
                                   ▼
                          OWNER REVIEW GATE
                                   │
                                   ▼
                     On approval → publish-and-track
                     (reuses existing Shopify push +
                     snapshot + experiment registry
                     + review-harness)
                                   │
                                   ▼
                          decisions.jsonl entry
                          (opp_id → feedback loop)
```

### Why thin orchestration, not "extend v2"

1. **v2's revise is a stub.** Extending `NotImplementedError` is writing it
   fresh. No sunk cost preserved.
2. **v3 already implements 13-step existing-blog optimization** with
   baseline + guardrails. Reusing v3's engine via a routing layer is
   strictly less code than re-implementing in v2.
3. **Pipeline integration lives naturally at the orchestration layer**,
   not inside any one audit skill. A routing layer can decide between
   audit skills per action type without polluting any individual skill
   with the integration contract.
4. **Three-mode authorization is preserved** verbatim — the new skill
   inherits AUDIT / REVISE / PUBLISH_AND_TRACK from v2's documented model
   and routes to mode-specific handlers within the REVISE mode.

### Where the new skill lives (my pick)
Option G2.a — new `skill/blog-improvement/` directory inside
`wenstorm-blog-audit-skill` repo. Same repo, sibling to
`skill/purchase-intent-blog-audit/`. Pros: co-located with the experiment
registry + article snapshots the skill operates on. Cons: requires
G3 (registry schema reconciliation) to happen first.

### Structure of the new skill

```
wenstorm-blog-audit-skill/
├── skill/
│   ├── purchase-intent-blog-audit/   (existing, unchanged — AUDIT only)
│   └── blog-improvement/              (NEW — thin orchestration)
│       ├── SKILL.md
│       ├── orchestrator.py            (consumes backlog.json, routes by action)
│       ├── modes/
│       │   ├── ctr_optimize.py
│       │   ├── enrich_evidence.py
│       │   ├── conversion_optimize.py
│       │   ├── targeted_rewrite.py
│       │   ├── recovery_audit.py
│       │   ├── add_cross_links.py
│       │   └── expand_merge.py
│       ├── decision_log.py            (writes decisions.jsonl)
│       └── references/
│           ├── ctr-optimization.md
│           ├── evidence-enrichment.md
│           ├── conversion-optimization.md
│           ├── targeted-rewrite.md
│           ├── recovery-audit.md
│           ├── internal-linking.md
│           ├── seo-preservation.md
│           └── pipeline-integration.md
```

Each `modes/*.py` is a **plugin that composes existing capabilities** —
not a from-scratch reimplementation. They enforce the "default scope"
rule from the spec (CTR_OPTIMIZE touches only title/meta, etc.).

---

## 5. What Phase 1 produces (deliverables ready for review)

1. ✓ This document (Phase 1 audit + capability matrix + architecture decision)
2. ✓ The four recorded commit SHAs
3. ✓ Named gaps G1–G5 requiring owner decision
4. — Not produced yet (requires owner approval): skill scaffolding, mode-handler
   plugins, pipeline-integration contract, regression tests, pilot runs

---

## 6. What happens next (gated on owner review)

If the architecture is approved as-written, the next step is a **Phase 2 pre-work pack**
that resolves G1–G5 first — specifically:

- **G1:** PR to delete `purchase-intent-blog-audit/` from `wenstorm-blog-skill-suite`
- **G3:** Diff the 21-col vs 37-col experiment registry and produce a migration note
- **G5:** Write `pipeline-integration.md` with the exact decisions.jsonl schema

**No code is written** on the new skill until G1–G5 are resolved.

If the architecture is NOT approved, I'll iterate this document with
whatever direction you give — extend v2 after all, or merge into v3, or
go a different direction entirely.

---

## 7. Hard constraints honored throughout this audit

Per the spec:

- ✓ Did not modify any live Shopify content
- ✓ Did not modify the keyword-pipeline scoring system
- ✓ Did not modify the general new-blog-creation workflow
- ✓ Did not create duplicate schemas (the pipeline's `opportunity_schema.json`
  stays authoritative)
- ✓ Did not touch any skill code in this phase
- ✓ Recorded exact commit SHAs for all four code locations
- ✓ Preferred reuse over new code at every capability
- ✓ Flagged the `wenstorm-blog-skill-suite` duplicate I created last session
