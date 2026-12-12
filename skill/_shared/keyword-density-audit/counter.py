"""Keyword counting + placement scanner.

Wraps scripts/blog_keyword_density_v2.py so there's exactly one DOM extractor
in the repo. Adds:
  - keyword-family matching with variant dedup
  - placement scan (H1, H2, H3, TL;DR, first 100 editorial words)
  - meta title / description lookup from HTML <head> and .meta.md sidecar
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from bs4 import BeautifulSoup, Comment, Tag

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import blog_keyword_density_v2 as _v2  # noqa: E402

tokenize = _v2.tokenize
extract_article_dom = _v2.extract_article_dom
STRIP_CLASSES = _v2.STRIP_CLASSES
STRIP_SECTIONS = _v2.STRIP_SECTIONS


# ---------------------------------------------------------------------------
#  Keyword-family counting
# ---------------------------------------------------------------------------
@dataclass
class KeywordFamily:
    """One primary phrase + its variants, counted as a unit."""
    label: str                        # display name, e.g. "NEMA 14-50 EV charger"
    variants: list[str] = field(default_factory=list)
    priority: str = "secondary"        # primary | secondary | commercial

    def all_phrases(self) -> list[str]:
        """Label + variants, deduplicated case-insensitively."""
        seen: set[str] = set()
        out: list[str] = []
        for p in [self.label, *self.variants]:
            key = p.lower().strip()
            if key and key not in seen:
                seen.add(key)
                out.append(p)
        return out


@dataclass
class FamilyCount:
    label: str
    priority: str
    occurrences: int
    density_pct: float
    per_1000_words: float
    per_phrase_counts: dict[str, int]
    occurrence_positions: list[int]


def _phrase_tokens(phrase: str) -> list[str]:
    return tokenize(phrase.lower())


def _find_phrase_positions(tokens: list[str], phrase_tokens: list[str]) -> list[int]:
    """Return every start-index in `tokens` where `phrase_tokens` matches."""
    if not phrase_tokens:
        return []
    n = len(phrase_tokens)
    hits = []
    for i in range(len(tokens) - n + 1):
        if tokens[i:i + n] == phrase_tokens:
            hits.append(i)
    return hits


def count_family(tokens: list[str], family: KeywordFamily) -> FamilyCount:
    """Count a keyword family with positional dedup.

    A token position covered by ANY variant counts once. Longer variant
    wins on overlap (so "NEMA 14-50 EV charger" is preferred over "NEMA 14-50"
    when both match the same span).
    """
    total = len(tokens)
    # Find all (start, length, phrase) matches
    matches: list[tuple[int, int, str]] = []
    per_phrase: dict[str, int] = {}
    for phrase in family.all_phrases():
        pt = _phrase_tokens(phrase)
        if not pt:
            per_phrase[phrase] = 0
            continue
        positions = _find_phrase_positions(tokens, pt)
        per_phrase[phrase] = len(positions)
        for p in positions:
            matches.append((p, len(pt), phrase))

    # Sort by start, then by length desc (longer match preferred)
    matches.sort(key=lambda m: (m[0], -m[1]))
    accepted: list[int] = []
    covered_until = -1
    for start, length, _phrase in matches:
        if start < covered_until:
            continue
        accepted.append(start)
        covered_until = start + length

    occ = len(accepted)
    return FamilyCount(
        label=family.label,
        priority=family.priority,
        occurrences=occ,
        density_pct=round(100 * occ / total, 4) if total else 0.0,
        per_1000_words=round(1000 * occ / total, 3) if total else 0.0,
        per_phrase_counts=per_phrase,
        occurrence_positions=accepted,
    )


# ---------------------------------------------------------------------------
#  Placement scanner
# ---------------------------------------------------------------------------
@dataclass
class PlacementReport:
    in_h1: bool
    in_meta_title: bool
    in_meta_description: bool
    in_tldr: bool
    in_first_100w: bool
    h2_count: int
    h3_count: int
    meta_title_source: str | None = None
    meta_description_source: str | None = None


def _phrase_present(text: str, family: KeywordFamily) -> bool:
    """Case-insensitive, tokenize-normalized phrase search."""
    tks = tokenize(text or "")
    for phrase in family.all_phrases():
        pt = _phrase_tokens(phrase)
        if pt and _find_phrase_positions(tks, pt):
            return True
    return False


def _clean_soup_for_placement(body_html: str, title: str | None = None) -> tuple[BeautifulSoup, str]:
    """Return a cleaned soup (editorial only) + its plain text.

    Mirrors extract_article_dom's stripping so placement uses the same
    editorial scope as density counting.
    """
    soup = BeautifulSoup(body_html, "lxml")
    # Strip comments
    for c in list(soup.find_all(string=lambda s: isinstance(s, Comment))):
        c.extract()
    # Strip scripts/styles
    for t in soup.find_all(["script", "style"]):
        t.decompose()
    # Strip ws-buy / ws-ad / related / bio by class
    for cls in STRIP_CLASSES:
        for el in soup.select(f'[class*="{cls}"]'):
            el.decompose()
    # Strip Table of Contents + Related sections (match v2's section strip)
    for h in list(soup.find_all(["h1", "h2", "h3"])):
        htext = re.sub(r"\s+", " ", h.get_text()).strip().lower()
        if htext in STRIP_SECTIONS:
            _v2._strip_section(h)  # noqa: SLF001
    # Strip product-link card ancestors. Iterate over a snapshot so
    # decompose() mid-loop doesn't corrupt the walker.
    product_anchors = [a for a in list(soup.find_all("a"))
                       if a.attrs and "/products/" in (a.get("href") or "")]
    deduped: set[int] = set()
    for a in product_anchors:
        if not a.attrs:
            continue
        card = _v2._find_card_ancestor(a)  # noqa: SLF001
        if card and card.name not in {"body", "html"} and id(card) not in deduped:
            deduped.add(id(card))
            card.decompose()
    # Strip "Written by" paragraphs
    for el in soup.find_all(["div", "p"]):
        if re.sub(r"\s+", " ", el.get_text()).strip().lower().startswith("written by"):
            el.decompose()

    text = soup.get_text(" ", strip=True)
    # Prepend title so "first 100 editorial words" aligns with density counting
    if title:
        text = f"{title}. {text}"
    return soup, text


def _extract_meta_from_html(body_html: str) -> tuple[str | None, str | None]:
    """Some archived body_html includes <title> / <meta> tags (rare).
    Return (title, description) if present.
    """
    soup = BeautifulSoup(body_html, "lxml")
    title = None
    desc = None
    t = soup.find("title")
    if t:
        title = t.get_text(strip=True) or None
    m = soup.find("meta", attrs={"name": "description"})
    if m and m.get("content"):
        desc = m["content"].strip() or None
    return title, desc


META_MD_PATTERNS = {
    "meta_title": [
        re.compile(r"^#+\s*(?:SEO\s*|Meta\s*)?Title\s*(?:\(approved[^)]*\))?\s*$", re.IGNORECASE),
        re.compile(r"^#+\s*Meta title", re.IGNORECASE),
        re.compile(r"^-\s*Meta title[:\s]+(.+)$", re.IGNORECASE),
    ],
    "meta_description": [
        re.compile(r"^#+\s*Meta description\s*(?:\([^)]*\))?\s*$", re.IGNORECASE),
        re.compile(r"^-\s*Meta description[:\s]+(.+)$", re.IGNORECASE),
    ],
}


def _parse_meta_md(meta_md_path: Path) -> tuple[str | None, str | None]:
    """Extract meta title + description from a WenStorm `.meta.md` sidecar.

    Sidecars use varying shapes. This parser handles two common forms:
      (a) `## Meta description ...` heading followed by a fenced ```code block```
      (b) `- Meta description: value` inline bullet.
    """
    if not meta_md_path.exists():
        return None, None
    lines = meta_md_path.read_text().splitlines()
    out: dict[str, str | None] = {"meta_title": None, "meta_description": None}

    i = 0
    while i < len(lines):
        line = lines[i]
        for field_name, patterns in META_MD_PATTERNS.items():
            if out[field_name] is not None:
                continue
            for pat in patterns:
                m = pat.match(line.strip())
                if not m:
                    continue
                # Inline-value form
                if m.groups():
                    out[field_name] = m.group(1).strip().strip("`")
                    break
                # Heading form — look ahead for next fenced block OR next non-blank line
                j = i + 1
                captured: list[str] = []
                in_fence = False
                while j < len(lines):
                    nxt = lines[j]
                    if nxt.strip().startswith("```"):
                        if in_fence:
                            break
                        in_fence = True
                        j += 1
                        continue
                    if in_fence:
                        captured.append(nxt)
                        j += 1
                        continue
                    # No fence — fall back to first non-blank content line
                    if nxt.strip() and not nxt.strip().startswith("#"):
                        captured.append(nxt.strip())
                        break
                    if nxt.strip().startswith("#"):
                        break
                    j += 1
                val = " ".join(captured).strip()
                if val:
                    out[field_name] = val
                break
        i += 1
    return out["meta_title"], out["meta_description"]


def scan_placements(
    body_html: str,
    title: str | None,
    family: KeywordFamily,
    meta_md_path: Path | None = None,
) -> PlacementReport:
    soup, editorial_text = _clean_soup_for_placement(body_html, title=title)

    # H1 — Shopify article title OR an in-body H1
    h1_text = title or ""
    for h1 in soup.find_all("h1"):
        h1_text = f"{h1_text} {h1.get_text(' ')}"
    in_h1 = _phrase_present(h1_text, family)

    # H2 / H3 occurrence counts
    h2_hits = sum(1 for h in soup.find_all("h2") if _phrase_present(h.get_text(" "), family))
    h3_hits = sum(1 for h in soup.find_all("h3") if _phrase_present(h.get_text(" "), family))

    # TL;DR — paragraph(s) that follow the first <h2> whose text is or starts with TL;DR
    in_tldr = False
    for h in soup.find_all("h2"):
        t = re.sub(r"\s+", " ", h.get_text()).strip().lower()
        if t.startswith("tl;dr") or t.startswith("tldr") or t == "tl dr":
            sib = h.find_next_sibling()
            tldr_chunks: list[str] = []
            while sib and (not isinstance(sib, Tag) or sib.name not in {"h1", "h2"}):
                if isinstance(sib, Tag):
                    tldr_chunks.append(sib.get_text(" "))
                sib = sib.find_next_sibling() if sib else None
            in_tldr = _phrase_present(" ".join(tldr_chunks), family)
            break

    # First 100 editorial words (strip title prefix if present)
    body_only = editorial_text
    if title and body_only.lower().startswith(title.lower()):
        body_only = body_only[len(title):].lstrip(". ").strip()
    first_100 = " ".join(tokenize(body_only)[:100])
    in_first_100w = _phrase_present(first_100, family)

    # Meta title / description — HTML head first, meta.md second
    html_title, html_desc = _extract_meta_from_html(body_html)
    meta_title: str | None = html_title
    meta_desc: str | None = html_desc
    meta_title_source = "html_head" if html_title else None
    meta_desc_source = "html_head" if html_desc else None
    if (meta_title is None or meta_desc is None) and meta_md_path:
        md_title, md_desc = _parse_meta_md(meta_md_path)
        if not meta_title and md_title:
            meta_title = md_title
            meta_title_source = f"meta_md:{meta_md_path.name}"
        if not meta_desc and md_desc:
            meta_desc = md_desc
            meta_desc_source = f"meta_md:{meta_md_path.name}"

    return PlacementReport(
        in_h1=in_h1,
        in_meta_title=_phrase_present(meta_title or "", family),
        in_meta_description=_phrase_present(meta_desc or "", family),
        in_tldr=in_tldr,
        in_first_100w=in_first_100w,
        h2_count=h2_hits,
        h3_count=h3_hits,
        meta_title_source=meta_title_source,
        meta_description_source=meta_desc_source,
    )


# ---------------------------------------------------------------------------
#  Unified measurement
# ---------------------------------------------------------------------------
@dataclass
class ArticleMeasurement:
    handle: str
    editorial_word_count: int
    extraction_stats: dict
    families: list[FamilyCount]
    placements: dict[str, PlacementReport]           # keyed by family label
    meta_title: str | None = None
    meta_description: str | None = None


def measure(
    handle: str,
    body_html: str,
    title: str | None,
    families: Iterable[KeywordFamily],
    meta_md_path: Path | None = None,
) -> ArticleMeasurement:
    article_text, stats = extract_article_dom(body_html, title=title)
    tokens = tokenize(article_text)
    family_counts = [count_family(tokens, f) for f in families]

    placements: dict[str, PlacementReport] = {}
    families_list = list(families) if not isinstance(families, list) else families
    # Re-iterate because the above generator may be exhausted
    for f in family_counts:
        families_list_match = next((x for x in families_list if x.label == f.label), None)
        if families_list_match is None:
            continue
        placements[f.label] = scan_placements(body_html, title, families_list_match, meta_md_path)

    meta_title_raw = None
    meta_desc_raw = None
    html_t, html_d = _extract_meta_from_html(body_html)
    if html_t or html_d:
        meta_title_raw, meta_desc_raw = html_t, html_d
    if (not meta_title_raw or not meta_desc_raw) and meta_md_path:
        md_t, md_d = _parse_meta_md(meta_md_path)
        meta_title_raw = meta_title_raw or md_t
        meta_desc_raw = meta_desc_raw or md_d

    return ArticleMeasurement(
        handle=handle,
        editorial_word_count=len(tokens),
        extraction_stats=stats,
        families=family_counts,
        placements=placements,
        meta_title=meta_title_raw,
        meta_description=meta_desc_raw,
    )
