"""YAML keyword-profile load / save / freeze.

One file per Shopify blog handle at data/keyword_profiles/<handle>.yml.
Round-trip-safe with PyYAML; falls back to a minimal parser if unavailable.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[3]
PROFILES_DIR = REPO / "data" / "keyword_profiles"


try:
    import yaml  # type: ignore
    _HAS_YAML = True
except Exception:
    _HAS_YAML = False


# ---------------------------------------------------------------------------
#  Schema
# ---------------------------------------------------------------------------
@dataclass
class KeywordEntry:
    keyword: str
    variants: list[str] = field(default_factory=list)
    priority: str = "secondary"
    gsc_impressions_90d: int | None = None
    gsc_clicks_90d: int | None = None


@dataclass
class BaselineBlock:
    snapshot_sha256: str | None = None
    snapshot_path: str | None = None
    editorial_word_count: int | None = None
    primary_density_pct: float | None = None
    primary_occurrences: int | None = None
    placements: dict[str, Any] = field(default_factory=dict)
    captured_at_utc: str | None = None
    label: str | None = None  # e.g., "pre-exp024" or "post-exp024-live"


@dataclass
class KeywordProfile:
    handle: str
    url: str
    market: str = "US"
    intent: str = ""
    profile_version: int = 1
    frozen: bool = False
    provisional: bool = False
    primary: KeywordEntry | None = None
    secondary: list[KeywordEntry] = field(default_factory=list)
    commercial: list[KeywordEntry] = field(default_factory=list)
    gsc: dict[str, Any] = field(default_factory=dict)
    baseline: BaselineBlock | None = None
    additional_baselines: list[BaselineBlock] = field(default_factory=list)
    scorer_meta: dict[str, Any] = field(default_factory=dict)
    last_updated_utc: str = ""
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        d: dict[str, Any] = {
            "handle": self.handle,
            "url": self.url,
            "market": self.market,
            "intent": self.intent,
            "profile_version": self.profile_version,
            "frozen": self.frozen,
            "provisional": self.provisional,
            "primary": _entry_to_dict(self.primary) if self.primary else None,
            "secondary": [_entry_to_dict(e) for e in self.secondary],
            "commercial": [_entry_to_dict(e) for e in self.commercial],
            "gsc": self.gsc,
            "baseline": asdict(self.baseline) if self.baseline else None,
            "additional_baselines": [asdict(b) for b in self.additional_baselines],
            "scorer_meta": self.scorer_meta,
            "last_updated_utc": self.last_updated_utc,
            "notes": self.notes,
        }
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "KeywordProfile":
        p = cls(
            handle=d["handle"],
            url=d.get("url", ""),
            market=d.get("market", "US"),
            intent=d.get("intent", ""),
            profile_version=int(d.get("profile_version", 1)),
            frozen=bool(d.get("frozen", False)),
            provisional=bool(d.get("provisional", False)),
            gsc=d.get("gsc") or {},
            last_updated_utc=d.get("last_updated_utc", ""),
            notes=list(d.get("notes") or []),
        )
        pr = d.get("primary")
        if pr:
            p.primary = _entry_from_dict(pr, default_priority="primary")
        p.secondary = [_entry_from_dict(e, default_priority="secondary")
                       for e in (d.get("secondary") or [])]
        p.commercial = [_entry_from_dict(e, default_priority="commercial")
                        for e in (d.get("commercial") or [])]
        bl = d.get("baseline")
        if bl:
            p.baseline = BaselineBlock(**{k: bl.get(k) for k in BaselineBlock.__dataclass_fields__})
        for ab in (d.get("additional_baselines") or []):
            p.additional_baselines.append(
                BaselineBlock(**{k: ab.get(k) for k in BaselineBlock.__dataclass_fields__})
            )
        p.scorer_meta = dict(d.get("scorer_meta") or {})
        return p


def _entry_to_dict(e: KeywordEntry) -> dict:
    return {
        "keyword": e.keyword,
        "variants": list(e.variants),
        "priority": e.priority,
        "gsc_impressions_90d": e.gsc_impressions_90d,
        "gsc_clicks_90d": e.gsc_clicks_90d,
    }


def _entry_from_dict(d: dict | str, default_priority: str = "secondary") -> KeywordEntry:
    if isinstance(d, str):
        return KeywordEntry(keyword=d, priority=default_priority)
    return KeywordEntry(
        keyword=d["keyword"],
        variants=list(d.get("variants") or []),
        priority=d.get("priority") or default_priority,
        gsc_impressions_90d=d.get("gsc_impressions_90d"),
        gsc_clicks_90d=d.get("gsc_clicks_90d"),
    )


# ---------------------------------------------------------------------------
#  YAML I/O
# ---------------------------------------------------------------------------
_HEADER = """# Auto-generated by blog-keyword-density-audit.
# Hand-edit freely: the skill preserves owner-authored keywords unless
# `frozen: false` AND the discover command is run with --overwrite.
# When `frozen: true`, the compare mode uses this file as the contract.
---
"""


def profile_path(handle: str) -> Path:
    return PROFILES_DIR / f"{handle}.yml"


def load(handle: str) -> KeywordProfile | None:
    p = profile_path(handle)
    if not p.exists():
        return None
    text = p.read_text()
    if _HAS_YAML:
        data = yaml.safe_load(text) or {}
    else:
        data = _minimal_yaml_load(text)
    return KeywordProfile.from_dict(data)


def save(profile: KeywordProfile) -> Path:
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)
    profile.last_updated_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    p = profile_path(profile.handle)
    body = profile.to_dict()
    if _HAS_YAML:
        dumped = yaml.safe_dump(body, sort_keys=False, allow_unicode=True,
                                default_flow_style=False, width=100)
    else:
        # Fallback: write JSON in a YAML-compatible block so the file
        # still parses with PyYAML when it later becomes available.
        dumped = json.dumps(body, indent=2, ensure_ascii=False)
    p.write_text(_HEADER + dumped)
    return p


def freeze(handle: str) -> KeywordProfile:
    prof = load(handle)
    if prof is None:
        raise FileNotFoundError(f"No profile for handle={handle}")
    prof.frozen = True
    save(prof)
    return prof


def unfreeze(handle: str) -> KeywordProfile:
    prof = load(handle)
    if prof is None:
        raise FileNotFoundError(f"No profile for handle={handle}")
    prof.frozen = False
    save(prof)
    return prof


def list_profiles() -> list[Path]:
    if not PROFILES_DIR.exists():
        return []
    return sorted(PROFILES_DIR.glob("*.yml"))


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
#  Minimal YAML loader (safe fallback — supports the shape we emit above)
# ---------------------------------------------------------------------------
def _minimal_yaml_load(text: str) -> dict:
    """Parses the JSON-shaped fallback output above. Not a full YAML parser.
    If the file was written by PyYAML, re-install PyYAML to read it.
    """
    body = "\n".join(line for line in text.splitlines() if not line.startswith("#")).strip()
    if body.startswith("---"):
        body = body[3:].strip()
    # JSON fallback form
    if body.startswith("{"):
        return json.loads(body)
    raise RuntimeError(
        "Profile file is YAML-formatted but PyYAML is not installed. "
        "Install with: python3 -m pip install --break-system-packages pyyaml",
    )
