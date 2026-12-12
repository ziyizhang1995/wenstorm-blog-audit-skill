---
name: purchase-intent-blog-audit
description: Audit, revise, or publish-and-track a WenStorm blog article (vehicle-specific or general buying-decision guide) against the 5-step purchase-intent editorial framework. Mode-separated — a read-only audit never changes files; revise and publish-and-track require explicit authorization.
when_to_use: >
  When the user asks to "audit", "check", or "review" an article → Audit mode.
  When the user asks to "revise", "fix", "improve", or "apply the framework to" an article → Revise mode (requires authorization for the specific scope).
  When the user asks to "publish", "push", or "ship" a prepared revision → Publish-and-track mode.
  When the user asks "does this follow our rules" or references the vehicle-specific blog series → Audit mode by default.
---

# purchase-intent-blog-audit

Captures the 5-step editorial framework established in EXP-005, EXP-008, EXP-009, and EXP-010.

## Three modes — pick the right one before acting

The CRITICAL distinction: a request to "check this article" ends with findings, not edits. A request to "fix" or "improve" ends with prepared changes. A request to "publish" ends with a live push + tracking artifacts.

| Mode | Default when | What it does | What it does NOT do |
|---|---|---|---|
| **Audit** | User says "check", "audit", "review", "does this follow" | Reads the article, verifies claims, produces a findings report with 4 statuses per check (Pass / Needs revision / Not applicable / Evidence missing) | NEVER modifies files · never pushes to Shopify · never commits · never schedules reminders |
| **Revise** | User explicitly says "fix", "revise", "improve", "apply the framework" | Prepares a revision within the user's stated scope. Returns a diff summary + the prepared body_html, optionally pushed if the user already authorized that scope | Does not expand scope beyond what the user asked for. Does not treat each individual correction as needing fresh authorization — authorization carries forward within the stated scope. |
| **Publish-and-track** | User explicitly says "publish", "push", "ship", or confirms a prepared revision | Pushes to Shopify Admin API, verifies the live render matches the submitted body_html, captures baseline + post-push snapshots, appends to registry, writes tracking doc, builds .ics, commits + pushes to GitHub | Does not re-run audit mid-publish. Does not promise a measurement verdict on a fixed date (see §Checkpoints and reviews). |

**Monitoring restricts edits, not audits.** An article under T+30 monitoring can be audited freely at any time. Only Revise / Publish-and-track modes should ask about the monitoring confound.

## Inputs accepted

- Shopify article handle (e.g. `tesla-model-y-home-charging-guide`)
- Shopify article_id (numeric)
- Direct HTML content (for drafts not yet in Shopify) — pass via `--html <path>` or stdin
- URL on the live site — handle will be extracted

## The 5-step editorial framework (summary — full text in FRAMEWORK.md)

**Topic formula**: Specific vehicle / equipment context + charging situation or question + decision to make. Must have a concrete trigger (missing equipment, insufficient speed, incompatible connector, new parking arrangement, second location). Vehicle name alone does NOT establish buying intent.

**One primary question per article.**

**Five editorial steps:**
1. **Answer the question directly.** Readers should understand the main answer without a quiz or completing the article. Make the primary question and direct answer immediately clear. (The specific phrasing — "Q-form", "~90 words", etc. — is a guideline, not a rule. The goal is clarity, not a word count.)
2. **Help readers identify their setup.** Compact table or optional selector. Include the setup dimensions that can CHANGE this article's recommendation (not all nine every time). Framework dimensions: market, model year, trim, actual inlet, existing equipment, available outlet, charging time, daily driving, cable reach.
3. **Show evidence.** Distinguish three categories:
   - **Manufacturer specifications** — cite source + model year / trim / market. Example: "per Chevrolet 2022 Bolt EV owner's manual, page 200 (US)".
   - **WenStorm calculations** — show inputs, assumptions, formula; label clearly as estimate.
   - **Owner accounts** — attributed with context; never presented as WenStorm testing or proof of compatibility.
4. **Explain when the product is unsuitable.** Cover the meaningful limitations relevant to the primary question. Required coverage categories (not a count): existing-equipment-sufficient, another-product-more-appropriate, missing-information-prevents-recommendation. Do NOT pad with scenarios that don't apply.
5. **Offer one relevant next step.** Match action to outcome: suitable product → exact variant; existing equipment OK → keep using; unresolved compatibility → manufacturer support; uncertain electrical install → qualified electrician; different need → appropriate alternative. **Never force every reader toward a purchase.**

