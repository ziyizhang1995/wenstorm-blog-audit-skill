#!/usr/bin/env python3
"""WenStorm blog keyword-density analyzer — v2 (DOM-aware).

Differences from v1 (`scripts/blog_keyword_density.py`, kept intact):
  1. BeautifulSoup/lxml DOM parsing instead of regex strip.
  2. Article H1 prepended from Shopify `article.title` (body_html lacks it).
  3. Buy-box containers detected by DOM — the ancestor <div> of any <a>
     linking to /products/* is excised, regardless of inline style noise.
  4. Table-of-contents section (<h2>Table of contents</h2> + following <ul>)
     and Related-reading section stripped from the editorial measurement.
  5. Author-bio paragraph (contains "Written by") stripped.
  6. ws-buy-card / ws-ad-card marker comments stripped.
  7. Search-intent classified summary added (`search_intent_report.md`).
  8. Full raw 2–5-word CSVs preserved alongside — no information lost.
  9. Regression tests in `scripts/blog_keyword_density_tests.py`.

v2 outputs go to `reports/keyword_density/<handle>/before_v2_<date>/`,
leaving v1 bundles at `.../before_<date>/` untouched for audit.

Usage: same CLI as v1.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html as html_lib
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Iterable

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

REPO = Path(__file__).resolve().parent.parent
OUT_ROOT = REPO / "reports" / "keyword_density"
PILOT_BACKUPS = REPO / "output" / "pilot_backups"
BASE_URL = "https://www.wenstormcharge.com"

PILOT_HANDLES = [
    "how-to-charge-ev-at-rental-home-apartment-2026-us",
    "can-you-use-extension-cord-ev-charger",
    "portable-ev-charger-buying-guide",
]

ARCHIVE_CALIBRATION_URL = f"{BASE_URL}/blogs/guides"
ARCHIVE_BASELINE = {
    "total_words": 1332,
    "phrases": {
        "ev charging": 24,
        "ev charger": 18,
        "portable ev charger": 8,
        "home charging": 3,
    },
}

TOKEN_RE = re.compile(r"[a-z0-9]+")

# Headings whose entire section (heading + following siblings until next
# same-level heading) is excised from the editorial measurement.
STRIP_SECTIONS = {
    "table of contents",
    "related reading",
    "related articles",
    "about this guide + sources",   # editorial sources list — keep OUT of
                                     # density measurement (it's attribution)
                                     # per owner feedback about "US Department
                                     # of Energy" repetition.
}

# Phrases hidden only from the "top 30 meaningful" view. Raw CSVs carry them.
STOP_PHRASES = {
    # Function-word fragments the owner flagged as noise
    "if you", "of the", "for a", "to the", "on a", "is a", "in a", "to a",
    "with a", "and the", "at a", "if your", "if the", "and a", "or a",
    "the outlet", "with the", "for the", "that the", "that a", "that is",
    "from the", "than the", "to be", "do not", "can be", "will be",
    "has a", "have a", "is the", "are the", "to use", "use a", "it is",
    "there is", "there are", "the article", "this article", "the first",
    "the same", "the right", "the way", "the next", "the main", "the most",
    "if you re", "you re", "you ll", "you ve", "you can", "you have",
    "you can t", "you don", "you don t", "it s", "that s",
    # Commerce / site UI
    "regular price", "sale price", "unit price", "add to cart", "shop now",
    "learn more", "read more", "shop all", "free shipping", "privacy policy",
    "terms of service", "shipping policy", "return policy", "cookie settings",
    "sign up", "sign in", "log in", "my account", "min read",
    "all rights reserved", "rights reserved", "sold out", "quick view",
    "shop this kit", "buy it now", "shop this",
    "page not found",
    # Attribution noise (owner flagged "US Department of Energy" × 7)
    "us department of energy", "department of energy",
    "us census bureau", "census bureau",
}

# Classes/attrs that mark non-editorial scaffolding we want to drop.
STRIP_CLASSES = {
    "ws-buy-card", "ws-ad-card", "buy-card", "ad-card",
    "related-articles", "related-reading", "related",
    "author-bio", "byline",
    "breadcrumb", "breadcrumbs",
    "social-share", "share-buttons",
    "newsletter", "subscribe",
    "cookie", "cookie-banner", "consent",
}


# ---------------------------------------------------------------------------
#  DOM-aware extraction
# ---------------------------------------------------------------------------
def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _strip_section(start_heading: Tag) -> None:
    """Remove the heading and every following sibling at the same depth,
    until the next heading of same-or-higher level, or end of parent."""
    heading_level = int(start_heading.name[1])
    nxt = start_heading.find_next_sibling()
    start_heading.decompose()
    while nxt is not None:
        if isinstance(nxt, Tag) and nxt.name in {"h1", "h2", "h3", "h4", "h5"} and int(nxt.name[1]) <= heading_level:
            break
        following = nxt.find_next_sibling()
        if isinstance(nxt, (Tag, Comment)) or (isinstance(nxt, NavigableString) and nxt.strip()):
            if hasattr(nxt, "decompose"):
                nxt.decompose()
            else:
                nxt.extract()
        nxt = following


def _is_product_link(el: Tag) -> bool:
    if el.name != "a":
        return False
    href = el.get("href", "")
    return "/products/" in href


def _find_card_ancestor(a_tag: Tag) -> Tag | None:
    """Walk up from a product-link anchor to the enclosing 'card' container.
    Heuristic: climb while the parent is a <div> or <li> and contains an
    image + a heading, OR has inline flex style, OR has a card-ish class.
    Stop at the first ancestor that doesn't look like a card."""
    el = a_tag
    best = None
    for _ in range(10):
        parent = el.parent
        if not parent or not isinstance(parent, Tag):
            break
        if parent.name not in {"div", "li", "section", "article"}:
            break
        style = parent.get("style", "") or ""
        classes = " ".join(parent.get("class", []))
        has_card_look = (
            "display:flex" in style.replace(" ", "")
            or "flex" in style.lower()
            or any(c in classes for c in ("card", "product", "buy", "ad", "promo"))
            or (parent.find("img") is not None and parent.find(["h2", "h3", "h4"]) is not None)
        )
        if has_card_look:
            best = parent
            el = parent
        else:
            break
    return best


