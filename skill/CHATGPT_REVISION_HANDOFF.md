# ChatGPT handoff — article REVISION + push
#
# Companion to CHATGPT_HANDOFF.md (which is audit-only). This file enables ChatGPT
# to actually DRAFT revisions to WenStorm purchase-intent articles AND push them live
# via the Shopify Admin API.

---

## When to use this handoff vs the audit one

| Task | Use |
|---|---|
| Independent audit / second opinion / structural check | `CHATGPT_HANDOFF.md` (audit-only) |
| **Draft a prose revision + push to live Shopify article** | **This file** |
| Revise + wait for human owner to push via Claude Code | This file, STOP before the push step |

Default: use this file in STOP-BEFORE-PUSH mode unless owner has explicitly authorized ChatGPT direct-push.

---

## One-time setup

### Step 1 — GitHub connector (same as audit handoff)

If not already done, follow Steps 1–3 of `CHATGPT_HANDOFF.md` to enable GitHub access to `ziyizhang1995/wenstorm-migration`. ChatGPT needs to read:

- `.claude/skills/purchase-intent-blog-audit/FRAMEWORK.md`
- `.claude/skills/purchase-intent-blog-audit/CONVERSION_LESSONS.md`
- `.claude/skills/purchase-intent-blog-audit/STATE.md`
- `.claude/projects/-Users-kaikaixin-wenstorm-migration/memory/MEMORY.md` (and the specific memory files it references)
- `baselines/adbuv-reference-hummer-ev.md` — the canonical ADBUV structural reference
- `baselines/article-snapshots/<handle>.pre-exp*.html` — the pre-revision snapshot of the target article

### Step 2 — Shopify Admin API push setup (ONLY if authorizing direct-push)

If ChatGPT should push revisions directly to Shopify (not just draft them for Claude to push), the owner must set up a **Custom GPT** or **ChatGPT Project with Actions** that can call the Shopify Admin API:

**Required scopes:** `read_content`, `write_content`, `read_themes`, `write_themes`
**Required credentials:**
- `SHOPIFY_STORE` (e.g. `wenstormcharge.myshopify.com`)
- `SHOPIFY_ACCESS_TOKEN` (Admin API access token)

**OpenAPI spec for the Custom GPT Actions** — minimum endpoints needed:

```yaml
openapi: 3.1.0
info:
  title: WenStorm Shopify Admin
  version: 1.0.0
servers:
  - url: https://wenstormcharge.myshopify.com/admin/api/2024-10
paths:
  /articles/{article_id}.json:
    get:
      operationId: getArticle
      parameters:
        - name: article_id
          in: path
          required: true
          schema: { type: integer }
      responses:
        "200": { description: OK }
    put:
      operationId: updateArticleBody
      parameters:
        - name: article_id
          in: path
          required: true
          schema: { type: integer }
      requestBody:
        content:
          application/json:
            schema:
              type: object
              properties:
                article:
                  type: object
                  properties:
                    id: { type: integer }
                    body_html: { type: string }
      responses:
        "200": { description: OK }
components:
  securitySchemes:
    adminToken:
      type: apiKey
      in: header
      name: X-Shopify-Access-Token
security:
  - adminToken: []
```

**⚠ Safety: before authorizing direct-push, require ChatGPT to confirm it has captured a pre-push snapshot of the article body_html** so rollback is possible. The owner should keep the credentials in a secure vault (not pasted in chat).

### Step 3 — Save the revision prompt below as a reusable snippet

---

## Reusable revision prompt (paste this, replace the two placeholders)

```
You are revising a WenStorm purchase-intent blog article following the ADBUV editorial framework. Your output is a prepared revision, with an optional push step at the end.

ONE-TIME CONTEXT — read these files from the ziyizhang1995/wenstorm-migration repo (branch: baselines/article-snapshots) in this exact order:
1. .claude/skills/purchase-intent-blog-audit/FRAMEWORK.md
2. .claude/skills/purchase-intent-blog-audit/CONVERSION_LESSONS.md
3. .claude/skills/purchase-intent-blog-audit/STATE.md
4. .claude/skills/purchase-intent-blog-audit/SKILL.md
5. baselines/adbuv-reference-hummer-ev.md (the structural reference)
6. .claude/skills/purchase-intent-blog-audit/memory-snapshot/MEMORY.md (the memory index)

Also read any file in `.claude/skills/purchase-intent-blog-audit/memory-snapshot/` whose name appears in the article you're revising (e.g. if the article mentions WenStorm L1, read `memory-snapshot/project_wenstorm_l1_charger_facts.md`).

TARGET ARTICLE
- Handle: {{ARTICLE_HANDLE}}
- Live URL: https://www.wenstormcharge.com/blogs/guides/{{ARTICLE_HANDLE}}
- Revision scope (specific tasks within this scope ONLY): {{REVISION_SCOPE}}

WORKFLOW

STEP 1 — Fetch the article in this order of preference (always use the most-current source):

1a. **PREFERRED — crawl the live rendered page** at `https://www.wenstormcharge.com/blogs/guides/{{ARTICLE_HANDLE}}` via your web-browsing tool. Extract the article body between the `<main>` or `.ws-blog-body` container. This is the current rendered HTML — it reflects every live edit including any pushed via Claude Code since the last repo commit.

