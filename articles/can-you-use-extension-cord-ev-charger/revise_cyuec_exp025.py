#!/usr/bin/env python3
"""EXP-025 — can-you-use-extension-cord-ev-charger — Option B revision.

Owner-approved scope:
  1. Byline cleanup:
     a. article.author field:  Johnny Yao  → WenStorm
     b. custom.author_name metafield (id=49741103235361):  Erik Nyholm  → WenStorm
     (Safety-adjacent carve-out per feedback_never_team_author_byline 2026-12-11 revision.
     Also removes the Shopify-level "Johnny Yao" leak that could surface in JSON-LD author.name.)

  2. Add scenario-specific safety notice immediately below TL;DR (replaces the
     need for a lengthy editorial disclaimer per the revised policy).

  3. Add a one-sentence scenario-tagged intro paragraph before EACH of the two
     ws-buy-card markers so readers know which product fits which scenario.

Explicitly NOT in scope:
  - Moving buy-boxes earlier (keeping risk explanation → decision table → product
    recommendation order, which is correct safety editorial judgment)
  - Re-architecting the article (Option B, not Option C)
  - Trimming the 42,985-char length (justified by comprehensive-reference intent)
"""
from __future__ import annotations
import argparse
import datetime
import difflib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
from blog_image_swap import load_env, get_config, api_get, api_put, list_blogs, list_articles  # noqa: E402

HANDLE = "can-you-use-extension-cord-ev-charger"
AUTHOR_NEW = "WenStorm"
AUTHOR_NAME_METAFIELD_ID = 49741103235361

# --- Body edits -------------------------------------------------------------

SAFETY_NOTICE_ANCHOR_OLD = (
    'A vehicle-side J1772 or NACS extension is a different product category, '
    'but its rating, compatibility, complete-product certification, permitted '
    'cable length and manufacturer instructions must still be verified.</p>'
)
SAFETY_NOTICE_ANCHOR_NEW = (
    'A vehicle-side J1772 or NACS extension is a different product category, '
    'but its rating, compatibility, complete-product certification, permitted '
    'cable length and manufacturer instructions must still be verified.</p>\n\n'
    '<p style="font-size:14px; padding:12px 16px; background:rgba(255,200,0,0.08); '
    'border-left:3px solid #ffc800; margin:16px 0 24px;"><strong>Safety notice:</strong> '
    'wall-side extension cords between a household outlet and an EV charger can '
    'overheat under 12–40A continuous load. If you are considering that arrangement, '
    "read your EVSE manufacturer's instructions first — the manufacturer's position "
    'is what matters for warranty and insurance, not general internet advice.</p>'
)

J1772_PREFIX_OLD = (
    '</tbody>\n</table>\n'
    '<!-- ws-buy-card: j1772-ev-extension-cable-level-2 -->'
)
J1772_PREFIX_NEW = (
    '</tbody>\n</table>\n'
    '<p style="margin:24px 0 8px;"><strong>If you need a J1772 vehicle-side '
    'extension</strong> — EVSE connector to car inlet, for any non-Tesla EV or any '
    'J1772-equipped Tesla via adapter — this is the WenStorm option:</p>\n'
    '<!-- ws-buy-card: j1772-ev-extension-cable-level-2 -->'
)

NACS_PREFIX_OLD = (
    '<!-- ws-buy-card: j1772-ev-extension-cable-level-2 -->\n'
    '<!-- ws-buy-card: tesla-nacs-extension-cord-50a-240v -->'
)
NACS_PREFIX_NEW = (
    '<!-- ws-buy-card: j1772-ev-extension-cable-level-2 -->\n'
    '<p style="margin:24px 0 8px;"><strong>If you need a NACS / Tesla vehicle-side '
    'extension</strong> — Tesla Mobile Connector output or NACS DC cable to car '
    'inlet — this is the WenStorm option:</p>\n'
    '<!-- ws-buy-card: tesla-nacs-extension-cord-50a-240v -->'
)

EDITS = [
    ("1. Safety notice below TL;DR", SAFETY_NOTICE_ANCHOR_OLD, SAFETY_NOTICE_ANCHOR_NEW),
    ("2. J1772 buy-box scenario prefix", J1772_PREFIX_OLD, J1772_PREFIX_NEW),
    ("3. NACS buy-box scenario prefix", NACS_PREFIX_OLD, NACS_PREFIX_NEW),
]

