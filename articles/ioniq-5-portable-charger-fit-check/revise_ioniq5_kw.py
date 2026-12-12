#!/usr/bin/env python3
"""IONIQ 5 keyword-strengthening revision — 2026-12-12.

Primary keyword "ioniq 5 portable charger" currently has ZERO exact-phrase
occurrences in the body + meta. The primary is semantically covered but the
contiguous anchor phrase is missing. Three natural insertions:

  E1 — article.title field:  "Hyundai IONIQ 5 Home Charging: Which Portable Charger Fits Your Model Year?"
        → "Hyundai IONIQ 5 Portable Charger: Which Fits Your Model Year?"
        (contains contiguous "IONIQ 5 Portable Charger")

  E2 — global.title_tag metafield:  "Hyundai IONIQ 5 Home Charging: Which Charger Fits?"
        → "Hyundai IONIQ 5 Portable Charger: Which Fits?"

  E3 — global.description_tag metafield:  "Which portable charger fits your IONIQ 5? …"
        → "The right IONIQ 5 portable charger depends on your model year (pre-2025 J1772 vs 2025+ NACS) …"

  E4 — TL;DR opening (body_html):  "The right portable charger for your Hyundai IONIQ 5 …"
        → "The right IONIQ 5 portable charger depends on the model year and charging port of your Hyundai:"

Scope discipline: no other changes. Preserves H2 outline, bridging paragraph,
benefits list (EXP-022 additions), buy-box, scenario selector, FAQ, sources.
"""
from __future__ import annotations
import argparse
import datetime
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
from blog_image_swap import load_env, get_config, api_get, api_put, list_blogs, list_articles  # noqa: E402

HANDLE = "ioniq-5-portable-charger-fit-check"

TITLE_OLD = "Hyundai IONIQ 5 Home Charging: Which Portable Charger Fits Your Model Year?"
TITLE_NEW = "Hyundai IONIQ 5 Portable Charger: Which Fits Your Model Year?"

TITLE_TAG_MF_ID = 53500367503649
TITLE_TAG_OLD = "Hyundai IONIQ 5 Home Charging: Which Charger Fits?"
TITLE_TAG_NEW = "Hyundai IONIQ 5 Portable Charger: Which Fits?"

DESC_TAG_MF_ID = 53500367536417
DESC_TAG_OLD = "Which portable charger fits your IONIQ 5? Answer depends on your model year (2024 J1772 vs 2025 native NACS) and your trim's onboard charger rating."
DESC_TAG_NEW = "The right IONIQ 5 portable charger depends on your model year (pre-2025 J1772 vs 2025+ native NACS) and your trim's onboard charger rating."

