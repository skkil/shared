# Reference library: what the bar looks like, in numbers

Pick 2 references per design and say what each lends ("Linear's dimmed chrome so the week grid leads"; "Apple's section rhythm for the story"). Borrow principles and proportions, never logos, copy, illustrations or exact layouts. Values were measured from each company's own CSS or design files in December 2026; third-party extractions are marked.

## Vercel (official agent-facing design file, vercel.com/design.md)
- Geist Sans + Geist Mono. Weights 400 body, 450 headings, 500 labels, 600 sparingly.
- Headings (px size/line-height): 72/72, 64/64, 56/56, 48/56, 40/48, 32/40, 24/32. Tracking -0.06em at 40-96 px, -0.04em at 24-32, -0.02em below. Body 16/24, compact 14/20, labels 13/18. Prose 60-68 characters.
- Light: bg #FFF (#FAFAFA secondary), text #171717, secondary #4D4D4D, hairline #EAEAEA. Dark: #000, #EDEDED, #A1A1A1, #2E2E2E.
- "Design in monochrome; use colour only when it adds meaning to state, action or data."
- Spacing 4-based: 4…120; each level of relationship ≥ 1.5× the one below. Radius 6 controls, 8 surfaces. No ornamental shadows.
- Marketing: hero 64 px (40 mobile), section headings 48-56, header 64 tall, buttons 40 in hero, content ≤ 1400, section padding 96-120 (64 mobile). The first viewport shows headline, one paragraph and the primary action.
- No stock imagery, decorative AI illustration, abstract shapes or fake screenshots. With no product visual, show the real command, a diff or a mechanism diagram.
- **Lends:** restraint, monochrome discipline, exact type steps.

## Linear (official posts + third-party token extraction)
- Inter Variable / Inter Display, `"cv01","ss03"`; weights 400, 510, 590; never 700.
- Display 72/1.0/-0.022em, 64, 48; H1 32/1.13; body 16/1.5, large 18/1.6.
- Dark surfaces step up in lightness: #08090a, #0f1011, #191a1b, #28282c. Text #f7f8f8, #d0d6e0, #8a8f98, #62666d. Borders rgba(255,255,255,.05-.08). Indigo #5e6ad2 only for actions.
- Radius 6 buttons, 8 cards, 12 panels. Sections ≥ 80 px. Width ~1200.
- 2025 refresh: "structure should be felt, not seen"; chrome dimmed so content leads; fewer, smaller icons; no coloured icon backgrounds; themes generated from 3 inputs (base, accent, contrast) in LCH.
- **Lends:** app chrome that recedes, dark-mode surfaces, density done calmly.

## Stripe (official colour post + third-party token extraction)
- Colour ramps built in CIELAB so every hue shares one lightness curve; colours 5+ steps apart pass 4.5:1.
- sohne-var; hero 56/1.03/-0.025em; section 32/1.1; body 16-18/1.4. Headings navy #061b31, body #64748d, accent #533afd, borders #e5edf5.
- Shadows blue-tinted and layered: `0 30px 45px -30px rgba(50,50,93,.25), 0 18px 36px -18px rgba(0,0,0,.1)`. Radius 4-8. Width ~1080. `tnum` on money.
- **Lends:** tinted shadows, colour-system rigour, numbers that look trustworthy.

## Apple product pages (live CSS)
- Headline 96/1.04/600/-0.015em; 64/1.06; 48/1.08; intro 21/1.38; body 17/1.47/-0.022em.
- Section padding-top 160 (128 tablet, 90 mobile); content ≤ 980; 70 px between headline and intro. One idea per section.
- Korean pages: `body:lang(ko){line-height:1.747; letter-spacing:0; word-break:keep-all}`, headlines 1.155.
- **Lends:** vertical rhythm, one idea per section, big calm headlines, Korean typesetting.

## Raycast, Superhuman, Things (productivity apps)
- Raycast: "fast, simple, delightful"; the central control made larger; a bottom action bar showing shortcuts; one icon style.
- Superhuman: actions under 100 ms, optimistic UI with undo instead of spinners, shortcuts shown in the command palette, colour only for status and focus, 150-200 ms animation, onboarding as practice on synthetic data (secondary source).
- **Lends:** speed as a feeling, keyboard-first app screens, onboarding by doing.

## Toss-style Korean product writing and layout (observed practice)
- Pretendard-like grotesque, generous line-height, big friendly numbers, one blue accent, white space over boxes.
- Copy: short 해요체 sentences, one message per screen, concrete amounts.
- **Lends:** Korean consumer tone, money shown clearly, one action per screen.

## Common recipe (what all of them share)

| Property | At the bar |
|---|---|
| Families | one grotesque (+ mono); Korean: Pretendard |
| Display | line-height 1.0-1.1, tracking -0.015 to -0.06em, weight 500-600 |
| Body | 16-18 px, 1.4-1.6 (Korean 1.6-1.75), tracking 0 |
| Measure | 60-70 characters |
| Width | prose ~980, layout 1080-1400 |
| Section padding | 96-160 desktop |
| Spacing | 4/8 base; levels ≥ 1.5× apart |
| Radius | 4-8 controls and cards, 12-16 panels |
| Borders | 1 px hairlines, often translucent |
| Shadows | layered, soft, tinted; none on dark (step lightness) |
| Colour | tinted neutrals + one accent for actions and state |
| Hero | the real product UI |
