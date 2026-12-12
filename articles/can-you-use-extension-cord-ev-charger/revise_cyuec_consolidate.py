#!/usr/bin/env python3
"""cyuec Push-3 consolidation — 2026-12-12.

Owner directive: "Consolidate repetitive explanations introduced during the
latest revision. The article increased from approximately 3,444 to 3,662 words.
Avoid unnecessary expansion."

The Push-3 factual-corrections revision added:
  - E1 — scenario prefix (small, keep)
  - E2 — 4-way taxonomy numbered list (984c, keep — core new content)
  - E3/E4/E5 — three product LI blocks with overlapping explanations:
      * "UL 2263 EV Cable" / "Finished cable listed to..." (phrased 3×)
      * "AC Level 2 only — not for DC/Superchargers" (also in E1 prefix)
      * "Physical [X]-to-[X] fit does not establish compatibility" (also in E2 #1)
      * "EVSE manufacturer permission" (also in E2 #4)
      * "UL listing is the finished-cable rating; it does not replace EVSE
         manufacturer permission" (restates E2 #3 + #4)

Consolidation target: collapse the 3 LI blocks to just per-product specifics
(conductor spec + UL rating + any product-unique caveat). The 4-way taxonomy
upstream carries the general message once. Each LI references the taxonomy
only indirectly via "see the four checks above" where needed.

3 anchor-based LI replacements:
  E3 — 50A Tesla/NACS cord LI: 569 → ~315c  (−254c)
  E4 — 50A J1772 cable LI:     487 → ~315c  (−172c)
  E5 — 32A J1772 cable LI:     485 → ~345c  (−140c)
Expected total removal: ~566 chars / ~110 words of repetition.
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

E3_OLD = (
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
E3_NEW = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/tesla-nacs-extension-cord-50a-240v">'
    '<strong>WenStorm Tesla / NACS 50A Extension Cord, 21 ft</strong></a> — '
    '8 AWG × 2 conductors + 10 AWG ground + 18 AWG signal. UL 2263 listing at '
    '<strong>50 A, 240 V AC</strong> (<strong>UL-US-2407470-0</strong>). '
    'AC Level 2 only. Also verify NEC 625.17(C) overall-length limits for your install.</li>'
)

E4_OLD = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 50A Extension Cable, 21 ft</strong></a> — same '
    'conductor spec (8 AWG × 2 + 10 AWG ground + 18 AWG signal). Finished cable '
    'listed to UL 2263 EV Cable at <strong>50 A, 240 V AC</strong>. J1772 '
    'connector at both ends for pass-through between EVSE and vehicle. Physical '
    'J1772-to-J1772 fit does not establish full compatibility — confirm your '
    'EVSE manual permits an extension.</li>'
)
E4_NEW = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 50A Extension Cable, 21 ft</strong></a> — same '
    'conductor spec. UL 2263 listing at <strong>50 A, 240 V AC</strong>. J1772-to-J1772 '
    'pass-through between EVSE and vehicle.</li>'
)

E5_OLD = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 32A Extension Cable, 21 ft</strong></a> — '
    '10 AWG × 2 conductors. Finished cable listed to UL 2263 EV Cable at '
    '<strong>32 A, 240 V AC</strong>. NEC 625.42 125% branch-circuit sizing '
    'applies to the upstream wiring feeding the EVSE, not to this cable\'s own '
    'listed rating. Suitable for portable EVSE units at or below 32 A output; '
    'still requires EVSE manufacturer approval.</li>'
)
E5_NEW = (
    '<li>\n'
    '<a href="https://www.wenstormcharge.com/products/j1772-ev-extension-cable-level-2">'
    '<strong>WenStorm J1772 32A Extension Cable, 21 ft</strong></a> — '
    '10 AWG × 2 conductors. UL 2263 listing at <strong>32 A, 240 V AC</strong>. '
    'Suitable for portable EVSE at or below 32 A output. '
    '(NEC 625.42 125% breaker sizing applies to the upstream branch wiring feeding '
    'the EVSE, not to this cable\'s own UL listing.)</li>'
)

# Lead-in: upgrade the brief 'For readers picking a product to match this table:'
# paragraph so it references the 4-way taxonomy once, replacing the per-LI
# "still requires EVSE manufacturer approval" repetition.
LEADIN_OLD = (
    '<p>For readers picking a product to match this table:</p>'
)
LEADIN_NEW = (
    '<p>For readers picking a product to match this table — the four separate '
    'checks above (physical fit, WenStorm testing, UL listing, EVSE manufacturer '
    'permission) still apply to each:</p>'
)

EDITS = [
    ("E-LEADIN — lead-in paragraph references 4-way taxonomy", LEADIN_OLD, LEADIN_NEW),
    ("E3 — 50A Tesla/NACS cord LI (collapse repeated prose)", E3_OLD, E3_NEW),
    ("E4 — 50A J1772 cable LI (collapse repeated prose)", E4_OLD, E4_NEW),
    ("E5 — 32A J1772 cable LI (collapse repeated prose)", E5_OLD, E5_NEW),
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
        print("ERROR: not found", file=sys.stderr); return 2

    aid = target["id"]
    art = api_get(store, token, f"blogs/{tblog}/articles/{aid}.json").get("article")
    before = art.get("body_html") or ""

    print(f"=== cyuec Push-3 consolidation — {HANDLE} ===\n")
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
        per_edit.append((label, len(old), len(new), delta))

    overall = len(after) - len(before)
    print("Consolidation edits:")
    for label, ol, nl, delta in per_edit:
        print(f"  {label}")
        print(f"    {ol}c → {nl}c ({delta:+})")
    print(f"\n  Body total: {len(before):,} → {len(after):,} ({overall:+})\n")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    ROLLBACK.mkdir(parents=True, exist_ok=True)
    (ROLLBACK / f"cyuec-pre-consolidate-{stamp}.html").write_text(before)
    (ROLLBACK / f"cyuec-prepared-consolidate-{stamp}.html").write_text(after)

    diff = "".join(difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile="BEFORE", tofile="AFTER", n=1,
    ))
    print(f"--- Diff ({diff.count('@@ -')} hunks) ---")
    print(diff[:4000])

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": after}})
    print(f"\nPushed. updated_at={result.get('article', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        for _ in range(12):
            time.sleep(4)
            req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                         headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            if "the four separate checks above" in html and "UL 2263 listing at" in html:
                break
        checks = [
            ("Lead-in now references 4-way taxonomy",
             "the four separate checks above (physical fit, WenStorm testing, UL listing, EVSE manufacturer permission)" in html),
            ("50A Tesla/NACS cord compacted",
             "UL 2263 listing at <strong>50 A, 240 V AC</strong> (<strong>UL-US-2407470-0</strong>)" in html),
            ("Old 50A Tesla verbose string removed",
             "UL listing is the finished-cable rating; it does not replace EVSE manufacturer permission" not in html),
            ("50A J1772 cable compacted",
             "J1772-to-J1772 pass-through between EVSE and vehicle." in html),
            ("Old 50A J1772 'physical fit' repetition removed",
             "Physical J1772-to-J1772 fit does not establish full compatibility" not in html),
            ("32A J1772 cable compacted",
             "(NEC 625.42 125% breaker sizing applies to the upstream branch wiring feeding the EVSE, not to this cable's own UL listing.)" in html),
            ("4-way taxonomy block still intact (not touched)",
             "Four separate checks apply to any vehicle-side extension" in html
             and "WenStorm internal testing" in html),
            ("Scenario prefixes still intact",
             "If you need a J1772 vehicle-side extension" in html
             and "If you need a NACS / Tesla AC Level 2 extension" in html),
            ("TL;DR unchanged",
             "Generally, no." in html),
            ("Buy-boxes intact",
             'j1772-ev-extension-cable-level-2' in html and 'tesla-nacs-extension-cord-50a-240v' in html),
            ("WenStorm byline unchanged",
             'Erik Nyholm' not in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
