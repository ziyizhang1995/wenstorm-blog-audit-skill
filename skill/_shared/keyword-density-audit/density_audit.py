#!/usr/bin/env python3
"""blog-keyword-density-audit — CLI.

Modes:
    discover    Generate / refresh a per-blog keyword profile from GSC + HTML
    audit       Measure the current article against its frozen profile
    compare     Before/after comparison for a revision
    bulk        Run `audit` across every profile

All modes are read-only w.r.t. Shopify. Nothing here pushes or edits live.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import counter as C  # noqa: E402
import gsc_queries as G  # noqa: E402
import profile as P  # noqa: E402
import report as R  # noqa: E402
import candidate_scorer as CS  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
BASE_URL = "https://www.wenstormcharge.com"
BLOG_PATH = "/blogs/guides/"


# ---------------------------------------------------------------------------
#  Article HTML loading
# ---------------------------------------------------------------------------
def _find_local_html(handle: str) -> tuple[Path | None, Path | None]:
    """Return (html_path, meta_md_path) for a blog handle, searched under blog/."""
    blog_root = REPO / "blog"
    html: Path | None = None
    meta: Path | None = None
    for p in blog_root.rglob("*.html"):
        name = p.name.lower()
        if f"-{handle}.html" in name or name.endswith(f"-{handle}.html"):
            html = p
            break
    if html:
        meta_candidate = html.with_suffix(".meta.md")
        # Many handles have a different sidecar name; try adjacent `-{handle}.meta.md`
        if meta_candidate.exists():
            meta = meta_candidate
        else:
            for p in html.parent.glob(f"*-{handle}.meta.md"):
                meta = p
                break
    return html, meta


def _fetch_shopify(handle: str) -> tuple[str, str] | None:
    """Return (body_html, title) from live Shopify Admin API, or None on failure."""
    try:
        sys.path.insert(0, str(REPO / "scripts" / "blog-image-swap"))
        from blog_image_swap import load_env, get_config, list_blogs, list_articles, get_article  # type: ignore
        load_env()
        store, token = get_config()
        for b in list_blogs(store, token):
            for a in list_articles(store, token, b["id"]):
                if a.get("handle") == handle:
                    full = get_article(store, token, b["id"], a["id"])
                    return full.get("body_html", ""), full.get("title", handle)
    except Exception as e:
        print(f"WARN: Shopify Admin fetch failed: {e}", file=sys.stderr)
    return None


def _load_html(args, handle: str) -> tuple[str, Path | None, Path | None, str]:
    """Return (body_html, source_path, meta_md_path, title).

    Resolution order:
      1. --html <path> (explicit file)
      2. --live (force Shopify Admin API fetch, bypassing local repo)
      3. local repo under blog/
      4. live Shopify Admin API (fallback if local missing)
    """
    if args.html:
        p = Path(args.html).resolve()
        body = p.read_text()
        meta_md = p.with_suffix(".meta.md")
        if not meta_md.exists():
            meta_md = None
        title = _guess_title(body) or handle.replace("-", " ").title()
        return body, p, meta_md, title

    if getattr(args, "live", False):
        fetched = _fetch_shopify(handle)
        if fetched is None:
            raise RuntimeError(f"Could not fetch live body_html for handle={handle}")
        body, title = fetched
        # Still look up the local sidecar for meta title/description, since
        # the sidecar is the source of truth for owner-authored meta changes
        # that have been pushed via the Admin API metafield.
        _, meta_md = _find_local_html(handle)
        print(f"  Source: LIVE Shopify Admin API (body_html, {len(body)} chars)")
        return body, None, meta_md, title

    html_path, meta_md = _find_local_html(handle)
    if html_path:
        body = html_path.read_text()
        title = _guess_title(body) or handle.replace("-", " ").title()
        return body, html_path, meta_md, title

    fetched = _fetch_shopify(handle)
    if fetched is not None:
        body, title = fetched
        return body, None, None, title
    raise FileNotFoundError(f"No HTML source found for handle={handle}")


def _guess_title(body_html: str) -> str | None:
    """Pull an H1 or <title> from body_html if present."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(body_html, "lxml")
    t = soup.find("title")
    if t:
        tx = t.get_text(strip=True)
        if tx:
            return tx
    h1 = soup.find("h1")
    if h1:
        tx = h1.get_text(strip=True)
        if tx:
            return tx
    return None


