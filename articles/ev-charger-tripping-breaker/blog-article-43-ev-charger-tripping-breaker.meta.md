# Blog #43 — Why Does My EV Charger Keep Tripping the Breaker? — Meta Bundle (v3 — audit-skill pilot revision 2026-12-12)

## Revision history

- **2026-12-12 v3 (audit-skill pilot push, registered as EXP-024 — tracking: `reports/seo_experiments/exp024-tripping-breaker-tracking.md`, baselines: `baselines/article-snapshots/ev-charger-tripping-breaker.{pre,post}-exp024.html`):** Full restructure per owner editorial 2nd-pass review. TL;DR rewritten to name causes + solutions directly. Added 4-card scenario selector after TL;DR. Added 30A/40A/50A/60A circuit-compatibility table. Moved buy-box from 71% → 31% depth with explicit 32A-fixed scoping. Removed footer editorial-persona disclaimer. Removed "Most breaker trips are not caused by the EVSE" unsupported frequency claim. Replaced 3× `/ev-charger-stopped-mid-session` with `/ev-charger-stopped-charging` (canonical URL). Added EVSE-manufacturer-support outcome. Corrected "breaker will eventually trip" → "exceeding continuous-load is unsafe even if breaker hasn't tripped." Corrected "breaker remains ON = EVSE fault" to include vehicle-side + scheduled-stop causes. Replaced generic reset-once with equipment-specific manual-guidance pointer. Removed unrelated forum discussion. Consolidated 30 AFCI references into one breaker-type table row + one clarifying paragraph. Removed "the article's previous version" meta-commentary. **Author changed from `Marcus Chen` to `WenStorm`** on both `article.author` field and `custom.author_name` metafield per revised safety-adjacent byline policy (feedback_never_team_author_byline 2026-12-11 revision). Body: 24,261 → 18,748 chars on server. Audit: Section A 20 PASS / 0 NEEDS_REVISION; Section B 4 PASS / 0 NEEDS_REVISION / 1 NEEDS_REVIEW (purchase-journey "moderate" flag — editorial choice). Pre-push snapshot: `scripts/blog-schema-patch/rollback/tripping-breaker-pre-v2-push-20261212-083413.html`.

---

# Previous: v2 (2026-07-29 reviewer critique revision)