See `FRAMEWORK.md` for the full verbatim framework (source of truth).

## Audit mode — what the script does

**v2 output has TWO sections, reported separately.** A technically compliant article does not automatically receive a high conversion rating.

- **Section A — Technical and editorial compliance:** publishing standards, factual accuracy, safety, SEO structure, schema, links, mobile readability.
- **Section B — Purchase conversion effectiveness:** visitor intent, product relevance, scenario coverage, buy-box quality, CTA placement, purchase journey.

Each finding carries:

- **Status:** PASS · NEEDS_REVISION · NEEDS_REVIEW · EVIDENCE_MISSING · NOT_APPLICABLE
- **Priority:** P0 (ship-blocker) · P1 (fix in same pass) · P2 (nice-to-have)
- **Expected purpose:** safety · seo · ai_visibility · user_experience · conversion · compliance
- **Evidence** (what the script observed)
- **Recommended modification** (how to fix)

(Pre-v2 used UNDETERMINED for both editorial-judgment and missing-evidence cases. v2 keeps EVIDENCE_MISSING for unverifiable external references and uses NEEDS_REVIEW for relevance/judgment calls. `UNDETERMINED` remains as an alias to NEEDS_REVIEW for back-compat.)

**The script is advisory, not a gate.** A NEEDS_REVISION finding should be reviewed, not auto-fixed. A missing decision table on a focused adapter article may be a correct absence — not a failure. Only require scenario categories and outcome paths genuinely applicable to the article's search intent. Do NOT force every article into an identical content structure.

**Do not claim a modification will increase conversion without measurement.** Section B findings are hypotheses to test, not guaranteed outcomes.

### Section A checks (technical + editorial compliance)

Grouped by framework rule. Each check reports status + evidence + remediation.

**Rule 2 — Primary question clarity**
- TL;DR is the first H2 (a preamble `<style>` block is allowed and skipped by the regex)
- TL;DR heading is a statement, NOT a question
- **NEW in v2:** flags lengthy generic editorial disclaimer at article top. Boilerplate phrases like "Educational content, not electrical or insurance advice" or "This article has not been reviewed by a licensed electrician" are FLAGGED, not required. Replace with a scenario-specific safety notice placed below the TL;DR. Legally required disclosures stay.

**Rule 3a — TL;DR compact**
- Soft cap ≤ 110 words in the TL;DR paragraph itself (excluding any table beneath).
- Do not enforce an arbitrary keyword density. Evaluate topical relevance, search intent, clarity, and natural terminology instead.

**Rule 3b — Setup identification**
- Compact decision/situation table OR scenario selector present (NEEDS_REVIEW if neither — may be N/A for pure explainers / troubleshooting)

**Rule 3b-wrap — Mobile table readability**
- Every `<td>` / `<th>` must have `overflow-wrap:break-word` (either inline OR via a scoped `<style>` block with `.ws-table-wrap` selectors — **v2 recognizes both forms**)

**Rule 5b-schema — Buy-box standard**
- ws-buy-card marker IS the standard. Hand-authored `<div class="ws-buybox">`, legacy flex-HTML, `<aside class="ft-adcard">`, and any `<!-- ws-ad-card: b64: -->` marker are all P0 blockers (no Product JSON-LD renders).

**Rule 5c-spec — Product-spec consistency across references (v2.1, 2026-12-12)**
- Loads the centralized spec reference at `.claude/skills/_shared/product_spec_references.yaml` (keyed by Shopify product handle).
- For each referenced product with a `range_estimate`, scans the article body for mi/hr claims near a mention of that product (handle, marker, or generic SKU descriptors like "32A portable", "Level 2 portable", "NEMA 14-50").
- FLAGS (NEEDS_REVIEW, P1 compliance) any claim that drifts from the approved range by more than 3 mph on either endpoint, UNLESS the same sentence / table cell / list item contains one of:
  - A vehicle-specific manufacturer citation (`per Tesla`, `per Chevrolet`, `owner's manual`, etc.)
  - A labelled WenStorm calculation (`calculated`, `calculation`, `approximately`, `depending on`, `varies with`)
  - An explicit different-product-class attribution (`40A`, `48A`, `80A hardwired`, `Wall Connector`, `Mobile Connector`, `Gen 2`, `Gen 3`, `Emporia`, `ChargePoint`, `Grizzl-E`, etc.)