ROLLBACK = REPO / "scripts" / "blog-schema-patch" / "rollback"
ROLLBACK.mkdir(parents=True, exist_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--verify-live", action="store_true")
    args = ap.parse_args()

    load_env()
    store, token = get_config()
    target = tblog = None
    for b in list_blogs(store, token):
        for a in list_articles(store, token, b["id"]):
            if a.get("handle") == HANDLE:
                target, tblog = a, b["id"]; break
        if target: break
    if not target:
        print("ERROR: article not found", file=sys.stderr); return 2

    aid = target["id"]
    art = api_get(store, token, f"blogs/{tblog}/articles/{aid}.json").get("article")
    before = art.get("body_html") or ""
    cur_author = art.get("author") or ""

    mfs = api_get(store, token, f"articles/{aid}/metafields.json").get("metafields", [])
    author_mf = next((m for m in mfs if m["id"] == AUTHOR_NAME_METAFIELD_ID), None)
    if not author_mf:
        print(f"ERROR: author_name metafield id={AUTHOR_NAME_METAFIELD_ID} not found", file=sys.stderr); return 3
    cur_author_name = author_mf.get("value") or ""

    print(f"=== EXP-025 revise — {HANDLE} ===\n")
    print(f"article_id={aid}  blog_id={tblog}  chars={len(before):,}\n")

    # Guard: all 3 body anchors must match exactly 1x
    missing = []
    for label, old, _ in EDITS:
        c = before.count(old)
        if c != 1:
            missing.append(f"{label}: {c}× (need 1)")
    if missing:
        print("ABORT — anchor mismatch:", file=sys.stderr)
        for m in missing: print(f"  - {m}", file=sys.stderr)
        return 4

    after = before
    per_edit = []
    for label, old, new in EDITS:
        delta = len(new) - len(old)
        after = after.replace(old, new, 1)
        per_edit.append((label, delta))

    overall = len(after) - len(before)
    print("Body edits:")
    for label, delta in per_edit:
        print(f"  {label:50s}  ({delta:+})")
    print(f"\n  Overall body:  {len(before):,} → {len(after):,}  ({overall:+})\n")

    print("Author field edits:")
    print(f"  article.author           : {cur_author!r} → {AUTHOR_NEW!r}")
    print(f"  custom.author_name (mf)  : {cur_author_name!r} → {AUTHOR_NEW!r}\n")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    snap_pre = ROLLBACK / f"cyuec-pre-exp025-{stamp}.html"
    snap_pre.write_text(before)
    snap_post = ROLLBACK / f"cyuec-prepared-exp025-{stamp}.html"
    snap_post.write_text(after)
    print(f"Snapshot BEFORE: {snap_pre}")
    print(f"Snapshot AFTER:  {snap_post}")

    import json
    snap_meta = ROLLBACK / f"cyuec-pre-exp025-authors-{stamp}.json"
    snap_meta.write_text(json.dumps({
        "article_id": aid,
        "article.author": cur_author,
        "custom.author_name": cur_author_name,
    }, indent=2))
    print(f"Author snapshot: {snap_meta}")

    # Diff preview
    diff = "".join(difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile="BEFORE", tofile="AFTER", n=2,
    ))
    print(f"\n--- Diff hunks: {diff.count('@@ -')} ---")
    print(diff[:4000])
    if len(diff) > 4000:
        print(f"\n[diff truncated; total {len(diff):,} chars]")

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    # Push body + author via single article update
    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": after, "author": AUTHOR_NEW}})
    print(f"\nPushed body + author. updated_at={result.get('article', {}).get('updated_at')}")

    # Push author_name metafield
    mf_result = api_put(store, token, f"metafields/{AUTHOR_NAME_METAFIELD_ID}.json",
                        {"metafield": {"id": AUTHOR_NAME_METAFIELD_ID, "value": AUTHOR_NEW,
                                       "type": "single_line_text_field"}})
    print(f"Pushed author_name metafield. updated_at={mf_result.get('metafield', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        time.sleep(6)
        req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                     headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
        checks = [
            ("Safety notice live below TL;DR",
             "wall-side extension cords between a household outlet and an EV charger can overheat" in html),
            ("J1772 scenario prefix live",
             "If you need a J1772 vehicle-side extension" in html),
            ("NACS scenario prefix live",
             "If you need a NACS / Tesla vehicle-side extension" in html),
            ("Byline rendered as WenStorm",
             'By <a href="/blogs/guides?author=WenStorm">WenStorm</a>' in html
             or '>WenStorm<' in html),
            ("Old Erik Nyholm byline removed from live render",
             '>Erik Nyholm<' not in html),
            ("Old Johnny Yao byline removed from JSON-LD",
             'Johnny Yao' not in html),
            ("Both buy-box markers still present",
             html.count("ws-buybox") >= 2 or html.count("ws-buy-card") >= 2
             or ('j1772-ev-extension-cable-level-2' in html and 'tesla-nacs-extension-cord-50a-240v' in html)),
            ("H1 unchanged",
             "Can You Use an Extension Cord With an EV Charger?" in html),
            ("Meta description unchanged (not in scope)",
             "Learn why wall-side cords are usually restricted" in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
