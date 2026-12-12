# The skkil scoreboard

Jennifer and Rebecca ship identical copies of this file and of `scripts/scoreboard.py`. Both keep one board per product repo in `.skkil/board.json`, written only by the script, plus `.skkil/progress.md` for free notes. Rubric version: `skkil-2026.12`. Scores from another rubric version are shown but never compared.

Contents: 1 Why it is strict · 2 Idea gates · 3 Idea factors and the evidence ladder · 4 Verdicts · 5 Judging protocol · 6 Design gates and dimensions · 7 File formats

## 1. Why it is strict

- An LLM's unaided score of an idea agrees with experts about as often as a coin (43-53%). Its own design looks fine to it. So a number without outside evidence is capped low, and the agent that made something never scores it.
- Yes/no checks before numbers. Each score is derived from evidence the judge can quote.
- The yardstick is frozen. Gates, anchors and caps don't change between rounds; only the candidates and their evidence do. Changing the rubric starts a new version.
- A score can rise only when new evidence arrives. The script rejects a rise with no new source.
- Rounds are append-only. Nobody edits a past score; a better idea gets a new round.

## 2. Idea gates (pass/fail, in order; the first failure drops the idea)

These are skkil's philosophy from research rounds 1-8. Each gate needs one line of evidence; gate 2 needs 3+ urls. Check them in the kill order of idea-rounds.md (founder rule and 7, then 1, 3, 2, the rest): once a gate fails, mark the gates you never reached `"unchecked"` and stop. The script records the failed gate and leaves the factor scores optional; fill them only when the user asked for scores.

