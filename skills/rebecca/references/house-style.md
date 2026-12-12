# skkil house style

The default for every skkil surface: modern, professional, clean. Calm, precise, confident; generous whitespace; one accent. A visitor should know in five seconds what the product does and what to do next, and should enjoy staying.

This is the common recipe of the pages that set the bar (Linear, Vercel, Stripe, Apple, Raycast, Toss), measured from their own CSS and design files (`references/exemplars.md`). The tokens are in `assets/house/tokens.css`; a product's own `.design/DESIGN.md` may change values, never the rules.

**The house style is grammar, not a brand.** It fixes how things are built (one goal, scales, contrast, restraint). It does not make every skkil product look alike. In a blind test, a page built straight from the house tokens lost to an older page with its own identity, because it read as "a SaaS template". So every product picks two things of its own, each with a one-line reason in DESIGN.md:

- **Its accent**, from the product's world (a writing tool's ink, a finance tool's ledger green, a time tool's signal orange). Ship the house blue only when the product has no brand yet, and say so in the handoff.
- **One content material**: the surface the product is about, rendered with care. A manuscript in a serif for a writing tool, a ruled ledger for accounting, a week grid for time. Only the material may use a second family, declared as `--font-material` and used only inside the product visual.

Contents: 1 Principles · 2 Type · 3 Colour · 4 Space and layout · 5 Surfaces · 6 Landing pages · 7 App screens · 8 Pricing, trust, onboarding · 9 Motion and interaction · 10 Korean · 11 Common misses

## 1. Principles

1. **One page, one goal.** Every page or screen exists for one action. One primary button per view; everything else is secondary (outlined or ghost) or a link.
2. **Show the product working.** The hero is the real product UI with realistic data, big and crisp, and on a landing page it does the core promise once: the visitor types, pastes, drags or presses one thing and sees the result (text in → corrections out, a CSV row → a filled week). A working moment beats any screenshot. Not illustrations, not abstract shapes, not a stock photo, not a div mockup with grey bars.
3. **Hierarchy with weight and colour, not only size.** Three levels per view at most: primary text, secondary text (lighter colour, same size), meta.
4. **Monochrome first.** Tinted neutrals do the work. One accent marks actions, links, focus and selected state. Colour carries meaning, never decoration.
5. **Space is the luxury.** Start with too much whitespace and remove some. Each level of relationship is at least 1.5× the space of the level inside it.
6. **Structure is felt, not seen.** Hairline borders only where they clarify; separation by spacing and a background step first.
7. **Spend boldness in one place.** One signature element per page (the live product demo, a precise data visual, a striking headline). Everything around it is quieter.
8. **Every action leads somewhere real.** The primary button opens the next step on the page (an inline signup form or a dialog with email and plan) or goes to a real url the brief gives. Never to `#pricing`, `#top`, `#`, or a `/trial` that doesn't exist in a one-file prototype. `design_lint.py` flags these.
9. **Every claim is true.** No invented logos, testimonials, user counts, ratings or metrics. Sample data is labelled "sample" / "예시".

## 2. Type

- **One family.** Latin: Inter (or Geist). Korean or mixed: Pretendard Variable (its Latin is Inter, so mixed text needs no size fixes). A mono (Geist Mono, JetBrains Mono, SF Mono) only for code, numbers in tables, shortcuts.
- **Scale (px, desktop → mobile):** display 64 → 40 · h2 40 → 30 · h3 20 · lede 20 · body 16-17 · small 14 · label 13. At most six sizes on a page. Use `clamp()` for display and h2.
- **Display:** weight 600 (never 700+ on big type, never below 400), line-height 1.0-1.1 for Latin (Korean display: 1.2-1.3, see §10), tracking -0.03 to -0.045em. h2: 1.1, -0.025em. h3: 1.3, -0.01em.
- **Body:** 16-17 px, line-height 1.5-1.6, tracking 0, colour `--text-2` for long text so headings lead.
- **Measure:** 60-70 characters (`max-width: 65ch` Latin, `36em` Korean). Ledes ≤ 2 lines on desktop.
- **Numbers:** `font-variant-numeric: tabular-nums` wherever numbers are compared (tables, timers, prices).
- **Inline marks** (highlights, corrections, mentions inside a sentence) stay inline: `display: inline`, `box-decoration-break: clone`, padding no more than 2px 0. A button or `inline-block` inside running text breaks the line into boxes; give a clickable mark `role="button"` and `tabindex="0"` on an inline element instead.
- **Details:** curly quotes and the real ellipsis; `text-wrap: balance` on headings, `pretty` on paragraphs; no widows in headlines; no all-caps labels except tiny table headers (+0.04em then).

