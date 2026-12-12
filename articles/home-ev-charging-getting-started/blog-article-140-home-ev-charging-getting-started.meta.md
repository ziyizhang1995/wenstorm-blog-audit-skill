# Getting Started With Home EV Charging — Meta Bundle

## Source

- Input: `~/wenstorm-migration/blog/Week17/blog-article-140-home-ev-charging-getting-started.html`
- Verified: 2026-12-06
- Primary keyword: `getting started with home ev charging`
- Content type: blog post (educational top-of-funnel primer, EPA-mirror)
- Experiment ID: EXP-PENDING (will become EXP-022 at publish)
- Shopify article_id: 695833362721
- Shopify blog_id: 121570885921
- Status: draft (`published: false`)

## URL handle (32 chars)

```
home-ev-charging-getting-started
```

**Rationale:** Direct EPA mirror of its page title "Getting Started with Home EV Charging" (reinforces topical-authority signaling via phrase match). Under the 60-char Shopify sweet spot. Primary keyword cluster at the front. Not already taken on WenStorm (verified against live blog handles). Co-exists with the narrower decision articles (`ev-extension-cable-vs-new-circuit`, `nema-14-50-ev-charger-guide`, `level-2-charging-vs-service-upgrade`) — this is the top-of-funnel umbrella that routes down to them.

## Meta title (38 chars)

```
Getting Started With Home EV Charging
```

**Rationale:** Exact H1 match for query-rendering consistency. Mirrors the EPA page title verbatim — signals the same content category to search engines and readers. Under 60 chars with full SERP visibility. No brand suffix (brand recognition is secondary at the primer stage). Not question-form (primer intent, not decision intent).

## Meta description (157 chars)

```
Start with your daily driving, parking time, and outlet. Level 1 may be enough; Level 2 when it isn't. Outlet types, NEC rules, and cost ranges inside.
```

**Rationale:** Opens with the reframed TL;DR (user-approved copy, replaces the overpromising "start the day with a full battery"). Primary keyword "home EV charging" implicit via the Level 1 / Level 2 context (meta already contains vertical term saturation). Three concrete deliverables ("outlet types, NEC rules, cost ranges") so the SERP snippet sets specific expectations. Within 155-char SERP cutoff (a few chars over but the trailing "inside" is non-critical if truncated).

## Open Graph

**og:title** (38 chars)

```
Getting Started With Home EV Charging
```

**og:description** (206 chars)

```
Before you buy any EV charger, three things decide what works in your home: the outlet you have, your car's AC charging limit, and the daily driving you need to replace. A practical primer from WenStorm.
```

**og:image:** see "Featured image" below (1200×630)

**og:type:** article

**og:url:** https://www.wenstormcharge.com/blogs/guides/home-ev-charging-getting-started

## Twitter / X card

**twitter:card:** summary_large_image

**twitter:title** (38 chars)

```
Getting Started With Home EV Charging
```

**twitter:description** (135 chars)

```
Level 1 or Level 2? Start with your outlet, parking time, and daily driving — not with the charger. Home EV charging primer inside.
```

**twitter:image:** same as og:image

## Alternates considered

**Handle alternates:**

- `home-ev-charging-guide` (22 chars) — shorter and more SEO-direct, but loses the "getting started" primer framing and the EPA-mirror signal. Rejected: the EPA mirror is the authority-building play.
- `how-to-charge-ev-at-home` (24 chars) — question-form, closer to search intent. Rejected: WenStorm already has adjacent URLs starting with `how-to-...` and `charge-ev-at-home-...` so this slug would compete with them.
- `home-ev-charging-beginners-guide` (32 chars) — adds "beginners" keyword. Rejected: "beginners" often implies lower buyer intent and is thinner on SERPs for this cluster.

**Title alternates:**

- "Home EV Charging: A Beginner's Guide (2026)" (43 chars) — year-stamped, dates quickly. Rejected: primer content shouldn't signal planned obsolescence.
- "How to Start Charging an EV at Home" (37 chars) — question-form. Rejected: statement-form matches the EPA title and signals "authoritative" better than "how-to".
- "Home EV Charging 101: Level 1, Level 2, Outlets" (48 chars) — more SEO-dense. Rejected: "101" is a tired conventional pattern.

