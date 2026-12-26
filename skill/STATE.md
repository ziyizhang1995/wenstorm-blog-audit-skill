# purchase-intent-blog-audit — maintained state

Dated references that would otherwise go stale inside SKILL.md. Update this file when state changes; keep SKILL.md focused on the framework and workflow.

**Last updated:** 2026-10-30

---

## Vehicle-specific blog series — queue + status

| # | Vehicle | Article handle | Status | Experiment | Next action |
|---|---|---|---|---|---|
| 1 | Tesla Model Y | tesla-model-y-home-charging-guide | ✓ Live | EXP-010 (2026-10-29) | T+7 review 2026-11-05 |
| 2 | Hyundai IONIQ 5 | (TBD) | Pending | — | Verify 2024 J1772 / 2025 US native NACS (N exception); start Revise mode |
| 3 | Tesla Model 3 | tesla-model-3-home-charging-guide | ✓ Live | EXP-011 (2026-10-30) | T+7 review 2026-11-06 |
| 4 | Ford Mustang Mach-E | (TBD) | Pending | — | Phase 2 — new article (through 2024 J1772) |
| 5 | Chevrolet Equinox EV | (TBD) | Pending | — | Phase 2 — new article |
| 6 | Honda Prologue | (TBD) | Pending | — | Verify included equipment |
| 7 | Rivian R1S | (TBD) | Pending | — | Establish buy-reason trigger |
| 8 | Ford F-150 Lightning | (TBD) | Pending | — | Documented charging needs |
| 9 | Tesla Cybertruck | (TBD) | Pending | — | Verify compat + performance |
| 10 | GMC Hummer EV | (TBD) | Pending | — | Pickup/SUV practical differences |

---

## Experiments established with this framework

| Experiment | Article | Type | Push date | Review dates | Status |
|---|---|---|---|---|---|
| EXP-005 | chevy-bolt-home-charging-guide | MIXED (reclassified from CONTENT) | 2026-10-22 launch; 2026-10-29 revision | T+7 2026-11-05, T+14 2026-11-12, T+30 2026-11-23 original | Under review |
| EXP-008 | ev-extension-cable-buyers-guide | CONTENT_RESTRUCTURE | 2026-10-28 | T+7 2026-11-04, T+14 2026-11-11, T+30 2026-11-27 | Under review |
| EXP-009 | tesla-gen-2-mobile-connector-adapter-decision-matrix-2026 | CONTENT_RESTRUCTURE | 2026-10-28 | T+7 2026-11-05, T+14 2026-11-12, T+30 2026-11-28 | Under review |
| EXP-010 | tesla-model-y-home-charging-guide | CONTENT_RESTRUCTURE | 2026-10-29 | T+7 2026-11-05, T+14 2026-11-12, T+30 2026-11-28 | Under review |
| EXP-011 | tesla-model-3-home-charging-guide | CONTENT_RESTRUCTURE | 2026-10-30 | T+7 2026-11-06, T+14 2026-11-13, T+30 2026-11-29 | Under review |
| EXP-012 | ioniq-5-portable-charger-fit-check | CONTENT (new) | 2026-10-30 (02:40 ET) | T+7 2026-11-06, T+14 2026-11-13, T+30 2026-11-29 | **UNREGISTERED in `data/seo_experiment_registry.csv`** — article is live but tracking artifacts not generated. Action: back-register before T+7. |
| EXP-013 | j1772-extension-cable-fit-guide | CONTENT (new) | 2026-10-30 (05:14 ET) | T+7 2026-11-06, T+14 2026-11-13, T+30 2026-11-29 | Under review. New-article split from EXP-008 umbrella per owner directive 2026-10-30. First article in 3-article extension-cable series. All 3 audits ran: structural 22/0, avoid-ai-writing clean, citation-check 10/10. |

Each has a tracking doc at `reports/seo_experiments/exp{NNN}-*-tracking.md` and a baseline snapshot at `baselines/article-snapshots/<handle>.pre-exp{NNN}.html`.

---

## Dated platform facts (verify before citing)

| Fact | Source | Last verified | Recheck trigger |
|---|---|---|---|
| Google removed FAQPage rich results | Google Search Central blog | 2026-05 (per memory) | Semi-annual |
| Federal EV tax credit EXPIRED | IRS | 2025-09-30 sunset | Annually or when policy changes |
| §30C charger credit ENDED | IRS | 2026-06-30 sunset | Annually |
| Tesla Mobile Connector unbundled | Elon Musk April 2022 | Historical fact | N/A |
| Tesla Gen 3 Mobile Connector launch | Tesla | 2023 | N/A |
| Tesla Universal Wall Connector price | shop.tesla.com | 2026-07-30 ($600) | Monthly spot-check |
| WenStorm theme ws-buy-card component | theme-whisper-port/snippets/blog-buy-card.liquid | 2026-10-30 (bugs FIXED and pushed to live Whisper theme; see "Theme component bugs — RESOLVED" section below) | After next theme deploy |
| EIA 2026 residential average | eia.gov Electric Power Monthly | ~18.11¢/kWh YTD May 2026 | Quarterly |