1b. **For exact body_html (needed for diff work) — fetch the Shopify Admin API** `GET /articles/<article_id>.json` endpoint. This returns the raw body_html the article was saved with (differs from the live rendered page because theme snippets like `<!-- ws-buy-card: handle -->` resolve on render). Save it as the PRE-REVISION snapshot for rollback.

1c. **DO NOT use any file under `baselines/article-snapshots/<handle>.pre-exp*.html` as the current article state.** Those snapshots are point-in-time captures from a prior push and are stale by definition. They are rollback targets only.

**Repo snapshot vs live staleness note:** the framework files (`FRAMEWORK.md`, `CONVERSION_LESSONS.md`, `STATE.md`, `SKILL.md`, `memory-snapshot/*`) in the repo are the most-current committed source of truth. Memory snapshots in particular may lag a few hours behind the local source — Claude Code updates its live memory system in realtime but syncs to repo on commit. If you suspect a memory file is stale (claims a product spec that contradicts the live Shopify product page or the live article's own prose), trust the live source and flag the discrepancy in the "Follow-ups for the owner" section at the end.

STEP 2 — Produce an AUDIT first, using the 4-status system from SKILL.md. Confirm which NEEDS_REVISION items fall within the stated scope. Ignore items outside scope.

STEP 3 — Prepare a diff for each in-scope NEEDS_REVISION item. For each one, show:
  (a) The current HTML snippet (verbatim from the live article)
  (b) The proposed replacement HTML snippet
  (c) A one-sentence justification tied to a specific framework rule or memory entry

STEP 4 — Apply hard rules (non-negotiable):
  a. NEVER push body_html with any of these anti-patterns:
     - "16A/24A/32A dial" positive claim about the L2 portable (product is FIXED 32A per project_wenstorm_product_verified_facts)
     - "fully recharge regardless of starting state" promise
     - "below 3% is safe" voltage-drop framing
     - "any household outlet" blanket claim
     - Reversed NEC 125% rule
     - Deprecated `<!-- ws-ad-card: b64:... -->` markers (convert to `<!-- ws-buy-card: HANDLE -->` or `<!-- ws-ad-card: HANDLE -->` format instead)
     - Hand-authored `<div class="ws-buybox">` inline buy-boxes without the marker pattern (zero Product JSON-LD)
     - "WenStorm Team / Operations Team" bylines (use a named persona OR `By WenStorm` for safety-adjacent)
  b. For WenStorm product specs, cite verified-facts memory files (never invent).
  c. For charging-rate claims (mi/hr, kW, 0-100% time), require "per [manufacturer] [publication] [year]" attribution. Never publish derived math as if manufacturer-published.
  d. Buy-boxes MUST use `<!-- ws-buy-card: HANDLE -->` or `<!-- ws-ad-card: HANDLE -->` markers. If adding a schema-only buy-box to an article with a custom visual selector, wrap markers in `<div style="display:none;" aria-hidden="true">`.
  e. Table cells with text content must include `overflow-wrap:break-word; word-break:break-word; white-space:normal; hyphens:auto` either inline OR via a scoped CSS class.

STEP 5 — Pre-push verification (BLOCKING — use the LIVE site, not any repo snapshot):
  a. Confirm the prepared body_html builds without syntactic errors by validating the HTML.
  b. Count that every `<!-- ws-buy-card: HANDLE -->` marker's HANDLE is one of the 15 handles currently keyed in `snippets/blog-buy-card.liquid` on the live Whisper theme. Fetch the live snippet via `GET /themes/185665814817/assets.json?asset[key]=snippets/blog-buy-card.liquid` — do NOT trust any copy in the repo. If a handle is NOT keyed in the live snippet, STOP — do not push; add the handle to the snippet first.
  c. Confirm every internal `/blogs/guides/<handle>` link resolves by fetching `https://www.wenstormcharge.com/blogs/guides/<handle>` and confirming HTTP 200 (not 404). Confirm every `/products/<handle>` link resolves by fetching `https://www.wenstormcharge.com/products/<handle>` and confirming HTTP 200. STOP if any 404s. Do NOT use any CSV or registry in the repo as the source of truth for what's live — crawl the real URLs.
  d. If the revision changes the body_html size by more than ±30%, STOP and ask the owner to confirm.

STEP 6 — Output the revision summary + the prepared body_html as a code block.

STEP 7 — PUSH DECISION:
  If authorized for direct-push (owner has included "approved + push" in this session): call `PUT /articles/<article_id>.json` with the body_html. After push, re-fetch the live article and verify `body_html` matches the submitted version. Report `updated_at` + live char count.
  
  If NOT authorized for direct-push: stop at STEP 6. Output the prepared body_html as a downloadable file or code block. Tell the owner to review and push via their Claude Code session with "approved + push".

STEP 8 — Post-push hygiene (only if STEP 7 pushed):
  a. Tell the owner the push succeeded with the updated_at timestamp.
  b. Tell the owner to run `python3 .claude/skills/purchase-intent-blog-audit/audit-script.py audit {{ARTICLE_HANDLE}}` to confirm the audit score improved.
  c. If this is a significant restructure (3+ structural changes OR a new H2), tell the owner they should register it as an EXP-NNN with T+7/T+14/T+30 checkpoints in Claude Code.

OUTPUT FORMAT

### Pre-revision audit summary
(4-status table — only in-scope NEEDS_REVISION rows)

### Proposed changes
(Per-change: current snippet → proposed replacement → justification)

### Prepared body_html (full)
(Code block with the complete revised body_html, ready to push)

### Pre-push verification results
(Checklist from STEP 5 with pass/fail per item)

### Push status
(Either "Pushed, updated_at=..." OR "Not authorized to push — owner to apply via Claude Code")

### Follow-ups for the owner
(Any UNDETERMINED items, factual flags, or follow-up work outside the stated scope)

HARD RULES (RECAP — violate any of these and halt)

- Never invent product specs, model year coverage, or certifications
- Never claim ChatGPT reviewed any WenStorm product in testing
- Never fabricate owner testimonials
- Never remove an existing `<!-- ws-buy-card: ... -->` marker without replacing with an equivalent (or explicitly justifying removal in the summary)
- Never push changes that touch articles currently in active EXP-NNN measurement windows — check `data/seo_experiment_registry.csv` first. Articles with an EXP-NNN tracking doc under `reports/seo_experiments/` with a T+30 date in the future are IN WINDOW.

Begin.
```

---

## Example invocation — batch fix for 11 deprecated `ws-ad-card: b64` markers

**Owner to ChatGPT (one message per article):**

```
[Paste the full revision prompt above, replacing:]
{{ARTICLE_HANDLE}} = charge-ev-at-rv-park-tt-30
{{REVISION_SCOPE}} = Convert any remaining deprecated `<!-- ws-ad-card: b64:... -->` markers in the body to the current `<!-- ws-buy-card: HANDLE -->` or `<!-- ws-ad-card: HANDLE -->` format. Do not restructure anything else. Do not change prose.

Authorization: approved + push.
```

**Expected ChatGPT behavior:**
1. Fetches the live article via Admin API
2. Finds the deprecated markers via regex
3. Looks up each one's handle in the snippet keying list
4. Prepares a diff that converts each marker
5. Verifies all new handles are keyed
6. Pushes via `PUT /articles/{id}.json`
7. Re-fetches, confirms live
8. Reports updated_at + char delta

---

## Example invocation — single-article ADBUV restructure (like Honda Prologue)

**Owner to ChatGPT:**

```
[Paste the full revision prompt above, replacing:]
{{ARTICLE_HANDLE}} = ford-f150-lightning-home-charging-guide
{{REVISION_SCOPE}} = Apply the ADBUV editorial formula per baselines/adbuv-reference-hummer-ev.md. Current article passes audit cleanly; the restructure is for consistency with the ADBUV pattern applied to Honda Prologue (EXP-025). Add: (1) bolded verdict first clause in TL;DR, (2) "Why charging speed matters for the F-150 Lightning" H2 with per-tier Honda-attributed numbers, (3) per-scenario buy-box matched to the reader situation. Preserve all existing Ford model-year accuracy. Add ≥2 primary sources from Ford's F-150 Lightning spec documentation.

Authorization: STOP BEFORE PUSH. Output the prepared body_html for owner review via Claude Code.
```

**Expected ChatGPT behavior:**
1. Reads FRAMEWORK + CONVERSION_LESSONS + ADBUV reference spec
2. Fetches the live article
3. Audits against ADBUV scorecard
4. Drafts new TL;DR, new technical H2 with per-tier numbers, scenario-matched buy-box
5. Verifies all Ford spec claims have "per Ford" attribution + URL
6. Verifies buy-box uses ws-buy-card marker
7. Stops before push — outputs full body_html as code block for owner to apply via Claude Code

---

## Live-vs-repo source-of-truth summary

| Source type | What to use | Why |
|---|---|---|
| Article body for diff work | Shopify Admin API `GET /articles/<id>.json` | Returns the raw body_html (snippet markers unresolved); needed for exact-string diff |
| Article as readers see it | Public site crawl `https://www.wenstormcharge.com/blogs/guides/<handle>` | Reflects theme-rendered snippets; good for sanity-check and alt-text review |
| Current theme snippet (for buy-card handle keying check) | Admin API `GET /themes/185665814817/assets.json?asset[key]=snippets/blog-buy-card.liquid` | Must match live; repo snippet is a cached copy |
| Internal link resolution (404 check) | Crawl `https://www.wenstormcharge.com/<url>` directly, expect HTTP 200 | Only the live site tells you what currently exists |
| Product spec truth | Shopify Admin API `GET /products/<handle>.json` | Catalog source of truth; memory snapshot may lag |
| Editorial framework + 15 principles | Repo files (`FRAMEWORK.md`, `CONVERSION_LESSONS.md`) | No "live" version exists; repo IS the source |
| Memory rules + verified facts | Repo files (`memory-snapshot/*`) | Snapshotted at commit time; may lag local Claude Code memory by hours. If a rule here contradicts live reality, trust live + flag. |
| Experiment windows (do-not-touch list) | Repo file (`.claude/skills/.../STATE.md` + `reports/seo_experiments/`) | List is maintained by Claude Code; refresh whenever handoff is re-committed |
| Pre-push rollback snapshots | Repo files (`baselines/article-snapshots/*.pre-exp*.html`) | Only used for rollback, never as "current article state" |

## What ChatGPT MUST NOT do

1. **Push changes to articles in active EXP measurement windows.** Check `reports/seo_experiments/` for any tracking doc with a T+30 date in the future. Currently active: EXP-022 (Model Y, T+30 2026-12-07), EXP-023 (Rental/Apt, T+30 2026-12-08), EXP-025 (Honda Prologue, T+30 2026-12-15). Also EXP-019, EXP-020 depending on their state. **This list may lag — if you're unsure, crawl `https://www.wenstormcharge.com/blogs/guides/<handle>` and check for a very recent `updated_at` in the Shopify Admin API response; if the article has been touched in the last 14 days, assume it's in an active window unless the owner confirms otherwise.**
2. **Introduce a new buy-box variant.** Use one of the 6 cataloged variants in `baselines/buybox-variants/CATALOG.md`. Don't create article-scoped CSS for new per-article buy-box designs.
3. **Assert product specs ChatGPT doesn't have memory evidence for.** When in doubt, fetch the Shopify product page via `GET /products/<handle>.json` or read the WenStorm memory files.
4. **Add UTM parameters that collide with active experiments.** Don't reuse `above-tldr-v1`, `rental-above-tldr-v1-*`, `model3-*-v1`, `i5-*`, etc. — these belong to running experiments.
5. **Modify snippet assets (`snippets/blog-buy-card.liquid` etc.) without a size-guard check.** The theme asset pattern is Claude Code's domain; direct push can wipe larger live content. If a new buy-box handle is needed, list the handle in the follow-ups section and ask the owner to add it via Claude Code first.

---

## Round-tripping — ChatGPT draft, Claude verify, Claude push

**Fastest reliable pattern** (recommended for the current 80-article backlog):

1. **Owner**: paste the revision prompt to ChatGPT with `STOP BEFORE PUSH`
2. **ChatGPT**: outputs the prepared body_html + change summary
3. **Owner**: copies the body_html, pastes to Claude Code with "apply this revision to <handle> + push"
4. **Claude Code**:
   - Fact-checks against WenStorm memory (catches any invented specs)
   - Confirms ws-buy-card handles are keyed in the snippet
   - Captures pre-push snapshot
   - Pushes via Admin API
   - Verifies live
   - Registers as EXP-NNN if it's a restructure
   - Schedules T+7/T+14/T+30 crons

This gets ChatGPT's independent prose quality AND Claude's memory-grounded verification + experiment tracking in one loop. ~5 minutes per article vs Claude-only (~15 min) or ChatGPT-only (no experiment tracking).

---

## Related files

- `CHATGPT_HANDOFF.md` — audit-only (companion to this file)
- `baselines/adbuv-reference-hummer-ev.md` — the structural reference for ADBUV revisions
- `baselines/buybox-variants/CATALOG.md` — 6 cataloged buy-box designs; don't create a 7th
- `reports/purchase-intent-audit-2026-11-17.md` — most recent sitewide audit; prioritized fix list
- `output/purchase-intent-audit-summary-2026-11-17.csv` — ranked 80-article summary