## Source
- Input: `/Users/kaikaixin/wenstorm-migration/blog/Week10/blog-article-43-ev-charger-tripping-breaker.html`
- Verified: 2026-07-29 (v1 drafted earlier today as `blog-article-43-afci-breaker-tripping-ev-charger.html`, rewritten after reviewer critique flagged the AFCI-narrow framing as a false premise for most Level 2 EV circuits; old v1 files deleted)
- Primary keyword: `ev charger tripping breaker`
- Secondary keywords: `GFCI breaker tripping EV charger`, `Level 2 charger trips breaker`, `EV charger keeps tripping breaker`, `EV charger trips breaker after 30 minutes`, `AFCI breaker tripping EV charger`
- Content type: How-to / Diagnostic (spoke blog under hub #42)
- Author byline: Marcus Chen (WenStorm editorial persona for electrical-safety content)
- Cluster: C (Tier 2 — diagnostic / error scenarios); item #2 per `WEEKLY-PLAN-2026-07-28-CLUSTER-STRATEGY.md`
- Reviewer verdict at v2 target: **Do not publish v1** (Accuracy 4/10, SEO 7/10 after reframing). v2 reframes as broad "tripping the breaker" article with breaker-identification-first, keeping AFCI as one section within a broader scope.
- Word count: 3387 (v1 was 3083; v2 adds the breaker-identification table + broader GFCI + standard-breaker cause sections)

## Reviewer critique — resolution summary

**Central premise correction:** v1 treated AFCI as normal equipment on a typical 240V Level 2 EV circuit. It is not. NEC 210.12 AFCI provisions generally concern 120V, single-phase, 15A and 20A branch circuits. Level 2 EV charging on 240V 30-60A branches typically sits outside ordinary AFCI scope. v2 leads with breaker-identification and treats AFCI as one section within a broader scope.

Every reviewer must-fix item resolved:

1. **AFCI applicability to dedicated EV circuits** — v1 said requirements have "been debated and adjusted across code cycles." v2 says: "Under the current NEC framework for dwelling units, AFCI protection ordinarily applies to specified 120V, single-phase, 15A and 20A branch circuits. A typical Level 2 EV charging circuit (240V, 30-60A) sits outside that scope."
2. **"Jurisdictions specifically require dual-function protection for garage EV branch circuits"** — removed. v2 says GFCI protection may apply per NEC 625.54 and related provisions; does not automatically mean AFCI.
3. **"Older AFCIs interpreting sustained EV current as an arc" as most common cause** — removed the ranking. v2 says "documented electronic-load incompatibility" and requires manufacturer documentation before applying.
4. **"Sustained high current itself can resemble arcing"** — softened. v2 says "some electronic devices can generate electrical noise that specific AFCI designs interpret as an arc signature. Whether this applies to your specific EVSE and your specific AFCI is a device-specific question that requires manufacturer documentation."
5. **"Replace with current-generation dual-function AFCI/GFCI"** — removed as universal solution. v2 says have an electrician identify the trip type and install only a breaker listed for the panel and required by the applicable code.
6. **"Parallel arcs are also caught by conventional overcurrent and ground-fault protection"** — removed the always-caught framing. v2 says AFCI can detect some hazardous arcs that ordinary overcurrent protection may not.
7. **Nail-punctured cable as series-arc example** — corrected. v2 says "damaged conductor or compromised insulation" without overclassifying, notes "depending on the damage, this may present as an arc, a partial ground fault, or a combination."
8. **Inspect the neutral termination as normal EV-circuit cause** — corrected. v2 says "inspect all conductors and terminations used by the specific circuit; inspect neutral wiring where present" and notes many 240V EVSEs do not use a neutral.
9. **Ten-year breaker service-life claim** — removed. v2 says determination requires manufacturer diagnostic procedures and electrician testing.
10. **Seven-day repeat window** — removed. v2 says "no code-defined threshold" and points at standard electrician practice of identifying trip cause after any unexplained protective trip.

Additional reviewer improvements applied in v2:

- **Breaker-identification table** as the lead structural element (before any cause discussion)
- **Buy-box completely rewritten**: removed "Continuous-Load Aware EVSE" badge, softened "UL-required ground-fault and thermal protection" to "WenStorm identifies this charger as part of an ETL-listed product family and states that it includes temperature monitoring; confirm the exact model's certification and protective functions in its certificate and user manual," changed CTA framing to support-oriented ("If your electrician recommends a listed replacement EVSE")
- **AFCI vs GFCI separation**: Cause 4 in v1 (upstream GFCI + EVSE-integrated GFCI interaction) is correctly placed under GFCI trips in v2, not AFCI
- **NEC 625.54 referenced** for GFCI protection of EVSE receptacles (per reviewer note that current EV requirements specifically address GFCI protection)
- **Sources footer strengthened** with NFPA 2026 NEC 210 reference, Leviton captain-code 210.12 reference, Leviton captain-code 625.40/42 reference, Siemens AFCI/GFCI diagnostic guide
- **New SEO target** per reviewer: broad "ev charger tripping breaker" query rather than narrow AFCI query
- **Author byline updated** to explicitly identify Marcus Chen as WenStorm editorial persona (transparent about the author-identity question the reviewer raised; the persona system is a user-approved editorial decision per [[wenstorm-author-personas]])

Balance check (phrase frequency in v2):
- AFCI: 32 uses (down from 69 in v1)
- GFCI: 28 uses (up substantially)
- breaker: 90 uses (up substantially)
- "tripping breaker" as a phrase: 13 uses (v1 never used it)

Reframe accomplished: the article is no longer AFCI-narrow.

## URL handle (28 chars)
```
ev-charger-tripping-breaker
```
**Rationale:** Reviewer-recommended slug. Matches the primary keyword query and covers standard/GFCI/AFCI/dual-function scenarios. Under 40-char ideal. **OLD SLUG `afci-breaker-tripping-ev-charger` is deprecated**; since the v1 was never posted, no redirect needed.

## SEO title (51 chars)
```
EV Charger Tripping the Breaker? Causes & Safe Fixes
```
**Rationale:** Reviewer-recommended title. Question-form + specific-cause-and-fix hook. Under 60-char cap.

## H1 (48 chars)
```
Why Does My EV Charger Keep Tripping the Breaker?
```
**Rationale:** Reviewer-recommended H1. Matches the exact reader query more closely than the SEO title, uses the possessive "my" to establish reader-address.

## Meta description (152 chars)
```
Learn why an EV charger trips a GFCI or standard breaker, how to identify the trip type, and when to stop resetting it and call an electrician.
```
**Rationale:** Reviewer-recommended description. Direct-answer opener + enumerated deliverables. Under 155-char cap.

## Open Graph
**og:title** (58 chars)
```
Why my EV charger keeps tripping the panel breaker
```

**og:description** (158 chars)
```
Standard, GFCI, AFCI, or dual-function? Identifying the tripped breaker is the diagnostic starting point. The rule for when to reset vs when to call an electrician.
```

## Twitter / X card
**twitter:title** (53 chars)
```
EV charger tripping the breaker? The diagnostic rule
```

**twitter:description** (148 chars)
```
Identify the breaker type first: standard, GFCI, AFCI, dual-function. Each responds to different faults. When to reset once, when to call an electrician.
```

## Alternates considered (v2)

**Handle alternates:**
- `afci-breaker-tripping-ev-charger` (32 chars) — v1 slug; deprecated because it commits the page to a narrow interpretation of the problem
- `ev-charger-breaker-keeps-tripping` (33 chars) — verb-form variant; slightly longer

**Title alternates:**
- `Why My EV Charger Keeps Tripping the Breaker: Causes & Fixes` (60 chars) — first-person alternate; at cap
- `EV Charger Trips Breaker? Standard, GFCI, or AFCI` (49 chars) — enumerated hook; loses the reader-symptom framing

## Featured image

**Filename:** `ev-charger-tripping-breaker-cover.jpg`
**Alt text (137 chars — ≤150 ✓):**
```
Residential electrical panel with a breaker on an EV charging circuit in the tripped middle position, breaker-identification diagnostic scene
```
**Shopify image title:**
```
Residential electrical panel with EV charging circuit breaker in tripped position
```

**Image prompt (semantically decodable; cyberpunk aesthetic per [[image-prompt-style-cyberpunk]]):**
```
Photorealistic wide-format editorial photograph, 16:9. Interior of a residential garage or utility area, close view of an opened electrical panel with breaker labels visible. A double-pole breaker labeled "EV CHARGER 50A" is visible in the middle "tripped" position (not fully OFF, not fully ON). Adjacent breakers in the panel are all in the ON position, isolating the EV circuit as the diagnostic focus. Warm interior work-light illuminates the panel, with a cool cyan neon accent light spilling from an overhead source, giving the scene a modern cyberpunk edge without overwhelming the technical subject. In the soft-focus background, a portable Level 2 EV charger control box is visible, cable connected to a wall receptacle, with its status LED indicating an interrupted state. Editorial 35mm cinematic composition, mid depth of field, sharp focus on the tripped breaker in the panel. No people, no visible brand logos on the breaker or the EVSE, no text overlays.
```

## In-body images

### Image 1 — breaker-face identification composite
- **HTML placeholder:** `<!-- IMAGE 1 — breaker-face identification: standard, GFCI, AFCI, dual-function AFCI/GFCI, showing the distinguishing labels and test-button colors on each -->`
- **Section:** "First, Identify What Type of Breaker Tripped"
- **Type:** four-panel identification photograph
- **Filename:** `ev-charger-tripping-breaker-identification.jpg`
- **Alt text (145 chars — ≤150 ✓):**
  ```
  Four-panel breaker face comparison: standard thermal-magnetic, GFCI breaker, AFCI breaker, dual-function AFCI/GFCI showing label and test button
  ```
- **Prompt:**
  ```
  Photorealistic editorial composite photograph, 16:9, split into four vertical panels of equal width. Each panel shows a single circuit breaker face in isolation on a clean matte dark-slate background with a soft cyan accent light. Panel 1 (leftmost, labeled "STANDARD"): a plain thermal-magnetic double-pole breaker labeled "50A" with no test button. Panel 2 ("GFCI"): a GFCI breaker with clearly visible "GFCI" label on the face and a small TEST button. Panel 3 ("AFCI"): an AFCI breaker with clearly visible "AFCI" label on the face and a TEST button. Panel 4 ("DUAL-FUNCTION"): an AFCI/GFCI dual-function breaker with clearly visible "AFCI/GFCI" label on the face, a TEST button, and a small indicator flag or LED. Thin vertical dividers separate the panels. Small readable labels at the top of each panel matching the header names above. All text on the breaker faces sharply readable at natural viewing size. Editorial style, no visible brand logos on any breaker.
  ```

### Image 2 — cause matrix by trip type
- **HTML placeholder:** `<!-- IMAGE 2 — cause matrix: standard-breaker causes, GFCI causes, AFCI causes (rare on Level 2), grouped by trip type -->`
- **Section:** "The Most Common EV Charger Breaker-Trip Causes"
- **Type:** infographic / three-column cause matrix
- **Filename:** `ev-charger-tripping-breaker-cause-matrix.jpg`
- **Alt text (146 chars — ≤150 ✓):**
  ```
  Three-column cause matrix classifying breaker trip causes on EV charging circuits by trip type: standard, GFCI, and AFCI (rare on Level 2)
  ```
- **Prompt:**
  ```
  Clean editorial infographic on a matte dark-slate background with cyberpunk cyan-and-magenta accents, 4:3 aspect ratio. A three-column matrix. Column 1 header "STANDARD BREAKER" (cyan accent) with 5 rows: over-continuous load, undersized circuit, sustained termination heat, shared-circuit interference, end-of-life breaker. Column 2 header "GFCI BREAKER" (magenta accent) with 5 rows: moisture at receptacle, insulation fault, wiring error, upstream-GFCI + EVSE-integrated-GFCI interaction, aging GFCI. Column 3 header "AFCI BREAKER (rare on Level 2)" (subdued cyan-gray accent, indicating less common) with 3 rows: damaged conductor, loose termination, documented electronic-load incompatibility. Below the matrix, single line of readable text: "Identify the tripped breaker type FIRST; each responds to different faults." All labels sharply readable. Thin grid backdrop, no logos.
  ```

### Image 3 — identify-then-diagnose flowchart
- **HTML placeholder:** `<!-- IMAGE 3 — flowchart: identify breaker type → read trip indicator → single vs repeat → visible-damage stop trigger -->`
- **Section:** "The Diagnostic Path"
- **Type:** flowchart / decision rule
- **Filename:** `ev-charger-tripping-breaker-diagnostic-flowchart.jpg`
- **Alt text (137 chars — ≤150 ✓):**
  ```
  Diagnostic flowchart for an EV charger breaker trip: identify breaker type, read trip indicator, single vs repeat, visible-damage stop
  ```
- **Prompt:**
  ```
  Editorial flowchart infographic on a matte dark-slate background with cyberpunk cyan-and-magenta accents, 4:3 aspect ratio. Vertical five-step decision tree in modern product-design style. Step 1: "Identify breaker type at the panel" (standard, GFCI, AFCI, dual-function). Step 2: "Read any trip indicator" (breaker face flag or LED). Step 3 (red-stop branch): "Any visible receptacle damage, burning smell, smoke, or breaker fully OFF? → STOP IMMEDIATELY. Turn breaker fully OFF at panel before removing plug. Call electrician." Step 4 (yellow-caution branch): "Trip recurs on same load pattern? → Stop DIY-restarting. Licensed electrician evaluation." Step 5 (green-clear branch): "Single trip, cleared cleanly, no visible damage → Reset once. Do not repeatedly reset if it retrips within seconds." Each step and branch clearly readable. Thin grid backdrop, no logos.
  ```

## FAQ Schema (paste inside `<script type="application/ld+json">` block in the Shopify HTML editor)

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Is my EV charger tripping an AFCI or a GFCI?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Most 240V Level 2 EV charging circuits in typical US dwellings are on a standard thermal-magnetic breaker or a GFCI breaker, not an AFCI breaker. NEC 210.12 AFCI provisions generally concern 120V, single-phase, 15A and 20A branch circuits. Level 1 (120V) EV charging setups and some unusual 240V installations may have AFCI protection. The label on the tripped breaker at your panel is the fastest way to know. If unsure, a licensed electrician can identify each protection device in the panel."
      }
    },
    {
      "@type": "Question",
      "name": "Can I replace my EV branch breaker with a non-protection breaker to stop the tripping?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Only if your locally adopted NEC edition and your local AHJ's interpretation do not require the specific protection for that circuit AND a licensed electrician has evaluated the circuit and confirmed there is no real fault. Removing protection without first ruling out a real fault leaves a fire or shock risk in place. The correct fix is usually to identify and resolve the actual cause of the trip, not to remove the protection."
      }
    },
    {
      "@type": "Question",
      "name": "My electrician says it is a nuisance trip. Is that safe?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Nuisance trip is a diagnostic conclusion, not a starting assumption. The conclusion is safe when the electrician has documented what was tested, what real fault causes were ruled out, and why the specific breaker and EVSE combination has a documented pattern of nuisance tripping. Ask the electrician to document that reasoning. That documentation matters if the trip pattern returns and if any insurance or warranty question arises later."
      }
    },
    {
      "@type": "Question",
      "name": "Will a breaker trip damage my EV or my EVSE?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "A properly designed EVSE is designed to interrupt charging cleanly when its supply is cut and to resume cleanly when supply is restored. A single breaker trip is not likely to damage a properly designed EVSE or the vehicle. Repeated trips warrant investigation for safety and reliability reasons."
      }
    },
    {
      "@type": "Question",
      "name": "The breaker did not trip but my EV stopped charging. What now?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "That is an EVSE-internal or vehicle-side stop event, not a panel-breaker trip. Read any EVSE status LED or fault code, and read the vehicle-reported stop reason on the dashboard or app. See our EV charger stopped mid-session diagnostic for that scenario."
      }
    },
    {
      "@type": "Question",
      "name": "How many trips is too many before I should call an electrician?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "There is no code-defined threshold. Standard electrician practice is to identify the trip cause after any unexplained protective trip, and to never repeatedly reset a breaker that retrips within seconds. If the trip recurs on the same load pattern, get an electrician to identify the cause. If you notice any visible damage, burning smell, smoke, or unusual heat at the receptacle at any point, stop immediately and get an electrician regardless of trip count."
      }
    }
  ]
}
</script>
```

## On-Page SEO Checklist

- [ ] Paste HTML into Shopify blog post editor (`<>` button)
- [ ] Set meta title: `EV Charger Tripping the Breaker? Causes & Safe Fixes` (51 chars)
- [ ] Set meta description: 152-char version above
- [ ] Set URL slug: `ev-charger-tripping-breaker` (28 chars)
- [ ] Set featured image using cover-image spec (137-char alt)
- [ ] Set author byline: Marcus Chen (WenStorm editorial persona)
- [ ] Add category: Guides
- [ ] Add tags: `EV charging`, `breaker`, `GFCI`, `AFCI`, `diagnostic`, `troubleshooting`, `electrical`
- [ ] Upload 3 in-body images at each `<!-- IMAGE N -->` placeholder
- [ ] Paste FAQ schema JSON-LD at the bottom of the HTML body
- [ ] Add `BlogPosting` structured data with author, `datePublished` (2026-07-29), `dateModified` (2026-07-29), headline, and featured image URL
- [ ] Verify every internal link resolves:
  - [ ] `/blogs/guides/ev-charger-stopped-mid-session` (blog #42 hub — QUEUED, not yet posted)
  - [ ] `/blogs/guides/why-nema-14-50-outlets-melt-ev-charger` (blog #21 — live)
  - [ ] `/blogs/guides/charge-ev-from-dryer-outlet` (blog #41 v2 — QUEUED, not yet posted)
  - [ ] `/blogs/guides/why-is-my-ev-charging-slow` (blog #38 v2 — QUEUED, not yet posted)
  - [ ] `/products/level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs`
  - [ ] `/pages/build-kit`
- [ ] External source links (verify 200 before publish):
  - [ ] `https://link.nfpa.org/publications/70/2026/chapters/2/articles/210`
  - [ ] `https://captaincode2023.leviton.com/node/311`
  - [ ] `https://captaincode2023.leviton.com/node/357`
  - [ ] `https://assets.new.siemens.com/siemens/assets/api/uuid%3Ad10cec71-f518-4f35-83c4-cd40e8c308ab/afci-gfci-guide-compressed.pdf`
