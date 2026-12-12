#!/usr/bin/env python3
"""EXP-025 addendum — swap the in-body "Written by Erik Nyholm" bio block for a
WenStorm brand bio. Discovered during live-verify of the main EXP-025 push:
the article body contained a hard-coded author-bio paragraph with
schema.org/Person markup that the earlier byline cleanup didn't reach (that
cleanup only touched article.author + custom.author_name metafield).

Scope: ONE anchor-based swap on the 454-char bio block at 98% depth.
"""
from __future__ import annotations
import argparse
import datetime
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
from blog_image_swap import load_env, get_config, api_get, api_put, list_blogs, list_articles  # noqa: E402

HANDLE = "can-you-use-extension-cord-ev-charger"

BIO_OLD = (
    '<div style="border-top: 1px solid #e5e7eb; margin-top: 32px; padding-top: 20px; '
    'font-size: 14px; color: #4a5568;" itemscope="" itemtype="https://schema.org/Person">\n'
    '<p style="margin: 0;">Written by <strong itemprop="name">Erik Nyholm</strong>, '
    '<span itemprop="jobTitle">EV Charging Specialist</span> at WenStorm. Erik covers '
    'electrical safety, receptacle and connector wear, cold-weather charging behavior, '
    'and NEMA / J1772 / NACS spec nuance.</p>\n'
    '</div>'
)
BIO_NEW = (
    '<div style="border-top: 1px solid #e5e7eb; margin-top: 32px; padding-top: 20px; '
    'font-size: 14px; color: #4a5568;" itemscope="" itemtype="https://schema.org/Organization">\n'
    '<p style="margin: 0;">Published by <strong itemprop="name">WenStorm</strong>, '
    'an EV charging accessories brand based in the US. This guide references EVSE '
    'manufacturer documentation (owner\'s manuals + support material) and current US '
    'electrical code where applicable.</p>\n'
    '</div>'
)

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

    c = before.count(BIO_OLD)
    if c != 1:
        print(f"ABORT — bio anchor matched {c}× (need 1)", file=sys.stderr); return 4

    after = before.replace(BIO_OLD, BIO_NEW, 1)
    delta = len(after) - len(before)
    print(f"=== EXP-025 bio-block fix — {HANDLE} ===\n")
    print(f"article_id={aid}  body: {len(before):,} → {len(after):,}  ({delta:+})\n")
    print("BIO block swap: schema.org/Person Erik Nyholm → schema.org/Organization WenStorm")
    print(f"  Old (454 chars): 'Written by Erik Nyholm, EV Charging Specialist at WenStorm...'")
    print(f"  New ({len(BIO_NEW)} chars): 'Published by WenStorm, an EV charging accessories brand based in the US...'\n")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    (ROLLBACK / f"cyuec-pre-bio-fix-{stamp}.html").write_text(before)
    (ROLLBACK / f"cyuec-prepared-bio-fix-{stamp}.html").write_text(after)

    if not args.push:
        print("=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "body_html": after}})
    print(f"Pushed. updated_at={result.get('article', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        for i in range(10):
            time.sleep(4)
            req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                         headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            if "Erik Nyholm" not in html and "Published by <strong" in html:
                break
        checks = [
            ("Erik Nyholm removed site-wide on this article", "Erik Nyholm" not in html),
            ("'Published by WenStorm' bio live", "Published by <strong itemprop=\"name\">WenStorm</strong>" in html),
            ("schema.org/Organization present in bio", 'itemtype="https://schema.org/Organization"' in html),
            ("Johnny Yao still absent", "Johnny Yao" not in html),
            ("Safety notice still present", "wall-side extension cords between a household outlet and an EV charger can overheat" in html),
            ("J1772 scenario prefix still present", "If you need a J1772 vehicle-side extension" in html),
            ("NACS scenario prefix still present", "If you need a NACS / Tesla vehicle-side extension" in html),
            ("H1 unchanged", "Can You Use an Extension Cord With an EV Charger?" in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
