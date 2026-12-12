# The prototype loop (Jennifer ⇄ Rebecca)

Run this when the user asks Jennifer and Rebecca to work together, to "loop", or for a high-quality prototype of an app's design. Jennifer and Rebecca ship identical copies of this file. One agent can play both roles in turn; the critic is always a fresh context.

Why a loop at all: a single pass converges on generic defaults, and self-review talks itself into approving the work. Measured loops help only with an outside signal (scripts, a separate judge, a blind A/B), they plateau after 2-3 rounds, and the best round is often not the last. So: contract first, strict scoring, keep the best, stop early.

## Loop or solo

`design start --mode loop` (the default) is the Jennifer ⇄ Rebecca loop below: it needs her brief check and her review every round. `--mode solo` is Rebecca alone on a design task the user did not ask Jennifer into: no brief check, no review, the same gates, critic and ship bar. Never fake Jennifer's role to satisfy the script; pick the mode that is true.

## Roles

| Role | Owns | Never does |
|---|---|---|
| Jennifer (PM) | the brief, the first-session scenario, copy truth, the review of goal and claims | visual instructions or mockups; she gives places, actions and content, not layouts |
| Rebecca (designer) | the design plan, tokens, the build, the handoff note | changing the brief's goal or inventing claims |
| Critic (fresh context) | gates, dimensions, findings, the blind A/B | seeing Rebecca's rationale before scoring |

## Files (in the product repo)

```
.skkil/board.json                 scoreboard (script only)
.skkil/progress.md                notes
.skkil/loops/<name>/brief.md      Jennifer's brief (template: assets/templates/design-brief.md in Jennifer)
.skkil/loops/<name>/rNN/          Rebecca's round: index.html (or app files), plan.md, handoff.md
.skkil/loops/<name>/rNN/critique.json, review.json
```

## Steps

`scoreboard.py design next <name>` always says what comes next. Follow it.

1. **Start.** `scoreboard.py design start <name> --goal "<one line>" --max-rounds 3`. Three rounds by default; up to 5 when the user asks to keep going. Past 5, the research shows mostly wasted work.
2. **PLAN (Jennifer).** Write `brief.md`: problem, user by situation, today's workaround and where it fails, the first-session scenario step by step (arrive → import real data → first "aha" → the moment they would pay), 5-7 key screens or sections each with its one job and primary action, realistic sample content (real field names, lengths, numbers, labelled as sample), the five states for each app screen (ideal, empty, loading, partial, error), appetite and no-gos, the pass line, pricing, kill criteria, open questions for design. Check the 11 items honestly and record them: `design brief <name> --from brief-check.json`. A "no" goes back to Jennifer, not around Rebecca.
3. **BUILD (Rebecca).** Round 1 starts with a one-page plan (tokens chosen from the house style, section or screen list with one sentence each, the one signature element, 2 references from the library and what each lends). Then the build, from tokens only. Run `design_lint.py` and `slop_lint.py` until clean, and `capture.py` where a browser exists. Write `handoff.md` (≤ 10 lines: goal, key decisions, where input is wanted). Then `design submit <name> --artifact .../index.html`.
4. **CRITIQUE (fresh critic).** Spawn a subagent (Claude Code) or do a separate pass that reads only: references/scoreboard.md, the artifact files, lint output, screenshots if any. It fills `critique.json`: `"independent": true` (false when the builder had to judge its own work, which raises the ship bar to 35), every gate with evidence, all ten dimensions with evidence and a fix below 4, up to 5 findings, worst first, and, once a best round exists, the blind A/B against it in both orders (no best round yet means no A/B). Record it: `design critique <name> --from critique.json`.
5. **REVIEW (Jennifer).** Goal, copy and truth only: does the headline say what it does, is the primary action the page's one goal, is every claim true or labelled as sample, does the first-session scenario work end to end, are the states there, is the copy specific. Decisions she makes go into `decisions` and join the keep list. Record: `design review <name> --from review.json`.
6. **REVISE / PIVOT / POLISH (Rebecca).** Start from the best round, not the last (or, while no round has passed the gates, from the highest-scoring one). Fix only the listed findings; anything on the keep list stays unless a finding names it; add no new elements unless a finding asks for them (complexity creeps otherwise). After round 1 only, if the critic scored below 24/40, one pivot to a new direction from a different reference is allowed instead of polishing. POLISH is the script's one extra round when the best round ships with severity-2 findings open: fix those findings only, and keep it only if it wins the A/B both ways. "Polish is removal" belongs to the first build; in revisions you change what the findings name and nothing else.
7. **STOP.** The script stops the loop when the ship bar is met (all gates, every dimension ≥ 3, total ≥ 32, no severity 3+, review passes), after 2 rounds that fail to beat the best (counted only once a best round exists), or at the round cap. If no round passed the gates by the cap, deliver the highest-scoring round and say plainly that it did not meet the bar. Deliver the best round, its scores, the open findings, and one line if a middle round won.

## Restate every round

Each new round's prompt carries the brief's one-line goal, the keep list and only the top findings. Not the whole history: long histories drift.

## Running it unattended (Claude Code)

The loop can run as subagents: one for Rebecca's build, one fresh critic per round. The main agent plays Jennifer and runs the script between steps. Write each handoff to the files above so a new session can pick up from `design next`.

## Reporting to the user

Lead with the verdict: which round to use and its score. Then the 2-3 changes that mattered, the open findings, and what was not checked (for example, no screenshots without a browser). Never present a score the script didn't record.
