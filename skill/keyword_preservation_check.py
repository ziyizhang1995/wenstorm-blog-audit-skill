#!/usr/bin/env python3
"""Keyword preservation check — before/after comparison for purchase-intent
revisions on EXISTING articles.

Implements Rule 6 of the purchase-intent-blog-audit skill (v2.2, 2026-12-12).

Usage:
    # From HTML files on disk
    python3 keyword_preservation_check.py --before pre.html --after post.html \\
        --keywords keywords.txt

    # Keywords file format — one per line, optionally with tier label
    # (tab-separated or '|' separated). Example:
    #   NEMA 14-50    primary
    #   Tesla         secondary
    #   7.7 kW        technical

    # Optional: mark intentional losses so the audit surfaces them with
    # explanatory status instead of FLAG:
    python3 keyword_preservation_check.py --before pre.html --after post.html \\
        --keywords keywords.txt --intentional-loss mph,mi/hr "25 mph"

Exit codes:
    0  — all primary keywords preserved (no HARD FLAG)
    1  — HARD FLAG raised (one or more primary keyword losses ≥10%)
    2  — usage error
"""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path


def extract_text(html: str) -> str:
    """Strip <style>/<script>/HTML tags for word-count + regex matching."""
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL)
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL)
    html = re.sub(r"<[^>]+>", " ", html)
    html = re.sub(r"\s+", " ", html).strip()
    return html


def load_keywords(path: Path) -> list[tuple[str, str]]:
    """Parse keywords file. One keyword per line. Optional tier tag
    (tab- or pipe-separated). Default tier is 'secondary'."""
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "\t" in line:
            parts = line.split("\t", 1)
        elif "|" in line:
            parts = line.split("|", 1)
        else:
            parts = [line]
        kw = parts[0].strip()
        tier = parts[1].strip().lower() if len(parts) > 1 else "secondary"
        out.append((kw, tier))
    return out


def count_in_text(text: str, keyword: str, case_sensitive: bool = True) -> int:
    flags = 0 if case_sensitive else re.IGNORECASE
    return len(re.findall(re.escape(keyword), text, flags))


def main() -> int:
    ap = argparse.ArgumentParser(description="Keyword preservation check (v2.2)")
    ap.add_argument("--before", required=True, help="Path to BEFORE HTML (live-body snapshot)")
    ap.add_argument("--after", required=True, help="Path to AFTER HTML (prepared revision)")
    ap.add_argument("--keywords", required=True,
                    help="Keywords file. One per line; optional '<kw>\\t<tier>' or '<kw>|<tier>'")
    ap.add_argument("--impressions", help="Optional path to a 'keyword\\timpressions' file for annotation")
    ap.add_argument("--intentional-loss", action="append", default=[],
                    help="Comma-separated keywords whose loss is intentional (won't trigger HARD FLAG). Repeatable.")
    ap.add_argument("--primary-loss-threshold", type=float, default=10.0,
                    help="Percent loss on a primary keyword that triggers HARD FLAG (default 10)")
    ap.add_argument("--case-insensitive", action="store_true",
                    help="Case-insensitive matching (default: case-sensitive, so 'NEMA 14-50' and 'nema 14-50' count separately)")
    args = ap.parse_args()

    before_html = Path(args.before).read_text()
    after_html = Path(args.after).read_text()
    keywords = load_keywords(Path(args.keywords))

    # Flatten --intentional-loss values (may be comma-separated and repeated)
    intentional = set()
    for group in args.intentional_loss:
        for kw in group.split(","):
            intentional.add(kw.strip())

    # Optional impressions
    impressions = {}
    if args.impressions:
        for line in Path(args.impressions).read_text().splitlines():
            if "\t" in line:
                kw, imp = line.split("\t", 1)
                try:
                    impressions[kw.strip()] = int(imp.strip().replace(",", ""))
                except ValueError:
                    pass

    before_text = extract_text(before_html)
    after_text = extract_text(after_html)
    before_total = len(before_text.split())
    after_total = len(after_text.split())

    print(f"Word count — BEFORE: {before_total:,}  AFTER: {after_total:,}  delta: {after_total-before_total:+}")
    print()

    header_cols = ["Keyword", "Tier", "Impressions", "Before", "After", "Dens B", "Dens A", "Status"]
    widths = [32, 11, 12, 8, 8, 10, 10, 20]
    header = "".join(f"{col:<{w}}" for col, w in zip(header_cols, widths))
    print(header)
    print("=" * len(header))

    flagged = []
    all_rows = []
    for kw, tier in keywords:
        before_cnt = count_in_text(before_text, kw, case_sensitive=not args.case_insensitive)
        after_cnt = count_in_text(after_text, kw, case_sensitive=not args.case_insensitive)
        before_dens = (before_cnt / before_total) * 100 if before_total else 0
        after_dens = (after_cnt / after_total) * 100 if after_total else 0
        imp = impressions.get(kw, "")
        imp_str = f"{imp:,}" if isinstance(imp, int) else "—"

        if before_cnt == 0 and after_cnt == 0:
            status = "n/a"
        elif after_cnt > before_cnt:
            status = f"+{after_cnt - before_cnt}"
        elif after_cnt == before_cnt:
            status = "="
        else:
            # Loss case
            pct_loss = ((before_cnt - after_cnt) / before_cnt) * 100
            if kw in intentional:
                status = f"-{pct_loss:.0f}% (intentional)"
            elif tier == "primary" and pct_loss >= args.primary_loss_threshold:
                status = f"⚠ -{pct_loss:.0f}% PRIMARY FLAG"
                flagged.append((kw, tier, before_cnt, after_cnt, before_dens, after_dens, pct_loss))
            else:
                status = f"-{pct_loss:.0f}%"

        row = [kw[:30], tier, imp_str, str(before_cnt), str(after_cnt),
               f"{before_dens:.3f}%", f"{after_dens:.3f}%", status]
        print("".join(f"{col:<{w}}" for col, w in zip(row, widths)))
        all_rows.append(row)

    print()
    print(f"Total keywords checked: {len(keywords)}")
    print(f"Primary-keyword HARD FLAGS: {len(flagged)}")
    if flagged:
        print("\nReview before publish:")
        for kw, tier, bc, ac, bd, ad, pct in flagged:
            print(f"  ⚠ '{kw}' ({tier}): {bc} → {ac} ({pct:.0f}% drop; density {bd:.3f}% → {ad:.3f}%)")

    if after_total > before_total:
        print(f"\nNote: article grew by {after_total - before_total} words. Equal keyword count = slight density dilution from added content, not keyword removal.")
    elif after_total < before_total:
        print(f"\nNote: article shrank by {before_total - after_total} words. Equal keyword count = slight density increase from removed content.")

    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
