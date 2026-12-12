#!/usr/bin/env python3
"""Purchase-intent blog audit script — v2 (2026-12-11).

Three modes:
    audit                  Read-only; report findings. Never modifies files.
    revise --scope "..."   Prepare changes within the stated scope. (not yet implemented)
    publish                Push + snapshot + register + commit. (not yet implemented)

Two-section output:
    SECTION A — Technical and editorial compliance
    SECTION B — Purchase conversion effectiveness

Status + priority + purpose per finding:
    PASS / NEEDS_REVISION / NEEDS_REVIEW / NOT_APPLICABLE / EVIDENCE_MISSING
    P0 / P1 / P2 (priority)
    purpose: safety | seo | ai_visibility | user_experience | conversion | compliance

Usage:
    python3 audit-script.py audit <handle-or-article-id>
    python3 audit-script.py audit --html path/to/draft.html
    python3 audit-script.py audit --output <path> <handle>

Changes vs v1 (pre-v2 backup at audit-script.py.pre-v2.bak):
  - fetch_all_handles() now paginates fully via Link header; no more 250 cap
  - resolve_article() paginates similarly
  - Internal-link check distinguishes 200 / 301 / 404 / unreachable (via HEAD requests)
  - Table-cell wrap check recognizes scoped <style> with .ws-table-wrap rules
  - Primary-source count deduplicates by host (not raw occurrences)
  - Removed the "preamble <em> disclosure before TL;DR" requirement — TL;DR may come
    directly after the H1 title
  - ADDED: lengthy generic editorial-disclaimer paragraph is now FLAGGED (not required)
  - ADDED: Section B conversion checks (visitor intent, product relevance, buy-box
    quality + placement, purchase journey)
  - Each finding carries priority + purpose metadata
  - Report splits findings into Section A and Section B
  - Conversion baseline template dumped in the report tail

Requires: scripts/blog-image-swap/blog_image_swap.py (for Shopify auth, when
          fetching live articles)
"""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path
from typing import Optional

# Centralized product-spec reference (lazy-loaded; audit script continues to
# work even if PyYAML isn't installed — the spec-consistency check simply
# becomes a no-op).
_PRODUCT_SPECS_CACHE: Optional[dict] = None
_PRODUCT_SPECS_PATH = Path(__file__).resolve().parents[1] / '_shared' / 'product_spec_references.yaml'


def load_product_specs() -> dict:
    """Return the centralized product-spec reference dict, or {} if unavailable."""
    global _PRODUCT_SPECS_CACHE
    if _PRODUCT_SPECS_CACHE is not None:
        return _PRODUCT_SPECS_CACHE
    if not _PRODUCT_SPECS_PATH.exists():
        _PRODUCT_SPECS_CACHE = {}
        return _PRODUCT_SPECS_CACHE
    try:
        import yaml  # noqa
        _PRODUCT_SPECS_CACHE = yaml.safe_load(_PRODUCT_SPECS_PATH.read_text()) or {}
    except ImportError:
        # Minimal YAML-ish parser for the handful of fields we need.
        # Supports the structure used in product_spec_references.yaml:
        # products: { handle: { range_estimate: { low_mph, high_mph } } }
        text = _PRODUCT_SPECS_PATH.read_text()
        _PRODUCT_SPECS_CACHE = {'products': {}}
        current_handle = None
        in_range = False
        for line in text.splitlines():
            if re.match(r'^  ([a-z0-9-]+):\s*$', line):
                current_handle = re.match(r'^  ([a-z0-9-]+):\s*$', line).group(1)
                _PRODUCT_SPECS_CACHE['products'][current_handle] = {'range_estimate': {}}
                in_range = False
            elif current_handle and re.match(r'^    range_estimate:', line):
                in_range = True
            elif current_handle and re.match(r'^    [a-z_]+:', line):
                in_range = False
            elif current_handle and in_range:
                m = re.match(r'^      (low_mph|high_mph):\s*(\d+)', line)
                if m:
                    _PRODUCT_SPECS_CACHE['products'][current_handle]['range_estimate'][m.group(1)] = int(m.group(2))
    return _PRODUCT_SPECS_CACHE

# =========================================================================
#   Status / priority / purpose constants
# =========================================================================
PASS = 'PASS'
NEEDS_REVISION = 'NEEDS_REVISION'
NEEDS_REVIEW = 'NEEDS_REVIEW'        # was UNDETERMINED in v1; keeps editorial/relevance flags distinct from objective failures
EVIDENCE_MISSING = 'EVIDENCE_MISSING'
NOT_APPLICABLE = 'NOT_APPLICABLE'

# Back-compat alias — pre-v2 callers used UNDETERMINED
UNDETERMINED = NEEDS_REVIEW

P0 = 'P0'  # ship-blocker: safety, legally required, broken links, missing schema
P1 = 'P1'  # fix in same pass: structural compliance, mobile readability
P2 = 'P2'  # nice-to-have: polish, soft structural gaps

PURPOSE_SAFETY = 'safety'
PURPOSE_SEO = 'seo'
PURPOSE_AI = 'ai_visibility'
PURPOSE_UX = 'user_experience'
PURPOSE_CONVERSION = 'conversion'
PURPOSE_COMPLIANCE = 'compliance'

# =========================================================================
#   Shopify helpers (pagination-aware)
# =========================================================================
PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / 'scripts' / 'blog-image-swap'))


def shopify_client():
    """Lazy-load Shopify auth; only when needed."""
    import requests
    from blog_image_swap import load_env, get_config
    load_env()
    store, token = get_config()
    return store, token, {"X-Shopify-Access-Token": token}, requests


def _paginate_rest(requests_mod, url: str, headers: dict, fields: str, limit: int = 250):
    """Full REST pagination via Link header. Returns combined list.

    Fixes the pre-v2 bug where only the first 250 handles were fetched,
    which caused false-positive 'broken link' findings on articles linking
    to any handle beyond the first page.
    """
    out = []
    params = {'limit': limit, 'fields': fields}
    next_url = url
    seen_pages = 0
    while next_url and seen_pages < 50:  # safety cap
        r = requests_mod.get(next_url, headers=headers,
                             params=params if seen_pages == 0 else None,
                             timeout=30)
        if r.status_code != 200:
            break
        key = 'articles' if 'articles' in next_url else 'products'
        out.extend(r.json().get(key, []))
        # Shopify's cursor pagination exposes the next page via Link header
        link = r.headers.get('Link') or r.headers.get('link') or ''
        m = re.search(r'<([^>]+)>;\s*rel="next"', link)
        next_url = m.group(1) if m else None
        seen_pages += 1
    return out


def resolve_article(ident: str):
    """Return (title, handle, article_id, body_html, updated_at) or raise.

    v2: paginates the handle lookup so articles beyond page 1 resolve correctly.
    """
    store, token, headers, requests_mod = shopify_client()
    if ident.isdigit():
        r = requests_mod.get(f"https://{store}/admin/api/2024-10/articles/{ident}.json",
                             headers=headers, timeout=30)
        a = r.json().get('article')
    else:
        articles = _paginate_rest(
            requests_mod,
            f"https://{store}/admin/api/2024-10/articles.json",
            headers,
            'id,handle,title,updated_at,body_html',
        )
        a = next((x for x in articles if x['handle'] == ident), None)
    if not a:
        raise SystemExit(f"Article not found: {ident}")
    return a['title'], a['handle'], str(a['id']), a['body_html'], a['updated_at']


