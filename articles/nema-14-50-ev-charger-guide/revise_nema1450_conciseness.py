#!/usr/bin/env python3
"""Final conciseness pass — nema-14-50-ev-charger-guide (2026-12-12).

Owner-approved scope: tighten the intro paragraphs of 4 specific sections.
Target reduction: ~200-230 chars (soft target; don't repeat the cycle to hit
exactly).

Sections touched:
  1. "Already Have a NEMA 14-50 Outlet? Pick Your Setup"
  2. "What Is a NEMA 14-50 Outlet?"
  3. "Don't Have a NEMA 14-50 Outlet Yet? What Installation Involves"
  4. "Cost — directional ranges" (<h3>)

Preserved: TL;DR, buy boxes, technical tables, FAQ, product specs, safety
requirements, source links, article structure, URL, H2/H3 headings, author
byline.

Keyword preservation (Rule 6): all primary + secondary + commercial keywords
preserved or UPGRADED (specific terminology like "NEMA 14-50 outlet" replaces
generic references where natural).
"""
from __future__ import annotations
import argparse
import datetime
import difflib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
from blog_image_swap import load_env, get_config, api_put, list_blogs, list_articles  # noqa: E402

HANDLE = "nema-14-50-ev-charger-guide"

EDITS = [
    # Section 1 — "Already Have a NEMA 14-50 Outlet? Pick Your Setup" intro
    (
        "S1 — Pick Your Setup intro",
        '<p>Two plug-and-play paths are available if you already have a safe, compatible NEMA 14-50 outlet. <strong>Choose based on whether you need a complete portable EV charger or already own a Tesla Mobile Connector.</strong> Both setups can deliver up to 32A / 7.68 kW, depending on the vehicle and circuit.</p>',
        '<p>If your NEMA 14-50 outlet is safe and on a dedicated 50A circuit, two paths deliver up to 32A / 7.68 kW. <strong>Choose by what you already own: a complete portable EV charger or a Tesla Mobile Connector plus adapter.</strong></p>',
    ),
    # Section 2 — "What Is a NEMA 14-50 Outlet?" intro
    (
        "S2 — What Is a NEMA 14-50 Outlet intro",
        '<p>A NEMA 14-50 is a 240V / 50A four-prong electrical outlet — the standard outlet used for home EV charging in the United States.</p>',
        '<p>A NEMA 14-50 outlet is a 240V / 50A four-prong receptacle — the US standard for home EV charging.</p>',
    ),
    # Section 3 — "Don't Have a NEMA 14-50 Outlet Yet?" intro
    (
        "S3 — Don't Have a NEMA 14-50 Outlet Yet intro",
        '<p>Some people searching "NEMA 14-50" want the <strong>receptacle itself</strong>, not a portable charger. WenStorm doesn\'t sell the outlet or the wiring — that\'s electrician work. Here\'s what to spec so you can get accurate quotes.</p>',
        '<p>If you want the NEMA 14-50 outlet itself — not a portable charger — that\'s electrician work (WenStorm doesn\'t sell the receptacle or wiring). Here\'s what to spec for accurate quotes.</p>',
    ),
    # Section 4 — "Cost — directional ranges" intro
    (
        "S4 — Cost directional ranges intro",
        '<p>Cost is mostly about panel-to-outlet distance and whether your panel has spare breaker space. US owners typically report:</p>',
        '<p>Install cost tracks panel-to-outlet distance plus spare breaker space. US owners typically report:</p>',
    ),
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
        print("ERROR: not found", file=sys.stderr); return 2
    aid = target["id"]
    before = target.get("body_html") or ""
    print(f"=== Conciseness pass — {HANDLE} ===\n")
    print(f"article_id={aid} chars={len(before):,}")

    # Guard: all 4 anchors must match 1x
    missing = []
    for label, old, _ in EDITS:
        c = before.count(old)
        if c != 1:
            missing.append(f"{label}: {c}× (need 1)")
    if missing:
        print("\nABORT:", file=sys.stderr)
        for m in missing: print(f"  - {m}", file=sys.stderr)
        return 3

    after = before
    totals = []
    for label, old, new in EDITS:
        delta = len(new) - len(old)
        after = after.replace(old, new, 1)
        totals.append((label, len(old), len(new), delta))

    overall_delta = len(after) - len(before)
    print(f"\nPer-section changes:")
    for label, ol, nl, delta in totals:
        print(f"  {label}:  {ol} → {nl}  ({delta:+})")
    print(f"\nOverall body: {len(before):,} → {len(after):,} chars (delta {overall_delta:+})")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    snap_pre = ROLLBACK / f"nema1450-pre-conciseness-{stamp}.html"
    snap_pre.write_text(before)
    snap_post = ROLLBACK / f"nema1450-prepared-conciseness-{stamp}.html"
    snap_post.write_text(after)
    print(f"\nSnapshot BEFORE: {snap_pre}")
    print(f"Snapshot AFTER:  {snap_post}")

    diff = "".join(difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile="BEFORE", tofile="AFTER", n=2,
    ))
    print(f"\nHunks: {diff.count('@@ -')}")
    print(diff[:3000])
    if len(diff) > 3000:
        print(f"\n[diff truncated; total {len(diff):,} chars]")

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": after}})
    print(f"\nPushed. updated_at={result.get('article', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        time.sleep(6)
        req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                     headers={"User-Agent":"Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
        checks = [
            ("S1 new line live", "If your NEMA 14-50 outlet is safe and on a dedicated 50A circuit" in html),
            ("S2 new line live", "A NEMA 14-50 outlet is a 240V / 50A four-prong receptacle" in html),
            ("S3 new line live", "If you want the NEMA 14-50 outlet itself" in html),
            ("S4 new line live", "Install cost tracks panel-to-outlet distance" in html),
            ("S1 old removed", "Two plug-and-play paths are available if you already have a safe, compatible" not in html),
            ("S4 old removed", "Cost is mostly about panel-to-outlet distance and whether your panel has spare breaker space" not in html),
            ("TL;DR unchanged", "Already have a suitable NEMA 14-50 outlet? Choose by the charging equipment you own" in html),
            ("Buy-box marker still present", "ws-buybox" in html),
            ("Meta description (EXP-023) still live",
             "Charging your EV with a NEMA 14-50 outlet? Compare portable Level 2" in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
