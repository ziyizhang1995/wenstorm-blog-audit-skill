# ChatGPT handoff — second-opinion audits via GitHub connector

Setup instructions and reusable prompts for using ChatGPT as a second-opinion auditor on WenStorm purchase-intent blog articles.

**Pattern:** ChatGPT reads the framework + conversion lessons + vehicle research directly from the `ziyizhang1995/wenstorm-migration` repo (via its GitHub connector), then audits the live article. No copy-paste after one-time setup.

---

## One-time setup

### Step 1 — Enable GitHub connector in ChatGPT

1. Open ChatGPT (chat.openai.com or the desktop/mobile app)
2. Go to **Settings → Connectors** (or **Settings → Beta features → Connectors**)
3. Find **GitHub** in the list; click **Connect**
4. Authorize OpenAI's GitHub app
5. When prompted for repo access, grant access to **`ziyizhang1995/wenstorm-migration`** (or "All repos" if you prefer)

### Step 2 — Verify the connector works

In ChatGPT, send:

> *Read `.claude/skills/purchase-intent-blog-audit/FRAMEWORK.md` from my `ziyizhang1995/wenstorm-migration` repo (branch `baselines/article-snapshots`) and summarize the 5-step editorial framework.*

If ChatGPT returns the 5 steps, the connector is working. If it says it can't access the repo, repeat Step 1 and confirm permissions.

### Step 3 — Save the audit prompt as a reusable snippet

Save the audit prompt below (Section "Per-article audit prompt") as a ChatGPT custom instruction, a saved prompt, or a text snippet in your clipboard manager. You'll paste it before each audit.

---

## Per-article audit prompt (copy this, replace `{{ARTICLE_URL_OR_HANDLE}}`)

```
You are auditing a WenStorm purchase-intent blog article as a second-opinion reviewer.

STEP 1 — read these files from the `ziyizhang1995/wenstorm-migration` repo
(branch: baselines/article-snapshots) in this exact order:

1. `.claude/skills/purchase-intent-blog-audit/FRAMEWORK.md`
2. `.claude/skills/purchase-intent-blog-audit/CONVERSION_LESSONS.md`
3. `.claude/skills/purchase-intent-blog-audit/STATE.md`
4. `.claude/skills/purchase-intent-blog-audit/SKILL.md`

STEP 2 — fetch the article:

Article URL or handle: {{ARTICLE_URL_OR_HANDLE}}

If it's a URL (https://www.wenstormcharge.com/blogs/guides/...), fetch the live
rendered page.

If it's a handle only, read the current post-revision snapshot from the repo at:
`baselines/article-snapshots/{{handle}}.post-exp*.html`
(pick the most recent timestamp if multiple exist).

STEP 3 — audit the article against the framework.

Use the 4-status system from SKILL.md:
- PASS: structural check succeeded + content is reasonable
- NEEDS_REVISION: specific anti-pattern or structural gap present
- EVIDENCE_MISSING: a claim references an external source you can't verify
- UNDETERMINED: relevance or quality judgment — note what human review
  should check

STEP 4 — report findings as a markdown table with columns:
| Rule / Lesson | Check | Status | Evidence from article | Suggested remediation |

Specifically audit for the 15 principles in CONVERSION_LESSONS.md, with
focus on:
- Principle 7 (no "default amperage" without supply confirmation)
- Principle 8 (article-level vs product-recommendation gap separation)
- Principle 9 (no invented credentialed reviewer)
- Principle 10 (matrix hygiene — one note under table, not per-cell)
- Principle 11 (interactive tool evidence standard)
- Principle 12 (no "most third-party guides miss" claims)
- Principle 14 (TL;DR direct conclusion, no "The question / Short answer"
  labels, no "most owners" / "typical daily driving", no overnight
  guarantees)
- Principle 15 (closing Summary optional, Disclosure inline not H2)

STEP 5 — at the end, note:
1. Any NEEDS_REVISION items that should block publishing
2. Any EVIDENCE_MISSING items that need source verification
3. Any UNDETERMINED items with your recommended human-review action
4. Your overall confidence in the article's compliance (High / Medium / Low)
5. Any concern that isn't captured by the 15 principles (open comment)

Be direct. Flag inconsistencies. Don't accept weak claims that reference
sources without a specific URL + model year + market scope.
```

---

## Example invocation

**User to ChatGPT:**

> [Pastes the full audit prompt from above with `{{ARTICLE_URL_OR_HANDLE}}` replaced by:]
> `tesla-model-3-home-charging-guide`

**Expected ChatGPT behavior:**

1. Fetches the 4 framework files from GitHub
2. Reads the most recent `tesla-model-3-home-charging-guide.post-exp*.html` snapshot
3. Returns a findings table with 15-20 rows mapping each principle to a status
4. Returns the 5-item summary at the end

---

## Workflow in context — when to use ChatGPT audit vs the Python script

| Scenario | Use |
|---|---|
| Just drafted or revised an article, want fast structural check | `audit-script.py` (my own tool, 25 checks, 5 seconds) |
| Want a second-opinion review from a different model | ChatGPT via this handoff |
| Need both | Run `audit-script.py` first for structural; use ChatGPT for prose/content judgment on UNDETERMINED items |

The two aren't redundant — the Python script catches structural issues deterministically; ChatGPT catches content-quality issues the script marks as UNDETERMINED.

---

## When ChatGPT disagrees with the Python script

Both outputs are advisory. If they disagree:

- **Structural check (link resolves, UTM present, markdown correct)**: trust the Python script. It has deterministic access.
- **Content judgment (is this claim supported, is this scenario relevant, is this tone right)**: ChatGPT's reasoning is often more useful. Review its argument, not its verdict alone.
- **Both say NEEDS_REVISION**: likely a real issue; fix it.
- **Both say PASS**: strong signal the article is in good shape, but you still own the final publish decision.

---

## Keeping ChatGPT's access current

The handoff relies on ChatGPT reading the latest versions of FRAMEWORK, CONVERSION_LESSONS, STATE, and SKILL files. These are all committed to the `baselines/article-snapshots` branch. Whenever I update them (which I do when new lessons appear), ChatGPT automatically sees the latest on the next read.

If you ever revoke the GitHub connector, the handoff stops working until you re-enable it. The audit-script.py remains available regardless.

---

## Limitations

1. **ChatGPT GitHub connector may not read all file sizes/types** — markdown files are fine, large HTML snapshots may be truncated. If a snapshot HTML is huge, feed ChatGPT the live URL instead.
2. **Private repo access depends on your GitHub permissions** — if you lose write access to the repo, the connector stops working. (Not a concern since you own it.)
3. **ChatGPT may hallucinate about files it can't actually read** — if ChatGPT returns an audit without actually fetching the files, re-prompt: *"Confirm you have read FRAMEWORK.md by quoting the first H2 heading."* If it can't, the connector isn't working.