def fetch_all_handles():
    """Return set of all live /blogs/guides/ + /products/ handles for link checks.

    v2: paginates fully — fixes the 250-article cap false positives.
    """
    store, token, headers, requests_mod = shopify_client()
    out = set()
    for which in ('articles', 'products'):
        items = _paginate_rest(
            requests_mod,
            f"https://{store}/admin/api/2024-10/{which}.json",
            headers,
            'handle',
        )
        out.update(x['handle'] for x in items)
    return out


# =========================================================================
#   URL health check — distinguishes 200/301/404/unreachable
# =========================================================================
def classify_link_status(url: str, handle_set: Optional[set] = None) -> str:
    """Return one of: 'ok' | 'redirect' | 'broken' | 'unreachable'.

    Prefers the Admin handle set for a fast O(1) check; falls back to a
    live HEAD request when the handle isn't in the known set (e.g.,
    the article references a non-guides blog post or an off-site link
    we still want to classify).
    """
    path = url.split('?')[0]
    if path.startswith('/blogs/guides/') or path.startswith('/products/'):
        handle = path.rsplit('/', 1)[-1]
        if handle_set is not None and handle in handle_set:
            return 'ok'
    # Fall through to HEAD request
    try:
        import urllib.request
        req_url = url if url.startswith('http') else f"https://www.wenstormcharge.com{url}"
        req = urllib.request.Request(req_url, method='HEAD',
                                     headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=10)
        code = resp.getcode()
        if code == 200:
            return 'ok'
        if 300 <= code < 400:
            return 'redirect'
        return 'broken'
    except Exception:
        return 'unreachable'


# =========================================================================
#   Finding data class with priority + purpose
# =========================================================================
class Finding:
    def __init__(self, rule: str, label: str, status: str,
                 evidence: str = '', remedy: str = '',
                 priority: str = P1, purpose: str = PURPOSE_COMPLIANCE):
        self.rule = rule
        self.label = label
        self.status = status
        self.evidence = evidence
        self.remedy = remedy
        self.priority = priority
        self.purpose = purpose

    def to_row(self) -> str:
        icon = {
            PASS: '✓', NEEDS_REVISION: '✗', EVIDENCE_MISSING: '?',
            NEEDS_REVIEW: '~', NOT_APPLICABLE: '—',
        }.get(self.status, '?')
        # Keep evidence/remedy readable at glance
        ev = self.evidence[:90].replace('\n', ' ')
        rm = self.remedy[:120].replace('\n', ' ')
        return (f"| {self.rule} | {self.label} | {icon} {self.status} | "
                f"{self.priority} | {self.purpose} | {ev} | {rm} |")


