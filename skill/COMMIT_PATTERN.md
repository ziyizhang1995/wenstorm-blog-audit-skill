# Git commit pattern for purchase-intent-blog-audit experiments

## Files to stage (push-scope discipline)

Only stage files directly related to the experiment. Do NOT bundle unrelated uncommitted work.

```
baselines/article-snapshots/{HANDLE}.pre-{expXXX}.html
baselines/article-snapshots/{HANDLE}.post-{expXXX}.html         # optional, when captured
reports/seo_experiments/{expXXX}-{slug}-tracking.md
reports/seo_experiments/{expXXX}-checkpoints.ics
data/edited_article_handles.txt                                  # one line appended
data/seo_experiment_registry.csv                                 # one row appended
```

Verify staged files before commit:
```bash
git diff --cached --name-only
```

## Commit message template

```
{EXP-XXX} {SeriesPhaseLabel} ({HANDLE}) — {YYYY-MM-DD}

{One-line summary of the experiment type and intent.}

{N} changes applied:
1. {Change 1 description}
2. {Change 2 description}
...

Preserved: URL, H1, meta description, {other load-bearing elements}.

NOT changed (per scope discipline): {Any component-level issues flagged
but intentionally not touched because they would affect other articles}.

Baseline: {N} chars. Post-revision: {N} chars ({±%}).
Checkpoints: T+7={YYYY-MM-DD}, T+14={YYYY-MM-DD}, T+30={YYYY-MM-DD}.
Rollback: baselines/article-snapshots/{HANDLE}.pre-{expXXX}.html

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
```

## Push

```bash
git push origin baselines/article-snapshots
```

(The `baselines/article-snapshots` branch is the convention for this project per existing commit history. Do NOT push to `main` unless explicitly instructed.)

## Hooks + hard rules

- Never skip hooks (`--no-verify`, `--no-gpg-sign`) unless the user explicitly asks.
- Never amend a prior commit — create a new one.
- Never force-push to shared branches.
- If the pre-commit hook fails, fix the underlying issue and create a NEW commit.

## After pushing

Verify:
```bash
git log --oneline -3
git log --all --name-only --oneline -- 'reports/seo_experiments/{expXXX}-tracking.md' 2>&1 | head
```

Report the commit SHA + GitHub URL in the completion note.