## 3. Colour

- **Neutrals:** a ramp tinted slightly toward the brand hue (chroma 0.003-0.012 in OKLCH). Background near-white, never pure #fff for large areas if the brand is warm or cool; text never pure #000 (use ~#111-#1a1a1a or a tinted equivalent).
- **Text tokens:** `--text` (headings, primary), `--text-2` (body, secondary, ≥ 4.5:1 on every surface), `--text-3` (meta, captions, ≥ 4.5:1 for small text; only large text may drop to 3:1).
- **Accent:** one hue, chosen for the product (a deliberate blue, green, violet, orange are all fine when chosen). Used for the primary button, links, focus ring, selected and progress states, and one highlight in the product visual. Provide `--accent`, `--accent-hover`, `--on-accent` (≥ 4.5:1), `--accent-soft` for tinted backgrounds.
- **Status:** success, warning, danger, each with a soft background, always with a non-colour cue (icon or text).
- **Dark mode** when the product's use scene calls for it (developer tools, night use): step surfaces up in lightness instead of shadows; borders translucent white 6-10%; text #EDEDED-ish, never pure white.
- **Never:** purple-to-blue gradients, gradient text, glows, coloured icon tiles, grey text on coloured backgrounds (tint it instead).

## 4. Space and layout

- **Scale (px):** 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160. Nothing else.
- **Relationships:** label → its field 8; items in a group 12-16; groups 24-32; blocks 48-64; sections 96-160 desktop, 64-96 mobile.
- **Page:** content max 1200 px (prose 640-720), gutters 24 (desktop) / 20 (mobile), 12-column grid desktop, 4 mobile. Header 64 px.
- **First viewport:** headline, one sentence of lede, the primary action and the product visual are all visible at 1440×900 and the top of the product visual at 390×844. Something peeks in at the bottom so the page doesn't end visually.
- **Hero shapes:** centred (headline over a wide product frame) or split (copy left in 5 columns, the working product right in 7, at 1440 px; stacked on mobile with copy first). Choose the split when the product moment is interactive, so the visitor can read and try side by side.
- **Alignment:** a strong left edge or a deliberate centred axis, not both mixed in one section. Everything snaps to the grid.
- **Rhythm:** vary section shape (full-width product, two-column text + visual, a table, a single quote) rather than repeating one card grid.

## 5. Surfaces

