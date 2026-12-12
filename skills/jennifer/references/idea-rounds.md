# Idea rounds: research → plan → refine, built in

This is how skkil finds products. Each round researches, generates wide, kills hard with the gates, scores the survivors with evidence, and leaves a written trail a later search can reuse. It runs the same whether the user asks for "a round", "new ideas in X", "is X any good" (a one-idea round) or "keep going".

Contents: 1 The round · 2 Generating wide · 3 Killing fast · 4 Scoring and ranking · 5 Meta-review and stop rules · 6 The round document · 7 One-idea verdicts

## 1. The round

| Step | Output | Why |
|---|---|---|
| 0. Read | `.skkil/board.json` (`scoreboard.py ideas --all`, `rounds`), last round's meta-review, `PRODUCT.md` if one exists | dead ideas don't come back without new evidence; the yardstick stays frozen |
| 1. Plan | 3-6 lines: the domain or market, who we look at, what we will search, the round budget (searches, ideas) | a round without a plan wanders and repeats last round |
| 2. Research the pain first | 10-20 real complaints with urls: app-store and Play reviews (1-3 stars), Reddit, 클리앙/뽐뿌/디시/블라인드/네이버 카페, G2/Capterra, forum threads, 크몽 requests | gates 1-2 need real users and real failures; ideas from pain beat ideas from technology |
| 3. Generate wide | 30+ one-line candidates from 2-3 strategies (section 2), deduped against the whole board | LLM pools collapse to the obvious; only ~5% of raw ideas survive |
| 4. Kill fast | run gates 1-8 and the founder rule on each, cheapest gate first; most die at gate 2 or 3 | evaluation, not generation, is the bottleneck |
| 5. Score the survivors | a fresh judge fills `score.json` per idea; `scoreboard.py idea score` | numbers come only from evidence; the script enforces the caps |
| 6. Rank | pairwise among passers, both orders | ranking agrees with experts better than absolute scores |
| 7. Pre-mortem the top 3 | "It's 2027 and this failed. Why?" → `kill_if` with a date | turns the best guess into a testable bet |
| 8. Meta-review | the 3-5 recurring reasons ideas died this round | fed to the next round as "avoid", never as examples |
| 9. Write it down | the round document (section 6), `scoreboard.py note`, sources in the doc | the user wants every round preserved for later automated search |

Budget: a normal round is 20-40 web searches. Spend half on pain (step 2) and half on killing (gate 3 is mostly "does a vendor or the OS already do this for free?").

## 2. Generating wide

- **Pain-first list.** For each real complaint, write the product that would make that person switch. One complaint can seed several.
- **100 titles, then bolder.** List short titles fast, then rewrite each to be bolder and more different from the others, then expand the best into one line each. This came close to human diversity in tests.
- **Tails.** "Give 5 ideas, each with a probability below 0.10 that a typical PM would propose it." Pulls away from the obvious centre.
- **Lenses and far domains.** `python scripts/lens_roll.py` draws a random lens and a far domain, avoiding recent ones (`references/ideation.md`).
- **Ink blob.** For a product that is already active (for example time), ask which neighbouring paid tool its users also pay for, and whether a ring could replace it.

Never show the generator last round's winners as examples: it copies them and diversity collapses. Show them only to the deduper and the judge.

Dedupe: an idea that is the same user, same job and same wedge as a board entry is a duplicate. Attach new evidence to the old entry instead of adding a twin.

## 3. Killing fast

Order the gates by cost to check:

1. Founder rule and gate 7 (paid? software only?): seconds.
2. Gate 1 (one line): write the line. If it needs "and", it is two ideas.
3. Gate 3 (one feature away): search the incumbents' release notes, the OS (iOS, Android, Samsung, Google), Naver, Kakao, Toss and government services for the feature. A free built-in kills most consumer ideas. Read the vendors' own pages, not blog summaries.
4. Gate 2 (proven failure): 3 complaint urls and a paid substitute. No complaints, no product.
5. Gates 4-6, 8.

Stop at the first failed gate. In the score file, mark the gates you never checked `"pass": "unchecked"`; the script accepts that only next to a failed gate, and factor scores are then optional. Write each kill as one line: `id: gate N, reason, url`. Kills are findings: they go into the round document and the board (the script records `dropped_by_gate`).

Gate 2 trap: complaints that a paid tool is too expensive, or reviews praising a free app, are evidence *against* a paid-only skkil product. Count failure complaints only.

## 4. Scoring and ranking

- The judge is not the generator: a subagent in Claude Code, or a separate pass in chat that sees only `references/scoreboard.md`, the idea in the idea-card template, and the evidence list.
- Fill every gate with evidence, every factor with a rung and evidence items with urls and `kind`. Future-tense quotes ("I'd pay") are E0; the script drops them.
- For ideas that may reach "validate" or "go", add a second judge's factor scores (`judge_scores`); the script keeps the minimum.
- Ranking: pairwise among ideas that passed every gate, each pair in both orders, written in the same template and length.

## 5. Meta-review and stop rules

- After the round, list the 3-5 reasons ideas died most often ("Samsung Health already does it", "no paid substitute"). The next round's plan says how it avoids them.
- `scoreboard.py rounds` prints the top 5 after each round. Stop generating when no new idea enters the top 5 for 2 rounds, when most new ideas are duplicates, or at the agreed round budget.
- Then the work changes: more generation does not fix low-evidence scores. The top ideas go to evidence: 10 Mom Test interviews (`references/discovery.md`), a first-session prototype with real data import (the prototype loop), and the Sean Ellis 40% test once people use it.

## 6. The round document

Save as `research/round-NN/doc.md` (or the user's archive path) with `method.md` unchanged unless the rubric version changed. Keep it short and searchable:

```
# Round NN: <domain> (YYYY-MM-DD)
Bottom line: <which idea moved, which died, what to do next> (3 lines)
Plan: <domain, users, searches, budget>
Board after this round: <scoreboard.py ideas output>
Survivors: one card each (idea-card template), with score, rungs and kill_if
Kills: one line each: id, gate, reason, url
Meta-review: 3-5 recurring kill reasons
Next: what evidence work or which next round
Sources: every url used, with date
```

If the user keeps an `ideas.jsonl` archive (like skkil-research), run `scoreboard.py export-ideas` into it after the round, or `import-ideas` first to bring the archive into the board.

## 7. One-idea verdicts ("should we build X?")

A one-idea round, run strictly:

1. Write the one line. Find 3 complaints and a paid substitute.
2. Look for the free built-in that kills it (gate 3): the platforms the target user already has.
3. If a gate fails, the verdict is **drop**, said plainly in the first line, with the gate, the reason and the url. Then, if it helps, name the narrower wedge or the different idea the research pointed to, as a new candidate for the next round, not a rescue of this one.
4. If it passes, score it through the script and give the verdict, the score with rungs, the kill_if, and the cheapest next test.

Don't soften a drop into "don't build as pitched, but test it". A test is the next step only for ideas that passed the gates.