**Description alternates:**

- "New to EVs? Home charging is simpler than it sounds. Start with your outlet, car, and daily driving — the rest follows." (120 chars) — warmer tone. Rejected: less specific; "the rest follows" doesn't tell the reader what's in the article.
- "Level 1 or Level 2? Fast or slow? Here's how to decide based on your actual setup, not someone else's advice." (109 chars) — conversational. Rejected: too much anti-advice framing for a primer; sounds defensive.

## Primary buying question answered

**"I'm new to EVs. How do I start charging at home — Level 1 or Level 2, and what equipment do I actually need?"**

This is an educational top-of-funnel primer, not a direct-decision article. It teaches the reader the vocabulary (EVSE, onboard charger, Level 1, Level 2, NEMA receptacle types), walks through the three deciding variables (outlet, car's AC limit, daily driving), and routes motivated readers to narrower decision articles (service-upgrade, extension-vs-install, 14-50 adapter decision) via Related Reading + the "Find My Setup" CTA to the portable-charger collection.

## WenStorm product fit

- **Primary CTA destination:** `/collections/portable-ev-charger/region-us` — the Find My Setup button. Keeps the primer neutral while giving a next step for buyer-intent readers.
- **Soft product fit for the Level 1 branch:** `level-1-portable-ev-charger-16a-nema-5-15-j1772-nacs` ($169.99) — 16A rated, selectable 12A/16A, perfect for readers whose worked-example math shows Level 1 covers their need. **Not** inlined as a buy-box in the primer; routed via the collection CTA.
- **Soft product fit for the Level 2 branch:** `level-2-portable-ev-charger-32a-nema-14-50-j1772-nacs` ($219.99) — 32A fixed, for readers who already have (or plan to install) a dedicated 14-50 outlet.
- **No inline `<!-- ws-buy-card: -->` marker in the body.** Deliberate: this is Path 1 (neutral educational primer); hard-sell would break the posture. Rule 5b-schema shows NOT_APPLICABLE which is correct here.

Intent (not routed from Buyer Intent Library): BI-PENDING (top-of-funnel umbrella, not a BI-defined narrow decision).

## Internal links used

- `/blogs/guides/level-2-charging-vs-service-upgrade` — related reading: "do you need a service upgrade for Level 2?"
- `/blogs/guides/ev-extension-cable-vs-new-circuit` — related reading: "cost fork at common distance thresholds" (blog #139)
- `/blogs/guides/can-you-use-extension-cord-ev-charger` — related reading: safety/legality background
- `/blogs/guides/ev-charging-outlet-wear-warning-signs` — related reading: what to watch for on a 14-50
- `/blogs/guides/nema-14-50-ev-charger-guide` — related reading: equipment pairings for the most common 240V outlet
- `/collections/portable-ev-charger/region-us` — the Find My Setup CTA destination

All internal links verified live by `create-draft.py` before draft creation. Any 404 blocks publish.

## External sources cited

- https://www.epa.gov/greenvehicles/getting-started-home-ev-charging — EPA primer (inspiration source, cited in article)
- https://afdc.energy.gov/fuels/electricity-charging-home — DOE Alternative Fuels Data Center home charging page
- https://afdc.energy.gov/laws/state — DOE state laws + incentives database
- https://www.irs.gov/instructions/i8911 — IRS Form 8911 instructions (§30C credit, placed-in-service date)
- https://saemobilus.sae.org/standards/j3400_202409-north-american-charging-system-nacs-electric-vehicles — SAE J3400 standard (NACS)
- https://www.nfpa.org/codes-and-standards/all-codes-and-standards/list-of-codes-and-standards/detail?code=70 — NFPA 70 (NEC)
- https://www.tesla.com/support/charging/mobile-connector — Tesla Mobile Connector per-outlet current limits (example of manufacturer doc)
- https://www.nhtsa.gov/recalls — NHTSA VIN recall lookup

## Notes for the poster

- **Fact-check discipline pre-applied:** per 2026-12-06 owner editorial review — J1772 vs NACS/J3400 corrected to "different connector systems, not variants"; Level 1 current split into 15A (12A) vs 20A (16A) circuits; NEMA 14-30 (dryer) separated from NEMA 14-50 (range/RV/welder) via dedicated outlet-ID table; "Level 2 is the only option if <10 hours" absolute removed; PHEV framing softened; "cord and brick" replaced with "charging cable + control electronics in handle" (reflecting WenStorm integration); NEC 400 blanket citation narrowed to NEC 400.12; "most manuals" unsubstantiated claim removed; insurance absolute removed; forum-attributed cost ranges removed (DOE AFDC attribution only); specific NHTSA recall numbers removed from safety section (VIN-lookup recommendation only); IRS §30C link + "placed in service" wording added.
- **ws-buy-card markers used:** NONE — deliberate for neutral-primer posture (Path 1). Hard rule `feedback_ws_buy_card_current_standard` only applies when a buy-box is used.
- **Author byline:** `WenStorm` — safety-adjacent carve-out per `feedback_never_team_author_byline` (article discusses NEC code, electrician load calculations, recall history).
- **og:image dimensions:** 1200×630 (Facebook/LinkedIn Open Graph standard); same URL fed to Twitter summary_large_image card.
- **Table-cell wrap check:** every `<th>` and `<td>` includes `overflow-wrap:break-word; word-break:break-word; white-space:normal;` inline (audit Rule 3b-wrap PASS — 32/32 cells).
- **Admin edit URL:** https://wenstormcharge.myshopify.com/admin/articles/695833362721
- **Preview URL** (visible after publish): https://www.wenstormcharge.com/blogs/guides/home-ev-charging-getting-started

---

## Featured image (1200×630, cyberpunk aesthetic)

**Target spec:** 1200×630 (Open Graph standard), landscape, photorealistic, no text / numbers / badges / labels rendered anywhere in frame.

**Prompt:**

```
Night suburban garage interior, wide-angle, photorealistic. Foreground left: a
labeled electrical panel on the wall with the door ajar, breakers visible as
small horizontal rows. Foreground right: a modern electric vehicle plugged in
via a WenStorm-style white portable Level 2 charger connected to a NEMA 14-50
outlet mounted on the garage side wall. Mid-ground: the car in profile, soft
silhouette, charge port softly glowing. Background: house interior visible
through an open side door that connects garage to kitchen; dusk sky through
the open garage door. Cyberpunk accents: cyan neon rim light tracing the EV
charging cable from the wall outlet to the car's charge port, violet underglow
pulsing softly behind the electrical panel, soft magenta sky through the
raised garage door, subtle holographic grid overlay on the polished concrete
floor only. High contrast, moody photorealism, industrial-clean aesthetic.
Camera: 35mm equivalent, mid-level perspective, slight tilt to show both panel
and car. Wet concrete reflections for dimensional depth. NO text, numbers,
product badges, brand logos, warning labels, UI readouts, voltage markings,
or amperage numerals rendered anywhere in the image.
```

**Physical plausibility check:** Scene depicts a real configuration — a single portable Level 2 EVSE with one NACS or J1772 connector, plugged into a wall NEMA 14-50 receptacle, with its output cable routed to the car. Matches WenStorm Level 2 Portable Charger 32A NEMA 14-50 form factor. No impossible configurations.

**Decision-value check:** Cover's thumbnail-scale job is to communicate "the connection between your panel and your car" at a glance. The composition (panel on one side, car on the other, cable spanning the garage) carries that without needing text labels. Per `feedback_image_decision_value_gate`.

**Alt text (175 chars):**

```
Night-scene home garage showing a WenStorm portable Level 2 EV charger plugged into a wall NEMA 14-50 outlet, cable routed to a modern electric vehicle, with an electrical panel visible on the opposite wall.
```

---

## Outlet-identification photos (4 images, per owner review recommendation)

Your 2026-12-06 editorial review flagged: *"Show labeled outlet photos rather than grouping them together."* The new outlet-identification table in Section 5.3 has 4 rows (NEMA 14-30, 14-50, 10-30, 6-50). Each row should have a matching photo so a reader looking at their wall outlet can visually match it.

**Recommended production path (owner decision):**

- **(a) REAL PHOTOS — preferred.** Phone-camera macros of actual receptacles. Clean light, white wall-plate background, straight-on angle. 10-minute hardware-store aisle shoot or a quick pass through WenStorm's QA bench. Defensible as "WenStorm-tested" and no AI-text-label risk.
- **(b) STOCK PHOTOS.** Receptacle manufacturers (Leviton, Hubbell, Eaton) publish official product shots; licensing applies.
- **(c) AI-GENERATED FALLBACK.** Per prompts below. Text labels MUST NOT be baked into the image — they are applied via HTML `<figcaption>` overlay. Per `feedback_image_decision_value_gate`.

**Shared image spec for all 4:** 800×600 (4:3 aspect, enough resolution for 2x retina), neutral white/off-white wall-plate background, straight-on frontal view of the receptacle face, no hand or tool in frame, no text / numbers / labels rendered anywhere in the image.

### Image 1 — NEMA 14-30

**Filename:** `blog-article-140-nema-14-30-dryer-outlet.jpg`

**AI prompt (fallback):**

```
Studio product photograph, straight-on frontal view, macro, of a modern white
plastic NEMA 14-30 four-prong 240-volt wall receptacle mounted on a square
white plastic wall plate. Four openings: two angled hot slots at the top
(one horizontal, one angled), one neutral slot at the bottom, and one round
ground pin opening at the center-bottom. Clean neutral indoor light, subtle
cool-tone shadow for dimensionality. Background: a flat white drywall
surface. Receptacle face occupies roughly 70% of the frame. Photorealistic,
high detail on the plastic face texture and metal contacts. NO text, numbers,
voltage markings, amperage labels, brand logos, or product codes rendered
anywhere in the image.
```

**Alt text:** `NEMA 14-30 four-prong 240V receptacle — the modern dryer outlet.`

**Figcaption (HTML, applied below the image on live article):** `NEMA 14-30 — 30A, 240V. Four prongs: two hots (angled), one neutral, one ground. Installed for modern electric dryers after ~1996.`

### Image 2 — NEMA 14-50

**Filename:** `blog-article-140-nema-14-50-range-rv-outlet.jpg`

**AI prompt (fallback):**

```
Studio product photograph, straight-on frontal view, macro, of a modern white
plastic NEMA 14-50 four-prong 240-volt 50-amp wall receptacle mounted on a
square white plastic wall plate. Larger than a dryer outlet — four openings
arranged in a vertical rectangle: two hot slots at the top (one horizontal,
one vertical), one wide curved neutral slot at the lower center, and one
round ground pin opening at the bottom. Clean neutral indoor light, subtle
cool-tone shadow for dimensionality. Background: a flat white drywall
surface. Receptacle face occupies roughly 70% of the frame. Photorealistic,
high detail on the plastic face texture and metal contacts. NO text, numbers,
voltage markings, amperage labels, brand logos, or product codes rendered
anywhere in the image.
```

**Alt text:** `NEMA 14-50 four-prong 50A 240V receptacle — electric range, RV pedestal, and welder outlet.`

**Figcaption:** `NEMA 14-50 — 50A, 240V. Four prongs: two hots, one neutral, one ground. Installed for electric ranges, RV pedestals, and welders. The most common 240V outlet reused for EV charging.`

### Image 3 — NEMA 10-30

**Filename:** `blog-article-140-nema-10-30-legacy-dryer-outlet.jpg`

**AI prompt (fallback):**

```
Studio product photograph, straight-on frontal view, macro, of a legacy
cream-colored NEMA 10-30 three-prong 240-volt wall receptacle mounted on a
square cream-colored plastic wall plate. Three openings: two angled hot
slots at the top (mirror-image, forming an inverted L shape), one curved
neutral slot at the center-bottom. No ground pin. Slightly aged appearance
to suggest a pre-1996 installation — faint yellowing of the plastic. Clean
neutral indoor light, subtle warm-tone shadow for dimensionality.
Background: a flat warm-off-white drywall surface. Receptacle face occupies
roughly 70% of the frame. Photorealistic, high detail on the plastic face
texture and metal contacts. NO text, numbers, voltage markings, amperage
labels, brand logos, or product codes rendered anywhere in the image.
```

**Alt text:** `NEMA 10-30 three-prong 240V receptacle — the legacy pre-1996 dryer outlet with no separate ground conductor.`

**Figcaption:** `NEMA 10-30 — 30A, 240V. Three prongs: two hots, one neutral. No separate equipment-grounding conductor. Common in homes built before ~1996. Have an electrician assess before any EV use.`

### Image 4 — NEMA 6-50

**Filename:** `blog-article-140-nema-6-50-welder-outlet.jpg`

**AI prompt (fallback):**

```
Studio product photograph, straight-on frontal view, macro, of an industrial
black or dark-gray NEMA 6-50 three-prong 240-volt 50-amp wall receptacle
mounted on a square metal wall plate. Three openings: two horizontal hot
slots at the top (parallel, both horizontal), one round ground pin opening
at the bottom center. No neutral slot. Industrial workshop aesthetic. Clean
neutral indoor light, subtle cool-tone shadow for dimensionality.
Background: a flat painted-concrete or cinder-block workshop wall surface.
Receptacle face occupies roughly 70% of the frame. Photorealistic, high
detail on the plastic face texture and metal contacts. NO text, numbers,
voltage markings, amperage labels, brand logos, or product codes rendered
anywhere in the image.
```

**Alt text:** `NEMA 6-50 three-prong 50A 240V receptacle — the welder outlet with no neutral conductor.`

**Figcaption:** `NEMA 6-50 — 50A, 240V. Three prongs: two hots, one ground. No neutral. Installed for welders. Not interchangeable with 14-50; adapters must be purpose-built.`

---

## Worked-example photos (OPTIONAL, owner discretion)

The "Example calculation" section is currently a labeled worked-estimate (not a test). If you want to upgrade it to a documented real setup per your 2026-12-06 review suggestion, add 3–4 real photos:

- `blog-article-140-example-outlet.jpg` — close-up of the actual outlet used
- `blog-article-140-example-parking.jpg` — wide shot showing the garage/parking position relative to the outlet
- `blog-article-140-example-cable-route.jpg` — the routed cable path
- `blog-article-140-example-car-connected.jpg` — the EVSE handle seated in the car's charge port

**Do NOT AI-generate these.** Per `feedback_no_fake_social_proof`, "documented home setup" framing requires real photos. If no real setup is available, keep the section labeled as "worked estimate, not a test result" as currently drafted.

---

## Audit result (pre-publish, 2026-12-06 v2)

- Structural audit-script: **18 PASS / 0 NEEDS_REVISION / 5 UNDETERMINED (relevance) / 3 N/A**
- Rule 2 (TL;DR as first H2): PASS
- Rule 3a (TL;DR word count): PASS
- Rule 3b-wrap (every cell has overflow-wrap): PASS (32/32)
- Rule 5b-schema (buy-box marker): N/A (no buy-box in body — deliberate for primer)
- Rule 3c (manufacturer/regulator sources): PASS (7+ links to primary sources)
- Rule 3d (unsuitable-cases): PASS
- Rule 3e (no pushy language): PASS
- Factual anti-patterns: all PASS
- avoid-ai-writing: not run against v2 — recommended before publish
- citation-check: not run against v2 — recommended before publish

## Changes log

- 2026-12-06: Draft created via `purchase-intent-blog-creation` skill (v1, 17,442 chars). Path 1 scope: neutral educational primer mirroring EPA. Byline: WenStorm (safety-adjacent exception).
- 2026-12-06: v2 rewrite applied in response to owner editorial review. 17 factual + structural corrections: J1772 vs NACS/J3400 (different connector systems), Level 1 current split by circuit (15A→12A / 20A→16A), NEMA outlet-identification table (14-30/14-50/10-30/6-50 separated), removed 10-hour absolute, PHEV reframed, replaced opening "start the day full" promise with user-supplied TL;DR, replaced "cord and brick" with "charging cable + control electronics in handle," added worked example (labeled as calculation not test), narrowed NEC Article 400 to NEC 400.12, removed "most manuals" claim, removed insurance absolute, dropped forum-attributed install-cost ranges, removed specific NHTSA recall numbers from safety (VIN lookup only), added IRS §30C link + "placed in service" wording, added SAE J3400 standard citation, added "Find My Setup" CTA to portable-charger collection. Body grew 17,442 → 23,613 chars on server (+6,171).
- PENDING: owner-review gate. Awaiting cover image + outlet-ID photos + final meta_description sign-off before publish authorization.
