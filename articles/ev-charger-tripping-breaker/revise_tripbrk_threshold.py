#!/usr/bin/env python3
"""ev-charger-tripping-breaker — resolve FAQ-contradicts-safety-notice issue.

Owner feedback 2026-12-12: the opening safety notice tells readers "stop
charging" if the breaker keeps tripping, but later sections give a specific
"more than twice in a week" threshold — a direct contradiction. Also:
substitution-testing with another known-good EVSE on the same circuit is
unsafe unless the circuit has already been verified by an electrician.

Three anchor-based edits:
  E1 — FAQ answer: replace the "twice in a week" threshold with the
       owner-approved copy ("stop charging / investigate the cause / do not
       wait for a specific number of trips").
  E2 — "When to stop and call an electrician" bullet list: drop the
       "tripped more than twice in a week" numeric threshold; replace with a
       non-numeric "any repeat trip" condition that aligns with the safety
       notice.
  E3 — "When replacing the charger is actually the right call" list: tighten
       the substitution-testing bullet to require electrician circuit
       verification before trying another EVSE on the same circuit.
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

E1_OLD = (
    '<h3>How many trips is too many before calling an electrician?</h3>\n'
    '<p>More than twice in a week is the practical threshold. Earlier if you observe '
    'any heat, odor, or physical damage. A single reset with no recurrence over the '
    'following week is within the range of acceptable outcomes; recurring trips are '
    'not.</p>'
)
E1_NEW = (
    '<h3>How many trips is too many before calling an electrician?</h3>\n'
    '<p>If your EV charger repeatedly trips the breaker, stop charging and have a '
    'licensed electrician investigate the cause. Do not wait for a specific number '
    'of trips.</p>'
)

E2_OLD = '<li>The breaker has tripped more than twice in a week.</li>'
E2_NEW = (
    '<li>The breaker trips more than once on the same circuit, even without visible '
    'damage — repeated trips indicate a fault, not a transient event.</li>'
)

# Note: the live HTML uses a Unicode right-single-quote (U+2019) in "manufacturer's"
# — must match exactly.
E3_OLD = (
    "<li>Your existing EVSE has been diagnosed as faulty — either by its "
    "manufacturer’s support process (fault code lookup, warranty return) or "
    "by substitution testing with another known-good EVSE on the same circuit.</li>"
)
E3_NEW = (
    "<li>Your existing EVSE has been diagnosed as faulty — either by its "
    "manufacturer’s support process (fault code lookup, warranty return) or "
    "by substitution testing with another known-good EVSE on the same circuit "
    "<strong>after a licensed electrician has verified the circuit itself is "
    "safe</strong>.</li>"
)

EDITS = [
    ("E1 — FAQ answer (owner-approved replacement)", E1_OLD, E1_NEW),
    ("E2 — 'twice in a week' bullet (remove numeric threshold)", E2_OLD, E2_NEW),
    ("E3 — substitution-testing bullet (require circuit verified first)", E3_OLD, E3_NEW),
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
    print(f"=== tripping-breaker threshold-contradiction fix — {HANDLE} ===\n")
    print(f"article_id={aid}  body: {len(before):,} chars")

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
    for label, old, new in EDITS:
        delta = len(new) - len(old)
        after = after.replace(old, new, 1)
        print(f"  {label}:  {delta:+}")
    overall = len(after) - len(before)
    print(f"\n  Body total: {len(before):,} → {len(after):,} ({overall:+})\n")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    ROLLBACK.mkdir(parents=True, exist_ok=True)
    (ROLLBACK / f"tripbrk-pre-threshold-{stamp}.html").write_text(before)
    (ROLLBACK / f"tripbrk-prepared-threshold-{stamp}.html").write_text(after)

    if not args.push:
        print("=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": after}})
    print(f"Pushed. updated_at={result.get('article', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        for _ in range(12):
            time.sleep(4)
            req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                         headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            if "Do not wait for a specific number of trips" in html:
                break
        checks = [
            ("New FAQ answer live (owner-approved copy)",
             "If your EV charger repeatedly trips the breaker, stop charging and have a licensed electrician investigate the cause. Do not wait for a specific number of trips." in html),
            ("Old 'more than twice in a week is the practical threshold' removed",
             "More than twice in a week is the practical threshold" not in html),
            ("Old bullet 'tripped more than twice in a week' removed",
             "has tripped more than twice in a week" not in html),
            ("New non-numeric 'repeated trips indicate a fault' bullet live",
             "repeated trips indicate a fault, not a transient event" in html),
            ("Substitution-testing caveat live (circuit verified first)",
             "after a licensed electrician has verified the circuit itself is safe" in html),
            ("Safety notice at top intact",
             "stop charging and have the circuit checked by a licensed electrician" in html),
            ("TL;DR opening unchanged (from previous keyword-strengthen revision)",
             "EV charger tripping the breaker usually means" in html),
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