- Status is NEEDS_REVIEW (not NEEDS_REVISION) because the script can't be certain whether a claim is a generic drift or a legitimate different-class / vehicle-specific statement. The excerpt in the finding gives the reviewer enough context to judge.
- **Owner-approved canonical for the 32A Level 2 Portable charger (2026-12-12):** *"Adds approximately 25–35 miles of range per charging hour for efficient EVs, depending on vehicle efficiency and charging conditions."* Treated as an estimate, not a guarantee or measured product spec. See `product_spec_references.yaml` for the full approved wording.
- **To add a new SKU to the consistency check:** add a `range_estimate` block to `product_spec_references.yaml` and the audit picks it up automatically on the next run — no script change required.

**Rule 3c — Primary-source evidence (v2: deduplicated by host)**
- Counts DISTINCT host domains, not raw link occurrences. Three links to tesla.com = 1 source, not 3.
- Recognized primary-source hosts: NFPA, DOE AFDC, NHTSA, SAE, IRS, EPA, EIA, UL, IEC, major OEMs (Tesla, Ford, GM, Hyundai, Rivian, etc.)
- Charging-rate estimates must have attribution (`per [brand]`, `approximately`, etc.)
- Flags invented-example patterns (fake-testing / fake owner-quote anti-patterns)
- Separately: counts prose citations (e.g. "NEC 210.19") and flags if the article names authorities but hyperlinks none of them.

**Rule 3d — Unsuitable-cases coverage**
- Section labeled with "NOT the right fix", "not suitable", "when to call", "when this isn't right", etc.
- Required scenario categories (existing-equipment-sufficient / another-product-more-appropriate / missing-info-prevents-recommendation) — reports which are present, does NOT fail on absence when not relevant.

**Rule 3e — Next step**
- Lists which of the 5 common outcome paths appear (product-link, keep-using-existing, manufacturer-support, licensed-electrician, alternative-guide-link). Reports counts, does NOT demand all 5.
- Scans for pushy purchase language (anti-pattern)

**Rule 5 — Tracking + link resolution**
- UTM parameters on hand-authored product CTAs (NEEDS_REVIEW, not fail — ws-buy-card markers get UTM at render time via the Liquid snippet)
- **v2 internal-link check:** full Shopify Admin pagination (fixes the pre-v2 250-handle cap false positives). Distinguishes `ok` / `redirect` (HTTP 3xx) / `broken` (confirmed 404) / `unreachable` (network / timeout — temporarily unverifiable). A 301 redirect is NEEDS_REVIEW not NEEDS_REVISION.

**Factual quality anti-patterns**
- "any household outlet" blanket claim
- "no landlord conversation" sweep
- "fully recharge regardless of starting state" promise
- Reversed NEC 125% rule (P0 — safety)
- "below 3% is safe" voltage-drop framing (performance ≠ permission)
- Deprecated `<!-- ws-ad-card: b64: -->` markers (P0 — schema)
- "16A/24A/32A dial" positive claim about the L2 portable (P0 — product is fixed 32A)
- Unverified L1 "automatic current reduction" claim

**Visual quality (structural only; relevance is NEEDS_REVIEW)**
- Alt text present on every `<img>`
- Articles with no images are not penalized.

### Section B checks (purchase conversion effectiveness)

For purchase-intent articles, the script evaluates:

**Visitor intent clarity**
- "If you're X..." phrasing somewhere in the body
- A problem-statement opening (first 2000 chars mention the trigger that brought the reader)
- A scenario table ("which situation describes you?") if the article routes to multiple decisions