TLDR_OLD = "<p><strong>The right portable charger for your Hyundai IONIQ 5 depends on its model year and charging port:</strong></p>"
TLDR_NEW = "<p><strong>The right Hyundai IONIQ 5 portable charger depends on the model year and charging port:</strong></p>"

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
    cur_title = art.get("title") or ""
    cur_body = art.get("body_html") or ""

    mfs = api_get(store, token, f"articles/{aid}/metafields.json").get("metafields", [])
    title_mf = next((m for m in mfs if m["id"] == TITLE_TAG_MF_ID), None)
    desc_mf = next((m for m in mfs if m["id"] == DESC_TAG_MF_ID), None)
    if not title_mf or not desc_mf:
        print("ERROR: title_tag or description_tag metafield not found", file=sys.stderr); return 3

    cur_title_tag = title_mf.get("value") or ""
    cur_desc_tag = desc_mf.get("value") or ""

    print(f"=== IONIQ 5 keyword-strengthening — {HANDLE} ===\n")
    print(f"article_id={aid}  body: {len(cur_body):,} chars")

    guards = []
    if cur_title != TITLE_OLD: guards.append(f"article.title: {cur_title!r}")
    if cur_title_tag != TITLE_TAG_OLD: guards.append(f"title_tag: {cur_title_tag!r}")
    if cur_desc_tag != DESC_TAG_OLD: guards.append(f"description_tag: {cur_desc_tag!r}")
    if cur_body.count(TLDR_OLD) != 1:
        guards.append(f"TL;DR anchor: {cur_body.count(TLDR_OLD)}× (need 1)")
    if guards:
        print("ABORT — anchor mismatch:", file=sys.stderr)
        for g in guards: print(f"  {g}", file=sys.stderr)
        return 4

    new_body = cur_body.replace(TLDR_OLD, TLDR_NEW, 1)
    body_delta = len(new_body) - len(cur_body)

    print(f"\nPrepared changes:")
    print(f"  E1 article.title     ({len(TITLE_OLD)} → {len(TITLE_NEW)} chars, {len(TITLE_NEW)-len(TITLE_OLD):+})")
    print(f"     OLD: {TITLE_OLD!r}")
    print(f"     NEW: {TITLE_NEW!r}")
    print(f"  E2 title_tag         ({len(TITLE_TAG_OLD)} → {len(TITLE_TAG_NEW)}, {len(TITLE_TAG_NEW)-len(TITLE_TAG_OLD):+})")
    print(f"     OLD: {TITLE_TAG_OLD!r}")
    print(f"     NEW: {TITLE_TAG_NEW!r}")
    print(f"  E3 description_tag   ({len(DESC_TAG_OLD)} → {len(DESC_TAG_NEW)}, {len(DESC_TAG_NEW)-len(DESC_TAG_OLD):+})")
    print(f"     OLD: {DESC_TAG_OLD!r}")
    print(f"     NEW: {DESC_TAG_NEW!r}")
    print(f"  E4 TL;DR body        ({len(TLDR_OLD)} → {len(TLDR_NEW)}, {len(TLDR_NEW)-len(TLDR_OLD):+})")
    print(f"     OLD: {TLDR_OLD}")
    print(f"     NEW: {TLDR_NEW}")
    print(f"\n  Body total: {len(cur_body):,} → {len(new_body):,} ({body_delta:+})")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    ROLLBACK.mkdir(parents=True, exist_ok=True)
    (ROLLBACK / f"ioniq5-pre-kw-{stamp}.html").write_text(cur_body)
    (ROLLBACK / f"ioniq5-prepared-kw-{stamp}.html").write_text(new_body)
    import json
    (ROLLBACK / f"ioniq5-pre-kw-meta-{stamp}.json").write_text(json.dumps({
        "article.title": cur_title, "title_tag": cur_title_tag, "description_tag": cur_desc_tag,
    }, indent=2))

    if not args.push:
        print("\n=== STOP — OWNER REVIEW GATE ===")
        return 0

    result = api_put(store, token, f"blogs/{tblog}/articles/{aid}.json",
                     {"article": {"id": aid, "title": TITLE_NEW, "body_html": new_body}})
    print(f"\nPushed article (title + body). updated_at={result.get('article', {}).get('updated_at')}")
    mf1 = api_put(store, token, f"metafields/{TITLE_TAG_MF_ID}.json",
                  {"metafield": {"id": TITLE_TAG_MF_ID, "value": TITLE_TAG_NEW, "type": "single_line_text_field"}})
    print(f"Pushed title_tag. updated_at={mf1.get('metafield', {}).get('updated_at')}")
    mf2 = api_put(store, token, f"metafields/{DESC_TAG_MF_ID}.json",
                  {"metafield": {"id": DESC_TAG_MF_ID, "value": DESC_TAG_NEW, "type": "single_line_text_field"}})
    print(f"Pushed description_tag. updated_at={mf2.get('metafield', {}).get('updated_at')}")

    if args.verify_live:
        import time, urllib.request
        for _ in range(12):
            time.sleep(4)
            req = urllib.request.Request(f"https://www.wenstormcharge.com/blogs/guides/{HANDLE}",
                                         headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            if "IONIQ 5 Portable Charger: Which Fits Your Model Year?" in html and "right IONIQ 5 portable charger" in html:
                break
        checks = [
            ("H1 (article.title) updated to contiguous primary",
             "IONIQ 5 Portable Charger: Which Fits Your Model Year?" in html),
            ("Meta title_tag updated",
             "IONIQ 5 Portable Charger: Which Fits?" in html),
            ("Meta description updated with contiguous primary",
             "right IONIQ 5 portable charger depends on your model year" in html),
            ("TL;DR body updated",
             "right IONIQ 5 portable charger depends on the model year" in html),
            ("Old H1 wording removed",
             "Hyundai IONIQ 5 Home Charging: Which Portable Charger" not in html),
            ("Buy-box still present",
             "ws-buybox" in html or "ws-buy-card" in html or "ws-i5-choice" in html),
            ("WenStorm byline unchanged",
             "Marcus Chen" not in html),
        ]
        ok_all = all(ok for _, ok in checks)
        print("\nLive verify:")
        for label, ok in checks:
            print(f"  {'OK  ' if ok else 'FAIL'} {label}")
        return 0 if ok_all else 10
    return 0


if __name__ == "__main__":
    sys.exit(main())