def _build_article_context(handle: str, title: str, body_html: str) -> "CS.ArticleContext":
    """Extract structured context from body_html for the v2 semantic scorer."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(body_html, "lxml")
    h1 = (soup.find("h1").get_text(strip=True) if soup.find("h1") else "") or title
    h2s = [h.get_text(strip=True) for h in soup.find_all("h2")]

    tldr_text = ""
    for h2 in soup.find_all("h2"):
        if "tl;dr" in h2.get_text(strip=True).lower():
            sib = h2.find_next_sibling()
            if sib:
                tldr_text = sib.get_text(" ", strip=True)[:500]
            break

    # First ~200 words from body (strip buy-cards, scripts, styles)
    import re
    cleaned = re.sub(r"<style[^>]*>.*?</style>", "", body_html, flags=re.DOTALL)
    cleaned = re.sub(r"<script[^>]*>.*?</script>", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    words = cleaned.split()
    first_200 = " ".join(words[:200])

    return CS.ArticleContext(
        handle=handle, title=title, h1=h1,
        tldr_text=tldr_text, first_200_words=first_200,
        all_h2_headings=h2s,
    )


def _gather_cluster_candidates(payload) -> list["CS.ClusterCandidate"]:
    """Translate the legacy GSC payload into a flat list of ClusterCandidates
    for the v2 scorer. Preserves per-cluster impression/click/position aggregates."""
    all_queries = []
    if payload.window_90d:
        all_queries.extend(payload.window_90d.top_queries)
    if payload.window_28d:
        seen = {q.query for q in all_queries}
        for q in payload.window_28d.top_queries:
            if q.query not in seen:
                all_queries.append(q)

    if not all_queries:
        return []

    clusters = G.cluster_queries(all_queries, top_n=20)
    out = []
    for key, qs in clusters.items():
        if not qs:
            continue
        rep = qs[0]
        total_impr = sum(q.impressions for q in qs)
        total_clicks = sum(q.clicks for q in qs)
        avg_pos = round(sum(q.position * q.impressions for q in qs) / max(total_impr, 1), 1)
        out.append(CS.ClusterCandidate(
            representative=rep.query,
            tokens_key=key,
            impressions=total_impr,
            clicks=total_clicks,
            position=avg_pos,
            variants=[q.query for q in qs[:10]],
        ))
    return out


# ---------------------------------------------------------------------------
#  Profile ↔ Families translation
# ---------------------------------------------------------------------------
def _profile_to_families(prof: P.KeywordProfile) -> list[C.KeywordFamily]:
    out: list[C.KeywordFamily] = []
    if prof.primary:
        out.append(C.KeywordFamily(
            label=prof.primary.keyword,
            variants=prof.primary.variants,
            priority="primary",
        ))
    for e in prof.secondary:
        out.append(C.KeywordFamily(
            label=e.keyword, variants=e.variants, priority="secondary",
        ))
    for e in prof.commercial:
        out.append(C.KeywordFamily(
            label=e.keyword, variants=e.variants, priority="commercial",
        ))
    return out


# ---------------------------------------------------------------------------
#  Mode: discover
# ---------------------------------------------------------------------------
def mode_discover(args) -> int:
    handle = args.handle
    body, src, meta_md, title = _load_html(args, handle)
    print(f"Discover: {handle}")
    print(f"  HTML source: {src or '(fetched from Shopify)'}")
    print(f"  Meta sidecar: {meta_md or '(none)'}")
    print(f"  Title: {title}")

    existing = P.load(handle)
    if existing and existing.frozen and not args.overwrite:
        print(f"  Profile is FROZEN — refreshing GSC + baseline only (keywords preserved).")
        prof = existing
    elif existing and not args.overwrite and existing.primary:
        print(f"  Profile exists (not frozen). Preserving owner-authored keywords. "
              f"Use --overwrite to regenerate keywords from GSC.")
        prof = existing
    else:
        prof = P.KeywordProfile(handle=handle, url=f"{BLOG_PATH}{handle}")

    # Always refresh GSC
    print(f"  Fetching GSC (28d + 90d)...")
    payload = G.fetch_page(handle)
    prof.gsc = {
        "last_pulled_utc": date.today().isoformat(),
        "page_url_matched": payload.url,
        "window_28d": payload.to_dict()["window_28d"],
        "window_90d": payload.to_dict()["window_90d"],
        "provisional": payload.provisional,
        "error": payload.error,
    }
    if payload.provisional:
        prof.provisional = True
        print(f"  GSC: provisional ({payload.error})")
    else:
        imp28 = payload.window_28d.total_impressions if payload.window_28d else 0
        imp90 = payload.window_90d.total_impressions if payload.window_90d else 0
        print(f"  GSC: 28d impressions={imp28}  90d impressions={imp90}")

    # --- v2 weighted-semantic scorer (2026-12-12 owner directive) ---
    # Build ArticleContext from HTML body for Gemini-based topic/intent scoring.
    article_ctx = _build_article_context(handle, title, body)
    raw_cluster_candidates = _gather_cluster_candidates(payload)
    verdict = CS.score_candidates(
        raw_cluster_candidates, article_ctx,
        use_gemini=(not getattr(args, "no_gemini", False)),
    )
    prof.scorer_meta = {
        "semantic_source": verdict.semantic_source,
        "confidence": verdict.confidence,
        "confidence_reason": verdict.confidence_reason,
        "top_three": [
            {
                "query": s.candidate.representative,
                "total": s.total,
                "scores": asdict(s.scores),
                "intent_type": s.intent_type,
                "impressions": s.candidate.impressions,
                "clicks": s.candidate.clicks,
                "rationale": s.rationale,
            }
            for s in verdict.top_three
        ],
        "excluded_count": len(verdict.excluded),
    }

    # Write scorer verdict as markdown + JSON for owner review
    verdict_dir = REPO / "reports" / "keyword_density" / handle / f"candidate_scoring_{date.today().isoformat()}"
    verdict_dir.mkdir(parents=True, exist_ok=True)
    (verdict_dir / "candidate_scoring.md").write_text(CS.verdict_to_markdown(verdict, handle))
    print(f"  Candidate scoring written to: {verdict_dir}/candidate_scoring.md")
    print(f"  Confidence: {verdict.confidence}  (semantic source: {verdict.semantic_source})")

    # Candidates only fill profile if empty / --overwrite AND profile not frozen
    if (args.overwrite or not prof.primary) and not prof.frozen:
        if verdict.top_three:
            top = verdict.top_three[0]
            prof.primary = P.KeywordEntry(
                keyword=top.candidate.representative,
                variants=[v for v in top.candidate.variants if v != top.candidate.representative][:6],
                priority="primary",
                gsc_impressions_90d=top.candidate.impressions,
                gsc_clicks_90d=top.candidate.clicks,
            )
            print(f"  Primary candidate (v2 scorer, {verdict.confidence}): "
                  f"{prof.primary.keyword} — total score {top.total}")
            if verdict.confidence != "HIGH":
                print(f"  NOTE: {verdict.confidence} confidence — owner review recommended before --freeze")
        else:
            # Provisional fall-back: derive from title
            derived = title.strip().strip(".")
            prof.primary = P.KeywordEntry(
                keyword=derived, variants=[], priority="primary",
            )
            print(f"  Primary (provisional from title; no scored candidates): {derived}")

    # Keep legacy candidates object alive for secondary/commercial fill below
    candidates = G.propose_candidates(payload, article_title=title)
    if (args.overwrite or not prof.primary) and not prof.frozen:
        pass  # primary handled above; secondary/commercial below

        prof.secondary = [
            P.KeywordEntry(
                keyword=s["representative"],
                variants=[v for v in s["variants"] if v != s["representative"]][:6],
                priority="secondary",
                gsc_impressions_90d=s["impressions"],
                gsc_clicks_90d=s["clicks"],
            )
            for s in candidates.secondary[:5]
        ]
        prof.commercial = [
            P.KeywordEntry(
                keyword=c["representative"],
                variants=[v for v in c["variants"] if v != c["representative"]][:6],
                priority="commercial",
                gsc_impressions_90d=c["impressions"],
                gsc_clicks_90d=c["clicks"],
            )
            for c in candidates.commercial[:4]
        ]
        if candidates.ambiguous:
            if "GSC ambiguous queries (not picked as primary): " \
                    + ", ".join(a["query"] for a in candidates.ambiguous[:10]) \
                    not in prof.notes:
                prof.notes.append(
                    f"GSC ambiguous queries (not picked as primary): "
                    + ", ".join(a["query"] for a in candidates.ambiguous[:10]),
                )

    # Measure baseline
    families = _profile_to_families(prof)
    if not families:
        print("  ERROR: no families available — skipping baseline measurement.", file=sys.stderr)
    else:
        print(f"  Measuring baseline on {len(families)} families...")
        measurement = C.measure(handle, body, title, families, meta_md_path=meta_md)
        prof.baseline = R.build_baseline(measurement, src)
        print(f"  Editorial word count: {measurement.editorial_word_count}")
        for fc in measurement.families:
            print(f"    - [{fc.priority}] {fc.label}: {fc.occurrences} hits "
                  f"({fc.density_pct}% density)")

    if args.freeze:
        prof.frozen = True
        print(f"  Profile FROZEN at version {prof.profile_version}.")
    else:
        prof.frozen = existing.frozen if existing else False

    path = P.save(prof)
    print(f"  Wrote profile: {path.relative_to(REPO)}")
    return 0


# ---------------------------------------------------------------------------
#  Mode: audit
# ---------------------------------------------------------------------------
def mode_audit(args) -> int:
    handle = args.handle
    prof = P.load(handle)
    if prof is None:
        print(f"ERROR: no profile for {handle}. Run `discover` first.", file=sys.stderr)
        return 2
    body, src, meta_md, title = _load_html(args, handle)
    families = _profile_to_families(prof)
    if not families:
        print(f"ERROR: profile for {handle} has no keywords.", file=sys.stderr)
        return 2
    measurement = C.measure(handle, body, title, families, meta_md_path=meta_md)

    label_tag = getattr(args, "baseline_label", None) or "audit"
    audit_subdir = f"audit_{date.today().isoformat()}" + (f"_{label_tag}" if label_tag != "audit" else "")
    out_dir = REPO / "reports" / "keyword_density" / handle / audit_subdir
    paths = R.audit_report(prof, measurement, out_dir, label=label_tag)
    print(f"Audit written to: {paths['md'].relative_to(REPO)}")
    print(f"              JSON: {paths['json'].relative_to(REPO)}")

    # --baseline-label: persist this measurement onto the profile as an additional baseline
    if getattr(args, "baseline_label", None):
        import hashlib
        from datetime import datetime, timezone
        primary = next((f for f in measurement.families if f.priority == "primary"), None)
        bl = P.BaselineBlock(
            snapshot_sha256=hashlib.sha256(body.encode("utf-8")).hexdigest(),
            snapshot_path=str(src.relative_to(REPO)) if src else f"live:{handle}",
            editorial_word_count=measurement.editorial_word_count,
            primary_density_pct=round(primary.density_pct, 4) if primary else None,
            primary_occurrences=primary.occurrences if primary else 0,
            placements=(_placement_dict(primary) if primary else {}),
            captured_at_utc=datetime.now(timezone.utc).isoformat(),
            label=label_tag,
        )
        # Dedupe by label — replace existing baseline with same label
        prof.additional_baselines = [b for b in prof.additional_baselines if (b.label or "") != label_tag]
        prof.additional_baselines.append(bl)
        P.save(prof)
        print(f"  Persisted as additional_baseline on profile: label={label_tag} sha={bl.snapshot_sha256[:12]}...")

    print("")
    print(paths["md"].read_text())
    return 0


def _placement_dict(fam) -> dict:
    """Convert a measured keyword family's placement attrs into a flat dict for the profile baseline."""
    try:
        return {
            "in_h1": bool(getattr(fam, "in_h1", False)),
            "in_tldr": bool(getattr(fam, "in_tldr", False)),
            "in_first_100w": bool(getattr(fam, "in_first_100w", False)),
            "in_meta_title": bool(getattr(fam, "in_meta_title", False)),
            "in_meta_description": bool(getattr(fam, "in_meta_description", False)),
            "h2_hits": int(getattr(fam, "h2_hits", 0)),
            "h3_hits": int(getattr(fam, "h3_hits", 0)),
        }
    except Exception:
        return {}


