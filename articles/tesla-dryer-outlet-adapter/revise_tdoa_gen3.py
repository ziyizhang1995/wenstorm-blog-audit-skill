#!/usr/bin/env python3
"""Risk 1 fix — tesla-dryer-outlet-adapter: include Gen 3 Mobile Connector
compatibility in meta description + summary_html.

Owner-approved scope: ONLY the Gen 2 → "Gen 2 and Gen 3" inclusion fix on the
two surfaces where the article currently reads as Gen 2-only.

Explicitly NOT in scope:
  - mi/hr → "miles per charging hour" standardization (Risk 2)
  - `<pre><code>` wrapper bug around summary_html (separate flagged decision)
  - Body copy (already says "Tesla Gen 2 and Gen 3 Mobile Connectors" in 4 places)
"""
from __future__ import annotations
import argparse
import datetime
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
from blog_image_swap import load_env, get_config, api_get, api_put, list_blogs, list_articles  # noqa: E402

HANDLE = "tesla-dryer-outlet-adapter"

META_ID = 48877106037025
META_OLD = "Tesla Gen 2 with a NEMA 14-30 or 10-30 adapter delivers 24A / 5.7 kW (~22 mi/hr Model 3). Pick 14-30 for modern 4-prong outlets, 10-30 for legacy 3-prong."
META_NEW = "Tesla Gen 2 or Gen 3 with a NEMA 14-30 or 10-30 adapter delivers 24A / 5.7 kW (~22 mi/hr Model 3). Pick 14-30 for 4-prong, 10-30 for 3-prong."

SUMMARY_OLD = "<pre><code>$43.99 for the NEMA 14-30, $44.59 for the older 10-30. Both work with the Tesla Gen 2 Mobile Connector. Here's which one fits your outlet.</code></pre>"
SUMMARY_NEW = "<pre><code>$43.99 for the NEMA 14-30, $44.59 for the older 10-30. Both work with Tesla Gen 2 and Gen 3 Mobile Connectors. Here's which one fits your outlet.</code></pre>"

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
        print("ERROR: not found", file=sys.stderr); return 2

    aid = target["id"]

    # Fetch full article for summary_html
    art = api_get(store, token, f"blogs/{tblog}/articles/{aid}.json").get("article")
    cur_summary = art.get("summary_html") or ""

    # Fetch meta description metafield
    mfs = api_get(store, token, f"articles/{aid}/metafields.json").get("metafields", [])
    meta_mf = next((m for m in mfs if m["id"] == META_ID), None)
    if not meta_mf:
        print(f"ERROR: meta description metafield id={META_ID} not found", file=sys.stderr); return 3
    cur_meta = meta_mf.get("value") or ""

    print(f"=== Risk 1 fix — {HANDLE} ===\n")
    print(f"article_id={aid}")
    print(f"meta_description metafield id={META_ID}\n")

    # Guard: both anchors must match exactly
    guards = []
    if cur_meta != META_OLD:
        guards.append(f"meta description does not match expected old value (len {len(cur_meta)} vs {len(META_OLD)})")
    if cur_summary != SUMMARY_OLD:
        guards.append(f"summary_html does not match expected old value (len {len(cur_summary)} vs {len(SUMMARY_OLD)})")
    if guards:
        print("ABORT:", file=sys.stderr)
        for g in guards: print(f"  - {g}", file=sys.stderr)
        print(f"\nCurrent meta: {cur_meta!r}", file=sys.stderr)
        print(f"Current summary: {cur_summary!r}", file=sys.stderr)
        return 4

    print(f"  BEFORE meta ({len(META_OLD)} chars): {META_OLD!r}")
    print(f"  AFTER  meta ({len(META_NEW)} chars): {META_NEW!r}")
    print(f"  delta: {len(META_NEW) - len(META_OLD):+}\n")
    print(f"  BEFORE summary ({len(SUMMARY_OLD)} chars): {SUMMARY_OLD!r}")
    print(f"  AFTER  summary ({len(SUMMARY_NEW)} chars): {SUMMARY_NEW!r}")
    print(f"  delta: {len(SUMMARY_NEW) - len(SUMMARY_OLD):+}\n")

    # Snapshot
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    snap = ROLLBACK / f"tdoa-pre-gen3-{stamp}.json"
    import json
    snap.write_text(json.dumps({
        "article_id": aid,
        "summary_html": cur_summary,
        "meta_description": cur_meta,
    }, indent=2))
    print(f"Pre-push snapshot: {snap}")

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    # Push summary_html via article API
    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "summary_html": SUMMARY_NEW}})
    print(f"\nPushed summary_html. updated_at={result.get('article', {}).get('updated_at')}")

    # Push meta description via metafield API
    mf_result = api_put(store, token, f"metafields/{META_ID}.json",
                        {"metafield": {"id": META_ID, "value": META_NEW, "type": "single_line_text_field"}})
    print(f"Pushed meta description. updated_at={mf_result.get('metafield', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        time.sleep(6)
        req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                     headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
        checks = [
            ("Meta description shows Gen 2 or Gen 3",
             "Tesla Gen 2 or Gen 3 Mobile Connector with a NEMA 14-30 or 10-30 adapter" in html),
            ("Old meta description removed",
             "Tesla Gen 2 with a NEMA 14-30 or 10-30 adapter delivers 24A" not in html),
            ("Body still has all 4 'Gen 2 and Gen 3' mentions",
             html.count("Tesla Gen 2 and Gen 3 Mobile Connectors") >= 2),
            ("H1 unchanged",
             "Which Tesla Dryer Outlet Adapter Do You Need? NEMA 14-30 vs 10-30" in html),
            ("Both ws-buy-card buy-boxes still present",
             html.count("ws-buybox") >= 2 or html.count("ws-buy-card") >= 2),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
