# G5 — `decisions.jsonl` Round-Trip Feedback Contract

**Phase 2 pre-work. Local branch: `blog-improvement/phase2-prep`. NOT pushed.**

## Problem

The upstream keyword pipeline emits `opportunity-backlog.json` with a
stable `id` field (slug). The downstream review-harness emits weekly
T+7/T+14/T+30 verdicts. **Nothing connects these two.** Verdicts never
feed back into the next week's prioritization. The new `/blog-improvement`
skill is the first downstream consumer of the backlog and is the right
place to close the loop.

## Decision

A single append-only log at `data/decisions.jsonl` in the operational repo,
one line per decided opportunity. Six fields. No schema evolution.

## Schema

```json
{
  "opp_id": "charge-ev-from-dryer-outlet",
  "action_taken": "CTR_OPTIMIZE",
  "scope": "Rewrite SEO title and meta description. Do not touch body, H1, TL;DR, buy-box.",
  "target_url": "https://www.wenstormcharge.com/blogs/guides/charge-ev-from-dryer-outlet",
  "pre_sha256": "a1b2c3d4e5f6...",
  "timestamp": "2026-12-26T14:35:12Z"
}
```

| Field | Type | Required | Meaning | Source |
|---|---|---|---|---|
| `opp_id` | string | ✓ | Stable slug from pipeline's `opportunity_schema.json`. Pipeline-authoritative. **This is the join key.** | `opportunity-backlog.json[].id` |
| `action_taken` | string | ✓ | One of the 7 spec modes, OR `SKIP`, OR `DEFERRED`. Enum: `CTR_OPTIMIZE`, `ENRICH_EVIDENCE`, `CONVERSION_OPTIMIZE`, `TARGETED_REWRITE`, `RECOVERY_AUDIT`, `ADD_CROSS_LINKS`, `EXPAND_MERGE`, `SKIP`, `DEFERRED`. | `blog-improvement` mode handler at commit time |
| `scope` | string | ✓ | Verbatim `--scope` string the operator authorized for publish. Reused across the three-mode authorization model. | Operator input, captured at publish authorization |
| `target_url` | string | ✓ | Canonical URL the action applied to. Resolved via `skill.contracts.action_router.resolve_edit_target(opp, operator_target_url=...)` — NOT `existing_asset.urls[0]`. Precedence: operator override > pipeline-emitted `existing_asset.primary_url` (future field) > single-URL unambiguous > multi-URL requires operator choice. Must be a member of `existing_asset.urls`. | Resolved at the start of REVISE mode |
| `pre_sha256` | string | ✓ | SHA256 of the live article body_html immediately before publish. Enables rollback verification + "live article unchanged since baseline" check. | Captured via Shopify Admin API at the publish gate |
| `timestamp` | string (ISO 8601, UTC, suffix `Z`) | ✓ | When the publish actually happened. Must match `push_timestamp_utc` in the experiment registry row for the same opportunity. | Server time at publish push |

**Hard rule: no optional fields.** The log is minimal on purpose. Anything
else — audit scores, keyword-density deltas, review verdicts — lives in
the experiment registry (see G3), not here. `decisions.jsonl` exists
solely to join opportunity IDs to real-world actions and timestamps.

## Location

`<operational-repo>/data/decisions.jsonl`

(Not inside the skill repo. The log is operational state, like the
experiment registry.)

## Writer

Exactly one writer: the new `blog-improvement` skill's PUBLISH_AND_TRACK
mode. When publish succeeds, emit one line. When the operator explicitly
declines after review, emit one line with `action_taken: "DEFERRED"` and
`pre_sha256: "0000…0000"` (sentinel for "no publish happened").

The skill MUST NOT write partial lines on error. Use atomic write:
write to `decisions.jsonl.tmp`, then rename.

## Readers

| Reader | Purpose | When |
|---|---|---|
| `wenstorm-keyword-pipeline/review-harness/review_edits.py` | Match verdicts to opportunity IDs. Join `decisions.jsonl[opp_id]` ↔ `review-harness/history.json[opp_id]`. | T+7 / T+14 / T+28 |
| `wenstorm-keyword-pipeline/decision-engine/` | Dedup the backlog — opportunities whose `id` appears in `decisions.jsonl` within the last 90 days are not re-proposed as NEW_ASSET/REWRITE unless explicitly reopened. | Weekly run |
| `workflows/weekly-blog-pipeline.js` Measure phase | Cross-reference with `seo_experiment_registry.csv`. If an EXP-NNN exists for a `target_url` but no `opp_id` in `decisions.jsonl`, that's a drift warning (someone pushed without routing through the skill). | Weekly run |

## Backward compatibility

- Pipeline runs before this contract: no `decisions.jsonl` reference →
  behaves as today (no dedup, no feedback).
- Pipeline runs after this contract with the file missing: treat as
  empty. Create on first write.
- Pipeline runs after this contract with corrupt lines: log + skip the
  line; do not crash.

## What this contract explicitly does NOT do

- **Does NOT** replace the experiment registry. The registry has 37 cols
  of measurement state; this log has 6 fields of attribution state.
- **Does NOT** store results of review checkpoints. Those live in the
  registry's `verdict_t7/14/30` columns.
- **Does NOT** store the full backlog opportunity. Only the ID + what
  the skill did about it.
- **Does NOT** version. Append-only. If an opportunity is reopened
  later, a new line is appended with a new timestamp and a scope note
  that references the prior line.

## Example full exchange

### Week 1 — pipeline emits backlog

```jsonc
// wenstorm-keyword-pipeline/outputs/opportunity-backlog.json
{
  "id": "nema-14-50-ev-charger-guide",
  "user_decision": "Which NEMA 14-50 charger should I buy...",
  "action": "REWRITE",
  "priority": 82,
  "existing_asset": { "status": "EXACT_MATCH", "urls": ["https://.../nema-14-50-ev-charger-guide"] },
  ...
}
```

### Week 1 — `/blog-improvement` routes it

Operator authorizes `--scope "Title+meta only. Do not change body."` →
mode handler = `ctr_optimize`.

### Week 1 — publish lands

```jsonl
// data/decisions.jsonl (new line appended)
{"opp_id":"nema-14-50-ev-charger-guide","action_taken":"CTR_OPTIMIZE","scope":"Title+meta only. Do not change body.","target_url":"https://www.wenstormcharge.com/blogs/guides/nema-14-50-ev-charger-guide","pre_sha256":"8f7c…","timestamp":"2026-12-26T14:35:12Z"}
```

Experiment registry row also written (37-col row, `experiment_id: EXP-041`,
`push_timestamp_utc: 2026-12-26T14:35:12Z`).

### Week 2 — pipeline re-runs

Decision engine reads `decisions.jsonl`. Finds `nema-14-50-ev-charger-guide`
decided 7 days ago. Does **not** re-emit it as a priority this week
(unless `--force-reopen`).

### Week 5 — review-harness runs T+28

Matches `opp_id` → fetches current GSC page metrics → joins with
`pre_sha256`'s baseline → emits verdict. Writes verdict to experiment
registry cols 32–34, not back to `decisions.jsonl`.

## What needs to exist before the new skill can write to this log

Nothing. The log is created on first write. No pre-seeding.

## What needs to exist before the pipeline can read from this log

An update to `wenstorm-keyword-pipeline/decision-engine/` that adds
`decisions.jsonl` as an optional dedup input. That change is Phase 4
pre-work, scoped to the pipeline repo, not this one.