**Product relevance**
- Purchase-intent article with ZERO buy-box AND zero /products/ or /collections/ CTAs → NEEDS_REVIEW
- Troubleshooting article (title signals "tripping / why does / stopped") WITH a product recommendation → NEEDS_REVIEW (verify the recommendation is conditional, not the default outcome — many troubleshooting readers don't need to buy anything)
- Articles that correctly surface a WenStorm product where the reader's problem matches a SKU → PASS
- Does NOT force a product into pure educational primers or diagnostic articles.

**Buy-box quality**
- Scenario-oriented copy ("If X applies to you, product is the fit") must precede each buy-box marker. Generic spec-list-only copy is NEEDS_REVIEW.
- Buy-box uses the approved `ws-buy-card` theme component (checked in Section A Rule 5b-schema).
- CTA clarity and product-image accuracy are human-review items (NEEDS_REVIEW).

**Buy-box placement**
- First buy-box position measured by character offset / total body length:
  - ≤50% depth → PASS
  - 50–75% → NEEDS_REVIEW
  - \>75% → NEEDS_REVISION (most readers don't reach there)

**Purchase journey**
- Character distance between TL;DR end and first buy-box marker:
  - \<3,000 chars → PASS (short, decisive path)
  - 3,000–8,000 → NEEDS_REVIEW (verify intervening content earns the scroll)
  - \>8,000 → NEEDS_REVISION (move a CTA higher)
- If the article signals purchase intent but has no scenario selector AND no comparison table → NEEDS_REVIEW (consider adding one to speed decisions)

### Rule 6 — Keyword Preservation (v2.2, 2026-12-12)

When optimizing an EXISTING article for purchase conversion, preserve its existing SEO strengths. This rule is MANDATORY for every `revise` of a live article that has measurable GSC traffic.

### Before modifying the article

1. **Identify primary and secondary keywords** using actual GSC query data for this URL (28-day or 90-day window — pass handles via the GSC export; the skill does not auto-pull this).
2. **Record the baseline**: article body word count, per-keyword frequency, keyword density (%), and keyword placement in H1 / H2 / TL;DR / meta title / meta description.
3. **Identify existing headings and paragraphs that address high-impression queries.** These are the article's current SEO load-bearing elements — changing them risks breaking ranking.

### After modifying the article

1. **Run the same keyword-extraction method** on the revised body for before/after parity.
2. **Preserve primary keyword occurrences.** A drop >10% in a primary keyword count is a HARD FLAG for review before publish.
3. **Preserve keywords in H1, H2 headings, TL;DR, meta title, meta description.** Structural placement carries more weight than body-density.
4. **Preserve existing search-intent coverage** and related technical terminology.
5. **Do not replace specific, relevant terminology with generic marketing language.** ("Level 2 charger" > "home charger"; "NEMA 14-50" > "240V outlet"; "Tesla Mobile Connector" > "Tesla charger.")
6. **Do NOT introduce keyword stuffing.** No arbitrary target density. A density decrease because of added useful content is acceptable — but it must be EXPLAINED in the revision log.

### Required deliverable: BEFORE/AFTER comparison table

Every `revise` on a live article with GSC traffic must produce a table:

| Keyword | Tier | GSC Impressions | Before Count | After Count | Before Density | After Density | Status |
|---|---|---|---|---|---|---|---|

Status values:
- `=` — unchanged
- `+N` — N occurrences added
- `-N` — N occurrences removed
- `-N% PRIMARY` — HARD FLAG. Primary keyword dropped ≥10%. Requires owner review before publish.
- `n/a` — keyword not present in either version (e.g., long-tail candidate not applicable to this article)
- Explanatory tag (e.g. "intentional — avoid 'mph' per 2026-12-12 directive") if the loss was a deliberate substitution

### Automation

The `blog-keyword-density-audit` sibling skill owns the counting logic. Invoke via `scripts/keyword_preservation_check.py`:

```bash
# BEFORE any revision — freeze the keyword profile against the baseline HTML.
# If no profile exists, the skill discovers one from GSC first (auto-pull via
# service-account creds at GOOGLE_CREDS_PATH).
python3 scripts/keyword_preservation_check.py freeze --handle <handle>

# AFTER the revised body is prepared — produce the Rule 6 comparison table.
# Exit code is non-zero if HARD FLAGS fire; use it as a pre-publish gate.
python3 scripts/keyword_preservation_check.py compare --handle <handle> \
    --before baselines/article-snapshots/<handle>.pre-<expXXX>.html \
    --after  <revised-body.html>
```

Thresholds (editorial review triggers, not ranking requirements):
- Primary keyword family density drops ≥ 10% relative → HARD FLAG
- Primary keyword lost from H1 / meta title / meta description / TL;DR → HARD FLAG
- Secondary / commercial drops ≥ 25% relative → REVIEW
- Editorial word count changes ± 30% → REVIEW

Review the Markdown report at `reports/keyword_density/<handle>/compare_<date>/compare_report.md` before publish. HARD FLAGS require explicit owner sign-off; REVIEWs can be acknowledged inline in the tracking doc.

### Rationale

A revision that technically improves conversion can still net-negative if it demolishes the article's organic reach. The comparison table makes any trade-off visible before the push — so if a conversion edit also drops a primary keyword 30%, the owner can decide whether the conversion lift is worth the ranking risk, rather than discovering the ranking loss at T+30.

---

## Conversion measurement baseline (recorded at publish time)

When analytics data is available, the baseline table in every audit report is populated with:
GSC impressions (28-day) · GSC clicks · Organic CTR · Average search position · Article landing sessions · Product CTA clicks · Add-to-cart events · Attributed Shopify orders · Purchase revenue.

**Mark unavailable metrics as `unverified`, not 0.** Review at T+7, T+14, T+30.

### Running the script

```
python3 audit-script.py audit <handle-or-article-id>           # live article
python3 audit-script.py audit --html path/to/draft.html        # pre-publish HTML
python3 audit-script.py audit --output <path> <handle>         # write report to file
```

## Revise mode — what the script does

Required: `--scope "<description of what the user authorized>"`. Example: `--scope "Fix broken links, add TL;DR Q-form, replace deprecated ws-ad-card marker with inline card"`. Scope is append-only within a single invocation; the script will NOT expand beyond the stated scope.

For each check that is NEEDS_REVISION AND falls within scope, the script prepares a diff. Returns:
1. A summary table of changes
2. The prepared body_html as a diff vs the current live state
3. Optionally pushes to Shopify (if `--publish` flag OR if the user's authorization statement included publish authority)

Authorization carries forward within the invocation — the script does not ask about every individual correction. It asks ONCE if the scope is unclear.

## Publish-and-track mode — what the script does

Required: a prepared revision from Revise mode, OR direct `--body-file <path>` input + explicit publish authorization.

1. Push body_html to Shopify Admin API
2. Fetch the live article immediately after push; verify the submitted body matches live
3. Capture pre-push snapshot (if not already captured) to `baselines/article-snapshots/<handle>.pre-<expXXX>.html`
4. Capture post-push snapshot to `baselines/article-snapshots/<handle>.post-<expXXX>.html`
5. Compute SHA256 for both
6. Append row to `data/seo_experiment_registry.csv` (new EXP-XXX)
7. Write tracking doc to `reports/seo_experiments/<expXXX>-tracking.md` using TRACKING_TEMPLATE.md
8. Build `.ics` with checkpoints — labeled as "review dates", NOT "verdict dates"
9. Append handle to `data/edited_article_handles.txt`
10. Git add scoped files only; commit with structured message; push to `origin/baselines/article-snapshots`
11. Return a 4-section completion note: changes · claims verified + evidence gaps · publication status + timestamp · tracking available + review dates

## Checkpoints and reviews (not fixed-date verdicts)

Review dates default to T+7, T+14, and T+30 from the push timestamp — but these are **checkpoints for review**, not promised verdicts.

At each checkpoint, the review reports **observed changes** and distinguishes them from **causal conclusions**. Returns one of:

- **Observed improvement** — specific metric moved; attribution to the revision is plausible given control URLs
- **Observed regression** — specific metric fell; decide rollback vs continue
- **Insufficient evidence** — traffic / sales / cart-adds too low to judge. Extend monitoring OR acknowledge the article may not get enough traffic for a measurable verdict ever.
- **Confounded** — simultaneous changes to related articles / products / platform prevent attribution

Pre-registered pass/fail thresholds are STARTING POINTS. If actual data volumes are too low to meet them, the honest review is "insufficient evidence" — not a forced verdict.

**Record major revisions and confounding factors in the tracking doc.** Keep every tracking doc updated with any post-publish touches (even small ones).

## Disclaimers, disclosures, and metadata (v2 — 2026-12-11)

### Disclaimer policy (NEW)

**Do not use lengthy, generic editorial disclaimers at the beginning of blog articles.** Avoid boilerplate like:

- "Educational content, not electrical or insurance advice."
- "This article has not been reviewed by a licensed electrician prior to publication."

These interrupt the direct answer, add low-relevance content, and reduce reader confidence. The v2 audit script FLAGS them as NEEDS_REVISION (P1, user_experience).

Instead:

- Place the TL;DR immediately after the article title, except where a legally required disclosure must appear first.
- Use concise, **scenario-specific** safety notices where appropriate — placed BELOW the TL;DR.
  - *Example for a breaker-tripping article:* "If your EV charger keeps tripping the breaker, stop charging and have the circuit checked by a licensed electrician. Do not repeatedly reset the breaker."
- Integrate technical limitations, manufacturer instructions, and electrical-code requirements into the relevant sections (not a blanket preamble).
- Preserve legally required disclosures and material safety information.
- Never fabricate professional review, certifications, testing, or firsthand experience.

**The audit must not penalize articles that lack a generic editorial disclaimer.** The absence of boilerplate is the default-correct state.

### Product-recommendation disclosure

Place a brief inline disclosure next to each product recommendation. A longer footer disclosure is optional if it serves readers. The right location is the one that makes the disclosure useful at the moment of reading, not a fixed template rule.

### Title / meta changes

Factual corrections do not need to wait for GSC evidence. Keyword additions for density do. Any title/meta change should be recorded in the tracking doc with its reason.

## Visual-quality check

Not a count — a relevance check. For each article, confirm visuals (if any):

1. Help the reader identify their equipment or understand the decision (not decorative stock photos)
2. Match the stated vehicle, model year, and actual product (compare image hash against the product's current primary image on Shopify)
3. Use verified data for connector diagrams, voltage/current comparisons, outlet-face illustrations (same source-attribution rules as text)
4. Clearly distinguish illustrations from real installations or owner evidence (caption + label)
5. Remain readable on mobile (test at ≤ 360px width if HTML preview is available)
6. Have appropriate alt text

Articles with no images are not penalized. Add images only when they help the reader; do not add images to pad the article.

## Hard rules (unchanged from framework)

| Rule | Reason |
|---|---|
| Scope discipline (commit only EXP-scoped files) | Keep push history clean |
| No invented cases, test results, photos, certifications | Honesty + legal |
| No fake social proof / undisclosed sampling | Legal + brand |
| No persona byline on safety-adjacent content — use `WenStorm` editorial byline + scenario-specific safety notice (NOT a lengthy "About this guide" disclaimer block) | Risk management (v2 policy, 2026-12-11) |
| No "FAQPage rich results" SEO claims | Google removed May 2026 |
| Treat missing tracking as missing, not zero | Honesty |
| Never force every reader to purchase | Framework rule 3e |
| Component scope | Never silently change a theme component — override inline in the article |
| Verify every link before publishing | 404s are reader-visible |
| Preserve URL unless user explicitly authorizes a change | URL change is a 301 cost |
| Factual corrections to title/meta OK without GSC evidence; keyword additions NOT OK without evidence | Honesty + SEO integrity |
| Standard `ws-buy-card` markers for every buy-box; no deprecated `ws-ad-card` markers; Product JSON-LD must render | Schema, AI visibility |
| Responsive table-cell wrapping — inline per-cell OR scoped `.ws-table-wrap` CSS, both valid | Mobile readability |
| Primary-source hyperlinks for technical claims (deduplicated by distinct host; ≥2 distinct required) | Compliance |
| Only require scenario categories + outcome paths genuinely applicable to the article's intent — do NOT force every article into an identical structure | Avoid padding |
| Do not claim a modification will increase conversion without measurement | Honesty |

## Reference files

- `.claude/skills/_shared/product_spec_references.yaml` — **centralized product-spec reference, keyed by Shopify product handle. Single source of truth for approved marketing specs and canonical customer-facing wording. Read by audit-script.py for Rule 5c-spec consistency check.**
- `.claude/skills/_shared/verified_facts.yaml` — shared fact repository used across skills (adapter compat, warranty, product dimensions, etc.)
- `FRAMEWORK.md` — verbatim 5-step framework (source of truth; cite directly, don't paraphrase)
- `CONVERSION_LESSONS.md` — 15 principles + anti-patterns + pre-publish checklist (what we've learned about what converts)
- `TRACKING_TEMPLATE.md` — tracking doc template (fill with experiment-specific values)
- `COMMIT_PATTERN.md` — git commit message pattern
- `CHATGPT_HANDOFF.md` — ChatGPT second-opinion audit setup via GitHub connector + reusable prompt
- `audit-script.py` — programmatic auditor (mode-based)
- `STATE.md` — current experiment status, vehicle-series queue, dated platform facts (**maintained reference file — update when state changes, don't let the SKILL.md go stale**)

## Dual-audit workflow

For every article at publish time, run BOTH auditors:

1. **Python script** (`audit-script.py audit <handle>`) — fast deterministic Section A + Section B checks, ~6 seconds. v2 separates deterministic technical checks from editorial-judgment items.
2. **ChatGPT via GitHub connector** — second-opinion content review. Catches prose-quality + relevance issues the script marks as NEEDS_REVIEW. See `CHATGPT_HANDOFF.md` for setup + prompt template.

The two complement each other. The script catches structural issues; ChatGPT catches content-quality issues. Both are advisory; the owner makes the final call.

**Separate deterministic from editorial.** The script's NEEDS_REVISION items are objective (a broken link, a deprecated marker, missing wrap properties). The NEEDS_REVIEW items require a human or model to judge relevance ("is this scenario table the right one for this article's intent?"). Do not auto-fix NEEDS_REVIEW items.