1. **One line.** The problem fits one plain sentence a stranger understands, under 160 characters, with no "and".
2. **Proven failure.** Real users already complain that the current tools fail them: 3+ independent public complaints (reviews, forum threads, app-store reviews) with urls, and proof people pay for the job today (a paid competitor's price page, hired help, a paid workaround). Complaints that a paid tool costs too much, or users leaving it for a free app, count *against* a paid-only skkil product: they show the job is being commoditised. They pass gate 2 only alongside failure complaints (bugs, missing jobs, data loss, lock-in).
3. **Not one feature away.** No incumbent can close the gap by shipping one feature. Name the structural reason (business model, platform position, legacy data model, conflict of interest). Check the vendors' own release notes and free OS or government features first: the cheapest kill. "We use an LLM" is not a reason; LLMs are not a moat.
4. **Replacement with import.** skkil replaces the competitor outright, as a platform, and imports the user's data from it in the first session.
5. **No borrowed network.** Works for one user on day one. No marketplace, no social graph, no "once everyone joins".
6. **Platform lets us.** The OS, app store, data source and law allow it (scraping bans, licences like mydata, 변호사법, medical rules).
7. **Software only.** No hardware, no field ops, no sales team, no licence.
8. **Spread test.** The wedge drops into a domain and expands like an ink blob: name 2-3 rings it grows into, each replacing another paid tool. A dead-end niche fails.

**Founder rule** (always): every skkil product is paid from day one. Never free, freemium-forever or open source. State the price. An idea that only works free is dropped.

## 3. Idea factors and the evidence ladder

Seven factors, 1-5 each, total /35. Every factor carries an evidence rung:

| Rung | Evidence | Example |
|---|---|---|
| E0 | Our opinion, a trend, an analogy, any future-tense promise ("I would pay") | "AI makes this possible now" |
| E1 | Desk estimate | market size arithmetic |
| E2 | 1-2 real public complaints with urls | one Reddit thread |
| E3 | 3+ independent complaints with urls, or market data (price pages, competitor revenue, review counts) | 5 store reviews naming the same failure |
| E4 | A commitment from a real person: time, reputation or money | 3 interviewees asked for the beta |
| E5 | Behaviour in our own test with their real data | 4 of 5 testers finished the import and core loop |
| E6 | Payment or retention | paid conversions, Sean Ellis 40%+ |

**Caps (enforced by the script):** scores 1-2 need nothing; 3 needs E3; 4 needs E4; 5 needs E5+. A rung the evidence doesn't support is lowered, and the score is capped with it. A citation the judge cannot open, or that doesn't say what is claimed, is E0.

Score each factor as the highest anchor whose checklist is all "yes" and whose rung cap is met.

- **push_now** (why now). 1 no dated change. 3 a named, dated change (regulation, platform shift, price drop, incumbent shutdown) with a source, affecting the target group. 5 that change is already making named users switch (E5+). Checks: dated event? cited? hits our users directly? people acting on it in the last 6 months?
- **frequency.** 1 yearly or rarer. 3 monthly, from dated complaints. 5 weekly or daily, from observed behaviour or recent "last time" stories. Checks: recurring task? stated by users, not by us?
- **pay_signal.** 1 no spending seen. 3 people pay for a worse substitute (named product and price) or hire help. 5 our own pre-orders or paid pilots. Checks: named paid substitute with price? money or time lost in complaints? money committed to us?
- **accumulating_value.** 1 day 300 is like day 1. 3 the user's data or setup builds up in a way we can name. 5 a test shows use rising with stored data. 
- **low_novelty_tax.** 1 a new category users must learn. 3 replaces a known workflow, with import from the current tool. 5 testers finished import and core loop unaided.
- **reach.** 1 no named channel. 3 a named community, marketplace or search term with measured size. 5 a channel already tested with real sign-ups.
- **skkil_fit.** 1 needs a network, hardware, sales or a licence. 3 pure software, one appetite, paid from day one. 5 also reuses a skkil product, ring or audience, with evidence.

Report as `24/35 (E3,E3,E4,E1,E3,E2,E3)`: total plus the rung per factor, in the order above.

## 4. Verdicts (computed by the script)

| Verdict | Rule | Archive status | Next move |
|---|---|---|---|
| drop | any gate or the founder rule fails, or total < 15 with every factor at E2 or better (researched and still weak) | dropped | record the gate and the reason in one line |
| investigate | any factor at E0-E1, or total < 21 | candidate | name the one piece of evidence that would move it |
| validate | total ≥ 21, every factor E2+ | shortlisted | stage 3: 10 Mom Test interviews, a first-session prototype with real data import |
| go | total ≥ 28, every factor ≥ 3, pay_signal E4+ | active | shape it for design (Jennifer) |

Every verdict other than drop carries a `kill_if` line with a date: the result that would drop it.

## 5. Judging protocol

1. The judge is a fresh context that did not write the idea or build the design: a subagent in Claude Code, or in chat a separate pass that reads only the rubric and the evidence file. Tell it the author is unknown.
2. Inputs: this rubric, the idea or design in a fixed template, the evidence with urls. Never the maker's rationale before scoring.
3. Output order per factor: the checklist answers with quoted evidence, then the rung, then the score. The verdict comes last, after the defects are listed. A defect you listed cannot be waived in the verdict.
4. When unsure, take the lower score. "Seems likely" is not evidence.
5. Use 2-3 judges for anything that will decide money or a build: put the extra judges' factor scores in `judge_scores`. The script keeps the minimum for each factor and flags a spread of 2+ for a human.
6. Ranking among ideas that passed the gates: pairwise, each pair judged in both orders, a win only if both orders agree. Rewrite ideas into the same template and length first.
7. Keep a calibration set: 5-10 past ideas with known outcomes (for skkil: time = active, story-linter = 25/35 candidate, family-medication-hub = dropped at gate 3 because Samsung Health already shows the family whether a parent took their medicine). Re-score them when the rubric or the judge model changes; a shift of more than 1 point means the rubric moved. If an idea you are asked about is already on the board, its past verdict is context, not the answer: score a new round from fresh evidence and say what changed.
8. Round numbers: `scoreboard.py rounds` prints the next one (1 on a new board). A one-idea check is a round of its own.

## 6. Design gates and dimensions

### Gates (all must pass; G8 may be "na" for non-Korean pages)

| Gate | Pass condition | How it is checked |
|---|---|---|
| G1 Tokens only | Every colour, font size, spacing value and radius comes from the tokens; no raw values off the scale | `design_lint.py` |
| G2 Contrast | Body text ≥ 4.5:1, large text and UI ≥ 3:1, in every theme the page ships | `design_lint.py` on token pairs, plus a look at text on images |
| G3 One goal | One primary-styled (filled accent) action per view, and it leads somewhere real (a signup form or dialog on the page, or a real url), not just to #pricing; the H1 says what the product does. App screens: the view title names the view, the primary is the screen's main job, and repeated row actions are secondary or ghost | lint count + judge |
| G4 Real evidence | Product shown as real UI or a faithful mock with realistic, labelled sample data that is true inside its own world (dates match weekdays, a figure agrees everywhere it appears, copy doesn't contradict the brief); no invented logos, testimonials, user counts, ratings or metrics | `design_lint.py` (dates) + judge |
| G5 No slop tells | `slop_lint.py` reports no FAIL | script |
| G6 Responsive | At 390 px: no horizontal scroll, tap targets ≥ 44 px, inputs ≥ 16 px. At 1440 px: no empty half viewport. Desktop-only app screens: 1280-1920 px with no overflow and pointer targets ≥ 28 px; a mobile layout only if the brief asks for one | `capture.py --overflow` where a browser exists, else lint + code reading |
| G7 States and behaviour | Hover, focus-visible and active styles; app screens have empty, loading, error and partial states; every interaction the brief names works (traced in code or run); a skip link, and live regions only for short messages | lint + judge |
| G8 Korean | `lang="ko"`, `word-break: keep-all`, Pretendard, body line-height ≥ 1.6, letter-spacing 0 on body | `design_lint.py` |

### Dimensions (0-4 each, total /40; apply the anchors literally)

| Dimension | 4 | 2 | 0 |
|---|---|---|---|
| goal_clarity | A first-time visitor says what it is and what to do next within 5 seconds of the first viewport | product clear, next action competes | unclear what it is |
| hierarchy | ≤ 3 levels per view, separated by weight and colour as well as size; the eye path is obvious | two elements compete | everything the same weight |
| typography | One family (+ mono for data), ≤ 6 sizes on the page, negative display tracking, body 16-18 px at 1.4-1.6 (Korean 1.6-1.75), measure 45-75 characters, no widows | minor off-scale or loose measure | several families, arbitrary sizes |
| spacing | One scale; each level of relationship ≥ 1.5× the one below; section padding ≥ 96 px desktop | mostly consistent, some cramped groups | uniform or random gaps |
| color_restraint | Tinted neutrals + one accent used only for actions, links, focus and state; no pure #000/#fff text | accent leaks into decoration | many colours or meaningless gradients |
| surfaces | Hairline borders, layered soft shadows, concentric radii (child ≤ parent), aligned to the grid | one inconsistent radius or shadow | heavy borders and shadows, misaligned |
| product_evidence | Real UI shown large and crisp, with realistic data, tied to the claims around it | product small or generic | no product |
| copy | Specific and short (headline ~6 words), no hype or rhetorical questions, action labels name the outcome | some generic phrases | buzzwords, "Learn more" everywhere |
| interaction | Feedback within 100 ms, transitions ≤ 200 ms on transform/opacity, reduced motion respected, the core action works | some jank or `transition: all` | bouncy or decorative motion, dead buttons |
| premium_feel | Placed side by side with Linear, Vercel or Stripe pages, it holds up | clean but forgettable | looks like a template or AI output |

**Ship bar:** all gates pass, no dimension below 3, total ≥ 32/40, no finding of severity 3+, and Jennifer's review passes (loop mode). A self-judged critique (`"independent": false`, the builder's own cold pass) needs total ≥ 35: builders over-score their own work by a few points, and our blind tests showed it.

**Polish:** when a round meets the ship bar with severity-2 findings still open and rounds remain, the script allows one POLISH round that fixes only those findings. It replaces the shipped round only if it wins the blind A/B both ways.

**No best yet:** while no round has passed every gate there is nothing to compare against, so there is no A/B and no "2 rounds without beating the best" stop; revise from the highest-scoring round until a round passes the gates or the round cap is reached.

**Findings** use Nielsen severity (0 not a problem, 1 cosmetic, 2 minor, 3 major, 4 catastrophe) and the format standard → gap → fix, with evidence (a selector, a value, a region). Send at most 5 per round, worst first; cosmetic findings wait until no severity 2+ remains.

**A/B:** from round 2, the critic compares the new round with the best round blind ("Design 1" and "Design 2", no rationale, no annotations), twice with the order swapped. The new round replaces the best only if it wins both orders, passes the gates and doesn't fail a gate the best passed.

## 7. File formats

`score.json` for `idea score`:

```json
{
  "gates": {"1": {"pass": true, "evidence": "Freelancers can't see which client ate their week"},
            "2": {"pass": true, "evidence": "Toggl reviews: timers forgotten", "urls": ["https://...", "https://...", "https://..."]},
            "3": {"pass": true, "evidence": "Toggl sells to teams; planning would cannibalise its seat model"},
            "4": {"pass": true, "evidence": "imports Toggl and Clockify CSV"}, "5": {"pass": true, "evidence": "single user"},
            "6": {"pass": true, "evidence": "no OS limits"}, "7": {"pass": true, "evidence": "software"},
            "8": {"pass": true, "evidence": "rings: invoicing, client portal, quarterly review"}},
  "founder_rule": {"pass": true, "price": "$6/month after a 14-day trial"},
  "factors": {"pay_signal": {"score": 3, "rung": "E3", "evidence": [{"claim": "Toggl Track Starter $10/user/month", "url": "https://...", "kind": "market"}]}},
  "judge_scores": {"judge-b": {"pay_signal": 3}},
  "kill_if": "fewer than 3 of 10 interviewees track time weekly, by 2027-01-31",
  "note": "one line"
}
```

Evidence `kind`: complaint, market, commitment, behaviour, payment, estimate, opinion. Mark an item `"new": true` when it is evidence from this round.

`brief-check.json` for `design brief` (Jennifer's design-ready checklist, each true or false):
`{"path": "docs/brief.md", "items": {"problem": true, "user": true, "workaround": true, "first_session": true, "screens": true, "states": true, "appetite_nogos": true, "success_line": true, "pricing": true, "kill_criteria": true, "open_questions": true}}`

`critique.json` for `design critique` (the fresh critic):

```json
{"judge": "critic-r2", "independent": true,
 "gates": {"G1": {"pass": true, "evidence": "design_lint: 0 FAIL"}, "G8": {"pass": "na", "evidence": "English page"}},
 "dims": {"hierarchy": {"score": 3, "evidence": ".hero h1 52px/600 vs .lede 20px", "fix": "drop the second outlined button"}},
 "findings": [{"severity": 3, "where": "pricing", "standard": "one highlighted plan", "gap": "all three cards look the same", "fix": "highlight Pro with the accent border", "evidence": ".plan:nth-child(2)"}],
 "ab": {"vs_round": 1, "order1": "this", "order2": "this"},
 "keep": ["hero layout: headline left, live week grid right"]}
```

(Every gate G1-G8 and all ten dimensions must be present; the example is shortened. `independent` is true only for a critic that never saw the build or its reasoning. `ab` is required once a best round exists, and only then.)

`review.json` for `design review` (Jennifer; goal, copy and truth, not visual craft):
`{"checks": {"headline_says_what": true, "one_goal": true, "claims_true": true, "scenario_covered": true, "states_present": true, "copy_specific": true}, "findings": [], "decisions": ["price shown as sample"]}`