# ---------------------------------------------------------------------------
#  Mode: compare
# ---------------------------------------------------------------------------
def mode_compare(args) -> int:
    handle = args.handle
    prof = P.load(handle)
    if prof is None:
        print(f"ERROR: no profile for {handle}. Run `discover --freeze` first.", file=sys.stderr)
        return 2
    if not prof.frozen and not args.allow_unfrozen:
        print(f"ERROR: profile is not frozen. Run `discover --freeze` first, or pass --allow-unfrozen.", file=sys.stderr)
        return 2

    before_body = Path(args.before).read_text()
    after_body = Path(args.after).read_text()
    before_meta = _adjacent_meta(Path(args.before))
    after_meta = _adjacent_meta(Path(args.after))
    before_title = _guess_title(before_body) or handle.replace("-", " ").title()
    after_title = _guess_title(after_body) or before_title

    families = _profile_to_families(prof)
    before_m = C.measure(handle, before_body, before_title, families, meta_md_path=before_meta)
    after_m = C.measure(handle, after_body, after_title, families, meta_md_path=after_meta)

    out_dir = REPO / "reports" / "keyword_density" / handle / f"compare_{date.today().isoformat()}"
    result = R.compare_report(prof, before_m, after_m, out_dir)
    print(f"Comparison written to: {result['md'].relative_to(REPO)}")
    print("")
    print(result["md"].read_text())
    if result["hard_flags"]:
        return 1       # non-zero exit for publish gates
    return 0