# =========================================================================
#   SECTION A — Technical and editorial compliance
# =========================================================================
def audit_section_a(body: str, title: str, all_handles: Optional[set] = None) -> list[Finding]:
    """Deterministic technical + editorial compliance checks."""
    f: list[Finding] = []

    # ------------------------------------------------------------
    # Rule 2 — Primary question clarity (TL;DR structure)
    # ------------------------------------------------------------
    # Strip optional preamble that doesn't count as "first content":
    # <style>...</style> blocks, and brief italic notices (NOT lengthy
    # editorial disclaimers — those are now FLAGGED separately below).
    stripped = re.sub(r'^(\s*<style[^>]*>.*?</style>\s*)+', '', body, flags=re.DOTALL)
    first_h2_match = re.search(r'<h2[^>]*>(.*?)</h2>', stripped, re.DOTALL)
    first_h2_text = (re.sub(r'<[^>]+>', '', first_h2_match.group(1)).strip()
                     if first_h2_match else '')
    first_h2_is_question = first_h2_text.rstrip().endswith('?')

    tldr_markers = ('TL;DR', 'Short answer', 'Quick answer', 'In short', 'Bottom line')
    first_h2_is_tldr = any(m in first_h2_text for m in tldr_markers)

    # Also check: is TL;DR present ANYWHERE as an H2 (user may have placed
    # it after a legitimate scenario-specific safety notice)?
    tldr_anywhere = any(f"<h2>{m}" in body or re.search(rf"<h2[^>]*>{re.escape(m)}", body)
                        for m in tldr_markers)

    if first_h2_is_tldr:
        f.append(Finding(
            rule='Rule 2',
            label='TL;DR is the first H2',
            status=PASS,
            evidence=f'First H2: "{first_h2_text[:60]}"',
            priority=P1, purpose=PURPOSE_UX,
        ))
    elif tldr_anywhere:
        f.append(Finding(
            rule='Rule 2',
            label='TL;DR present but not first H2',
            status=NEEDS_REVIEW,
            evidence=f'First H2 is "{first_h2_text[:60]}"; TL;DR appears later. May be intentional if a safety notice precedes it.',
            remedy='If the preceding H2 is a scenario-specific safety notice, keep. If generic, move TL;DR to first H2.',
            priority=P2, purpose=PURPOSE_UX,
        ))
    else:
        f.append(Finding(
            rule='Rule 2',
            label='No TL;DR heading found',
            status=NEEDS_REVISION,
            evidence=f'First H2 is "{first_h2_text[:60]}"; no TL;DR / Short answer / Quick answer heading anywhere.',
            remedy='Add <h2>TL;DR</h2> with a direct answer (≤110 words). Do NOT use a question as the heading.',
            priority=P1, purpose=PURPOSE_UX,
        ))

    # Flag: is the TL;DR heading a question?
    if first_h2_is_tldr and first_h2_is_question:
        # Should not happen if first_h2_is_tldr is True — belt-and-suspenders
        pass
    # Tightened to [^<?]* so the regex cannot span past the closing </h2>
    # (otherwise an FAQ question mark on a later H3 would false-positive the
    # TL;DR check).
    tldr_heading_is_question_anywhere = bool(re.search(
        r'<h2[^>]*>\s*(?:TL;DR|Short answer|Quick answer)[^<?]*\?[^<]*</h2>',
        body, re.IGNORECASE,
    ))
    if tldr_heading_is_question_anywhere:
        f.append(Finding(
            rule='Rule 2',
            label='TL;DR heading contains a question mark',
            status=NEEDS_REVISION,
            evidence='TL;DR heading should assert the answer, not ask the question.',
            remedy='Reword the TL;DR heading to a statement. The body paragraph can address the question.',
            priority=P1, purpose=PURPOSE_UX,
        ))

    # ------------------------------------------------------------
    # NEW: Lengthy editorial disclaimer flag
    # ------------------------------------------------------------
    # Flag generic editorial boilerplate at the top of the article.
    # Scenario-specific safety notices are allowed; blanket "educational
    # content, not advice" / "has not been reviewed by a licensed electrician"
    # paragraphs break the direct-answer promise.
    opener = body[:1500].lower()
    boilerplate_signals = [
        'educational content, not',
        'not electrical or insurance advice',
        'not been reviewed by a licensed electrician',
        'not legal advice',
        'for informational purposes only',
    ]
    found_boilerplate = [s for s in boilerplate_signals if s in opener]
    if found_boilerplate:
        f.append(Finding(
            rule='Rule 2+',
            label='Lengthy editorial disclaimer at article top',
            status=NEEDS_REVISION,
            evidence=f'Boilerplate phrases detected in first 1500 chars: {found_boilerplate}',
            remedy='Remove generic editorial disclaimer. Replace with a concise scenario-specific safety notice placed below the TL;DR where it is relevant. Keep legally required disclosures intact.',
            priority=P1, purpose=PURPOSE_UX,
        ))
    else:
        f.append(Finding(
            rule='Rule 2+',
            label='No generic editorial disclaimer at top',
            status=PASS,
            evidence='No boilerplate "educational content, not advice" phrases in opener',
            priority=P2, purpose=PURPOSE_UX,
        ))

    # ------------------------------------------------------------
    # Rule 3a — TL;DR compact
    # ------------------------------------------------------------
    tldr_match = re.search(
        r'<h2[^>]*>(?:TL;DR|Short answer|Quick answer|In short|Bottom line)[^<]*</h2>\s*<p>(.*?)</p>',
        body, re.DOTALL,
    )
    tldr_text = re.sub(r'<[^>]+>', '', tldr_match.group(1)).strip() if tldr_match else ''
    tldr_words = len(tldr_text.split())
    if tldr_words == 0:
        f.append(Finding(
            rule='Rule 3a',
            label='TL;DR paragraph word count',
            status=NEEDS_REVIEW,
            evidence='No TL;DR <p> paragraph detected after a TL;DR heading',
            remedy='If there is a TL;DR, it should be followed by a <p> containing the direct answer.',
            priority=P2, purpose=PURPOSE_UX,
        ))
    elif tldr_words <= 110:
        f.append(Finding(
            rule='Rule 3a',
            label=f'TL;DR compact ({tldr_words} words)',
            status=PASS,
            evidence=f'{tldr_words} words in TL;DR paragraph',
            priority=P2, purpose=PURPOSE_UX,
        ))
    else:
        f.append(Finding(
            rule='Rule 3a',
            label=f'TL;DR too long ({tldr_words} words)',
            status=NEEDS_REVIEW,
            evidence=f'{tldr_words} words — soft cap is 110',
            remedy='Trim to ~110 words; move secondary context to following sections.',
            priority=P2, purpose=PURPOSE_UX,
        ))

    # ------------------------------------------------------------
    # Rule 3b — Setup identification table
    # ------------------------------------------------------------
    has_decision_table = bool(re.search(r'<table', body))
    has_selector_hint = ('Solution Finder' in body or
                        'adapter finder' in body.lower() or
                        'situation describes you' in body.lower())
    f.append(Finding(
        rule='Rule 3b',
        label='Decision table or situation selector present',
        status=PASS if (has_decision_table or has_selector_hint) else NEEDS_REVIEW,
        evidence=('Table detected' if has_decision_table else 'No table — may be a focused explainer'),
        remedy='Add a compact situation table if the article has multiple decision scenarios. N/A for diagnostic explainers.',
        priority=P2, purpose=PURPOSE_UX,
    ))

    # ------------------------------------------------------------
    # Rule 3b-wrap — Every cell must support wrapping
    # v2: recognize scoped <style> blocks with .ws-table-wrap too
    # ------------------------------------------------------------
    cells = re.findall(r'<t[hd]\b[^>]*>', body)
    missing_wrap = [c for c in cells if 'overflow-wrap' not in c]
    scoped_wrap_css = bool(re.search(
        r'<style[^>]*>[^<]*\.ws-table-wrap[^{]*\{[^}]*overflow-wrap',
        body, re.DOTALL | re.IGNORECASE,
    ))
    # Also detect the pattern where a <div class="ws-table-wrap"> actually wraps the table
    has_wrapper_div = 'class="ws-table-wrap"' in body
    scoped_valid = scoped_wrap_css and has_wrapper_div

    if cells:
        if len(missing_wrap) == 0:
            f.append(Finding(
                rule='Rule 3b-wrap',
                label=f'Table cells have overflow-wrap inline ({len(cells)}/{len(cells)})',
                status=PASS,
                evidence=f'{len(cells)} cells all include overflow-wrap:break-word',
                priority=P1, purpose=PURPOSE_UX,
            ))
        elif scoped_valid:
            f.append(Finding(
                rule='Rule 3b-wrap',
                label=f'Table wrap via scoped CSS (ws-table-wrap style block)',
                status=PASS,
                evidence=f'{len(missing_wrap)}/{len(cells)} cells lack inline wrap but scoped .ws-table-wrap CSS covers them',
                priority=P1, purpose=PURPOSE_UX,
            ))
        else:
            f.append(Finding(
                rule='Rule 3b-wrap',
                label=f'Table cells missing overflow-wrap ({len(cells)-len(missing_wrap)}/{len(cells)})',
                status=NEEDS_REVISION,
                evidence=f'{len(missing_wrap)}/{len(cells)} cells have no overflow-wrap AND no scoped <style> rule covers them',
                remedy='Add overflow-wrap:break-word inline on each cell OR add a scoped <style> block with .ws-table-wrap rules + wrap tables in <div class="ws-table-wrap">.',
                priority=P1, purpose=PURPOSE_UX,
            ))

    # ------------------------------------------------------------
    # Rule 5b-schema — Buy-box marker usage
    # ------------------------------------------------------------
    marker_count = len(re.findall(r'<!--\s*ws-(?:buy|ad)-card:\s*[a-z0-9-]+\s*-->', body))
    buycard_marker_count = len(re.findall(r'<!--\s*ws-buy-card:\s*[a-z0-9-]+\s*-->', body))
    adcard_marker_count = len(re.findall(r'<!--\s*ws-ad-card:', body))
    inline_wsbuybox = body.count('class="ws-buybox"')
    legacy_flex = (body.count('display: flex; gap: 20px') +
                   body.count('display:flex;gap:20px'))
    legacy_ft_adcard = body.count('class="ft-adcard"')
    bad_patterns = inline_wsbuybox + legacy_flex + legacy_ft_adcard

    if adcard_marker_count > 0:
        f.append(Finding(
            rule='Rule 5b-schema',
            label=f'Deprecated <!-- ws-ad-card: --> marker present ({adcard_marker_count})',
            status=NEEDS_REVISION,
            evidence=f'{adcard_marker_count} ws-ad-card markers — deprecated since 2026-08-10',
            remedy='Replace EVERY ws-ad-card marker with <!-- ws-buy-card: PRODUCT-HANDLE --> for proper Product JSON-LD rendering.',
            priority=P0, purpose=PURPOSE_AI,
        ))
    elif bad_patterns > 0:
        f.append(Finding(
            rule='Rule 5b-schema',
            label=f'Hand-authored buy-box (no marker) — no Product JSON-LD',
            status=NEEDS_REVISION,
            evidence=f'{inline_wsbuybox} inline <div class="ws-buybox">, {legacy_flex} legacy flex-HTML, {legacy_ft_adcard} ft-adcard',
            remedy='Replace hand-authored buy-box blocks with <!-- ws-buy-card: PRODUCT-HANDLE --> markers.',
            priority=P0, purpose=PURPOSE_AI,
        ))
    elif buycard_marker_count > 0:
        f.append(Finding(
            rule='Rule 5b-schema',
            label=f'Buy-box uses ws-buy-card marker ({buycard_marker_count})',
            status=PASS,
            evidence=f'{buycard_marker_count} marker(s); theme renders Product JSON-LD on live page',
            priority=P1, purpose=PURPOSE_AI,
        ))
    else:
        f.append(Finding(
            rule='Rule 5b-schema',
            label='No buy-box in body',
            status=NOT_APPLICABLE,
            evidence='Article has no buy-box markup; no Product schema expected',
            priority=P2, purpose=PURPOSE_AI,
        ))

    # ------------------------------------------------------------
    # Rule 5c-spec — Product-spec consistency across references
    # (v2.1, 2026-12-12)
    # ------------------------------------------------------------
    # For each product that has a `range_estimate` entry in
    # .claude/skills/_shared/product_spec_references.yaml, scan the body
    # for mi/hr claims near a mention of that product and flag any claim
    # that drifts from the approved range WITHOUT a labelled exception
    # (vehicle-specific manufacturer citation, labelled calculation, or
    # explicit different-product-class attribution).
    specs = load_product_specs()
    products = specs.get('products', {}) if specs else {}
    drift_findings = []
    exception_flags = [
        # Vehicle-specific manufacturer citations
        'per Tesla', 'per Chevrolet', 'per Ford', 'per Hyundai', 'per Rivian',
        'per GMC', 'per Audi', 'per Volkswagen', 'per Honda', 'per Kia',
        "manufacturer documentation", "owner's manual", "owners manual",
        # Labelled calculations
        'calculated', 'calculation', 'calculating', 'calculator',
        'approximately', 'assumption', 'depending on', 'varies with',
        # Different charger-class attributions
        '40A ', '48A ', '80A ',
        '16A ', '24A ',                             # lower-amperage products
        '14-30', '10-30', '6-50', 'TT-30',          # non-14-50 adapter contexts
        'hardwired', 'Wall Connector', 'Charge Station Pro',
        'Mobile Connector', 'Gen 2', 'Gen 3',       # Tesla EVSE lineup
        'Emporia', 'ChargePoint', 'Grizzl-E',       # competitor products
    ]
    for handle, pdata in products.items():
        rng = (pdata or {}).get('range_estimate') or {}
        lo = rng.get('low_mph')
        hi = rng.get('high_mph')
        if not (lo and hi):
            continue
        # Signals that this product (OR a generic marketing claim overlapping
        # its scope) is referenced in this article. Loose matching catches
        # "Level 2 NEMA 14-50" generic claims per owner directive 2026-12-12:
        # "Flag conflicting general marketing claims across product pages,
        # FAQs, blogs, buy boxes, collection pages, landing pages and shared
        # theme components."
        product_signals = [handle, 'ws-buy-card: ' + handle]
        if 'level-2-portable-ev-charger-32a' in handle:
            product_signals += [
                '32A portable', '32A Level 2', 'Level 2 portable',
                'NEMA 14-50', '14-50',           # generic Level 2 context
                '32A',                           # amperage that defines the SKU
                'WenStorm Level 2',
            ]
        elif 'level-1-portable' in handle:
            product_signals += [
                'Level 1 portable', 'WenStorm Level 1',
                'NEMA 5-15', '5-15',             # generic Level 1 context
                '16A', '12A',                    # the two user-selectable modes
            ]
        # Find each mi/hr claim and check for a nearby product mention
        for m in re.finditer(r'(\d{1,3})\s*[-–~]\s*(\d{1,3})\s*(?:mi(?:les)?\s*(?:per|/)\s*(?:hour|hr)|mi/hr|mph)', body, re.I):
            claimed_lo, claimed_hi = int(m.group(1)), int(m.group(2))
            # Within-range: both endpoints fall inside [lo-3, hi+3] soft margin
            if (lo - 3) <= claimed_lo <= (hi + 3) and (lo - 3) <= claimed_hi <= (hi + 3):
                continue
            # Product-mention check uses 400-char window (claim may apply to
            # product mentioned in the preceding paragraph).
            start = max(0, m.start() - 400); end = min(len(body), m.end() + 400)
            window = body[start:end]
            window_lower = window.lower()
            product_mentioned = any(sig.lower() in window_lower for sig in product_signals)
            if not product_mentioned:
                continue
            # Exception-check uses a TIGHTER window — the same sentence /
            # same table cell / same list item as the claim. A Tesla mention
            # 300 chars away does NOT excuse a generic WenStorm-scope claim.
            # Walk backward and forward from the claim until we hit a
            # sentence terminator or close-tag that bounds the local clause.
            boundary_chars = '.!?'
            boundary_tags = ['</p>', '</li>', '</td>', '</th>', '<br', '<p>', '<li>', '<td>', '<th>']
            tight_start = m.start()
            while tight_start > 0 and body[tight_start - 1] not in boundary_chars:
                # Also stop at HTML block boundary
                lookback = body[max(0, tight_start - 10):tight_start]
                if any(tag in lookback for tag in boundary_tags):
                    break
                tight_start -= 1
            tight_end = m.end()
            while tight_end < len(body) and body[tight_end] not in boundary_chars:
                lookahead = body[tight_end:tight_end + 10]
                if any(tag in lookahead for tag in boundary_tags):
                    break
                tight_end += 1
            tight_window_lower = body[tight_start:tight_end + 1].lower()
            exception_present = any(exc.lower() in tight_window_lower for exc in exception_flags)
            if exception_present:
                continue
            drift_findings.append({
                'product': handle,
                'canonical_range': f'{lo}-{hi} mph',
                'claimed_range': f'{claimed_lo}-{claimed_hi} mph',
                'offset': m.start(),
                'excerpt': re.sub(r'<[^>]+>', ' ', window[300:500]).strip()[:160],
            })

    if drift_findings:
        for d in drift_findings[:5]:  # cap findings per audit run
            f.append(Finding(
                rule='Rule 5c-spec',
                label=f'Product-spec drift candidate: {d["claimed_range"]} ≠ canonical {d["canonical_range"]} near {d["product"][:40]}…',
                status=NEEDS_REVIEW,
                evidence=f'Article claim: "{d["claimed_range"]}" near this product. Canonical: "{d["canonical_range"]}". Excerpt: ...{d["excerpt"]}...',
                remedy=f'Review the claim in context. If it is a generic marketing claim about this product class, update to match the approved spec (see .claude/skills/_shared/product_spec_references.yaml for {d["product"]}). If it is a vehicle-specific or different-product-class claim with supporting context, add an explicit attribution so the audit stops flagging it.',
                priority=P1, purpose=PURPOSE_COMPLIANCE,
            ))
    elif products:
        f.append(Finding(
            rule='Rule 5c-spec',
            label='Product-spec consistency across references',
            status=PASS,
            evidence=f'No drift detected against {len(products)} referenced product(s) in product_spec_references.yaml',
            priority=P2, purpose=PURPOSE_COMPLIANCE,
        ))
    # else: no products loaded, check silently skipped

    # ------------------------------------------------------------
    # Rule 3c — Primary-source evidence (deduplicated by host)
    # ------------------------------------------------------------
    mfr_hosts = {
        'tesla.com', 'shop.tesla.com', 'energylibrary.tesla.com', 'digitalassets.tesla.com',
        'chevrolet.com', 'chevrolet.ca', 'media.chevrolet.com',
        'ford.com', 'hyundaiusa.com', 'hyundai.com', 'kia.com', 'rivian.com',
        'audi.com', 'vw.com', 'honda.com',
        'nhtsa.gov', 'static.nhtsa.gov',
        'nfpa.org',
        'afdc.energy.gov',
        'eia.gov',
        'irs.gov',
        'epa.gov',
        'saemobilus.sae.org', 'sae.org',
        'iec.ch', 'ul.com',
    }
    hrefs = re.findall(r'href="(https?://[^"]+)"', body)
    distinct_sources = set()
    for h in hrefs:
        m = re.match(r'https?://([^/]+)', h)
        if m:
            host = m.group(1).lower().lstrip('www.')
            # Match any suffix (e.g. sub.tesla.com matches tesla.com)
            for mh in mfr_hosts:
                if host == mh or host.endswith('.' + mh):
                    distinct_sources.add(mh)
                    break
    distinct_count = len(distinct_sources)
    if distinct_count >= 2:
        f.append(Finding(
            rule='Rule 3c',
            label=f'Primary-source hyperlinks (distinct hosts: {distinct_count})',
            status=PASS,
            evidence=f'Distinct primary-source hosts: {sorted(distinct_sources)[:5]}',
            priority=P1, purpose=PURPOSE_COMPLIANCE,
        ))
    elif distinct_count == 1:
        f.append(Finding(
            rule='Rule 3c',
            label='Only one distinct primary-source host',
            status=NEEDS_REVIEW,
            evidence=f'Distinct hosts: {sorted(distinct_sources)}',
            remedy='Add at least one additional primary-source hyperlink (NFPA, DOE, NHTSA, SAE, IRS, or manufacturer docs) for key technical claims.',
            priority=P2, purpose=PURPOSE_COMPLIANCE,
        ))
    else:
        # Check for in-text citations without hyperlinks (NEC, OEM references)
        prose_citations = len(re.findall(r'\b(NEC|NFPA|SAE J\d|UL \d|DOE|AFDC|NHTSA|IRS)\b', body))
        if prose_citations >= 2:
            f.append(Finding(
                rule='Rule 3c',
                label=f'Prose citations present but no primary-source hyperlinks',
                status=NEEDS_REVIEW,
                evidence=f'{prose_citations} prose citations (NEC/SAE/UL/DOE/NHTSA) detected, zero hyperlinks',
                remedy='Hyperlink at least two of these prose citations to the primary source.',
                priority=P1, purpose=PURPOSE_COMPLIANCE,
            ))
        else:
            f.append(Finding(
                rule='Rule 3c',
                label='No primary-source hyperlinks',
                status=NEEDS_REVIEW,
                evidence='Zero hyperlinks to recognized primary-source hosts',
                remedy='Add primary-source hyperlinks (manufacturer docs, NFPA, DOE, NHTSA, SAE, IRS) for technical claims.',
                priority=P1, purpose=PURPOSE_COMPLIANCE,
            ))

    # Charging-rate estimate attribution
    bare_rate_patterns = re.findall(r'\b\d+\s*(?:mi(?:les)?\s*(?:per|/)\s*(?:hour|hr)|mi/hr)\b', body, re.I)
    attributed_estimates = re.findall(
        r'(?:per Tesla|per Chevrolet|per Ford|per Hyundai|per Rivian|per\s+(?:[A-Z][a-z]+\s+)*(?:owner\'s|owners)\s+manual|per manufacturer|approximately|estimated|about)',
        body, re.I,
    )
    estimates_ok = len(bare_rate_patterns) == 0 or len(attributed_estimates) >= len(bare_rate_patterns) // 2
    f.append(Finding(
        rule='Rule 3c',
        label='Charging-rate estimates have attribution',
        status=PASS if estimates_ok else NEEDS_REVISION,
        evidence=f'{len(bare_rate_patterns)} rate claims, {len(attributed_estimates)} attributions',
        remedy='Prefix bare rate claims with "per [brand]" or "approximately".',
        priority=P1, purpose=PURPOSE_COMPLIANCE,
    ))

    # Invented-example anti-patterns
    invented = [p for p in ['one owner reports', 'customers tell us', 'our testing shows', 'owners in our community']
                if p in body.lower()]
    f.append(Finding(
        rule='Rule 3c',
        label='No invented owner examples / fake-testing claims',
        status=PASS if not invented else NEEDS_REVISION,
        evidence=f'Found: {invented}' if invented else 'None detected',
        remedy='Remove or attribute to a specific public source with URL + date.' if invented else '',
        priority=P0 if invented else P2,
        purpose=PURPOSE_COMPLIANCE,
    ))

    # ------------------------------------------------------------
    # Rule 3d — Unsuitable-cases coverage
    # ------------------------------------------------------------
    unsuitable_phrases = [
        'is NOT the right fix', 'NOT the right fix', 'not the right fix',
        'When this is not the right', 'Alternatives when',
        'If none of', 'not suitable', 'unsuitable',
        'when DIY', 'when to call', 'When to stop',
    ]
    unsuitable_present = any(x in body for x in unsuitable_phrases)
    f.append(Finding(
        rule='Rule 3d',
        label='Unsuitable-cases or when-not-to section present',
        status=PASS if unsuitable_present else NEEDS_REVIEW,
        evidence='Section header or phrase found' if unsuitable_present else 'Not detected — may be N/A for pure explainers',
        remedy='Add a section covering meaningful limitations relevant to the primary question (only if applicable).',
        priority=P2, purpose=PURPOSE_UX,
    ))

    # ------------------------------------------------------------
    # Rule 3e — Outcome paths + no-push language
    # ------------------------------------------------------------
    outcome_paths = {
        'product-link': '/products/' in body,
        'keep-using-existing': any(x in body for x in ['Keep using', 'keep using', 'no replacement needed', 'continue using', 'keep what you have']),
        'manufacturer-support': any(x in body.lower() for x in ['tesla support', 'manufacturer support', 'contact the manufacturer', 'evse manufacturer']),
        'licensed-electrician': 'licensed electrician' in body.lower() or 'qualified electrician' in body.lower(),
        'alternative-guide-link': body.count('/blogs/guides/') >= 2,
    }
    paths_present = [k for k, v in outcome_paths.items() if v]
    f.append(Finding(
        rule='Rule 3e',
        label=f'Outcome paths referenced ({len(paths_present)}/5 common paths)',
        status=NEEDS_REVIEW if len(paths_present) < 2 else PASS,
        evidence=f'Present: {paths_present}',
        remedy='Cover outcome paths that genuinely apply to this article (not all 5 are needed).',
        priority=P2, purpose=PURPOSE_UX,
    ))

    pushy = [p for p in ['every owner needs', 'everyone should buy', 'you need to upgrade', 'you must buy']
             if p in body.lower()]
    f.append(Finding(
        rule='Rule 3e',
        label='No pushy purchase language',
        status=PASS if not pushy else NEEDS_REVISION,
        evidence=f'Found: {pushy}' if pushy else 'None detected',
        remedy='Soften to "may be useful if..." or "consider... if..."' if pushy else '',
        priority=P1 if pushy else P2,
        purpose=PURPOSE_UX,
    ))

    # ------------------------------------------------------------
    # Factual quality anti-patterns
    # ------------------------------------------------------------
    anti_patterns = [
        ('No "any household outlet" blanket claim',
         'any standard household outlet' not in body.lower() and 'any household outlet' not in body.lower(),
         'Qualify: "dedicated-circuit NEMA 5-15 (shared circuits may not be suitable)"',
         P1, PURPOSE_SAFETY),
        ('No "no landlord conversation" sweeping claim',
         'no landlord conversation' not in body.lower(),
         'Scope to renters-may-still-need-permission for shared outlets',
         P1, PURPOSE_COMPLIANCE),
        ('No "fully recharge regardless of starting state" promise',
         'regardless of starting state' not in body.lower(),
         'Qualify: "depleted-to-full takes ~N hours per [brand]; shorter windows may not complete it"',
         P1, PURPOSE_COMPLIANCE),
        ('No reversed NEC 125% rule',
         not re.search(r'1\.25.{0,30}circuit\s+rating', body, re.I),
         'Rewrite: "branch circuit sized at ≥125% of continuous current"',
         P0, PURPOSE_SAFETY),
        ('No "below 3% is safe" voltage-drop framing',
         'below 3% is safe' not in body.lower(),
         'Reframe: voltage-drop threshold is performance, not safety or permission',
         P1, PURPOSE_SAFETY),
        ('No "16A/24A/32A dial" false L2-portable claim',
         not (re.search(r'(?:16|24)A[/|,\s]+(?:16|24|32)A[/|,\s]+(?:24|32)A\s*dial', body) and
              not re.search(r'(?:not|NOT|Not|Fixed)\s+(?:a\s+|an\s+)?(?:16|24)A[/|,\s]+(?:16|24|32)A[/|,\s]+(?:24|32)A\s*dial', body)),
         'WenStorm L2 portable is FIXED 32A per product page',
         P0, PURPOSE_COMPLIANCE),
        ('No unverified L1 "automatic current reduction" claim',
         not re.search(r'(?:auto|automatic)[^.]{0,40}(?:derat|reduc)', body, re.I),
         'L1 auto-derate claim is load-bearing per project_wenstorm_l1_charger_facts memory',
         P1, PURPOSE_COMPLIANCE),
    ]
    for label, condition, remedy, prio, purpose in anti_patterns:
        f.append(Finding(
            rule='Factual quality',
            label=label,
            status=PASS if condition else NEEDS_REVISION,
            evidence='Anti-pattern not detected' if condition else 'Anti-pattern present',
            remedy=remedy if not condition else '',
            priority=prio, purpose=purpose,
        ))

    # ------------------------------------------------------------
    # Visual quality
    # ------------------------------------------------------------
    imgs = re.findall(r'<img[^>]*>', body)
    if imgs:
        imgs_with_alt = sum(1 for i in imgs if re.search(r'\balt=', i))
        f.append(Finding(
            rule='Visual',
            label=f'Alt text on every image ({imgs_with_alt}/{len(imgs)})',
            status=PASS if imgs_with_alt == len(imgs) else NEEDS_REVISION,
            evidence=f'{imgs_with_alt}/{len(imgs)} images have alt attribute',
            remedy='Add alt text to every image' if imgs_with_alt < len(imgs) else '',
            priority=P1, purpose=PURPOSE_UX,
        ))
    else:
        f.append(Finding(
            rule='Visual',
            label='Article has no images',
            status=NOT_APPLICABLE,
            evidence='No <img> tags found',
            priority=P2, purpose=PURPOSE_UX,
        ))

    # ------------------------------------------------------------
    # Rule 5 — UTM + link resolution
    # ------------------------------------------------------------
    utm_on_ctas = re.findall(r'href="/products/[^"]*utm_source=', body)
    product_ctas = re.findall(r'href="/products/[^"]+"', body)
    f.append(Finding(
        rule='Rule 5',
        label=f'UTM parameters on product CTAs ({len(utm_on_ctas)}/{len(product_ctas)})',
        status=PASS if (len(product_ctas) == 0 or len(utm_on_ctas) == len(product_ctas)) else NEEDS_REVIEW,
        evidence=f'{len(utm_on_ctas)}/{len(product_ctas)} CTAs have UTM. Note: ws-buy-card markers get UTM at render time (snippet injects).',
        remedy='Only applies to hand-authored CTAs. Marker-rendered CTAs are UTM-injected by the Liquid snippet.',
        priority=P2, purpose=PURPOSE_CONVERSION,
    ))

    # Internal-link resolution (v2: distinguish ok/redirect/broken/unreachable)
    if all_handles is not None:
        internal_links = sorted(set(re.findall(r'href="(/(?:blogs/guides|products)/[^"]+)"', body)))
        results = {'ok': [], 'redirect': [], 'broken': [], 'unreachable': []}
        for link in internal_links:
            status = classify_link_status(link, handle_set=all_handles)
            # If handle is in known set, we already called it ok inside classify_link_status.
            # But we don't want to fire thousands of HEAD requests for giant articles —
            # only verify non-handle-set paths via HEAD.
            results.setdefault(status, []).append(link)

        broken_strict = results['broken']
        redirects = results['redirect']
        unreachable = results['unreachable']

        if broken_strict:
            f.append(Finding(
                rule='Rule 5',
                label=f'Broken internal links ({len(broken_strict)})',
                status=NEEDS_REVISION,
                evidence=f'Confirmed 404: {broken_strict[:3]}',
                remedy='Remove or update the broken hrefs.',
                priority=P0, purpose=PURPOSE_UX,
            ))
        if redirects:
            f.append(Finding(
                rule='Rule 5',
                label=f'Internal links that redirect ({len(redirects)})',
                status=NEEDS_REVIEW,
                evidence=f'HTTP 3xx: {redirects[:3]}',
                remedy='Update to the canonical URL to skip the redirect hop.',
                priority=P2, purpose=PURPOSE_SEO,
            ))
        if unreachable:
            f.append(Finding(
                rule='Rule 5',
                label=f'Internal links temporarily unreachable ({len(unreachable)})',
                status=NEEDS_REVIEW,
                evidence=f'Unreachable at audit time: {unreachable[:3]}',
                remedy='Re-check later. Not necessarily broken.',
                priority=P2, purpose=PURPOSE_UX,
            ))
        if not (broken_strict or redirects or unreachable):
            f.append(Finding(
                rule='Rule 5',
                label=f'All {len(internal_links)} internal links resolve (HTTP 200)',
                status=PASS,
                evidence=f'{len(internal_links)} links checked, all OK',
                priority=P1, purpose=PURPOSE_UX,
            ))

    return f