- [ ] Submit URL to Google Search Console after publishing
- [ ] **Strongly recommended:** licensed-electrician technical review before publish. Reviewer specifically called out that "not reviewed by a licensed electrician" disclosure alone is insufficient for high-risk electrical-safety content. The stronger solution is to obtain the review.

## Distribution Brief

**Reddit:**
- Target subreddits: `r/electricvehicles`, `r/evcharging`, `r/askanelectrician`, `r/electricians`
- Search queries: `EV charger trips breaker`, `EV charger keeps tripping breaker`, `GFCI breaker tripping EV`, `EV Level 2 breaker trip`
- Comment angle (Marcus, electrical authority): "First diagnostic step for an EV charger tripping the breaker: identify what kind of breaker actually tripped. Most 240V Level 2 EV circuits are on a standard or GFCI breaker, not AFCI (NEC 210.12 AFCI provisions generally concern 120V 15/20A). GFCI trips point at moisture, wiring, or documented upstream-GFCI + EVSE-integrated-GFCI interaction; standard trips point at over-continuous-load or termination heat. Full walkthrough plus the identification table."
- Link placement: only after 2+ substantive comments in the thread.

**Pinterest:**
- Pin title: Why does my EV charger keep tripping the breaker? Identification guide
- Pin description: Standard, GFCI, AFCI, or dual-function? The type of breaker that tripped points at very different causes. Identification table + diagnostic path + when to call an electrician.
- Board: EV Home Charging Real Talk
- Best image: Image 2 (three-column cause matrix)

