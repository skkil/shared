# Changelog

All notable changes to the `skkil` plugin. Versions follow `version` in
`.claude-plugin/plugin.json`; each release is tagged `skills-v<version>`.

## 0.5.2

- Rebecca: size the core object's parts by use (narrower weekend and away columns), draw the product's key comparison on the object itself (plan and actual on the same block), keep prototype controls outside the product chrome, give inverted surfaces (toasts, popovers, dark bars) their own button styles, and let empty states promise only features that exist.
- Rebecca: the behaviour and truth pass checks every button variant inside toasts, popovers and dark bars; `design_lint.py` adds an inverse-button warning for a button that sets only its text colour inside an inverted container.

## 0.5.1

- Rebecca: a behaviour and truth pass before every critique (each interaction the brief names traced or run, sample dates and figures consistent, copy that never contradicts the offer); a broken required interaction or a false detail is a severity-3 finding.
- Rebecca: `design_lint.py` adds date-weekday, inline-script syntax (with node), outside-click closers that misfire on re-rendered menus, re-rendered live regions, tables without a mobile layout and a missing skip link.
- Rebecca: the landing problem section shows the moment it hurts as an artefact from the user's world; the hero shows the core object the product is named for.
- Scoreboard: G4 now covers internally true sample data and G7 covers working interactions; the critique summary prints its gate result correctly.

## 0.5.0

- Jennifer and Rebecca: add the shared skkil scoreboard (`scripts/scoreboard.py`, `references/scoreboard.md`, identical in both skills): idea gates and the founder rule, evidence-capped factor scores, min across judges, no rise without new evidence, append-only rounds; design gates G1-G8, a 10-dimension /40 rubric, fresh-critic scoring, blind A/B in both orders, keep-the-best and stop rules.
- Jennifer and Rebecca: add the prototype loop (`references/prototype-loop.md`): Jennifer briefs and reviews, Rebecca builds, a fresh critic scores, `scoreboard.py design next` decides the next step.
- Jennifer: rebuilt around skkil's philosophy, with idea rounds (`references/idea-rounds.md`), one-idea verdicts that drop on a failed gate, a design-ready brief template and a gate-by-gate idea card.
- Rebecca: rebuilt around a clean, product-first house style (`references/house-style.md`, `references/exemplars.md`, `assets/house/tokens.css`) and a build loop of plan, tokens, lint, fresh critique and fix.
- Rebecca: add `design_lint.py` (tokens, spacing and type scale, token contrast, one primary action, viewport, focus, motion and Korean typesetting checks).
- Scoreboard: `--mode solo` for Rebecca-only design loops; critiques state whether the judge was independent, and a self-judged critique needs 35/40 to ship; a POLISH round for severity-2 findings left on a shipped round; no A/B or "two misses" stop until a round passes every gate; unchecked gates after a failed one; `rounds` prints the next round number.
- Rebecca: the house style is grammar, not a brand: each product picks its own accent and one content material, the landing hero lets visitors try the core promise, and primary buttons open a real next step. `design_lint.py` adds radius scale, dead call-to-action, input-border contrast and many-primaries checks; the house tokens add `--border-input` and `--radius-xs`.
- Jennifer: `doc_lint.py` ignores quoted text and Korean words that merely contain a vague word, and accepts the "sample" label.
- Rebecca: `slop_lint.py` no longer flags Inter or Geist; critique, critic prompt and DESIGN.md template move to the scoreboard rubric. Studio work (assets, 3D, video, mascots) is unchanged.

## 0.4.0

- Rebecca: add refinement passes (bolder, quieter, distill, polish, harden, clarify, adapt, delight) as concrete moves.
- Rebecca: `slop_lint.py` gains `--tokens` (DESIGN.md color drift), `--github` annotations, stale-allowance reporting and a `scale-from-zero` rule.
- Rebecca: `capture.py` captures 1440/768/390 by default and adds `--overflow` for horizontal-scroll detection.
- Rebecca: interaction-frequency motion budget, one-trait rule for directions, pre-component token checkpoint, blind UX walkthrough.
- Rebecca: add `blender.py` and `references/blender.md` for real 3D modeling in headless Blender: previews, mesh checks, GLB export, turntables.
- Rebecca: add `draw.py` and `references/generative-art.md` for seeded code painting: ink wash, flow fields, contours, hatching.
- Rebecca: add `video_check.py` for encode checks, loop seams, frame sheets, safe zones and delivery re-encodes.
- Rebecca: `palette.py` gains `roles` (contrast-solved palettes) and `cvd` (color-blindness simulation).
- Rebecca: `slop_lint.py` gains layout-animation, outline-none, clickable-div, timer-animation, perpetual-motion and hover-no-transition rules.
- Rebecca: procedural three.js, exploded views and perf budgets; dembrandt token extraction; logo sheets at 16/32 px; component registry gates.

## 0.3.0

- Add `vanessa`, the writer skill.
- Point Jennifer's docs handoffs at Vanessa and have her answer Vanessa's clarification requests.
- Have Rebecca defer voice to `.vanessa/voice.md`, take Vanessa's visual briefs, and ask Vanessa for copy inside designs.

## 0.2.0

- Add `jennifer`, the product-manager skill.

## 0.1.0

- Add `rebecca`, the lead-designer skill.
