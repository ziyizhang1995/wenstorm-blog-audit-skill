"""Weighted-semantic keyword candidate scorer.

Replaces the earlier "first cluster that shares any title token" primary-keyword
picker in `gsc_queries.propose_candidates`. Applies the 2026-12-12 owner-approved
weighting:

    40% — Article topic relevance (semantic, Gemini-evaluated)
    25% — Search intent alignment (semantic, Gemini-evaluated)
    15% — GSC impressions (log-normalized)
    10% — GSC clicks + ranking position (composite)
    10% — WenStorm business relevance (semantic + keyword dictionary)

Returns top-3 primary candidates per article with:
  - weighted total (0–100)
  - per-dimension breakdown
  - confidence: HIGH / MEDIUM / LOW
  - plain-language rationale

Confidence thresholds (owner-approved 2026-12-12):
  HIGH    — top score ≥ 70 AND gap to #2 ≥ 15 pts   → auto-approve in bulk
  MEDIUM  — top score ≥ 55 OR gap to #2 < 15 pts    → manual review before freeze
  LOW     — top score < 55 OR all < 50 OR GSC < 20  → manual review required

Exclusion filters applied BEFORE scoring (not scored at all):
  - Length < 3 chars
  - Navigational (brand name alone)
  - Nonsense / typo / unrelated long-tail (Gemini filter)
  - Duplicate of a higher-scoring candidate's token set
"""
from __future__ import annotations

import json
import math
import os
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

WEIGHTS = {
    "topic_relevance": 0.40,
    "search_intent": 0.25,
    "gsc_impressions": 0.15,
    "gsc_clicks_position": 0.10,
    "business_relevance": 0.10,
}
assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9

HIGH_SCORE_THRESHOLD = 70
MEDIUM_SCORE_THRESHOLD = 55
HIGH_GAP_THRESHOLD = 15
LOW_GSC_THRESHOLD = 20

NAVIGATIONAL_PATTERNS = [
    re.compile(r"^wenstorm(?:\s+charge)?$", re.I),
    re.compile(r"^wenstormcharge(?:\.com)?$", re.I),
]

BUSINESS_RELEVANCE_LEXICON = {
    "high": {
        # WenStorm SKU categories
        "portable charger", "level 2 charger", "ev charger", "ev charging",
        "j1772", "nacs", "tesla adapter", "nema", "extension cable",
        "extension cord", "mobile connector", "wall connector",
        "adapter", "charger", "charging kit", "charging cable",
    },
    "medium": {
        # EV-adjacent topical
        "ev", "charging", "charger", "outlet", "plug", "amp", "voltage",
        "240v", "120v", "install", "wire", "cable", "connector",
    },
    "low": {
        # Generic — present but weak purchase signal
        "home", "car", "electric", "power", "cord",
    },
}


@dataclass
class ArticleContext:
    handle: str
    title: str
    h1: str
    tldr_text: str
    first_200_words: str
    all_h2_headings: list[str] = field(default_factory=list)

    def summary(self) -> str:
        parts = [f"Title: {self.title}"]
        if self.h1 and self.h1 != self.title:
            parts.append(f"H1: {self.h1}")
        if self.all_h2_headings:
            parts.append(f"H2 outline: " + " | ".join(self.all_h2_headings[:12]))
        if self.tldr_text:
            parts.append(f"TL;DR: {self.tldr_text[:300]}")
        if self.first_200_words:
            parts.append(f"Opening: {self.first_200_words[:600]}")
        return "\n".join(parts)


@dataclass
class ClusterCandidate:
    representative: str
    tokens_key: str
    impressions: int
    clicks: int
    position: float = 0.0
    variants: list[str] = field(default_factory=list)


