#!/usr/bin/env python3
"""EXP-025 addendum #2 — can-you-use-extension-cord-ev-charger — targeted
factual corrections per owner directive 2026-12-12:

  1. Remove incorrect NACS DC cable / Supercharger compatibility reference
     (our NACS extension cord is AC Level 2 only).
  2. Reconcile 32A/50A extension cable specs — do NOT apply 80% branch-circuit
     continuous-load rule to the extension cable's documented UL 2263 finished-
     product rating. The 32A cord is listed to 32A; the 50A cord is listed to
     50A. NEC 625.42 125% breaker sizing applies to upstream wiring, not to the
     extension cable's own listing.
  3. Distinguish 4 dimensions: physical compatibility, WenStorm internal
     testing, complete-product certification, EVSE manufacturer permission.
     None substitutes for another.
  4. Preserve TL;DR, buy-boxes, product links, metadata, article structure,
     keyword coverage.

5 anchor-based edits:
  E1 — scenario prefix (remove NACS DC cable)
  E2 — 4-way taxonomy paragraph in 'Check your EVSE manual' section
  E3 — 50A Tesla/NACS cord LI (fix 80% derating + AC-only disclosure)
  E4 — 50A J1772 cable LI (add UL listing framing + compatibility caveat)
  E5 — 32A J1772 cable LI (remove 80% derating math applied to cable rating)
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

E1_OLD = (
    '<p style="margin:24px 0 8px;"><strong>If you need a NACS / Tesla vehicle-side '
    'extension</strong> — Tesla Mobile Connector output or NACS DC cable to car '
    'inlet — this is the WenStorm option:</p>'
)
E1_NEW = (
    '<p style="margin:24px 0 8px;"><strong>If you need a NACS / Tesla AC Level 2 '
    'extension</strong> — vehicle-side, between a Tesla Mobile Connector (or similar '
    'NACS AC source) and the car inlet; <strong>AC only, not for Superchargers or DC '
    'fast charging</strong> — this is the WenStorm option:</p>'
)

E2_OLD = (
    "<p>Every EVSE manufacturer's installation guide or owner's manual is the "
    "authoritative source for whether — and how — an extension cord may be used "
    "with that specific product. There is no substitute for reading the document "
    "that came with your unit.</p>\n"
    "<p>Documented examples:</p>"
)
E2_NEW = (
    "<p>Every EVSE manufacturer's installation guide or owner's manual is the "
    "authoritative source for whether — and how — an extension cord may be used "
    "with that specific product. There is no substitute for reading the document "
    "that came with your unit.</p>\n"
    "<p><strong>Four separate checks apply to any vehicle-side extension</strong> "
    "— none substitutes for another:</p>\n"
    "<ol>\n"
    "<li><strong>Physical compatibility</strong> — the connectors fit (J1772-to-J1772, "
    "NACS-to-NACS). The lowest bar; connector fit alone does not imply the arrangement "
    "is safe, certified, or permitted.</li>\n"
    "<li><strong>WenStorm internal testing</strong> — WenStorm has verified the cord's "
    "electrical behavior with specific EVSE models in-house. This is a WenStorm "
    "statement, not a third-party certification. Ask WenStorm support for the current "
    "tested-EVSE list.</li>\n"
    "<li><strong>Complete-product certification</strong> — the finished cable has been "
    "listed by a third-party lab (e.g., UL 2263 EV Cable). This is the cable's own "
    "listing, not an endorsement of any particular EVSE pairing.</li>\n"
    "<li><strong>EVSE manufacturer permission</strong> — the EVSE owner's manual "
    "explicitly permits the extension arrangement. This is the warranty-controlling "
    "factor.</li>\n"
    "</ol>\n"
    "<p>Documented examples:</p>"
)

E3_OLD = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/tesla-nacs-extension-cord-50a-240v">'
    '<strong>WenStorm Tesla / NACS 50A Extension Cord, 21 ft</strong></a> — '
    '8 AWG × 2 conductors + 10 AWG ground + 18 AWG signal. UL 2263-certified EV '
    'cable (<strong>UL-US-2407470-0</strong>). Rated up to 40 A continuous at 240 V. '
    "Confirm your EVSE manufacturer's documentation permits an extension and "
    "respects NEC 625.17(C) overall-length limits before use.</li>"
)
E3_NEW = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/tesla-nacs-extension-cord-50a-240v">'
    '<strong>WenStorm Tesla / NACS 50A Extension Cord, 21 ft</strong></a> — '
    '8 AWG × 2 conductors + 10 AWG ground + 18 AWG signal. Finished cable listed '
    'to UL 2263 EV Cable (<strong>UL-US-2407470-0</strong>) at <strong>50 A, '
    '240 V AC</strong>. <strong>AC Level 2 use only — not for DC fast charging or '
    'Superchargers.</strong> UL listing is the finished-cable rating; it does not '
    'replace EVSE manufacturer permission or NEC 625.17(C) overall-length limits '
    '— verify both before use.</li>'
)

E4_OLD = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 50A Extension Cable, 21 ft</strong></a> — same '
    'conductor spec (8 AWG × 2 + 10 AWG ground + 18 AWG signal). J1772 connector '
    'at both ends for pass-through between EVSE and vehicle.</li>'
)
E4_NEW = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 50A Extension Cable, 21 ft</strong></a> — same '
    'conductor spec (8 AWG × 2 + 10 AWG ground + 18 AWG signal). Finished cable '
    'listed to UL 2263 EV Cable at <strong>50 A, 240 V AC</strong>. J1772 '
    'connector at both ends for pass-through between EVSE and vehicle. Physical '
    'J1772-to-J1772 fit does not establish full compatibility — confirm your '
    'EVSE manual permits an extension.</li>'
)

E5_OLD = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 32A Extension Cable, 21 ft</strong></a> — '
    '10 AWG × 2 conductors. 32 A plug-end rating; 24 A continuous conductor '
    'rating per NEC 625.42 (125% breaker sizing). Adequate for lower-amperage '
    'portable EVSE units.</li>'
)
E5_NEW = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 32A Extension Cable, 21 ft</strong></a> — '
    '10 AWG × 2 conductors. Finished cable listed to UL 2263 EV Cable at '
    '<strong>32 A, 240 V AC</strong>. NEC 625.42 125% branch-circuit sizing '
    'applies to the upstream wiring feeding the EVSE, not to this cable\'s own '
    'listed rating. Suitable for portable EVSE units at or below 32 A output; '
    'still requires EVSE manufacturer approval.</li>'
)

EDITS = [
    ("E1 — scenario prefix (remove NACS DC)", E1_OLD, E1_NEW),
    ("E2 — 4-way taxonomy in 'Check EVSE manual'", E2_OLD, E2_NEW),
    ("E3 — 50A Tesla/NACS cord (fix 80% derating + AC-only)", E3_OLD, E3_NEW),
    ("E4 — 50A J1772 cable (UL listing + compat caveat)", E4_OLD, E4_NEW),
    ("E5 — 32A J1772 cable (remove 80% derating math)", E5_OLD, E5_NEW),
]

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
        print("ERROR: article not found", file=sys.stderr); return 2

    aid = target["id"]
    art = api_get(store, token, f"blogs/{tblog}/articles/{aid}.json").get("article")
    before = art.get("body_html") or ""

    print(f"=== EXP-025 addendum #2 (factual) — {HANDLE} ===\n")
    print(f"article_id={aid}  body: {len(before):,} chars\n")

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
        print(f"  {label:60s}  ({delta:+})")
    print(f"\n  Overall body:  {len(before):,} → {len(after):,}  ({overall:+})\n")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    snap_pre = ROLLBACK / f"cyuec-pre-factual-{stamp}.html"
    snap_pre.write_text(before)
    snap_post = ROLLBACK / f"cyuec-prepared-factual-{stamp}.html"
    snap_post.write_text(after)
    print(f"Snapshot BEFORE: {snap_pre}")
    print(f"Snapshot AFTER:  {snap_post}")

    diff = "".join(difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile="BEFORE", tofile="AFTER", n=2,
    ))
    print(f"\n--- Diff hunks: {diff.count('@@ -')} ---")
    print(diff[:5000])
    if len(diff) > 5000:
        print(f"\n[diff truncated; total {len(diff):,} chars]")

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": after}})
    print(f"\nPushed. updated_at={result.get('article', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        for i in range(10):
            time.sleep(4)
            req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                         headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            if "AC only, not for Superchargers" in html and "Four separate checks apply" in html:
                break
        checks = [
            ("NACS DC cable reference removed from scenario prefix",
             "NACS DC cable to car inlet" not in html),
            ("New NACS AC-only scenario prefix live",
             "AC only, not for Superchargers or DC fast charging" in html),
            ("4-way taxonomy paragraph live",
             "Four separate checks apply to any vehicle-side extension" in html),
            ("4-way taxonomy numbered list live",
             "WenStorm internal testing" in html and "EVSE manufacturer permission" in html),
            ("50A Tesla/NACS cord: new UL 50A rating live",
             "Finished cable listed to UL 2263 EV Cable (<strong>UL-US-2407470-0</strong>) at <strong>50 A, 240 V AC</strong>" in html),
            ("50A Tesla/NACS cord: old 40A derate string removed",
             "Rated up to 40 A continuous at 240 V" not in html),
            ("50A J1772 cable: new UL 50A rating live",
             "Finished cable listed to UL 2263 EV Cable at <strong>50 A, 240 V AC</strong>" in html),
            ("32A J1772 cable: new UL 32A rating live",
             "Finished cable listed to UL 2263 EV Cable at <strong>32 A, 240 V AC</strong>" in html),
            ("32A J1772 cable: old 24A continuous derate string removed",
             "24 A continuous conductor rating per NEC 625.42 (125% breaker sizing)" not in html),
            ("TL;DR unchanged",
             "Generally, no." in html and "Do not place a household, RV or other supply-side extension cord" in html),
            ("Both ws-buy-card markers still present",
             html.count("ws-buybox") >= 2 or html.count("ws-buy-card") >= 2
             or ('j1772-ev-extension-cable-level-2' in html and 'tesla-nacs-extension-cord-50a-240v' in html)),
            ("Meta description unchanged (not in scope)",
             "Learn why wall-side cords are usually restricted" in html),
            ("WenStorm byline unchanged from EXP-025 (schema.org Organization)",
             '"author"' in html and '"WenStorm"' in html and 'Erik Nyholm' not in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
