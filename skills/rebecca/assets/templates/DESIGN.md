# DESIGN.md (design memory)

This file is the design memory for the project. Every agent session reads it before designing and
updates it when a durable decision changes. Surface-specific overrides live in `.design/surfaces/<surface>.md`
and win over this file for that surface only.

## 1. Product truth
- **What it is (one sentence, user's words):**
- **Who uses it, where, under what light (the scene):**
- **The job it does (JTBD):** When ___, I want to ___, so I can ___.
- **User promise per key surface:** landing: ___ / onboarding: ___ / main screen: ___
- **Proof we actually have (real numbers, customers, quotes, screenshots):**
- **Claims we must NOT make:**
- **Category default (the page every competitor ships) and its predictable opposite (both are the rut):**

## 2. Direction (skkil house style unless the user asked for an expressive brand)
- **Base:** `assets/house/tokens.css` (Rebecca's skill folder) and references/house-style.md.
- **What changes for this product, with one reason each:** accent hue ___ / font ___ / light or dark ___
- **Hero:** which real product screen, in which state, with which sample data.
- **Signature element:** the one product detail done exceptionally well (not a theme).
- **Exemplars and what each lends:** ___ / ___
- **What we said no to:** defaults deliberately avoided.
- Expressive brand work only: seed key from `creative_roll.py`, own-world description, story.

## 3. Tokens (source of truth; the CSS custom properties win over prose)
Copy the `:root` block in use here, or point to the file that holds it. Record contrast for every text pair
(`design_lint.py` prints failures; `palette.py matrix` prints the full matrix).

| token | value | role | contrast |
|---|---|---|---|
| --bg / --surface / --surface-2 | | grounds | |
| --text / --text-2 / --text-3 | | text | on --bg x.x:1 |
| --accent / --on-accent / --accent-text | | actions, focus, links | |
| --success / --warning / --danger | | states | |

- Type: one family (+ mono for data); sizes only from --text-*; display 600, tracking -0.03 to -0.045em
- Spacing: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160 (--space-1 … --space-11)
- Radius: 8 / 12 / 16, concentric; shadows only on floating layers
- Motion: 120-200ms on transform and opacity; reduced-motion path

## 4. Illustration & asset system
- Medium (pixel / clay 3D / cute 2D / photo / ...):
- Character bible (if any): shape language, proportions in heads, palette hexes, outline weight, accessories, do/don't
- Canonical reference assets (library ids): A-____ (front), A-____ (3/4) ...
- Generation defaults: provider/model, background (#00B140 flat for keying), sizes
- Post-processing recipe applied to every raster (e.g. palette-map -> grain 0.04):

## 5. Voice
- If `.vanessa/voice.md` exists, it is the full voice and tone guide; keep this section as a summary that points to it.
- Voice: ___ (from the voice deck or custom). Vocabulary we use: ___ Words we never use: ___
- Error / empty / success patterns:

## 6. Platform notes
- Web: ___   iOS: ___ (Liquid Glass on controls layer only)   Android: ___   Flutter: ___   Desktop: ___

## 7. Allowances (where the brief overrides slop rules) -> mirrored in .design/slop-allow.json
| rule | reason quoted from the brief |
|---|---|

## 8. Decision log & tried log (newest first)
- YYYY-MM-DD: decision / what was tried and rejected and why