def _adjacent_meta(p: Path) -> Path | None:
    cand = p.with_suffix(".meta.md")
    if cand.exists():
        return cand
    for sib in p.parent.glob(f"*-{p.stem.split('-')[-1]}.meta.md"):
        return sib
    return None


# ---------------------------------------------------------------------------
#  Mode: bulk
# ---------------------------------------------------------------------------
def mode_bulk(args) -> int:
    paths = P.list_profiles()
    if not paths:
        print("No profiles found.")
        return 0
    bulk_dir = REPO / "reports" / "keyword_density" / f"bulk_{date.today().isoformat()}"
    bulk_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    for p in paths:
        handle = p.stem
        prof = P.load(handle)
        if prof is None:
            continue
        try:
            body, src, meta_md, title = _load_html(args, handle)
        except Exception as e:
            print(f"  SKIP {handle}: {e}")
            continue
        families = _profile_to_families(prof)
        if not families:
            continue
        m = C.measure(handle, body, title, families, meta_md_path=meta_md)
        primary = next((f for f in m.families if f.priority == "primary"), None)
        rows.append({
            "handle": handle,
            "editorial_word_count": m.editorial_word_count,
            "primary_label": primary.label if primary else None,
            "primary_count": primary.occurrences if primary else 0,
            "primary_density_pct": primary.density_pct if primary else 0.0,
        })
        print(f"  {handle}: primary={primary.label if primary else '-'} "
              f"count={primary.occurrences if primary else 0}")
    (bulk_dir / "bulk_summary.json").write_text(json.dumps(rows, indent=2))
    print(f"Wrote {bulk_dir / 'bulk_summary.json'}")
    return 0


