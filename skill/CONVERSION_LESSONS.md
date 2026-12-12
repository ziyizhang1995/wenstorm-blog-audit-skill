# CONVERSION LESSONS — purchase-intent-blog-audit

Living reference of what actually drives conversion on WenStorm's purchase-intent blog articles. Updated as experiments produce evidence. Separate from the editorial framework (`FRAMEWORK.md` is the ruleset; this file is the "what we've learned about why it works" layer).

**Last updated:** 2026-10-30
**Derived from:** EXP-005 (Bolt), EXP-008 (extension cable), EXP-009 (Tesla adapter matrix), EXP-010 (Model Y) + 2026-10-29 vehicle-series audit.

---

## The 6 conversion drivers (in order of leverage)

### 1. Time-to-answer < 10 seconds

The reader lands, scans, and gets a yes/no in under 10 seconds. If they need to read 500 words to find the answer, bounce rate wins. What achieves this:

- **TL;DR as the first H2.** Not disclosure, not an intro paragraph, not a general-education summary. The specific answer to the specific buying question.
- **Decision table immediately after TL;DR.** Reader can scan 5 rows and point at themselves.
- **Both must be above the first product card.** Not "scroll to find out."

Evidence: EXP-010 Model Y restructure put TL;DR + decision table above the first buy-box. Pre-today baseline had neither. (T+30 data pending to quantify.)

### 2. Match to actual search intent

The article's primary question matches what people actually type into Google. Guessing hurts. Methods that work:

- Pull page-filtered GSC query data BEFORE drafting (even if impressions are low; the top 5 queries are revealing)
- Check autocomplete suggestions on Google for the vehicle + "charger" / "home charging" / "32A"
- Look at owner forums (Reddit, Tesla Motors Club) for the question in their words
- The topic formula (vehicle + situation + decision) only works if the "decision" part is a real search

What doesn't work: SEO keyword stuffing without matching intent. "best charger for Tesla Model Y 2026" ≠ "do I need a 48A charger for Model Y."

### 3. Specific variant link, one click away

Not `/products/level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs` which forces a variant choice. The specific variant: `/products/level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs?variant=52679441383713` (J1772) or `?variant=12345` (NACS). The article has already told the reader which variant fits their vehicle; the link should pre-select it.

Current state: Model Y article's inline card links to the generic product URL, not the pre-selected NACS variant. This is a conversion-friction gap worth fixing on every vehicle article.

### 4. Trust signals in priority order

Readers decide whether to trust the recommendation. In descending order of weight:

1. **Primary manufacturer source citations** — "per Chevrolet 2022 Bolt EV owner's manual, page 200" beats "per our testing" and beats bare numbers
2. **Honest "when this ISN'T right"** — tells the reader we're not just selling. Removes the "but what if..." objection
3. **Real product specs that match the product page** — if the article says "32A fixed" and the product page says "32A fixed," trust holds. If one says adjustable and the other says fixed, trust breaks (and the reader may buy elsewhere)
4. **Owner evidence (attributed, not invented)** — public forum quotes with URL + date beat invented "customers tell us" by a long way
5. **Warranty + return visibility** — "2-year warranty" near the CTA removes a purchase objection
6. **No pushy language** — "every owner needs this" bounces readers; "may be useful if your parking window is under 8 hours" earns clicks

### 5. Friction removal

Technical and interface friction that costs conversions:

- **Broken internal links** → 404 is a trust kill. Audit script catches these.
- **No UTM on in-body CTAs** → can't measure which article drove the sale. Blind to what works.
- **Theme-component buy-cards with wrong claims** (adjustable dial, auto-derate) → reader sees inconsistency vs product page, trust breaks
- **Mobile table overflow** → tables that scroll horizontally are abandoned. All our tables should use `table-layout:fixed` + column widths + word-wrap on cells.
- **Opening disclosure that pushes TL;DR down** → disclosure is important but not as the first thing a reader reads. Place it where it helps the reader interpret claims, not where it blocks the direct answer.