---

## Theme component bugs — RESOLVED 2026-10-30

The `theme-whisper-port/snippets/blog-buy-card.liquid` snippet previously had two bugs that forced per-article workarounds. **Both fixed in live Whisper theme (id=185665814817) on 2026-10-30.**

| Component | Previous bug | Fix applied |
|---|---|---|
| `blog-buy-card.liquid` → L2 case `level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs` | `ws_bb_b3 = 'Adjustable 16A / 24A / 32A dial'` — WRONG, product is fixed 32A | Benefit b3 replaced with "25 ft cable · 2-year WenStorm warranty"; subhead now says "Fixed 32A / 7.7 kW output ... not adjustable" |
| Same component → L1 case `level-1-portable-ev-charger-16a-nema-5-15-j1772-nacs` | `ws_bb_subhead` + `ws_bb_b1` claimed "auto-derates to 12A on a standard 15A outlet" — UNVERIFIED per `project_wenstorm_l1_charger_facts` memory | Subhead now says "Rated up to 16A on a dedicated 20A circuit; use the 12A setting on a standard 15A outlet. Confirm your circuit rating before selecting a current level."; b1 now says "User-selectable 12A or 16A current (match to your circuit)" |

**Live theme push:** 2026-10-30 02:30 ET via Admin API PUT to `/themes/185665814817/assets.json` with asset `snippets/blog-buy-card.liquid`. Size went from 11,523 → 11,696 chars (+173). Verified live post-push.

**Impact:** future vehicle articles can now use the `<!-- ws-buy-card: handle -->` theme marker safely — the component renders accurate claims. The per-article inline `.ws-buybox` workaround is no longer required.

**However**: EXP-005 (Bolt), EXP-010 (Model Y), EXP-011 (Model 3), EXP-012 (IONIQ 5), and EXP-013 (J1772 extension) still use the inline `.ws-buybox` HTML (with their own CSS style block). These continue to render correctly — no action required unless we want to simplify them to marker-based rendering in a future revision.

---

## Known tracking gaps (project-wide)

- UTM parameters on in-body product CTAs: added for EXP-008 and EXP-009 on 2026-10-29; NOT added for EXP-010 (per owner directive on this specific article). Future articles should receive UTM at publish time unless the owner directs otherwise.
- Click-event instrumentation: not configured on ws-buy-card buttons today. Theme-level change needed.
- Wrong-fit returns + support enquiries: not tagged by article source. Attribution gap flagged in every tracking doc.

---

## Vehicle series — vehicle-specific research notes

### Hyundai IONIQ 5 (series #2)
- 2024 US and earlier: J1772 inlet
- 2025 US non-N trims: native NACS inlet (confirmed in verified_facts.yaml via EXP-009 Hyundai correction)
- 2025 Ioniq 5 N: documented exception, still J1772 (verify current status at writing time)
- Onboard charger: 10.9 kW per Hyundai spec (Ioniq 5)

### Tesla Model 3 (series #3)
- Native NACS all US model years
- 32A onboard charger: RWD base trims (verify by MY)
- 48A onboard charger: Long Range + Performance trims (verify by MY)
- Overlap with Model Y: both are NACS, same Mobile Connector + Wall Connector options
- Delta: Model 3 trim-to-OBC mapping is cleaner than Model Y per EXP-010 research

### Ford Mustang Mach-E (series #4)
- Through 2024 US: J1772
- 2025+: NACS native (verify current status)
- Ford Mobile Charger: 32A on 240V with included 14-50 adapter
- Ford Charge Station Pro: up to 80A on 100A circuit, configurable to 48A on 60A (per EXP-005 Bolt research)

### Chevrolet Equinox EV (series #5)
- Verify J1772/NACS status by MY + trim
- Verify onboard charger ratings per Chevrolet spec

### Honda Prologue (series #6)
- Shared platform with Chevy Blazer EV (per GM Ultium)
- Verify included equipment (Mobile Charger EVSE?)
- Connector: verify by MY

### Rivian R1S (series #7)
- Through 2024: J1772 per EXP-008 research
- 2025+: NACS transition
- Rivian Portable Charger: 40A on 240V

### Ford F-150 Lightning (series #8)
- Through 2024: J1772
- 2025+: NACS transition
- Ford Charge Station Pro: 80A hardwired, extensive charging capability (truck battery; Pro Power Onboard outbound)
- Verify charging needs for 131 kWh (extended range) vs 98 kWh (standard range) battery

### Tesla Cybertruck (series #9)
- Native NACS
- Verify 48A acceptance on all trims
- 123 kWh battery (dual motor) — significant capacity

### GMC Hummer EV (series #10)
- Massive battery (200+ kWh)
- Verify charging needs — pickup vs SUV differences
- Native NACS? Verify