# =========================================================================
#   SECTION B — Purchase conversion effectiveness
# =========================================================================
def audit_section_b(body: str, title: str) -> list[Finding]:
    """Conversion-oriented heuristics.

    Many Section B checks are NEEDS_REVIEW because true evaluation requires
    knowing the article's intended visitor intent (troubleshooting,
    comparison, scenario-based purchase). The script flags signals; the
    human reviewer judges fit.
    """
    f: list[Finding] = []

    # ---- Visitor intent clarity ----
    intent_signals = {
        'if-you-signal': bool(re.search(r"\bif (?:you'?re?|your)\b", body.lower())),
        'problem-statement-opening': bool(re.search(
            r'(?:tripped|stopped|not charging|too short|won\'t|melting|overheating|cannot|how to|which|what)',
            body[:2000].lower(),
        )),
        'scenario-table': 'situation describes you' in body.lower() or 'which situation' in body.lower(),
    }
    intent_present = [k for k, v in intent_signals.items() if v]
    f.append(Finding(
        rule='Visitor intent',
        label=f'Visitor-intent signals ({len(intent_present)}/3)',
        status=PASS if len(intent_present) >= 2 else NEEDS_REVIEW,
        evidence=f'Signals present: {intent_present}',
        remedy='Open with the problem the reader arrived with. "If you\'re X..." and scenario tables both qualify.',
        priority=P1, purpose=PURPOSE_CONVERSION,
    ))

    # ---- Product relevance (is there a buy-box AND does the article need one?) ----
    # Section B counts BOTH ws-buy-card and deprecated ws-ad-card as "a product
    # recommendation is present." Section A separately flags the deprecated form.
    buycard_count = len(re.findall(r'<!--\s*ws-buy-card:\s*[a-z0-9-]+\s*-->', body))
    adcard_count = len(re.findall(r'<!--\s*ws-ad-card:', body))
    marker_count = buycard_count + adcard_count
    buy_ctas = len(re.findall(r'href="/products/', body))
    collection_ctas = len(re.findall(r'href="/collections/', body))

    # Signals that this article WOULD benefit from a buy-box
    purchase_intent_signals = [
        'which charger', 'which cable', 'should i buy', 'best for',
        'buyer\'s guide', 'buy', 'purchase', 'recommended',
    ]
    purchase_intent_present = any(s in title.lower() or s in body[:3000].lower()
                                  for s in purchase_intent_signals)
    troubleshoot_signals = ['tripping', 'troubleshoot', 'why does', 'why is my', 'not working', 'stopped', 'overheating']
    is_troubleshoot = any(s in title.lower() for s in troubleshoot_signals)

    if marker_count == 0 and buy_ctas == 0 and collection_ctas == 0 and purchase_intent_present and not is_troubleshoot:
        f.append(Finding(
            rule='Product relevance',
            label='Purchase-intent article with no buy-box or collection CTA',
            status=NEEDS_REVIEW,
            evidence=f'Title/body signals purchase intent; zero ws-buy-card / /products/ / /collections/ CTAs',
            remedy='Consider adding a ws-buy-card marker for the recommended SKU, or a /collections/ CTA for selector pages.',
            priority=P1, purpose=PURPOSE_CONVERSION,
        ))
    elif is_troubleshoot and marker_count > 0:
        f.append(Finding(
            rule='Product relevance',
            label='Troubleshooting article contains a product recommendation',
            status=NEEDS_REVIEW,
            evidence=f'Title signals troubleshooting; {marker_count} ws-buy-card marker(s) present',
            remedy='Verify the recommendation is conditioned ("if your electrician recommends a replacement..."), not the default outcome. Many troubleshooting readers don\'t need to buy anything.',
            priority=P1, purpose=PURPOSE_CONVERSION,
        ))
    elif marker_count > 0 or buy_ctas > 0:
        f.append(Finding(
            rule='Product relevance',
            label=f'Buy-box or product CTA present ({marker_count} markers, {buy_ctas} /products/ links)',
            status=PASS,
            evidence=f'{marker_count} ws-buy-card markers, {buy_ctas} /products/ hrefs, {collection_ctas} /collections/ hrefs',
            priority=P2, purpose=PURPOSE_CONVERSION,
        ))
    else:
        f.append(Finding(
            rule='Product relevance',
            label='No product recommendation (may be N/A for pure primer / troubleshoot)',
            status=NOT_APPLICABLE,
            evidence='No purchase path in body — intentional for educational primers or diagnostic articles',
            priority=P2, purpose=PURPOSE_CONVERSION,
        ))

    # ---- Buy-box position relative to the decision ----
    # Ideal: buy-box appears AFTER the TL;DR / decision table but BEFORE the article's
    # mid-point. Early placement catches scroll fatigue.
    marker_positions = [m.start() for m in re.finditer(r'<!--\s*ws-(?:buy|ad)-card:', body)]
    if marker_positions:
        first_pos = marker_positions[0]
        body_len = len(body)
        pct = int(first_pos / body_len * 100) if body_len else 0
        if pct <= 50:
            f.append(Finding(
                rule='Buy-box placement',
                label=f'First buy-box in upper half of article ({pct}% depth)',
                status=PASS,
                evidence=f'First ws-buy-card at char {first_pos} of {body_len} ({pct}%)',
                priority=P2, purpose=PURPOSE_CONVERSION,
            ))
        elif pct <= 75:
            f.append(Finding(
                rule='Buy-box placement',
                label=f'First buy-box in lower half ({pct}% depth)',
                status=NEEDS_REVIEW,
                evidence=f'First ws-buy-card at {pct}% scroll depth',
                remedy='Consider moving the first buy-box above the article mid-point for readers who don\'t finish.',
                priority=P2, purpose=PURPOSE_CONVERSION,
            ))
        else:
            f.append(Finding(
                rule='Buy-box placement',
                label=f'First buy-box near end of article ({pct}% depth)',
                status=NEEDS_REVISION,
                evidence=f'First ws-buy-card at {pct}% scroll depth',
                remedy='Move the buy-box above the mid-point. Most readers don\'t scroll to 75%+.',
                priority=P1, purpose=PURPOSE_CONVERSION,
            ))

    # ---- Buy-box quality: is there scenario-oriented copy near the marker? ----
    for marker_pos in marker_positions[:3]:  # check up to 3 markers
        # Look at the 500 chars BEFORE the marker for scenario framing
        pre_marker = body[max(0, marker_pos - 500):marker_pos].lower()
        scenario_signals = [
            'if ', 'when ', 'for ', 'who should', 'best for', 'ideal for',
            'reader scenario', 'suited for', 'this is for',
        ]
        has_scenario = any(s in pre_marker for s in scenario_signals)
        f.append(Finding(
            rule='Buy-box quality',
            label='Scenario-oriented copy precedes buy-box marker',
            status=PASS if has_scenario else NEEDS_REVIEW,
            evidence=f'Scenario signals in 500 chars before marker: {has_scenario}',
            remedy='Prefix the buy-box with "If [scenario] applies to you, [product] is the fit." Avoid generic spec lists.',
            priority=P2, purpose=PURPOSE_CONVERSION,
        ))

    # ---- Purchase-journey length ----
    # Approximate: how much reading is between the TL;DR and the first product recommendation?
    tldr_end = body.find('</p>', body.find('TL;DR')) if 'TL;DR' in body else 0
    if marker_positions and tldr_end > 0:
        distance = marker_positions[0] - tldr_end
        if distance < 3000:
            f.append(Finding(
                rule='Purchase journey',
                label=f'Short path from TL;DR to first buy-box ({distance} chars)',
                status=PASS,
                evidence=f'{distance} chars between TL;DR end and first ws-buy-card',
                priority=P2, purpose=PURPOSE_CONVERSION,
            ))
        elif distance < 8000:
            f.append(Finding(
                rule='Purchase journey',
                label=f'Moderate path from TL;DR to first buy-box ({distance} chars)',
                status=NEEDS_REVIEW,
                evidence=f'{distance} chars reading before the first purchase path',
                remedy='Verify the intervening content earns the scroll (adds decision-value, not padding).',
                priority=P2, purpose=PURPOSE_CONVERSION,
            ))
        else:
            f.append(Finding(
                rule='Purchase journey',
                label=f'Long path from TL;DR to first buy-box ({distance} chars)',
                status=NEEDS_REVISION,
                evidence=f'{distance} chars reading before the first purchase path',
                remedy='Move a buy-box or product CTA closer to the TL;DR. Readers may bounce before reaching it.',
                priority=P1, purpose=PURPOSE_CONVERSION,
            ))

    # ---- Scenario selector or comparison table could help? ----
    has_comparison_table = bool(re.search(r'<table[^>]*>.*?(?:Option A|Option B|vs\.|comparison)', body, re.DOTALL | re.IGNORECASE))
    has_scenario_selector = 'situation describes you' in body.lower() or 'which situation' in body.lower()
    if purchase_intent_present and not (has_comparison_table or has_scenario_selector):
        f.append(Finding(
            rule='Purchase journey',
            label='Purchase-intent article lacks scenario selector or comparison table',
            status=NEEDS_REVIEW,
            evidence='No "which situation" selector and no Option-A-vs-B comparison table detected',
            remedy='Consider adding a scenario table ("which situation describes you?") or comparison table to speed decision-making.',
            priority=P2, purpose=PURPOSE_CONVERSION,
        ))

    return f