def extract_article_dom(body_html: str, title: str | None = None) -> tuple[str, dict]:
    """Return (plain editorial text, extraction stats).

    `title` (Shopify article.title) is PREPENDED as H1 since body_html omits it.
    """
    soup = BeautifulSoup(body_html, "lxml")
    stats = {"stripped": {"buy_cards": 0, "marker_comments": 0, "sections": [],
                          "class_matches": 0, "author_bio": 0, "scripts": 0,
                          "styles": 0, "comments": 0}}

    # 1. Strip HTML comments (ws-buy-card / ws-ad-card markers + any others)
    for c in list(soup.find_all(string=lambda s: isinstance(s, Comment))):
        text = str(c)
        if "ws-buy-card" in text or "ws-ad-card" in text:
            stats["stripped"]["marker_comments"] += 1
        else:
            stats["stripped"]["comments"] += 1
        c.extract()

    # 2. Strip <script> and <style>
    for t in soup.find_all("script"):
        stats["stripped"]["scripts"] += 1
        t.decompose()
    for t in soup.find_all("style"):
        stats["stripped"]["styles"] += 1
        t.decompose()

    # 3. Strip elements by class
    for cls in STRIP_CLASSES:
        for el in soup.select(f'[class*="{cls}"]'):
            stats["stripped"]["class_matches"] += 1
            el.decompose()

    # 4. Strip whole sections keyed by heading text
    for h in list(soup.find_all(["h1", "h2", "h3"])):
        htext = _norm(h.get_text())
        if htext in STRIP_SECTIONS:
            stats["stripped"]["sections"].append(htext)
            _strip_section(h)

    # 5. Strip buy-card ancestors around every /products/ anchor
    products_anchors = [a for a in soup.find_all("a") if _is_product_link(a)]
    deduped_targets: set[int] = set()
    for a in products_anchors:
        card = _find_card_ancestor(a)
        if card and id(card) not in deduped_targets:
            deduped_targets.add(id(card))
            # Don't strip if the ancestor is the article itself (short articles)
            if card.name not in {"body", "html"}:
                card.decompose()
                stats["stripped"]["buy_cards"] += 1
    stats["product_anchors_found"] = len(products_anchors)
    stats["buy_card_containers_removed"] = stats["stripped"]["buy_cards"]

    # 6. Strip author-bio divs/p containing "Written by"
    for el in soup.find_all(["div", "p"]):
        if _norm(el.get_text()).startswith("written by"):
            stats["stripped"]["author_bio"] += 1
            el.decompose()

    # 7. Decode entities and collect text
    article_html = str(soup)
    article_text = html_lib.unescape(BeautifulSoup(article_html, "lxml").get_text(" "))
    # 8. Prepend title as H1 (editorial intent) — once
    if title:
        article_text = f"{title}. {article_text}"

    return article_text, stats