# ---------------------------------------------------------------------------
#  CLI
# ---------------------------------------------------------------------------
def main() -> int:
    p = argparse.ArgumentParser(prog="density_audit")
    sub = p.add_subparsers(dest="mode", required=True)

    d = sub.add_parser("discover", help="Generate/refresh a per-blog keyword profile")
    d.add_argument("--handle", required=True)
    d.add_argument("--html", help="Path to local article HTML (else searched in blog/ or fetched from Shopify)")
    d.add_argument("--live", action="store_true",
                   help="Force fetch body_html from live Shopify Admin API (bypasses local repo)")
    d.add_argument("--freeze", action="store_true", help="Mark profile frozen after this run")
    d.add_argument("--overwrite", action="store_true",
                   help="Regenerate keywords from GSC even if profile exists")
    d.add_argument("--no-gemini", action="store_true",
                   help="Disable the Gemini semantic scorer; use heuristic fallback only")
    d.set_defaults(func=mode_discover)

    a = sub.add_parser("audit", help="Measure current article against its profile")
    a.add_argument("--handle", required=True)
    a.add_argument("--html", help="Path to local article HTML (else searched)")
    a.add_argument("--live", action="store_true",
                   help="Force fetch body_html from live Shopify Admin API (bypasses local repo)")
    a.add_argument("--baseline-label", help="If set, persist this audit's measurements as an additional baseline on the profile with the given label (e.g. 'pre-exp024' or 'post-exp024-live')")
    a.set_defaults(func=mode_audit)

    c = sub.add_parser("compare", help="Before/after preservation comparison")
    c.add_argument("--handle", required=True)
    c.add_argument("--before", required=True, help="Path to BEFORE article HTML")
    c.add_argument("--after", required=True, help="Path to AFTER article HTML")
    c.add_argument("--allow-unfrozen", action="store_true",
                   help="Permit comparison without a frozen profile (prints a warning)")
    c.set_defaults(func=mode_compare)

    b = sub.add_parser("bulk", help="Run audit across every profile")
    b.add_argument("--html", default=None)       # unused, present for uniform signature
    b.set_defaults(func=mode_bulk)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