# =========================================================================
#   Report rendering
# =========================================================================
def render_report(section_a: list[Finding], section_b: list[Finding], meta: dict) -> str:
    def status_counts(findings):
        return {
            PASS: sum(1 for x in findings if x.status == PASS),
            NEEDS_REVISION: sum(1 for x in findings if x.status == NEEDS_REVISION),
            NEEDS_REVIEW: sum(1 for x in findings if x.status == NEEDS_REVIEW),
            EVIDENCE_MISSING: sum(1 for x in findings if x.status == EVIDENCE_MISSING),
            NOT_APPLICABLE: sum(1 for x in findings if x.status == NOT_APPLICABLE),
        }

    def render_findings_table(findings):
        lines = [
            "| Rule | Check | Status | Priority | Purpose | Evidence | Remediation |",
            "|---|---|---|---|---|---|---|",
        ]
        for f in findings:
            lines.append(f.to_row())
        return '\n'.join(lines)

    a_counts = status_counts(section_a)
    b_counts = status_counts(section_b)

    out = []
    out.append(f"# Audit — {meta.get('handle', '?')}  ({meta.get('article_id', '?')})\n")
    out.append(f"**Title**: {meta.get('title', '?')}  ")
    out.append(f"**Chars**: {meta.get('chars', '?')}  ")
    out.append(f"**Updated**: {meta.get('updated_at', '?')}  \n")

    out.append("---\n")
    out.append("## Section A — Technical and editorial compliance\n")
    out.append(f"Counts: ✓ {a_counts[PASS]} PASS · ✗ {a_counts[NEEDS_REVISION]} NEEDS_REVISION · "
               f"~ {a_counts[NEEDS_REVIEW]} NEEDS_REVIEW · — {a_counts[NOT_APPLICABLE]} N/A\n")
    out.append(render_findings_table(section_a))

    out.append("\n---\n")
    out.append("## Section B — Purchase conversion effectiveness\n")
    out.append(f"Counts: ✓ {b_counts[PASS]} PASS · ✗ {b_counts[NEEDS_REVISION]} NEEDS_REVISION · "
               f"~ {b_counts[NEEDS_REVIEW]} NEEDS_REVIEW · — {b_counts[NOT_APPLICABLE]} N/A\n")
    out.append(render_findings_table(section_b))

    out.append("\n---\n")
    out.append("## Conversion measurement baseline (fill at publish time)\n")
    out.append("| Metric | Baseline value | Source | Captured at |")
    out.append("|---|---|---|---|")
    for metric in [
        'GSC impressions (28-day)', 'GSC clicks (28-day)', 'Organic CTR',
        'Average search position', 'Article landing sessions (GA4, 28-day)',
        'Product CTA clicks', 'Add-to-cart events', 'Attributed Shopify orders',
        'Purchase revenue',
    ]:
        out.append(f"| {metric} | *unverified* | *(fill)* | *(fill)* |")
    out.append("\nReview at T+7, T+14, T+30. Mark unavailable metrics as **unverified** rather than 0.\n")

    out.append("\n---\n")
    out.append("## How to interpret\n")
    out.append("- **PASS** — structural check succeeded. Review only if related claims look suspicious.")
    out.append("- **NEEDS_REVISION** — specific anti-pattern or structural gap present. Fix within scope.")
    out.append("- **NEEDS_REVIEW** — relevance / editorial judgment required. Script can't judge alone.")
    out.append("- **EVIDENCE_MISSING** — a claim references an external source the script can't verify.")
    out.append("- **NOT_APPLICABLE** — check doesn't apply to this article type.")
    out.append("")
    out.append("- **P0** — ship-blocker (safety, broken schema, confirmed broken links, false claims).")
    out.append("- **P1** — fix in the same revision pass (structural compliance, mobile readability).")
    out.append("- **P2** — nice-to-have (polish, soft structural gaps, minor UX improvements).")
    out.append("")
    out.append("- **Purpose:** safety | seo | ai_visibility | user_experience | conversion | compliance.")
    out.append("")
    out.append("*Script findings are advisory. Final determinations require human / model review.*")
    out.append("*Do not claim a modification will increase conversion without measurement.*")
    return '\n'.join(out)