@dataclass
class ScoreBreakdown:
    topic_relevance: float = 0.0
    search_intent: float = 0.0
    gsc_impressions: float = 0.0
    gsc_clicks_position: float = 0.0
    business_relevance: float = 0.0

    def weighted_total(self) -> float:
        return round(
            self.topic_relevance * WEIGHTS["topic_relevance"]
            + self.search_intent * WEIGHTS["search_intent"]
            + self.gsc_impressions * WEIGHTS["gsc_impressions"]
            + self.gsc_clicks_position * WEIGHTS["gsc_clicks_position"]
            + self.business_relevance * WEIGHTS["business_relevance"],
            1,
        )


@dataclass
class ScoredCandidate:
    candidate: ClusterCandidate
    scores: ScoreBreakdown
    total: float
    intent_type: str
    excluded: bool
    exclude_reason: str | None
    rationale: str


@dataclass
class ScorerVerdict:
    top_three: list[ScoredCandidate]
    excluded: list[ScoredCandidate]
    confidence: str  # HIGH / MEDIUM / LOW
    confidence_reason: str
    semantic_source: str  # "gemini" or "heuristic-fallback"


# ---------------------------------------------------------------------------
#  Pre-filters (cheap — run before any Gemini call)
# ---------------------------------------------------------------------------
def _is_navigational(query: str) -> bool:
    q = query.strip()
    if len(q) < 3:
        return True
    return any(p.match(q) for p in NAVIGATIONAL_PATTERNS)


def _dedupe_by_token_overlap(
    candidates: list[ClusterCandidate], threshold: float = 0.8
) -> list[ClusterCandidate]:
    """Drop a candidate if ≥threshold of its tokens appear in a higher-GSC candidate's key.

    Keeps the higher-impression one. Prevents 3 near-duplicate paraphrases of the
    same query from occupying top-3 slots.
    """
    sorted_c = sorted(candidates, key=lambda c: -c.impressions)
    kept: list[ClusterCandidate] = []
    for cand in sorted_c:
        cand_tokens = set(cand.tokens_key.split())
        if not cand_tokens:
            continue
        duplicate = False
        for already in kept:
            kept_tokens = set(already.tokens_key.split())
            overlap = len(cand_tokens & kept_tokens) / max(len(cand_tokens), 1)
            if overlap >= threshold:
                already.variants.extend(cand.variants)
                already.impressions += cand.impressions
                already.clicks += cand.clicks
                duplicate = True
                break
        if not duplicate:
            kept.append(cand)
    return kept


# ---------------------------------------------------------------------------
#  Deterministic (non-semantic) scorers
# ---------------------------------------------------------------------------
def score_gsc_impressions(impressions: int) -> float:
    """Log-normalized: 1000+ ≈ 100, 100 ≈ 66, 10 ≈ 33, 1 ≈ 0."""
    if impressions <= 0:
        return 0.0
    return min(100.0, round(math.log10(max(impressions, 1)) * 33.3, 1))


def score_gsc_clicks_position(clicks: int, position: float) -> float:
    """Composite: 50% clicks (sqrt-normalized), 50% position (lower = better)."""
    click_component = min(100.0, math.sqrt(max(clicks, 0)) * 25.0)
    if position <= 0:
        pos_component = 50.0
    elif position <= 3:
        pos_component = 100.0
    elif position <= 10:
        pos_component = 85.0
    elif position <= 20:
        pos_component = 55.0
    elif position <= 50:
        pos_component = 25.0
    else:
        pos_component = 10.0
    return round(click_component * 0.5 + pos_component * 0.5, 1)


def score_business_relevance_heuristic(query: str) -> float:
    """Dictionary-only fallback. Used when Gemini unavailable or to blend."""
    q = query.lower()
    score = 0.0
    for term in BUSINESS_RELEVANCE_LEXICON["high"]:
        if term in q:
            score += 30
    for term in BUSINESS_RELEVANCE_LEXICON["medium"]:
        if term in q:
            score += 15
    for term in BUSINESS_RELEVANCE_LEXICON["low"]:
        if term in q:
            score += 5
    return min(100.0, score)