**X/Twitter:**
- Tweet copy (259 chars): "EV charger keeps tripping the breaker? Diagnostic rule: identify what kind of breaker tripped FIRST. Standard vs GFCI vs AFCI vs dual-function each point at different causes. Most 240V Level 2 circuits are NOT on AFCI. Full identification guide. [LINK]"

**Adjacent forums:**
- Mike Holt forum — GFCI + EV branch threads regularly
- InsideEVs Forum — breaker trip threads on EV loads
- r/electricians — professional GFCI + EVSE interaction discussion

## Notes for the poster

- **Cover image + 3 in-body images all need to be generated per the semantically-decodable prompts before publishing.**
- **Post ORDER matters:** blog #42 (hub) should post first; #43 (this spoke) internally links to #42.
- **Licensed-electrician review before publish is now the highest-leverage quality upgrade for this article.** Reviewer specifically called out that safety-adjacent content with the "not reviewed" disclaimer alone is a credibility drag. Getting a real reviewer credit is more valuable than any further copy edit.
- **The URL slug and title changed from v1** (`afci-breaker-tripping-ev-charger` → `ev-charger-tripping-breaker`). v1 was never posted, so no redirect is needed.
- **Buy-box is now support-oriented** per reviewer. Do NOT re-add the "Continuous-Load Aware EVSE" badge or the "UL-required ground-fault and thermal protection" universal claim; both were reviewer flagged as too aggressive for a safety-diagnostic article.
- **Cluster C position:** this is item #2 in the 4-blog Cluster C. Next: #44 GFCI trip during EV charging (deeper focus on GFCI given its correct primacy per this article), #45 EV charger error codes reference. Note that after the reframe, #43 already covers GFCI comprehensively; #44 may need scope adjustment or repositioning.

