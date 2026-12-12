#!/usr/bin/env python3
"""scoreboard: the one writer of skkil's shared scoreboard (.skkil/board.json in the product repo).

Jennifer and Rebecca ship byte-identical copies of this script and of references/scoreboard.md.
Scores go in only through this script, so the rules in references/scoreboard.md hold mechanically:
gates before numbers, evidence caps on every factor, min across judges, no score rise without new
evidence, append-only rounds, a blind A/B before a design round can replace the best one.

Ideas
  scoreboard.py init
  scoreboard.py import-ideas research/ideas.jsonl        merge an existing ideas.jsonl archive
  scoreboard.py idea add --id time --name Time --problem "one line" [--market --segment --wedge --kind]
  scoreboard.py idea score ID --round 9 --from score.json [--date 2026-12-12] [--dry-run]
  scoreboard.py idea show ID
  scoreboard.py ideas [--all]                            leaderboard, best verdict first
  scoreboard.py rounds                                   top 5 per round, the stop rule and the next round number
  scoreboard.py export-ideas out.jsonl

Design loop (Jennifer plans and reviews, Rebecca builds, a fresh critic scores)
  scoreboard.py design start NAME --goal "one line" [--max-rounds 3] [--mode solo|loop]
                                                         solo: Rebecca alone (no brief check, no review); loop: with Jennifer
  scoreboard.py design brief NAME --from brief-check.json
  scoreboard.py design submit NAME --artifact path/index.html [--author rebecca] [--note "..."]
  scoreboard.py design critique NAME --from critique.json [--dry-run]
  scoreboard.py design review NAME --from review.json [--dry-run]
  scoreboard.py design next NAME                         prints PLAN, BUILD, CRITIQUE, REVIEW, REVISE, PIVOT or STOP
  scoreboard.py design show NAME
  scoreboard.py designs

  scoreboard.py note "free text for the progress log"

--root DIR picks the folder that holds .skkil (default: the nearest parent with .skkil, else the current folder).
Exit code 1 on any rejected write; the message names the rule and the fix.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

RUBRIC = "skkil-2026.12"
GATES = [str(n) for n in range(1, 9)]
GATE_NAMES = {
    "1": "one line problem",
    "2": "proven failure (3+ real complaints and payment proof)",
    "3": "not one feature away (structural reason)",
    "4": "replacement with import",
    "5": "no borrowed network",
    "6": "platform lets us",
    "7": "software only",
    "8": "spread test (drop, rings, domain)",
}
FACTORS = ["push_now", "frequency", "pay_signal", "accumulating_value", "low_novelty_tax", "reach", "skkil_fit"]
RUNGS = ["E0", "E1", "E2", "E3", "E4", "E5", "E6"]
FUTURE = re.compile(r"\b(would|will|i'?d|might|could) (pay|use|buy|switch|try|subscribe)\b|있으면 (쓸|살)|쓸 것 같|살 것 같", re.I)
STATUS = {"drop": "dropped", "investigate": "candidate", "validate": "shortlisted", "go": "active"}
VERDICT_ORDER = {"go": 0, "validate": 1, "investigate": 2, "drop": 3}

DESIGN_GATES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"]
DESIGN_GATE_NAMES = {
    "G1": "tokens only", "G2": "contrast", "G3": "one goal", "G4": "real evidence, no fake proof",
    "G5": "no slop tells", "G6": "responsive", "G7": "states", "G8": "Korean typesetting",
}
DIMS = ["goal_clarity", "hierarchy", "typography", "spacing", "color_restraint", "surfaces",
        "product_evidence", "copy", "interaction", "premium_feel"]
BRIEF_ITEMS = ["problem", "user", "workaround", "first_session", "screens", "states", "appetite_nogos",
               "success_line", "pricing", "kill_criteria", "open_questions"]
REVIEW_CHECKS = ["headline_says_what", "one_goal", "claims_true", "scenario_covered", "states_present", "copy_specific"]
SHIP_TOTAL = 32
SELF_SHIP_TOTAL = 35
MAX_ROUNDS_CAP = 6


class Reject(Exception):
    pass


def today():
    return dt.date.today().isoformat()


def find_root(arg):
    if arg:
        return Path(arg).resolve()
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".skkil").is_dir():
            return p
    return here


def board_path(root):
    return root / ".skkil" / "board.json"


def load(root, create=False):
    path = board_path(root)
    if not path.exists():
        if not create:
            raise Reject(f"no scoreboard at {path}. Run: scoreboard.py init (or pass --root to the product repo)")
        return {"version": 1, "rubric": RUBRIC, "ideas": {}, "designs": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def save(root, board):
    path = board_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(board, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)


def log(root, line):
    path = root / ".skkil" / "progress.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(f"- {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} {line}\n")


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Reject(f"{path} does not exist")
    except json.JSONDecodeError as e:
        raise Reject(f"{path} is not valid JSON: {e}")


def urls_of(items):
    out = []
    for it in items or []:
        if isinstance(it, dict) and isinstance(it.get("url"), str) and it["url"].startswith("http"):
            out.append(it["url"].strip())
        elif isinstance(it, str) and it.startswith("http"):
            out.append(it.strip())
    return out


def usable_evidence(items, warnings, where):
    kept = []
    for it in items or []:
        if not isinstance(it, dict):
            it = {"claim": str(it), "url": str(it) if str(it).startswith("http") else ""}
        claim = str(it.get("claim", ""))
        if FUTURE.search(claim):
            warnings.append(f"{where}: '{claim[:60]}' is a future-tense promise; it counts as E0 and was not counted")
            continue
        kept.append(it)
    return kept


def rung_supported(rung, items):
    kinds = {str(i.get("kind", "")).lower() for i in items}
    urls = set(urls_of(items))
    level = RUNGS.index(rung)
    if level <= 1:
        return True, ""
    if level == 2 and not urls:
        return False, "E2 needs at least one real source with a url"
    if level == 3 and not (len(urls) >= 3 or ("market" in kinds and urls)):
        return False, "E3 needs 3+ independent sources with urls, or market data (kind: market) with a url"
    if level == 4 and "commitment" not in kinds:
        return False, "E4 needs a commitment item (kind: commitment): time, reputation or money a real person gave"
    if level == 5 and "behaviour" not in kinds:
        return False, "E5 needs a behaviour item (kind: behaviour) from our own test with real data"
    if level == 6 and "payment" not in kinds:
        return False, "E6 needs a payment or retention item (kind: payment)"
    return True, ""


def score_idea(idea, data, rnd, date):
    errors, warnings = [], []
    gates_in = data.get("gates") or {}
    gates, failed, unchecked = {}, None, []
    for g in GATES:
        entry = gates_in.get(g)
        if not isinstance(entry, dict) or "pass" not in entry:
            errors.append(f"gate {g} ({GATE_NAMES[g]}) is missing; give {{\"pass\": true|false|\"unchecked\", \"evidence\": \"...\"}}")
            continue
        if entry["pass"] in (None, "unchecked"):
            gates[g] = "unchecked"
            unchecked.append(g)
            continue
        if not str(entry.get("evidence", "")).strip():
            errors.append(f"gate {g}: evidence is empty; quote what decided it")
        passed = entry["pass"] is True
        if g == "2" and passed and len(set(urls_of(entry.get("urls")))) < 3:
            errors.append("gate 2 passes only with 3+ distinct complaint urls in \"urls\"; otherwise mark it failed")
        gates[g] = "pass" if passed else "fail"
        if not passed and failed is None:
            failed = g
    if unchecked and failed is None:
        errors.append(f"gates {', '.join(unchecked)} are unchecked; \"unchecked\" is allowed only after another gate failed")
    founder = data.get("founder_rule") or {}
    if "pass" not in founder:
        errors.append("founder_rule is missing: {\"pass\": true, \"price\": \"what it costs from day one\"}; skkil sells nothing free")
    elif founder.get("pass") and not str(founder.get("price", "")).strip():
        errors.append("founder_rule passes only with a stated price")
    founder_ok = bool(founder.get("pass"))

    factors_in = data.get("factors") or {}
    others = data.get("judge_scores") or {}
    prev = latest_round(idea)
    scores, rungs, ev_out, spread_flags = {}, {}, {}, []
    gate_dead = failed is not None or not founder_ok
    for f in FACTORS:
        entry = factors_in.get(f)
        if entry is None:
            if not gate_dead:
                errors.append(f"factor {f} is missing")
            continue
        try:
            s = int(entry.get("score"))
        except (TypeError, ValueError):
            errors.append(f"{f}: score must be an integer 1-5")
            continue
        if not 1 <= s <= 5:
            errors.append(f"{f}: score {s} is outside 1-5")
            continue
        rung = str(entry.get("rung", "")).upper()
        if rung not in RUNGS:
            errors.append(f"{f}: rung must be one of {', '.join(RUNGS)}")
            continue
        items = usable_evidence(entry.get("evidence"), warnings, f)
        ok, why = rung_supported(rung, items)
        while not ok and RUNGS.index(rung) > 0:
            warnings.append(f"{f}: {why}; rung lowered from {rung}")
            rung = RUNGS[RUNGS.index(rung) - 1]
            ok, why = rung_supported(rung, items)
        cap = 2 if RUNGS.index(rung) < 3 else min(5, RUNGS.index(rung) if RUNGS.index(rung) < 5 else 5)
        if s > cap:
            warnings.append(f"{f}: score {s} needs a higher rung than {rung}; capped at {cap}")
            s = cap
        judged = [s]
        for judge, js in others.items():
            if f in js:
                try:
                    judged.append(int(js[f]))
                except (TypeError, ValueError):
                    errors.append(f"judge_scores.{judge}.{f} must be an integer")
        final = min(judged)
        if max(judged) - min(judged) >= 2:
            spread_flags.append(f)
        if prev and prev.get("rubric") == RUBRIC and f in (prev.get("score") or {}):
            before = prev["score"][f]
            if final > before:
                old = set(urls_of((prev.get("evidence") or {}).get(f)))
                new = set(urls_of(items)) - old
                kinds = {str(i.get("kind", "")).lower() for i in items if i.get("new")}
                if not new and not kinds:
                    errors.append(f"{f}: rises {before} -> {final} without new evidence; add the new source (a url not cited before, or an item marked \"new\": true)")
        scores[f], rungs[f], ev_out[f] = final, rung, items
    if errors:
        raise Reject("\n".join(errors))

    total = sum(scores.values()) if len(scores) == len(FACTORS) else None
    low_rung = [f for f, r in rungs.items() if RUNGS.index(r) <= 1]
    if failed is not None:
        verdict, dropped = "drop", failed
    elif not founder_ok:
        verdict, dropped = "drop", "founder"
    elif total is not None and total < 15 and not low_rung:
        verdict, dropped = "drop", None
    elif low_rung or total is None or total < 21:
        verdict, dropped = "investigate", None
    elif total >= 28 and min(scores.values()) >= 3 and RUNGS.index(rungs.get("pay_signal", "E0")) >= 4:
        verdict, dropped = "go", None
    else:
        verdict, dropped = "validate", None
    if verdict == "validate" and any(RUNGS.index(r) < 2 for r in rungs.values()):
        verdict = "investigate"
    min_rung = min((RUNGS.index(r) for r in rungs.values()), default=0)
    confidence = "low" if min_rung <= 1 else "medium" if min_rung <= 3 else "high"
    score = dict(scores)
    score["total"] = total
    entry = {
        "round": rnd, "date": date, "rubric": RUBRIC, "status": STATUS[verdict], "verdict": verdict,
        "score": score, "rungs": rungs, "gates": gates, "dropped_by_gate": dropped, "confidence": confidence,
        "evidence": ev_out, "judges": ["main", *others.keys()], "spread": spread_flags,
        "kill_if": data.get("kill_if", ""), "note": data.get("note", ""),
    }
    return entry, warnings


LEGACY = {"active": "go", "shortlisted": "validate", "conditional": "validate", "ring": "validate",
          "ring-candidate": "validate", "candidate": "investigate", "pending": "investigate",
          "alternative": "investigate", "parked": "drop", "merged": "drop", "dropped": "drop", "low": "drop"}


def verdict_of(r):
    v = r.get("verdict")
    return v if v in VERDICT_ORDER else LEGACY.get(r.get("status"), "investigate")


def latest_round(idea):
    rounds = idea.get("rounds") or []
    return rounds[-1] if rounds else None


def fmt_score(r):
    s = r.get("score") or {}
    t = s.get("total")
    if t is None:
        return "-"
    rungs = r.get("rungs") or {}
    return f"{t}/35 ({','.join(rungs.get(f, '?') for f in FACTORS)})" if rungs else f"{t}/35"


def cmd_init(args):
    root = find_root(args.root)
    board = load(root, create=True)
    save(root, board)
    log(root, "scoreboard initialised")
    print(f"scoreboard ready: {board_path(root)}")


def cmd_import(args):
    root = find_root(args.root)
    board = load(root, create=True)
    n = 0
    for line in Path(args.file).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        rid = rec.get("id")
        if not rid:
            continue
        cur = board["ideas"].get(rid)
        rounds = [dict(r, rubric=r.get("rubric", "legacy")) for r in rec.get("rounds") or []]
        if cur:
            seen = {(r.get("round"), r.get("rubric")) for r in cur["rounds"]}
            cur["rounds"] += [r for r in rounds if (r.get("round"), r.get("rubric")) not in seen]
            cur["rounds"].sort(key=lambda r: (r.get("round") or 0))
        else:
            rec["rounds"] = rounds
            board["ideas"][rid] = rec
        n += 1
    save(root, board)
    log(root, f"imported {n} ideas from {args.file}")
    print(f"imported {n} ideas")


def cmd_export(args):
    root = find_root(args.root)
    board = load(root)
    with open(args.file, "w", encoding="utf-8") as f:
        for idea in board["ideas"].values():
            f.write(json.dumps(idea, ensure_ascii=False) + "\n")
    print(f"wrote {len(board['ideas'])} ideas to {args.file}")


def cmd_idea_add(args):
    root = find_root(args.root)
    board = load(root)
    if args.id in board["ideas"]:
        raise Reject(f"idea {args.id} exists; score it with: idea score {args.id} --round N --from file.json")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.id):
        raise Reject("id must be lowercase-with-hyphens")
    problem = args.problem.strip()
    if len(problem) > 160 or "\n" in problem:
        raise Reject("the problem must be one line under 160 characters (gate 1); cut it until it is")
    board["ideas"][args.id] = {
        "id": args.id, "name": args.name, "kind": args.kind, "market": args.market, "segment": args.segment,
        "one_line_problem": problem, "wedge": args.wedge, "rings": [], "competitors": [], "counter_position": "",
        "evidence": [], "merged_into": None, "notes_files": [], "tags": [], "rounds": [],
        "current_status": "candidate", "first_round": None, "last_round": None,
    }
    save(root, board)
    log(root, f"idea added: {args.id}")
    print(f"added {args.id}")


def cmd_idea_score(args):
    root = find_root(args.root)
    board = load(root)
    idea = board["ideas"].get(args.id)
    if not idea:
        raise Reject(f"no idea {args.id}; add it first with: idea add --id {args.id} ...")
    rounds = idea.get("rounds") or []
    if any(r.get("round") == args.round and r.get("rubric") == RUBRIC for r in rounds):
        raise Reject(f"{args.id} already has a round {args.round} score; rounds are append-only, score the next round")
    last = latest_round(idea)
    if last and (last.get("round") or 0) > args.round:
        raise Reject(f"round {args.round} is older than the latest round {last.get('round')}; rounds only move forward")
    entry, warnings = score_idea(idea, read_json(args.source), args.round, args.date or today())
    for w in warnings:
        print(f"note: {w}")
    print(f"{args.id} round {args.round}: {entry['verdict'].upper()} {fmt_score(entry)}"
          + (f" dropped by gate {entry['dropped_by_gate']}" if entry["dropped_by_gate"] else "")
          + (f" judge spread >=2 on {', '.join(entry['spread'])}: ask a human" if entry["spread"] else ""))
    if args.dry_run:
        print("dry run: nothing written")
        return
    idea["rounds"] = rounds + [entry]
    idea["current_status"] = entry["status"]
    idea["last_round"] = args.round
    idea["first_round"] = idea.get("first_round") or args.round
    save(root, board)
    log(root, f"idea {args.id} r{args.round}: {entry['verdict']} {fmt_score(entry)}")


def cmd_idea_show(args):
    board = load(find_root(args.root))
    idea = board["ideas"].get(args.id)
    if not idea:
        raise Reject(f"no idea {args.id}")
    print(json.dumps(idea, ensure_ascii=False, indent=1))


def ranked(board, show_all=False):
    rows = []
    for idea in board["ideas"].values():
        r = latest_round(idea)
        if not r:
            continue
        verdict = verdict_of(r)
        if verdict == "drop" and not show_all:
            continue
        total = (r.get("score") or {}).get("total") or 0
        rows.append((VERDICT_ORDER.get(verdict, 2), -total, idea["id"], verdict, r))
    rows.sort()
    return rows


def cmd_ideas(args):
    board = load(find_root(args.root))
    rows = ranked(board, args.all)
    if not rows:
        print("no scored ideas yet")
        return
    for _, _, iid, verdict, r in rows:
        legacy = " (legacy rubric)" if r.get("rubric") != RUBRIC else ""
        print(f"{verdict:<11} {iid:<28} r{r.get('round')} {fmt_score(r)}{legacy}")


def top_after(board, rnd, k=5):
    rows = []
    for idea in board["ideas"].values():
        rs = [r for r in idea.get("rounds") or [] if (r.get("round") or 0) <= rnd]
        if not rs:
            continue
        r = rs[-1]
        verdict = verdict_of(r)
        if verdict == "drop":
            continue
        rows.append((VERDICT_ORDER.get(verdict, 2), -((r.get("score") or {}).get("total") or 0), idea["id"]))
    rows.sort()
    return [iid for *_, iid in rows[:k]]


def cmd_rounds(args):
    board = load(find_root(args.root))
    nums = sorted({r.get("round") for i in board["ideas"].values() for r in i.get("rounds") or [] if r.get("round")})
    if not nums:
        print("no rounds yet; the next round number is 1")
        return
    stale = 0
    prev = []
    for n in nums:
        top = top_after(board, n)
        fresh = [i for i in top if i not in prev]
        stale = stale + 1 if prev and not fresh else 0
        print(f"round {n}: top5 {', '.join(top) or '-'}" + (f"  new: {', '.join(fresh)}" if fresh and prev else ""))
        prev = top
    print(f"next round number: {nums[-1] + 1}")
    if stale >= 2:
        print("STOP generating: no new idea entered the top 5 for 2 rounds. Move the top ideas to evidence work (interviews, first-session prototype).")
    else:
        print(f"CONTINUE: {stale} round(s) without a new top-5 idea; stop at 2, or at the round budget")


def design_of(board, name):
    d = board["designs"].get(name)
    if not d:
        raise Reject(f"no design loop {name}; start it with: design start {name} --goal \"...\"")
    return d


def cmd_design_start(args):
    root = find_root(args.root)
    board = load(root)
    if args.name in board["designs"]:
        raise Reject(f"design loop {args.name} exists; use design next {args.name}")
    if not 1 <= args.max_rounds <= MAX_ROUNDS_CAP:
        raise Reject(f"max rounds must be 1-{MAX_ROUNDS_CAP}; past 5 rounds the research shows mostly wasted work")
    board["designs"][args.name] = {"name": args.name, "goal": args.goal, "max_rounds": args.max_rounds, "mode": args.mode,
                                   "rubric": RUBRIC, "brief": None, "rounds": [], "best": None, "keep": [],
                                   "created": today()}
    save(root, board)
    log(root, f"design loop {args.name} started: {args.goal}")
    print(f"design loop {args.name} started ({args.mode}, max {args.max_rounds} rounds). Next: {next_step(board['designs'][args.name]).split(':')[0]}")


def cmd_design_brief(args):
    root = find_root(args.root)
    board = load(root)
    d = design_of(board, args.name)
    data = read_json(args.source)
    items = data.get("items") or {}
    missing = [i for i in BRIEF_ITEMS if i not in items]
    if missing:
        raise Reject("brief check is missing items: " + ", ".join(missing))
    failing = [i for i in BRIEF_ITEMS if not items[i]]
    d["brief"] = {"path": data.get("path", ""), "items": items, "ready": not failing, "date": today()}
    save(root, board)
    log(root, f"design {args.name}: brief {'ready' if not failing else 'not ready: ' + ', '.join(failing)}")
    if failing:
        print("brief NOT ready for design; fix: " + ", ".join(failing))
        sys.exit(1)
    print("brief ready. Next: BUILD")


def cmd_design_submit(args):
    root = find_root(args.root)
    board = load(root)
    d = design_of(board, args.name)
    step = next_step(d)
    if not step.startswith(("BUILD", "REVISE", "PIVOT", "POLISH")):
        raise Reject(f"not time to build; next step is {step}")
    if not Path(args.artifact).exists():
        raise Reject(f"{args.artifact} does not exist")
    n = len(d["rounds"]) + 1
    if step.startswith("PIVOT"):
        d["pivoted"] = True
    d["rounds"].append({"round": n, "artifact": args.artifact, "author": args.author, "note": args.note,
                        "submitted": today(), "critique": None, "review": None,
                        "polish": step.startswith("POLISH")})
    save(root, board)
    log(root, f"design {args.name}: round {n} submitted ({args.artifact})")
    print(f"round {n} submitted. Next: CRITIQUE (a fresh judge that did not build it)")


def check_finding(f, where, errors):
    for k in ["severity", "where", "standard", "gap", "fix", "evidence"]:
        if f.get(k) in (None, ""):
            errors.append(f"{where}: finding lacks {k}")
    try:
        if not 0 <= int(f.get("severity", -1)) <= 4:
            errors.append(f"{where}: severity must be 0-4 (Nielsen)")
    except (TypeError, ValueError):
        errors.append(f"{where}: severity must be 0-4 (Nielsen)")


def evaluate_critique(d, rnd, data):
    errors, warnings = [], []
    judge = str(data.get("judge", "")).strip()
    if not judge:
        errors.append("judge is empty; name the fresh critic")
    elif judge.lower() == str(rnd.get("author", "")).lower():
        errors.append("the author cannot judge its own round; run a fresh critic")
    gates = {}
    for g in DESIGN_GATES:
        e = (data.get("gates") or {}).get(g)
        if not isinstance(e, dict) or "pass" not in e:
            errors.append(f"{g} ({DESIGN_GATE_NAMES[g]}) missing; give {{\"pass\": true|false|\"na\", \"evidence\": \"...\"}}")
            continue
        if not str(e.get("evidence", "")).strip():
            errors.append(f"{g}: evidence is empty")
        if e["pass"] == "na" and g != "G8":
            errors.append(f"{g}: only G8 may be na (page is not Korean)")
        gates[g] = "na" if e["pass"] == "na" else ("pass" if e["pass"] is True else "fail")
    dims = {}
    for k in DIMS:
        e = (data.get("dims") or {}).get(k)
        if not isinstance(e, dict):
            errors.append(f"dimension {k} missing")
            continue
        try:
            s = int(e.get("score"))
        except (TypeError, ValueError):
            errors.append(f"{k}: score must be 0-4")
            continue
        if not 0 <= s <= 4:
            errors.append(f"{k}: score must be 0-4")
            continue
        if not str(e.get("evidence", "")).strip():
            errors.append(f"{k}: evidence is empty; quote the selector, value or region")
        if s < 4 and not str(e.get("fix", "")).strip():
            errors.append(f"{k}: a score below 4 needs a concrete fix")
        dims[k] = s
    if not isinstance(data.get("independent"), bool):
        errors.append("independent must be true (a fresh critic that never saw the build) or false (the builder's own cold pass)")
    findings = data.get("findings") or []
    for i, f in enumerate(findings):
        check_finding(f, f"finding {i + 1}", errors)
    if not errors and any(int(f["severity"]) >= 2 for f in findings):
        cosmetic = [f for f in findings if int(f["severity"]) <= 1]
        if cosmetic:
            warnings.append(f"{len(cosmetic)} cosmetic finding(s) dropped: they wait until no severity 2+ remains")
            findings = [f for f in findings if int(f["severity"]) >= 2]
    ab = data.get("ab")
    best = d.get("best")
    beat = None
    if best:
        if not isinstance(ab, dict) or ab.get("vs_round") != best:
            errors.append(f"ab is required against the best round {best}: {{\"vs_round\": {best}, \"order1\": \"this|best|tie\", \"order2\": \"this|best|tie\"}}")
        else:
            beat = ab.get("order1") == "this" and ab.get("order2") == "this"
    if errors:
        raise Reject("\n".join(errors))
    total = sum(dims.values())
    gates_ok = all(v in ("pass", "na") for v in gates.values())
    severe = [f for f in findings if int(f["severity"]) >= 3]
    regress = []
    if best:
        best_gates = d["rounds"][best - 1]["critique"]["gates"]
        regress = [g for g, v in best_gates.items() if v == "pass" and gates.get(g) == "fail"]
    replaces = gates_ok and not regress and (best is None or beat)
    independent = data["independent"]
    ship = gates_ok and min(dims.values()) >= 3 and total >= (SHIP_TOTAL if independent else SELF_SHIP_TOTAL) and not severe
    top = sorted(findings, key=lambda f: -int(f["severity"]))[:5]
    return {"judge": judge, "independent": independent, "gates": gates, "dims": dims, "total": total, "findings": findings, "top": top,
            "ab": ab, "beat_best": beat, "regressed": regress, "replaces_best": replaces, "ship": ship,
            "date": today()}, warnings


def cmd_design_critique(args):
    root = find_root(args.root)
    board = load(root)
    d = design_of(board, args.name)
    if not d["rounds"] or d["rounds"][-1]["critique"]:
        raise Reject(f"nothing to critique; next step is {next_step(d)}")
    rnd = d["rounds"][-1]
    data = read_json(args.source)
    result, warnings = evaluate_critique(d, rnd, data)
    for w in warnings:
        print(f"note: {w}")
    failed = [g for g, v in result["gates"].items() if v == "fail"]
    print(f"round {rnd['round']}: {result['total']}/40" + ("" if result["independent"] else " (self-judged)") + f", gates {'all pass' if not failed else 'FAIL ' + ', '.join(failed)}"
          + (f", regressed {', '.join(result['regressed'])}" if result["regressed"] else "")
          + (", beats best in both orders" if result["beat_best"] else ", does not beat best" if result["beat_best"] is False else "")
          + (", SHIP bar met" if result["ship"] else ""))
    for f in result["top"]:
        print(f"  sev {f['severity']} {f['where']}: {f['gap']} -> {f['fix']}")
    if args.dry_run:
        print("dry run: nothing written")
        return
    rnd["critique"] = result
    if result["replaces_best"]:
        d["best"] = rnd["round"]
    for k in data.get("keep") or []:
        if k not in d["keep"]:
            d["keep"].append(k)
    save(root, board)
    log(root, f"design {args.name} r{rnd['round']}: {result['total']}/40 best=r{d['best']}")
    print(f"best so far: round {d['best']}. Next: {next_step(d)}")


def cmd_design_review(args):
    root = find_root(args.root)
    board = load(root)
    d = design_of(board, args.name)
    if d.get("mode") == "solo":
        raise Reject("this is a solo loop: there is no review step; start the loop with --mode loop to work with Jennifer")
    if not d["rounds"] or not d["rounds"][-1]["critique"] or d["rounds"][-1]["review"]:
        raise Reject(f"nothing to review; next step is {next_step(d)}")
    data = read_json(args.source)
    checks = data.get("checks") or {}
    missing = [c for c in REVIEW_CHECKS if c not in checks]
    errors = [f"review check {c} missing" for c in missing]
    for i, f in enumerate(data.get("findings") or []):
        check_finding(f, f"review finding {i + 1}", errors)
    if errors:
        raise Reject("\n".join(errors))
    failing = [c for c in REVIEW_CHECKS if not checks[c]]
    print(f"review: {'all checks pass' if not failing else 'fails ' + ', '.join(failing)}")
    if args.dry_run:
        print("dry run: nothing written")
        return
    d["rounds"][-1]["review"] = {"checks": checks, "findings": data.get("findings") or [],
                                 "decisions": data.get("decisions") or [], "pass": not failing, "date": today()}
    for k in data.get("decisions") or []:
        if k not in d["keep"]:
            d["keep"].append(k)
    save(root, board)
    log(root, f"design {args.name} r{d['rounds'][-1]['round']} review: {'pass' if not failing else ', '.join(failing)}")
    print(f"Next: {next_step(d)}")


def leader(d):
    scored = [r for r in d["rounds"] if r.get("critique")]
    if not scored:
        return None
    return max(scored, key=lambda r: (all(v != "fail" for v in r["critique"]["gates"].values()), r["critique"]["total"]))["round"]


def open_severity2(r):
    return [f for f in r["critique"]["findings"] + ((r.get("review") or {}).get("findings") or []) if int(f["severity"]) >= 2]


def next_step(d):
    solo = d.get("mode") == "solo"
    if not solo and (not d.get("brief") or not d["brief"].get("ready")):
        return "PLAN: Jennifer writes the design-ready brief and records it with design brief"
    rounds = d["rounds"]
    if not rounds:
        return "BUILD: Rebecca builds round 1 from the brief"
    last = rounds[-1]
    if not last["critique"]:
        return f"CRITIQUE: a fresh critic scores round {last['round']}" + (f" and runs the blind A/B against round {d['best']}" if d.get("best") else "")
    if not solo and not last["review"]:
        return f"REVIEW: Jennifer checks round {last['round']} against the brief (goal, copy, truth)"
    best = d.get("best")
    left = d["max_rounds"] - len(rounds)
    shipped = None
    if best:
        b = rounds[best - 1]
        if b["critique"]["ship"] and (solo or (b["review"] and b["review"]["pass"])):
            shipped = b
    if shipped:
        polished = last.get("polish")
        if left > 0 and open_severity2(shipped) and not polished:
            return (f"POLISH: round {best} meets the ship bar with severity-2 findings open; build round {len(rounds) + 1} "
                    f"from it fixing only those; it replaces round {best} only if it wins the blind A/B both ways")
        return f"STOP: ship bar met by round {best}" + ("" if shipped["critique"].get("independent", True) else " (self-judged: say so when you deliver)")
    if left <= 0:
        lead = best or leader(d)
        kind = "best" if best else "highest scoring; no round passed every gate"
        return f"STOP: round cap {d['max_rounds']} reached; deliver round {lead} ({kind}) with its open findings"
    if best:
        misses = 0
        for r in reversed(rounds):
            if r["critique"]["replaces_best"]:
                break
            misses += 1
        if misses >= 2:
            return f"STOP: 2 rounds without beating round {best}; deliver it and take the open findings back to the brief"
    first = rounds[0]["critique"]
    if len(rounds) == 1 and first["total"] < 24 and not d.get("pivoted"):
        return "PIVOT: round 1 is far below the bar; one new direction from a different reference is allowed"
    return f"REVISE: build round {len(rounds) + 1} from round {best or leader(d)}, fixing only the top findings; keep list holds"


def cmd_design_next(args):
    d = design_of(load(find_root(args.root)), args.name)
    print(next_step(d))
    top = []
    if d.get("rounds") and d["rounds"][-1].get("critique"):
        top = d["rounds"][-1]["critique"]["top"]
        rv = d["rounds"][-1].get("review") or {}
        first = (rv.get("findings") or []) if rv and not rv.get("pass") else []
        rest = [f for f in rv.get("findings") or [] if f not in first]
        top = (first + sorted(top + rest, key=lambda f: -int(f["severity"])))[:5]
    for f in top:
        print(f"  fix (sev {f['severity']}) {f['where']}: {f['fix']}")
    if d.get("keep"):
        print("  keep: " + "; ".join(d["keep"]))


def cmd_design_show(args):
    print(json.dumps(design_of(load(find_root(args.root)), args.name), ensure_ascii=False, indent=1))


def cmd_designs(args):
    board = load(find_root(args.root))
    if not board["designs"]:
        print("no design loops yet")
        return
    for d in board["designs"].values():
        best = d.get("best")
        tot = d["rounds"][best - 1]["critique"]["total"] if best else "-"
        print(f"{d['name']:<28} rounds {len(d['rounds'])}/{d['max_rounds']} best r{best or '-'} {tot}/40  {next_step(d).split(':')[0]}")


def cmd_note(args):
    root = find_root(args.root)
    load(root)
    log(root, args.text)
    print("noted")


def build_parser():
    ap = argparse.ArgumentParser(prog="scoreboard.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="folder that holds .skkil (the product repo)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)
    p = sub.add_parser("import-ideas")
    p.add_argument("file")
    p.set_defaults(fn=cmd_import)
    p = sub.add_parser("export-ideas")
    p.add_argument("file")
    p.set_defaults(fn=cmd_export)
    idea = sub.add_parser("idea").add_subparsers(dest="sub", required=True)
    p = idea.add_parser("add")
    p.add_argument("--id", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--problem", required=True)
    p.add_argument("--kind", default="product")
    p.add_argument("--market", default="")
    p.add_argument("--segment", default="")
    p.add_argument("--wedge", default="")
    p.set_defaults(fn=cmd_idea_add)
    p = idea.add_parser("score")
    p.add_argument("id")
    p.add_argument("--round", type=int, required=True)
    p.add_argument("--from", dest="source", required=True)
    p.add_argument("--date")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_idea_score)
    p = idea.add_parser("show")
    p.add_argument("id")
    p.set_defaults(fn=cmd_idea_show)
    p = sub.add_parser("ideas")
    p.add_argument("--all", action="store_true")
    p.set_defaults(fn=cmd_ideas)
    sub.add_parser("rounds").set_defaults(fn=cmd_rounds)
    design = sub.add_parser("design").add_subparsers(dest="sub", required=True)
    p = design.add_parser("start")
    p.add_argument("name")
    p.add_argument("--goal", required=True)
    p.add_argument("--max-rounds", type=int, default=3)
    p.add_argument("--mode", choices=["solo", "loop"], default="loop")
    p.set_defaults(fn=cmd_design_start)
    p = design.add_parser("brief")
    p.add_argument("name")
    p.add_argument("--from", dest="source", required=True)
    p.set_defaults(fn=cmd_design_brief)
    p = design.add_parser("submit")
    p.add_argument("name")
    p.add_argument("--artifact", required=True)
    p.add_argument("--author", default="rebecca")
    p.add_argument("--note", default="")
    p.set_defaults(fn=cmd_design_submit)
    for nm, fn in (("critique", cmd_design_critique), ("review", cmd_design_review)):
        p = design.add_parser(nm)
        p.add_argument("name")
        p.add_argument("--from", dest="source", required=True)
        p.add_argument("--dry-run", action="store_true")
        p.set_defaults(fn=fn)
    for nm, fn in (("next", cmd_design_next), ("show", cmd_design_show)):
        p = design.add_parser(nm)
        p.add_argument("name")
        p.set_defaults(fn=fn)
    sub.add_parser("designs").set_defaults(fn=cmd_designs)
    p = sub.add_parser("note")
    p.add_argument("text")
    p.set_defaults(fn=cmd_note)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        args.fn(args)
    except Reject as e:
        print(f"rejected:\n{e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