# ---------------------------------------------------------------------------
#  Gemini-powered semantic scorer (one batched call per article)
# ---------------------------------------------------------------------------
GEMINI_SYSTEM_PROMPT = """You are an SEO editor evaluating whether GSC query candidates are good primary keywords for a specific blog article.

For each candidate query, output JSON with these fields:
  "query": the candidate query text (verbatim)
  "topic_relevance": 0-100 — how well the query's TOPIC matches what the article is ACTUALLY about (not just surface words — intent + subject)
  "search_intent_type": one of "informational" | "commercial-investigation" | "transactional" | "navigational" | "ambiguous"
  "search_intent_alignment": 0-100 — how well the query's search intent matches the article's purpose
  "business_relevance": 0-100 — likelihood this query leads to a WenStorm product purchase (adapter / extension cable / charger / NEMA / Tesla / J1772 / NACS products)
  "exclude": true | false — set true if query is nonsense, pure typo, totally unrelated, or navigational
  "exclude_reason": short string if exclude=true (e.g. "unrelated long-tail", "typo", "navigational")
  "rationale": one short sentence explaining the scores

Return ONLY valid JSON (an array of objects, one per candidate). No preamble, no code fences."""


def _call_gemini(article: ArticleContext, candidates: list[ClusterCandidate]) -> list[dict] | None:
    """Return per-candidate semantic scores from Gemini, or None if unavailable/fails."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        return None

    candidate_lines = []
    for i, c in enumerate(candidates, 1):
        variant_str = ""
        if len(c.variants) > 1:
            variant_str = f"  (cluster variants: {', '.join(c.variants[:5])})"
        candidate_lines.append(f'  {i}. "{c.representative}" — impressions={c.impressions}, clicks={c.clicks}, position={c.position}{variant_str}')

    user_prompt = f"""ARTICLE
{article.summary()}

CANDIDATE QUERIES ({len(candidates)}):
{chr(10).join(candidate_lines)}