## Content-decay defense

Re-check this article every 90 days for:
- NEC edition adoption changes affecting 210.12 AFCI provisions
- NEC 625 amendments (specifically 625.54 GFCI provisions for EVSE receptacles)
- New NFPA Tentative Interim Amendments concerning EV branch protection
- New industry guidance on upstream-GFCI + EVSE-integrated-GFCI interaction

Set calendar reminder: **2026-10-29** for first quarterly review.

## Cluster tracking (for 4-week retro on 2026-08-25)

- **Cluster:** C (diagnostic / error scenarios, Tier 2). Spoke position under #42 hub. First substantive KB reframe of the session.
- **Hypothesis (post-reframe):** Broad "EV charger tripping the breaker" scope captures the actual reader query volume (all breaker types) rather than the narrow AFCI slice. The breaker-identification-first framing is genuinely load-bearing for the reader and rare in competitor content.
- **Success criteria at 4-week retro:**
  - Winner if: ≥30 clicks/mo from GSC within 4 weeks AND breaker-identification table appears in featured-snippet or PAA results for "ev charger tripping breaker" query
  - Neutral if: 15-29 clicks/mo AND some hub navigation to #42
  - Loser if: <15 clicks/mo OR the article ranks but does not drive hub navigation

## Reviewer critique documented for pattern-recognition

**This reframe was the second Cluster C reviewer critique** requiring substantive rewrite (first was blog #41 v2 dryer-outlet on 2026-07-29 earlier today). Pattern to preserve for future Cluster C work:

- Before writing any electrical-diagnostic article, confirm the NEC provisions actually cover the specific circuit type the article is about. AFCI covers 120V 15/20A; GFCI covers different scopes; Article 625 covers EV-specific provisions. Do not extrapolate from "NEC 210.12 has expanded across code cycles" to "AFCI protection may apply to my Level 2 EV branch" without a specific scope check.
- Breaker-identification-first is the correct diagnostic starting point for ANY breaker-trip article. Different breaker types respond to different faults and point at different causes.
- NEC 625.54 GFCI for EVSE receptacles is the primary EV-specific circuit protection question, not AFCI.

Added to [[project_ev_electrical_nuances]] as items #9, #10, #11.