# =========================================================================
#   Back-compat: single-list audit_body (callers pre-v2 may rely on it)
# =========================================================================
def audit_body(body: str, title: str, all_handles: Optional[set] = None) -> list[Finding]:
    """Back-compat wrapper that returns the concatenation of section A + B.

    Preserves the signature pre-v2 callers expected; new reports should use
    audit_section_a + audit_section_b + render_report.
    """
    return audit_section_a(body, title, all_handles=all_handles) + audit_section_b(body, title)


# =========================================================================
#   CLI
# =========================================================================
def main():
    p = argparse.ArgumentParser(description='Purchase-intent blog audit — v2 (Section A + B).')
    p.add_argument('mode', choices=['audit', 'revise', 'publish'])
    p.add_argument('target', nargs='?', help='Shopify handle or article_id')
    p.add_argument('--html', help='Path to HTML file (for drafts not on Shopify)')
    p.add_argument('--output', help='Write report to this path instead of stdout')
    p.add_argument('--scope', help='[revise mode] Description of the user-authorized scope of changes')
    p.add_argument('--publish', action='store_true', help='[revise mode] Push to Shopify after preparing')
    args = p.parse_args()

    if args.mode in ('revise', 'publish'):
        print(f"[not yet implemented] {args.mode} mode. Use audit mode and apply changes manually.",
              file=sys.stderr)
        print("[hint] Audit then follow the Revise or Publish-and-track workflow in SKILL.md.",
              file=sys.stderr)
        sys.exit(2)

    # Audit mode
    if args.html:
        body = Path(args.html).read_text()
        meta = {'title': '(draft)', 'handle': Path(args.html).stem,
                'article_id': 'draft', 'chars': len(body), 'updated_at': 'n/a'}
        all_handles = None
    else:
        if not args.target:
            print('Error: audit mode requires either <handle-or-article-id> or --html <path>',
                  file=sys.stderr)
            sys.exit(1)
        title, handle, aid, body, updated_at = resolve_article(args.target)
        meta = {'title': title, 'handle': handle, 'article_id': aid,
                'chars': len(body), 'updated_at': updated_at}
        all_handles = fetch_all_handles()

    section_a = audit_section_a(body, meta['title'], all_handles=all_handles)
    section_b = audit_section_b(body, meta['title'])
    report = render_report(section_a, section_b, meta)

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(report)
        print(f"✓ Audit report written: {args.output}")
    else:
        print(report)

    sys.exit(0)


if __name__ == '__main__':
    main()