### 6. Scenario matching in the decision table

The decision table has a row the reader can clearly see themselves in. Rows that work (EXP-010 Model Y example):

- Already own [a thing] that meets your daily need → keep using it (critical — bounces readers who were already going to leave because they don't need to buy; makes them trust the article)
- Bought a used [vehicle] without equipment → specific recommendation
- Have [the enabling thing] already → specific product match
- Only have [limited setup] → honest "it may not fit" + alternative
- Need [the premium option] → honest acknowledgment of when premium is justified

What NOT to do: generic rows like "if you want a charger, buy this one." The reader doesn't see themselves — they see sales copy.

---

## Specific anti-patterns learned (NEVER do these)

| Anti-pattern | Why it kills conversion | Where we learned it |
|---|---|---|
| Reversed 125% NEC rule ("continuous current ≥ 1.25× circuit rating") | Arithmetically wrong — expert readers spot it and distrust the whole article | EXP-005 Bolt pre-revision |
| "Any household outlet" blanket claim | Unsafe advice; expert readers spot it; shows we're not technically careful | EXP-005 Bolt pre-revision |
| "No landlord conversation needed" sweeping claim | Ignores lease/HOA realities; readers in rentals bounce or don't trust | EXP-005 Bolt pre-revision |
| "Full recharge overnight regardless of starting state" | Doesn't match Chevrolet's own 10-hour depleted-to-full math; expert readers spot it | EXP-005 Bolt pre-revision |
| "Below 3% voltage drop is safe" | Conflates performance with safety; electrical-literate readers distrust | EXP-008 Extension cable pre-revision |
| Deprecated `<!-- ws-ad-card: b64:... -->` marker | Theme component renders with wrong claims; article contradicts product page | EXP-008/009/010 pattern |
| "Adjustable 16A/24A/32A dial" (L2 portable) | Product is FIXED 32A — the article's own buy-card lies about the product it's selling | Theme ws-buy-card component bug (STATE.md) |
| "Automatic current reduction 16A→12A" (L1 portable, unverified) | Load-bearing claim engineering hasn't confirmed; publishing it is a liability | project_wenstorm_l1_charger_facts memory |
| Blanket "Yes" compatibility claim without manufacturer approval | Tesla Mobile Connector prohibition, Gen 3 Wall Connector prohibition — connector-match alone is NOT approval | EXP-008 Tesla warning (verified_facts.yaml) |
| Owner examples with "customers tell us" / "one owner reports" (invented) | Fake social proof; electrical-safety product means an incident destroys the brand | feedback_no_fake_social_proof memory |
| Persona byline on safety-adjacent content | Fire/shock liability if a persona vouches for electrical safety work | feedback_never_team_author_byline + exception |

---

## What converts, by article type

### Vehicle-specific home-charging guides (10-article series)

- **Primary question**: usually about equipment choice (32A enough? 48A hardwired worth it? J1772 or NACS?)
- **TL;DR formula**: "The question: [specific Q]? Short answer: [direct Y/N + condition]. You'd want [other option] instead if [specific condition]."
- **Decision table rows**: 5 rows covering already-own-something / bought-used / have-outlet / only-120V / need-faster
- **Variant direction**: tell the reader WHICH variant to pick (J1772 vs NACS) based on the vehicle
- **Honest "not for you"**: critical for brand trust — "if you already own a Mobile Connector, keep it"

### Equipment-specific buying guides (ex: extension cables, adapters)

- **Primary question**: usually about compatibility (does this fit? is it permitted?)
- **Permission framing is load-bearing**: matching connector + amperage ≠ manufacturer approval. Make this a core point.
- **Worked example with real math**: distinguish physical reach / purchased length / combined cable length
- **Alternatives section**: for the reader who shouldn't buy — re-park, longer-cable EVSE, electrician install, extension-only-when-fully-permitted

### Decision-matrix articles (ex: Tesla Mobile Connector adapters)

- **Primary question**: "which adapter fits my [X] and [Y]?"
- **Identification before recommendation**: reader must identify equipment AND outlet first
- **Honest "we don't sell this" where true**: WenStorm doesn't have a 5-20 standalone — say so
- **Separate wall-side vs vehicle-side vs appliance adapters** — different product categories, don't blur them

---

## Vehicle series — current lesson state

| Vehicle | Lesson learned |
|---|---|
| Tesla Model Y | Scenario-row decision table matters more than any single feature. "Already own a Mobile Connector" row prevents bounces from already-equipped owners. |
| Chevy Bolt | Single most important fact: 2017-2021 caps at 32A, 2022-2023 can accept 48A. Model year distinction is the whole article's spine. |
| Tesla Model 3 | *(Pending — audit shows 5 revisions needed; same framework pattern should apply but trim-to-OBC mapping is cleaner than Model Y)* |
| BYD Atto 3 (AU) | *(Pending — Australian market, Type 2 connector, different outlet standards; may be a separate playbook)* |

---

## Metrics that actually indicate conversion

| Metric | Source | What it tells you | Caveat |
|---|---|---|---|
| **GSC CTR on primary query** | Google Search Console | Does the title + meta match search intent? | Low volume = noisy; need 100+ impressions for signal |
| **Shopify cart adds attributable to article** | Shopify Analytics with UTM | Does the article actually drive purchase intent? | Only works if UTM is on the in-body CTA |
| **Time on page** | Shopify / GA4 | Is the reader engaging with the decision framework? | Confounded by article length — a longer article naturally has more time |
| **Scroll depth to decision table** | GA4 custom event | Does the reader get far enough to see the recommendation? | Requires GA4 setup; not currently instrumented |
| **Wrong-fit returns on linked SKUs** | Shopify returns + customer support tags | Did the article match reader to the right variant? | Not currently tagged by article source |
| **Compatibility enquiries referencing the article** | Customer support tickets | Did the article leave the reader confused about compatibility? | Not currently tagged by article source |

**Treat missing tracking as missing, not zero.** The checkpoint review distinguishes "observed improvement" from "insufficient evidence to judge" — never force a verdict without data.

---

## When to break the framework

The framework is a floor, not a ceiling. Specific article types can deviate:

- **Pure explainer articles** (what is NACS?): no decision table needed; "primary question" is informational, next step may just be "related reading"
- **Policy / safety articles** (fire-risk, electrical-code): editorial byline (not persona), no sales CTAs, explicit "see a licensed electrician"
- **Comparison articles** (brand A vs brand B): the decision table replaces the buy-card as the primary conversion moment
- **New-article launches** (not a revision): no pre-launch baseline to compare against; T+30 review compares against sibling control URLs instead

Document any deviation in the article's tracking doc so the measurement is honest.

---

## Open questions (research gaps)

1. **Does the 5-situation decision table actually move cart-adds?** We added it to EXP-010 Model Y; need T+30 data to see if attributable cart-adds improved vs baseline.
2. **Does variant-pre-selected URL beat generic product URL?** Hypothesis: pre-selected drops friction. Need A/B test or before-after measurement.
3. **Does UTM-attributed vs non-attributed matter for cart-adds, or just for measurement?** UTM adds a tracking parameter but doesn't change user experience. Cart-add rate should be identical; UTM just lets us see which article drove each add.
4. **Does the "when this ISN'T right" section lose or gain cart-adds?** Hypothesis: gains, because honest-not-for-you builds trust. Needs evidence from T+30 reviews.
5. **For vehicles where WenStorm's product doesn't fit the use case** (Hummer EV with its massive battery, F-150 Lightning on a work site), what's the honest article? Possibly: "when NOT to use WenStorm" is itself a trust-building article.

Add new lessons here as experiments produce them. Remove lessons when newer evidence invalidates them.

---

## New principles added 2026-10-30 (from EXP-012 IONIQ 5 draft review)

Captured from owner critique during the IONIQ 5 draft gate. Apply to every future article.

### 7. Never recommend a "default amperage" without supply-side confirmation

Hyundai's own IONIQ 5 manual (ICCB current-selection page: `https://ownersmanual.hyundai.com/full_webhelp/NE1a/2025/en_US/id12191ce1c7a.html`) describes selectable current settings and states that the appropriate setting depends on the available supply and environment. It does NOT establish a universally safe default for an unknown circuit.

**Rule:** when writing about current selection on any manufacturer-included charger, say:
> "Follow the equipment instructions and confirm that the electrical supply supports the intended charging load. If the circuit's suitability is unknown, have it assessed before recommending a charging setting."

Never write "default to X amps" without first confirming the reader has verified their circuit.

Specifically banned:
- "default to the included charger's amperage"
- "use the standard setting for a NEMA 14-50"
- Any example that pairs a 50A plug with a 30A breaker (both as a correct install AND as a common-case illustration)

### 8. Separate article-level evidence gaps from product-recommendation evidence gaps

Missing evidence for a specific WenStorm product variant should block **that specific recommendation**, not the whole article.

A reader of a vehicle-specific guide may still benefit from:
- Identifying their inlet (connector-identification is a hardware fact, not a product claim)
- Checking equipment they already own
- Distinguishing physical connector fit from documented product compatibility
- Learning what information they need before buying

An article can be published without a WenStorm product recommendation IF the content still helps the reader. For some vehicles (Hummer EV, F-150 Lightning on a work site), the honest article may be "WenStorm's current product line doesn't fit this use case; here's what will."

Keep documented compatibility (manufacturer specs, published listings) separate from hands-on testing. Never present manufacturer documentation as WenStorm testing. Never require WenStorm testing as the only possible evidence.

### 9. Never invent a credentialed reviewer

Our framework requires truthful authorship and supported claims. It does NOT require every article to have a licensed electrician byline.

**Rule:** use the actual author or editorial team. Name a technical reviewer ONLY when that specific person has actually reviewed the content. Never create a "Reviewed by: Licensed Electrician" byline as a trust signal if no such review happened.

Related: per existing memory `feedback_never_team_author_byline`, safety-adjacent content uses the editorial "About this guide + sources" block, not a persona byline. Not a licensed-electrician byline either.

### 10. Matrix hygiene: one note under the table, not per-cell disclaimers

Repeating "unverified" / "verify first" / "exact compatibility unknown" in every matrix cell obscures the answer the reader came for.

**Rule:** place ONE clear note directly beneath the table scoping what the table covers. Example:

> "This table identifies the vehicle's charging connector. It does not establish compatibility with a particular charger or adapter."

Then explain relevant exceptions beside the specific recommendation they affect — not inside the identification table.

Applied to inlet-by-model-year tables, trim-to-OBC tables, outlet compatibility tables.

### 11. Apply the same evidence standard to interactive tools

Routing readers to an interactive tool (Solution Finder, adapter finder, charger quiz) does NOT resolve missing compatibility evidence.

**Rule:** link an interactive tool as a recommendation path ONLY if its logic handles unknown vehicle compatibility appropriately. Otherwise use a specific next step such as "contact WenStorm support with your vehicle VIN and existing equipment photos" — a human verification path, not an automated-tool reassurance.

### 12. No "most third-party guides miss X" without competitor evidence

"The exception that most guides miss" / "no one else publishes this" are claims about competitors that require competitor evidence to make. Without a documented survey of third-party guides, these claims are editorial puffery.

**Rule:** state what WE know and cite why. Don't claim what competitors don't know unless we've looked.

### 13. Separate the decision to expand the series from permission to prepare a draft

Drafting an article in Shopify DRAFT mode is a research + authorship activity. It does NOT require series-expansion authorization. Publishing is where series-expansion decisions apply.

**Rule:** the creation-skill workflow stops at the owner-review gate (step 8) with the article as DRAFT. Owner reviews, then separately authorizes publish. "Can I draft this?" and "Should we publish this?" are independent decisions.

### 14. TL;DR structure — direct answer, not Q-form labels (REVISED 2026-10-30)

Earlier principle required "The question / Short answer" labels. **That was too rigid.** If the title or introduction already asks the question, start directly with the answer.

**Rule:** lead with the conclusion. Then conditions. Then when another option matters.

Structure: **direct answer → conditions that matter → when another option makes sense.**

Include the question explicitly only when it helps readers understand the answer. "The question / Short answer" labels make the article read like an audit template.

Avoid in TL;DR:
- "most owners" / "typical daily driving" — replace with "the reader's actual driving and charging window"
- Implying 48A guarantees depleted-to-full in any specific window
- Casual claims that need their own supporting evidence (e.g. "functionally equivalent", "any NACS-native EVSE fits directly") — move to a supporting section where they can be defended

Example (good, used in Tesla Model 3 after 2026-10-30 revision):
> "A 32A portable charger can be enough for daily Tesla Model 3 home charging if it replaces the energy you use between drives within your available charging time. Before buying, check your existing equipment, your Model 3's AC charging limit (32A for Rear-Wheel Drive; up to 48A for Long Range and Performance per Tesla), and whether your electrical setup supports the charger. A higher-power 48A hardwired option is worth considering when your driving needs and shorter charging windows justify it — and your vehicle trim and installation support it."

### 15. Closing summary is OPTIONAL; disclosure placement follows reader need

Previously required: a Summary H2 at the bottom, and a Disclosure H2 at the bottom. **Both are now optional / minimal.**

**Summary rule:** a closing summary is optional. Include it ONLY when it adds useful synthesis beyond the opening answer. If the TL;DR already covers the decision, remove the Summary — it just repeats specs and introduces broad claims ("functionally equivalent", "any X fits directly") that need their own evidence.

**Disclosure rule:** keep commercial disclosures concise and close to the recommendation they inform. One brief inline note above the first product card is sufficient. No oversized H2 heading. Standard readable text.

Example disclosure (good, used in Tesla Model 3 after 2026-10-30 revision):
> *"WenStorm sells the portable charger featured below. WenStorm is not affiliated with Tesla."*

Example disclosure (NOT recommended):
> `<h2>Disclosure</h2>` + 2-3 paragraph section at the article bottom

The brief inline note serves the reader at the point of decision; the oversized H2 feels formal + boilerplate without informing the reader better.

**For the article ending**, one relevant next step is enough — the exact product variant link for readers whose setup meets the documented requirements. You don't need another explanation of the entire decision; the TL;DR already covered it.

---

## Checklist to apply before publishing any purchase-intent article

Derived from the full set of 13 principles above. Run through this before authorizing publish:

- [ ] Primary buying question and direct answer immediately clear in TL;DR
- [ ] Setup identification covers only the dimensions that can change the recommendation
- [ ] Technical claims cite manufacturer sources with model year/trim/market scope
- [ ] Calculations labeled as calculations, with inputs + assumptions shown
- [ ] Owner accounts attributed with real URL + date; absent if no verified example exists
- [ ] "When this is NOT the right fix" covers meaningful limitations relevant to the primary question
- [ ] Next-step outcomes include "keep what you have" where applicable
- [ ] Specific product variant linked (not generic product URL) with UTM parameters
- [ ] No "default to X amps" advice without supply-side confirmation
- [ ] Product-level evidence gaps scoped to that recommendation only — don't block the whole article
- [ ] Author = actual author or editorial team; no invented credentialed reviewer
- [ ] Matrix tables have ONE clean compatibility note underneath, not per-cell disclaimers
- [ ] Interactive-tool references held to the same evidence standard as text claims
- [ ] No "most third-party guides miss" claims without competitor evidence
- [ ] All internal `/blogs/guides/` and `/products/` links resolve against live Shopify catalog
- [ ] Draft audited via `audit-script.py` with 0 NEEDS_REVISION; UNDETERMINED items noted
- [ ] Owner has explicitly authorized publish (not implied by prior conversation)