- **Radius:** controls 8, cards 12, large panels 16, pills only for badges or tags. Nested radius is concentric: inner = outer − padding.
- **Borders:** 1 px hairline in `--border` (light ≈ 7-9% black, dark ≈ 8-10% white).
- **Shadows:** layered and soft, tinted toward the neutral hue: a 1-2 px contact shadow plus a long low-opacity ambient one. Only on things that float (menus, dialogs, the hero product frame). Cards on the page use a border or a background step, not a shadow.
- **Product frames:** the real UI in a simple window frame (hairline border, radius 12-16, soft shadow), at a size where its text is readable.
- **Icons:** one set (Lucide, Phosphor or the platform's), one stroke width (1.5-2), 16-20 px in UI. No icon tiles, no emoji as icons.

## 6. Landing pages

A good skkil landing page in order (cut what the product can't fill truthfully):

1. **Header:** logo left, 3-5 nav links, sign in, the primary action repeated (small).
2. **Hero:** headline ~6 words saying what it does for whom (not a slogan), one-sentence lede with the specific mechanism, primary action ("Start 14-day trial") with the price or "no card" detail under it, and the real product, large and working (§1.2). Optional secondary link ("See how it works"). The primary action opens a signup form or dialog on the page.
3. **The problem in the user's words:** one short section naming today's workaround and where it fails. Specific, not dramatic. Show the moment it hurts as an artefact from their world (the reader comment that caught the mistake, the invoice that undercharged, the timer left running overnight), labelled as sample. In blind tests that one artefact made a page memorable where a paragraph made it generic.
4. **How it works:** 3-4 steps of the first session (import → see → act), each with a real crop of the product, not icons.
5. **The signature:** one deeper section that only this product can show (an interactive demo, the key screen in detail, a before/after with their own data).
6. **Proof that is true:** a working demo, a precise spec table, the changelog, the founder's name, a guarantee, the privacy stance. No invented logos or quotes.
7. **Pricing** (section 8), then a short FAQ answering the real doubts (import, data ownership, cancel, refunds).
8. **Final call to action** repeating the hero action, and a plain footer.

Copy rules: concrete nouns and verbs from the product's domain; action labels name the outcome ("Import your Toggl CSV", "Start trial"), never "Get started" or "Learn more"; no rhetorical questions, no "Not X. Y." patterns, no hype words, no em-dash cadence. Headlines are sentence case.

## 7. App screens

- **Layout:** a left sidebar (navigation, 220-260 px) or a top bar, a content area with a clear title row (title, key filter, one primary action top-right), and an optional inspector panel. Density is moderate: body 14-15 px in data-dense UI, row height 36-44 px.
- **The core object is the hero:** the week grid, the list, the document. Give it most of the screen; put controls at its edges. Size its parts by use (weekend columns narrower when the week is a work week, the active row taller) rather than splitting space evenly.
- **The product's key comparison lives on the object.** If the product is about plan against actual, draft against setting, budget against spend, draw both on the same block or row (a hatched overrun, a dashed early finish, a strike for "didn't happen"), readable without a legend. A thin side bar or a separate chart that needs a legend lost every blind comparison it was in.
- **Prototype controls stay outside the product.** A state switcher or "sample" toggle floats in a small labelled panel at a screen corner, outside the app's own header and navigation, so the screen still reads as the real product.
- **Keyboard and speed:** shortcuts shown in menus and tooltips; optimistic updates with an undo toast instead of spinners; command palette (⌘K) for power users when it fits.
- **States for every key screen:** ideal; empty first-use (what goes here, how it fills, a direct action or sample data); loading (skeletons after ~200 ms, never "no data" while loading); partial (sparse data that still guides the next step); error (what happened, what to do, input kept). A prototype shows them via a small "state" switcher labelled as a prototype control.
- **Realistic sample data:** real-looking names, lengths and numbers for the domain, labelled as sample. No "Lorem", "John Doe", "Acme". It must be true inside its own world: weekdays match dates, totals add up, the same number agrees on every screen.
- **The critical object fits its content.** The block, row or card the user must act on now (the block that just ended, the flagged sentence) is sized for its text and controls at the narrowest supported width; give it a minimum height or an expanded state rather than clipping.
- **Feedback:** every action changes something visible within 100 ms; destructive actions confirm or offer undo.
- **Inverted surfaces get their own button styles.** A button inside a dark toast, popover or bar needs its own colour and background pair (for example `--on-inverse`, `--inverse-2`). Overriding only the text colour keeps the base button's light background: white text on white, an Undo nobody can see.
- **States promise only what exists.** An empty or error state offers actions the brief gives (import from the tools it names, add the first item), never an integration or feature the product doesn't have.

## 8. Pricing, trust, onboarding

- **Pricing (skkil is paid only):** one to three plans, named for who they're for, one highlighted. Monthly and yearly toggle with the monthly equivalent. Say what the trial includes and what happens when it ends, whether a card is needed, how to cancel, the refund policy. Price examples in a design are labelled sample when the price isn't final.
- **Trust:** the real product, the price shown plainly, data export and import, privacy and where data lives, a named founder or team, the changelog. Never fake proof.
- **Onboarding:** no tutorial carousels. Import first (their real data from the tool they're leaving), then the core action on their own data, then the "aha" screen. Practice on clearly labelled sample data when there's nothing to import yet.

## 9. Motion and interaction

- Transitions 120-200 ms, ease-out (`cubic-bezier(.2,.8,.2,1)`), on `transform` and `opacity` only. Never `transition: all`.
- Hover only inside `@media (hover: hover)`; hover, active and focus are stronger than rest. Focus: a 2 px accent ring with offset, on `:focus-visible`.
- One orchestrated moment at most (the hero product animating its key interaction once). Content is visible without JavaScript and without scrolling triggers.
- `prefers-reduced-motion: reduce` removes movement and keeps the end state.
- Buttons ≥ 40 px tall on desktop, ≥ 44 px tap targets on mobile; inputs 16 px+ on mobile so iOS doesn't zoom.

## 10. Korean (when the page or app is in Korean)

- `<html lang="ko">`; font stack `"Pretendard Variable", Pretendard, -apple-system, BlinkMacSystemFont, system-ui, "Apple SD Gothic Neo", sans-serif` (load the dynamic-subset build from the jsDelivr CDN).
- `word-break: keep-all; overflow-wrap: break-word;` on body, so words don't split mid-syllable-block.
- Body line-height 1.6-1.75, headings 1.2-1.3. Letter-spacing 0 on body; display about half the Latin negative tracking (-0.01 to -0.02em).
- Measure 35-45 Korean characters (`max-width: 36em`); mobile 30-40.
- Weights 400 / 500 / 600 / 700; never below 400 for Hangul on screens.
- Korean copy reads like Korean product writing (Toss, 당근): short, 해요체 for consumer products, concrete; not translated English. Prices as "월 9,900원".

## 11. Common misses (each one has cost a past design points)

| Miss | Fix |
|---|---|
| A themed "world" (aviation chart, matchbox label, riso zine) carrying the page | the product carries the page; the theme at most flavours one detail |
| Two or three accent colours, or the accent used for decoration | one accent, only for actions and state |
| Display type at 700-800 with positive or no tracking | 600, tracking -0.03 to -0.045em |
| Hero with no product, or a product too small to read | product large, real data, readable |
| Every section the same card grid | vary section shape by content |
| Grey text that fails contrast for "elegance" | `--text-2`/`--text-3` that pass 4.5:1 |
| Fake proof ("Trusted by 10,000 freelancers") | true proof or none |
| Several equal buttons in the hero | one primary, one quiet secondary at most |
| Section padding 48-64 px on desktop | 96-160 px |
| Korean text breaking mid-word, tight line-height | keep-all, 1.6-1.75 |
| The house tokens shipped as-is: correct, forgettable, "a SaaS template" | the product's own accent and content material, each with a reason |
| A hero that only describes, while the product could be tried right there | one working product moment in the hero |
| Primary button to `#pricing`, `#` or a page that doesn't exist | an inline signup form or dialog, or the brief's real url |
| Highlights inside a sentence built as buttons, so the line breaks into boxes | inline element, `box-decoration-break: clone` |
| Input borders too faint to find the field | `--border-input` (≥ 3:1 against the background) |
| A demo control that doesn't do what it says (a menu that closes when you pick an option) | trace or run every interaction before the critique |
| Sample dates with the wrong weekday, totals that disagree between sections | check the sample world for truth like real data |
| Copy that contradicts the offer ("paid from day one" beside "14 days free") | say it once, the same way: "14-day trial, then $6/month" |
| A week planner whose hero shows one day as a list | the hero shows the core object the product is named for |
| No skip link; a whole draft inside `aria-live`; wide tables scrolling sideways on phones | skip link; short live messages; tables stack into labelled rows |
| App screen: actual shown as a thin side bar with a five-item legend | plan and actual drawn on the same block |
| Prototype state switcher in the app's own header | a labelled prototype panel outside the product chrome |
