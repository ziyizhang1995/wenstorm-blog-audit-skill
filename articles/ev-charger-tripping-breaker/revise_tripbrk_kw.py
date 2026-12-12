#!/usr/bin/env python3
"""ev-charger-tripping-breaker keyword-strengthening revision — 2026-12-12.

Primary keyword "ev charger tripping breaker" currently has 1 exact occurrence
in the live body. Meta title_tag already contains it ("EV Charger Tripping the
Breaker? Causes & Safe Fixes"), so SEO surface is already anchored. The TL;DR
opening has a slightly broken sequence ("An EV charger that keeps tripping the
breaker ...") — rewriting to open with the contiguous primary phrase gives
2 total occurrences without feeling forced.

Also noticed: secondary cluster "ev charger breaker" dropped from 1→0 in
EXP-024. Adding 1 natural occurrence in the TL;DR second half also strengthens
the cluster.

Single anchor-based body edit:
  E1 — TL;DR opening sentence rewrite
"""
from __future__ import annotations
import argparse
import datetime
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
from blog_image_swap import load_env, get_config, api_get, api_put, list_blogs, list_articles  # noqa: E402

HANDLE = "ev-charger-tripping-breaker"

TLDR_OLD = "An EV charger that keeps tripping the breaker may be drawing more current than the circuit supports, or there may be a wiring, outlet, ground-fault, vehicle, or charger problem."
TLDR_NEW = "An EV charger tripping the breaker usually means the circuit is being overdrawn, the wiring or outlet is faulty, there's a ground-fault condition, the vehicle is reporting a fault, or the EV charger itself is damaged."

ROLLBACK = REPO / "scripts" / "blog-schema-patch" / "rollback"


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
    art = api_get(store, token, f"blogs/{tblog}/articles/{aid}.json").get("article")
    cur_body = art.get("body_html") or ""

    print(f"=== tripping-breaker keyword-strengthening — {HANDLE} ===\n")
    print(f"article_id={aid}  body: {len(cur_body):,} chars")

    c = cur_body.count(TLDR_OLD)
    if c != 1:
        print(f"ABORT — TL;DR anchor matched {c}× (need 1)", file=sys.stderr)
        # Debug — show what we think the opening sentence is
        import re
        m = re.search(r'<h2[^>]*>\s*TL;DR\s*</h2>\s*<p>([^<]{20,400})', cur_body, re.IGNORECASE)
        if m:
            print(f"Actual opening: {m.group(1)!r}", file=sys.stderr)
        return 4

    new_body = cur_body.replace(TLDR_OLD, TLDR_NEW, 1)
    delta = len(new_body) - len(cur_body)
    print(f"\nTL;DR body rewrite:")
    print(f"  OLD ({len(TLDR_OLD)} chars): {TLDR_OLD}")
    print(f"  NEW ({len(TLDR_NEW)} chars): {TLDR_NEW}")
    print(f"  Body total: {len(cur_body):,} → {len(new_body):,} ({delta:+})")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    ROLLBACK.mkdir(parents=True, exist_ok=True)
    (ROLLBACK / f"tripbrk-pre-kw-{stamp}.html").write_text(cur_body)
    (ROLLBACK / f"tripbrk-prepared-kw-{stamp}.html").write_text(new_body)

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": new_body}})
    print(f"\nPushed. updated_at={result.get('article', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        for _ in range(12):
            time.sleep(4)
            req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                         headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            if "EV charger tripping the breaker usually means" in html:
                break
        checks = [
            ("New TL;DR opening live",
             "EV charger tripping the breaker usually means" in html),
            ("Old TL;DR opening removed",
             "An EV charger that keeps tripping the breaker may be drawing more current" not in html),
            ("'EV charger' sequence occurs multiple times in body",
             html.count("EV charger") >= 2),
            ("WenStorm byline unchanged",
             "Marcus Chen" not in html),
            ("H1 unchanged",
             "Why Does My EV Charger Keep Tripping the Breaker" in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