def extract_whole_page_dom(full_html: str) -> str:
    """Whole-page extraction: match competitor-method (keep nav/footer),
    only strip <script>, <style>, and HTML comments."""
    soup = BeautifulSoup(full_html, "lxml")
    for t in soup.find_all(["script", "style"]):
        t.decompose()
    for c in list(soup.find_all(string=lambda s: isinstance(s, Comment))):
        c.extract()
    return html_lib.unescape(soup.get_text(" "))


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def ngrams(tokens: list[str], n: int) -> Iterable[str]:
    for i in range(len(tokens) - n + 1):
        yield " ".join(tokens[i:i + n])


def count_ngrams(tokens: list[str], n: int) -> Counter:
    return Counter(ngrams(tokens, n))


def density(count: int, total: int) -> float:
    return round(100 * count / total, 4) if total else 0.0


# ---------------------------------------------------------------------------
#  Search-intent classifier
# ---------------------------------------------------------------------------
INTENT_RULES = [
    ("primary_charging_question",
     [r"charge (?:an? )?ev", r"ev charging", r"home charging",
      r"portable charger", r"portable ev charger", r"portable level 2",
      r"level 2 (?:charger|charging|portable)", r"level 1 (?:charger|charging)",
      r"charging at (?:home|an apartment|a rental)"]),
    ("outlet_or_connector_spec",
     [r"nema \d", r"nema \d+ \d+", r"\d+ \d+ outlet", r"j1772", r"nacs",
      r"tesla connector", r"dryer outlet", r"14 50", r"14 30", r"10 30",
      r"6 50", r"5 15", r"tt 30", r"gfci"]),
    ("safety_or_code",
     [r"nec \d", r"nec 625", r"nhtsa", r"recall", r"wire gauge", r"awg",
      r"continuous (?:load|current)", r"ul 2263", r"ul listed", r"etl listed",
      r"receptacle", r"breaker", r"overheat", r"melt"]),
    ("product_decision",
     [r"wenstorm", r"emporia pro", r"chargepoint", r"lectron", r"wallbox",
      r"mobile connector", r"amperage", r"32a", r"40a", r"48a", r"16a",
      r"adapter"]),
    ("supporting_context",
     [r"renter", r"apartment", r"landlord", r"hoa", r"right to charge",
      r"workplace charging", r"public charging", r"road trip", r"rv park"]),
]


def classify_phrase(phrase: str) -> str | None:
    for intent, patterns in INTENT_RULES:
        for p in patterns:
            if re.search(p, phrase):
                return intent
    return None