Score every candidate. Return JSON array only."""

    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    try:
        client = genai.Client(api_key=api_key)
        config = types.GenerateContentConfig(
            temperature=0.1,
            system_instruction=GEMINI_SYSTEM_PROMPT,
            response_mime_type="application/json",
        )
        response = client.models.generate_content(
            model=model, contents=user_prompt, config=config,
        )
    except Exception as e:
        print(f"  [candidate_scorer] Gemini call failed: {e}", flush=True)
        return None

    text = response.text or ""
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            # Gemini sometimes wraps in {"candidates": [...]}
            for v in data.values():
                if isinstance(v, list):
                    data = v; break
        if not isinstance(data, list):
            return None
        return data
    except json.JSONDecodeError:
        print(f"  [candidate_scorer] Gemini returned non-JSON", flush=True)
        return None


def _heuristic_semantic_scores(
    article: ArticleContext, candidate: ClusterCandidate
) -> tuple[float, float, str]:
    """Fallback: token-overlap-based topic + intent scoring. Used if Gemini unavailable.

    Returns: (topic_relevance, search_intent_alignment, intent_type)
    """
    # Build article token bag (title + H1 + TL;DR + first 200w + H2 headings)
    bag_text = " ".join([
        article.title, article.h1, article.tldr_text,
        article.first_200_words, " ".join(article.all_h2_headings),
    ])
    article_tokens = set(re.findall(r"[a-z0-9]+", bag_text.lower()))
    article_tokens -= {"a", "an", "the", "to", "for", "of", "in", "on", "at", "is", "and", "or"}

    cand_tokens = set(re.findall(r"[a-z0-9]+", candidate.representative.lower()))
    cand_tokens -= {"a", "an", "the", "to", "for", "of", "in", "on", "at", "is", "and", "or"}

    if not cand_tokens:
        return 0.0, 0.0, "ambiguous"

    overlap = len(article_tokens & cand_tokens) / max(len(cand_tokens), 1)
    topic_relevance = round(overlap * 100, 1)

    q = candidate.representative.lower()
    if any(w in q for w in ("buy", "price", "cost", "best", "vs", "versus")):
        intent_type = "commercial-investigation"
    elif any(w in q for w in ("review", "compare")):
        intent_type = "commercial-investigation"
    elif q.startswith(("how", "what", "why", "when", "can i", "do i")):
        intent_type = "informational"
    else:
        intent_type = "informational"

    intent_alignment = topic_relevance
    return topic_relevance, intent_alignment, intent_type


# ---------------------------------------------------------------------------
#  Public API
# ---------------------------------------------------------------------------
def score_candidates(
    raw_candidates: list[ClusterCandidate],
    article: ArticleContext,
    dedupe_threshold: float = 0.8,
    use_gemini: bool = True,
) -> ScorerVerdict:
    """Score candidates against the owner-approved 40/25/15/10/10 weighting.

    Returns top-3 non-excluded + full exclusion list + confidence verdict.
    """
    pre_filtered: list[ClusterCandidate] = []
    pre_excluded: list[ScoredCandidate] = []

    for c in raw_candidates:
        if _is_navigational(c.representative):
            pre_excluded.append(ScoredCandidate(
                candidate=c, scores=ScoreBreakdown(), total=0.0,
                intent_type="navigational", excluded=True,
                exclude_reason="navigational/brand-only query",
                rationale="Filtered: brand-name / navigational query; not a topic signal.",
            ))
            continue
        pre_filtered.append(c)

    deduped = _dedupe_by_token_overlap(pre_filtered, threshold=dedupe_threshold)

    semantic_rows = _call_gemini(article, deduped) if use_gemini else None
    semantic_source = "gemini" if semantic_rows else "heuristic-fallback"

    sem_by_query: dict[str, dict] = {}
    if semantic_rows:
        for row in semantic_rows:
            q = row.get("query", "").strip()
            if q:
                sem_by_query[q] = row

    scored: list[ScoredCandidate] = []
    for c in deduped:
        row = sem_by_query.get(c.representative)
        if row:
            tr = float(row.get("topic_relevance", 0))
            sia = float(row.get("search_intent_alignment", 0))
            br_sem = float(row.get("business_relevance", 0))
            intent_type = row.get("search_intent_type", "unknown")
            excluded = bool(row.get("exclude", False))
            exclude_reason = row.get("exclude_reason") if excluded else None
            gemini_rationale = row.get("rationale", "")
        else:
            tr, sia, intent_type = _heuristic_semantic_scores(article, c)
            br_sem = None
            excluded = False
            exclude_reason = None
            gemini_rationale = ""

        br_heur = score_business_relevance_heuristic(c.representative)
        if br_sem is None:
            br = br_heur
        else:
            br = round((br_sem * 0.65) + (br_heur * 0.35), 1)

        scores = ScoreBreakdown(
            topic_relevance=round(tr, 1),
            search_intent=round(sia, 1),
            gsc_impressions=score_gsc_impressions(c.impressions),
            gsc_clicks_position=score_gsc_clicks_position(c.clicks, c.position),
            business_relevance=round(br, 1),
        )

        if not excluded and tr < 20 and sia < 20:
            excluded = True
            exclude_reason = "very low topic + intent match (likely unrelated long-tail)"

        rationale_bits = []
        if gemini_rationale:
            rationale_bits.append(gemini_rationale.rstrip("."))
        else:
            rationale_bits.append(
                f"Heuristic: {int(tr)}% token overlap with article; intent={intent_type}"
            )
        rationale_bits.append(
            f"Breakdown — topic {scores.topic_relevance}, intent {scores.search_intent}, "
            f"GSC-impr {scores.gsc_impressions} (impr={c.impressions}), "
            f"clicks+pos {scores.gsc_clicks_position} (clicks={c.clicks}, pos={c.position}), "
            f"business {scores.business_relevance}."
        )

        scored.append(ScoredCandidate(
            candidate=c, scores=scores, total=scores.weighted_total(),
            intent_type=intent_type, excluded=excluded, exclude_reason=exclude_reason,
            rationale=" ".join(rationale_bits),
        ))

    kept = [s for s in scored if not s.excluded]
    excluded_all = [s for s in scored if s.excluded] + pre_excluded
    kept.sort(key=lambda s: -s.total)

    top_three = kept[:3]
    if not top_three:
        return ScorerVerdict(
            top_three=[], excluded=excluded_all,
            confidence="LOW",
            confidence_reason="No candidate survived topic/intent/navigational filters.",
            semantic_source=semantic_source,
        )

    top = top_three[0]
    runner_up_total = top_three[1].total if len(top_three) > 1 else 0.0
    gap = top.total - runner_up_total
    top_impressions = top.candidate.impressions

    if top.total >= HIGH_SCORE_THRESHOLD and gap >= HIGH_GAP_THRESHOLD and top_impressions >= LOW_GSC_THRESHOLD:
        confidence = "HIGH"
        reason = (
            f"Top candidate scores {top.total} (≥{HIGH_SCORE_THRESHOLD} threshold), "
            f"gap to #2 is {gap:.1f} pts (≥{HIGH_GAP_THRESHOLD}), "
            f"GSC impressions {top_impressions} (≥{LOW_GSC_THRESHOLD})."
        )
    elif top.total >= MEDIUM_SCORE_THRESHOLD and top_impressions >= LOW_GSC_THRESHOLD:
        confidence = "MEDIUM"
        why = []
        if top.total < HIGH_SCORE_THRESHOLD:
            why.append(f"top score {top.total} is below HIGH threshold ({HIGH_SCORE_THRESHOLD})")
        if gap < HIGH_GAP_THRESHOLD:
            why.append(f"gap to #2 is only {gap:.1f} pts")
        reason = "Manual review recommended: " + "; ".join(why) if why else "Edge case."
    else:
        confidence = "LOW"
        why = []
        if top.total < MEDIUM_SCORE_THRESHOLD:
            why.append(f"top score {top.total} is below MEDIUM threshold ({MEDIUM_SCORE_THRESHOLD})")
        if top_impressions < LOW_GSC_THRESHOLD:
            why.append(f"top candidate's GSC impressions ({top_impressions}) < {LOW_GSC_THRESHOLD}")
        reason = "Manual review required: " + "; ".join(why) if why else "Weak signal."

    return ScorerVerdict(
        top_three=top_three, excluded=excluded_all,
        confidence=confidence, confidence_reason=reason,
        semantic_source=semantic_source,
    )


def verdict_to_markdown(v: ScorerVerdict, handle: str) -> str:
    out = [f"# Candidate scoring — {handle}\n"]
    out.append(f"**Confidence:** {v.confidence} — {v.confidence_reason}")
    out.append(f"**Semantic source:** {v.semantic_source}\n")
    out.append("## Top 3 primary candidates\n")
    out.append("| Rank | Query | Topic (40%) | Intent (25%) | GSC impr (15%) | GSC clicks+pos (10%) | Business (10%) | **Weighted total** |")
    out.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for i, s in enumerate(v.top_three, 1):
        out.append(
            f"| {i} | `{s.candidate.representative}` | "
            f"{s.scores.topic_relevance} | {s.scores.search_intent} | "
            f"{s.scores.gsc_impressions} | {s.scores.gsc_clicks_position} | "
            f"{s.scores.business_relevance} | **{s.total}** |"
        )
    out.append("\n### Rationale\n")
    for i, s in enumerate(v.top_three, 1):
        out.append(f"**#{i} `{s.candidate.representative}`** (intent={s.intent_type}): {s.rationale}")
    if v.excluded:
        out.append(f"\n## Excluded ({len(v.excluded)})\n")
        for s in v.excluded[:15]:
            out.append(f"- `{s.candidate.representative}` — {s.exclude_reason or 'excluded'}")
    return "\n".join(out) + "\n"
