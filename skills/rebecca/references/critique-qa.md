# Critique and quality assurance

The rubric itself (gates G1-G8, ten dimensions, ship bar, file formats) lives in references/scoreboard.md §6-7, shared with Jennifer. This file is how to run a critique well.

## 1. Why the critique is set up this way

- **Self-review talks itself into approval.** A model judging its own output rates it higher than a stranger would. The critic is a fresh context that never sees the designer's reasoning.
- **Absolute scores drift; comparisons hold.** Judges agree far better on "which of these two is better" than on "is this a 7". So from round 2 the critic compares the new round with the best round, blind, in both orders, and the new round must win both.
- **Checklists before numbers.** Gates are pass/fail with evidence. Dimensions use literal anchors (0, 2, 4). A score without evidence is not recorded.
- **Few findings, worst first.** Long lists of small fixes produce churn. Up to five findings per round, using Nielsen severity, standard → gap → fix.
- **Code is a usable signal.** In measured web-design judging, models reading the code agreed with experts about as well as models looking at screenshots. Screenshots are better when available; without a browser, judge from code and say so.

## 2. Running the critic

1. Run the lints first and keep their output: `scripts/design_lint.py`, `scripts/slop_lint.py`, and `scripts/capture.py` (plus `--widths 280 --overflow`) where a browser exists.
2. Spawn a subagent with `assets/templates/critic-prompt.md`. Give it: the goal line from the brief, the artifact path(s), the lint output, screenshots if any, references/scoreboard.md, and from round 2 the best round's artifact. Do not give it the plan, the handoff note or anything that says what the designer intended.
3. It writes `critique.json`. Record it with `scripts/scoreboard.py design critique <name> --from critique.json`; the script rejects a critique with missing gates, missing evidence, or a judge who is the author.
4. Fix only the findings, from the best round. Then `scoreboard.py design next <name>`.

Without subagents (Claude.ai chat): do a separate cold pass with the same prompt, read only the artifact and lint output, and tell the user the critique was not independent.

For flows, add a blind walkthrough: a second fresh subagent gets the screens and the user's goal only and narrates where it would click; every hesitation is a finding.

## 3. Calibration (read before scoring)

- A clean, correct page built from the house tokens with real product UI usually lands 28-32. 36+ means it holds up next to Linear or Stripe side by side.
- A themed "world" page (charts, maps, paper, retro) that hides the product scores ≤ 2 on product_evidence and premium_feel, however well executed.
- Generic three-card features, "Learn more" buttons and a vague headline put copy and goal_clarity at 1-2.
- When unsure between two scores, give the lower one and name what would earn the higher one in `fix`.

## 4. Accessibility floor (WCAG 2.2 AA, quick list)

- Contrast: text 4.5:1 (large 3:1); UI components and meaningful graphics 3:1 (`design_lint.py` checks token pairs; `palette.py matrix` for more).
- Keyboard: everything operable; visible focus not hidden by sticky headers; logical order.
- Targets: at least 24×24 px (2.5.8); 44px recommended on touch.
- Names and roles: labels on inputs, alt text on meaningful images, decorative images hidden, headings in order.
- Motion: reduced-motion path; nothing flashes more than 3 times a second.
- Text resizes to 200% without loss.
- Errors named in text with a fix; no puzzle-only sign-in.

## 5. Pre-delivery checklist

- [ ] The first viewport says what it is, for whom, and what to do next
- [ ] `design_lint.py` and `slop_lint.py` exit 0; every WARN read; allowances quote the user
- [ ] Fresh critique recorded on the scoreboard; ship bar met, or the open findings are listed
- [ ] Every claim is true or labelled as sample; no invented logos, people or numbers
- [ ] App screens: ideal, empty, loading, partial and error states; hover, focus-visible, active, disabled
- [ ] Desktop and mobile checked (screenshots where a browser exists; say so when not)
- [ ] DESIGN.md updated if tokens changed
- [ ] Paid assets: plan approved, outputs rated, spend reported
- [ ] Subtraction pass: one thing removed that did not earn its place