def intent_report(counter: Counter, total: int, top_per_intent: int = 15) -> dict[str, list[dict]]:
    buckets: dict[str, list[tuple[str, int]]] = {name: [] for name, _ in INTENT_RULES}
    buckets["generic_noise"] = []
    buckets["repeated_commerce"] = []
    for phrase, c in counter.most_common():
        if phrase in STOP_PHRASES:
            if any(x in phrase for x in ("buy", "shop", "price", "cart")):
                buckets["repeated_commerce"].append((phrase, c))
            else:
                buckets["generic_noise"].append((phrase, c))
            continue
        intent = classify_phrase(phrase)
        if intent:
            buckets[intent].append((phrase, c))
    out = {}
    for name, rows in buckets.items():
        out[name] = [{"phrase": p, "count": c, "density_pct": density(c, total)}
                     for p, c in rows[:top_per_intent]]
    return out


# ---------------------------------------------------------------------------
#  Report writing
# ---------------------------------------------------------------------------
def _write_csv(counter: Counter, total: int, path: Path, min_count: int = 1) -> None:
    rows = [(p, c, total, density(c, total))
            for p, c in counter.most_common() if c >= min_count]
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["keyword", "count", "total_words", "density_pct"])
        w.writerows(rows)


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze_v2(handle: str, body_html: str, url: str, title: str,
               label: str, out_dir: Path, whole_page_html: str | None = None,
               body_source_path: Path | None = None) -> dict:
    stamp = date.today().isoformat()
    bundle = out_dir / handle / f"{label}_v2_{stamp}"
    bundle.mkdir(parents=True, exist_ok=True)

    (bundle / "source_body.html").write_text(body_html)
    article_text, stats = extract_article_dom(body_html, title=title)
    (bundle / "article_text.txt").write_text(article_text)
    article_tokens = tokenize(article_text)

    for n in (2, 3, 4, 5):
        _write_csv(count_ngrams(article_tokens, n), len(article_tokens),
                   bundle / f"article_ngram_{n}.csv")

    wp_tokens = []
    if whole_page_html:
        (bundle / "source_whole_page.html").write_text(whole_page_html)
        wp_text = extract_whole_page_dom(whole_page_html)
        (bundle / "whole_page_text.txt").write_text(wp_text)
        wp_tokens = tokenize(wp_text)
        for n in (2, 3, 4, 5):
            _write_csv(count_ngrams(wp_tokens, n), len(wp_tokens),
                       bundle / f"whole_page_ngram_{n}.csv")

    # Search-intent report (based on article-only ngrams)
    intent_md = [f"# Search-intent report — {handle}",
                 f"", f"- URL: {url}",
                 f"- Snapshot: {stamp}",
                 f"- Article tokens: {len(article_tokens)}",
                 f"- Whole-page tokens: {len(wp_tokens)}",
                 f""]
    all_phrases: Counter = Counter()
    for n in (2, 3, 4, 5):
        all_phrases.update(count_ngrams(article_tokens, n))
    report = intent_report(all_phrases, len(article_tokens))
    for name, rows in report.items():
        if not rows:
            continue
        intent_md.append(f"## {name.replace('_', ' ').title()}")
        intent_md.append("")
        intent_md.append("| Phrase | Count | Density % |")
        intent_md.append("|---|---|---|")
        for r in rows:
            intent_md.append(f"| {r['phrase']} | {r['count']} | {r['density_pct']} |")
        intent_md.append("")
    (bundle / "search_intent_report.md").write_text("\n".join(intent_md))

    # Validation markers — what we did NOT include in article tokens
    validation = {
        "article_contains_buy_it_now": "buy it now" in article_text.lower(),
        "article_contains_shop_this": "shop this" in article_text.lower(),
        "article_contains_219_99": "219.99" in article_text,
        "article_contains_129_99": "129.99" in article_text,
        "article_contains_169_99": "169.99" in article_text,
        "article_contains_table_of_contents": "table of contents" in article_text.lower(),
        "article_contains_related_reading": "related reading" in article_text.lower(),
        "article_contains_written_by": "written by" in article_text.lower(),
        "article_prepended_title": title is not None and title.lower() in article_text.lower()[:len(title) + 20],
    }
    (bundle / "validation.json").write_text(json.dumps(validation, indent=2))

    summary = {
        "handle": handle,
        "url": url,
        "title": title,
        "label": label,
        "stamp": stamp,
        "version": "v2",
        "article_total_words": len(article_tokens),
        "whole_page_total_words": len(wp_tokens),
        "extraction_stats": stats,
        "validation": validation,
        "body_source": str(body_source_path.relative_to(REPO)) if body_source_path else None,
        "body_source_sha256": _file_sha256(body_source_path) if body_source_path else None,
    }
    (bundle / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def load_pilot(handle: str) -> tuple[str, str, Path]:
    """Return (body_html, title, snapshot_path) using the pilot_backups meta."""
    matches = sorted(PILOT_BACKUPS.glob(f"{handle}__*.html"))
    if not matches:
        raise FileNotFoundError(handle)
    p = matches[-1]
    body = p.read_text()
    meta_path = p.with_suffix(".meta.json")
    title = ""
    if meta_path.exists():
        title = json.loads(meta_path.read_text()).get("title", "") or ""
    return body, title, p


def fetch_live(url: str, timeout: int = 30) -> str:
    import requests
    r = requests.get(url, timeout=timeout, headers={
        "User-Agent": "WenStormKeywordDensity/2.0 (internal diagnostic)"
    })
    r.raise_for_status()
    return r.text


def pilots_baseline_v2() -> list[dict]:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    summaries = []
    for handle in PILOT_HANDLES:
        print(f"\n=== {handle} ===")
        body, title, snap = load_pilot(handle)
        url = f"{BASE_URL}/blogs/guides/{handle}"
        try:
            whole = fetch_live(url)
        except Exception as e:
            print(f"  WARN: whole-page fetch failed: {e}")
            whole = None
        s = analyze_v2(handle, body, url, title, "before", OUT_ROOT,
                       whole_page_html=whole, body_source_path=snap)
        summaries.append(s)
        v = s["validation"]
        leak = any([v["article_contains_buy_it_now"], v["article_contains_shop_this"],
                    v["article_contains_219_99"], v["article_contains_129_99"],
                    v["article_contains_169_99"]])
        print(f"  article tokens: {s['article_total_words']}  whole-page tokens: {s['whole_page_total_words']}")
        print(f"  stats: {s['extraction_stats']['stripped']}")
        print(f"  title prepended: {v['article_prepended_title']}  buy-box/price leak: {leak}")
        print(f"  bundle: {Path(s['body_source']).parent if s['body_source'] else '-'}")
    _write_v2_summary(summaries)
    return summaries


def _write_v2_summary(summaries: list[dict]) -> None:
    md = [f"# Pilot baseline v2 — DOM-aware extraction ({date.today().isoformat()})",
          "",
          "**Version:** v2. v1 bundles (`before_<date>`) remain unchanged for audit.",
          "This v2 run is the official before-state for the SEO experiment per the",
          "owner's QA note of 2026-10-18.",
          "",
          "**Changes vs v1**",
          "- DOM-aware parsing (BeautifulSoup + lxml) replaces regex strip",
          "- Shopify `article.title` prepended as H1 (body_html omits it)",
          "- Buy-box containers detected by product-anchor ancestor, not inline-style regex",
          "- Table of contents, Related reading, Author bio excised from editorial measurement",
          "- Attribution lists (About this guide + sources) treated as non-editorial",
          "- Search-intent classified report alongside raw CSVs",
          "- `validation.json` per bundle verifies no buy-box or price leak into article tokens",
          "",
          "## Validation",
          "",
          "| Pilot | Title prepended | Buy It Now in article | Shop This in article | $$ in article | TOC in article | Related in article | Written by in article |",
          "|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        v = s["validation"]
        price_leak = v["article_contains_219_99"] or v["article_contains_129_99"] or v["article_contains_169_99"]
        md.append(f"| {s['handle']} | {'✓' if v['article_prepended_title'] else '✗'} "
                  f"| {'LEAK' if v['article_contains_buy_it_now'] else '—'} "
                  f"| {'LEAK' if v['article_contains_shop_this'] else '—'} "
                  f"| {'LEAK' if price_leak else '—'} "
                  f"| {'LEAK' if v['article_contains_table_of_contents'] else '—'} "
                  f"| {'LEAK' if v['article_contains_related_reading'] else '—'} "
                  f"| {'LEAK' if v['article_contains_written_by'] else '—'} |")
    md.append("")
    md.append("## Pilot totals — v1 vs v2 deltas")
    md.append("")
    md.append("| Pilot | v1 article | v2 article | Δ | v1 whole-page | v2 whole-page | Δ |")
    md.append("|---|---|---|---|---|---|---|")
    for s in summaries:
        v1_path = OUT_ROOT / s["handle"] / f"before_{s['stamp']}" / "summary.json"
        v1 = json.loads(v1_path.read_text()) if v1_path.exists() else {}
        v1_a = v1.get("article_total_words", 0)
        v1_w = v1.get("whole_page_total_words", 0)
        md.append(f"| {s['handle']} | {v1_a} | {s['article_total_words']} | "
                  f"{s['article_total_words'] - v1_a:+d} | {v1_w} | {s['whole_page_total_words']} | "
                  f"{s['whole_page_total_words'] - v1_w:+d} |")
    md.append("")
    md.append("Negative article-token deltas are expected (v1 was over-counting due to buy-box leaks).")
    md.append("")
    md.append("## Per-pilot bundles")
    md.append("")
    for s in summaries:
        md.append(f"### {s['handle']}")
        md.append("")
        md.append(f"- URL: {s['url']}")
        md.append(f"- Title: `{s['title']}`")
        md.append(f"- Bundle: `reports/keyword_density/{s['handle']}/before_v2_{s['stamp']}/`")
        md.append(f"- Body source: `{s['body_source']}` (sha256 `{s.get('body_source_sha256','')[:16]}…`)")
        md.append(f"- Article tokens: {s['article_total_words']}")
        md.append(f"- Whole-page tokens: {s['whole_page_total_words']}")
        md.append(f"- Content-relevance verdict: **PENDING** (no after-state yet)")
        md.append("")

    (OUT_ROOT / f"baseline_summary_v2_{date.today().isoformat()}.md").write_text("\n".join(md))
    print(f"\nWrote {OUT_ROOT / f'baseline_summary_v2_{date.today().isoformat()}.md'}")


# ---------------------------------------------------------------------------
#  Comparison before vs after (v2)
# ---------------------------------------------------------------------------
def compare_v2(before_dir: Path, after_dir: Path, out_md: Path, primary_phrase: str = "") -> None:
    def _read(bundle: Path, kind: str, n: int) -> dict[str, tuple[int, int, float]]:
        p = bundle / f"{kind}_ngram_{n}.csv"
        if not p.exists():
            return {}
        with p.open() as f:
            return {row["keyword"]: (int(row["count"]), int(row["total_words"]),
                                     float(row["density_pct"])) for row in csv.DictReader(f)}

    md = [f"# Keyword density comparison v2", "",
          f"- Before: `{before_dir.relative_to(REPO)}`",
          f"- After: `{after_dir.relative_to(REPO)}`",
          f"- Primary phrase: `{primary_phrase or '(not set)'}`", ""]

    for kind in ("article", "whole_page"):
        md.append(f"## {kind.replace('_', ' ').title()} measurement")
        md.append("")
        for n in (2, 3, 4, 5):
            before = _read(before_dir, kind, n)
            after = _read(after_dir, kind, n)
            if not before and not after:
                continue
            union = set(before) | set(after)
            scored = sorted(union, key=lambda p: max(before.get(p, (0,))[0], after.get(p, (0,))[0]), reverse=True)
            scored = [p for p in scored if p not in STOP_PHRASES][:30]
            md.append(f"### {n}-word phrases — top {len(scored)} by max count")
            md.append("")
            md.append("| Keyword | Before Count | Before Density | After Count | After Density | Δ (pp) |")
            md.append("|---|---|---|---|---|---|")
            for p in scored:
                bc, _, bd = before.get(p, (0, 0, 0.0))
                ac, _, ad = after.get(p, (0, 0, 0.0))
                delta = round(ad - bd, 3)
                md.append(f"| {p} | {bc} | {bd}% | {ac} | {ad}% | {'+' if delta>0 else ''}{delta} pp |")
            md.append("")
    out_md.write_text("\n".join(md))


# ---------------------------------------------------------------------------
#  CLI
# ---------------------------------------------------------------------------
def main() -> int:
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--pilots", action="store_true")
    g.add_argument("--handle")
    g.add_argument("--calibrate", action="store_true")
    g.add_argument("--url")
    p.add_argument("--after")
    p.add_argument("--source", choices=("snapshot", "live"), default="snapshot")
    p.add_argument("--title", default="")
    args = p.parse_args()

    if args.pilots:
        pilots_baseline_v2()
        return 0

    if args.calibrate:
        print(f"Fetching {ARCHIVE_CALIBRATION_URL} ...")
        html = fetch_live(ARCHIVE_CALIBRATION_URL)
        text = extract_whole_page_dom(html)
        tokens = tokenize(text)
        print(f"total words (DOM-aware whole-page): {len(tokens)}")
        for phrase, expected in ARCHIVE_BASELINE["phrases"].items():
            actual = sum(1 for ng in ngrams(tokens, len(phrase.split())) if ng == phrase)
            print(f"  {phrase:25s} expected {expected:>3}  actual {actual:>3}  Δ {actual - expected:+d}")
        return 0

    if args.handle:
        if args.source == "snapshot":
            body, title, snap = load_pilot(args.handle)
        else:
            sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
            from blog_image_swap import load_env, get_config, list_blogs, list_articles, get_article  # type: ignore
            load_env()
            store, token = get_config()
            body, title, snap = "", "", None
            for b in list_blogs(store, token):
                for a in list_articles(store, token, b["id"]):
                    if a.get("handle") == args.handle:
                        full = get_article(store, token, b["id"], a["id"])
                        body = full.get("body_html", "")
                        title = full.get("title", "")
                        break
                if body:
                    break
        url = f"{BASE_URL}/blogs/guides/{args.handle}"
        try:
            whole = fetch_live(url)
        except Exception:
            whole = None
        if args.after:
            after_body = Path(args.after).read_text()
            before_s = analyze_v2(args.handle, body, url, title, "before", OUT_ROOT,
                                  whole_page_html=whole, body_source_path=snap)
            after_s = analyze_v2(args.handle, after_body, url, title, "after", OUT_ROOT,
                                 whole_page_html=whole, body_source_path=Path(args.after))
            compare_v2(
                OUT_ROOT / args.handle / f"before_v2_{before_s['stamp']}",
                OUT_ROOT / args.handle / f"after_v2_{after_s['stamp']}",
                OUT_ROOT / args.handle / f"comparison_v2_{date.today().isoformat()}.md",
                primary_phrase=args.title or "",
            )
        else:
            analyze_v2(args.handle, body, url, title, "snapshot", OUT_ROOT,
                       whole_page_html=whole, body_source_path=snap)
        return 0

    if args.url:
        html = fetch_live(args.url)
        text = extract_whole_page_dom(html)
        tokens = tokenize(text)
        print(f"total words: {len(tokens)}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
