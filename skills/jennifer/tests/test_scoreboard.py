import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "scoreboard.py"
FACTORS = ["push_now", "frequency", "pay_signal", "accumulating_value", "low_novelty_tax", "reach", "skkil_fit"]
DIMS = ["goal_clarity", "hierarchy", "typography", "spacing", "color_restraint", "surfaces",
        "product_evidence", "copy", "interaction", "premium_feel"]


def run(root, *args, ok=True):
    p = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True)
    if ok:
        assert p.returncode == 0, p.stdout + p.stderr
    return p


def write(root, name, data):
    path = Path(root) / name
    path.write_text(json.dumps(data))
    return str(path)


def urls(n, tag="c"):
    return [{"claim": f"complaint {i}", "url": f"https://example.org/{tag}{i}"} for i in range(n)]


def idea_score(score=3, rung="E3", gates_pass=True, extra=None, factors=None):
    gates = {str(g): {"pass": True, "evidence": "checked"} for g in range(1, 9)}
    gates["2"]["urls"] = [u["url"] for u in urls(3, "g")]
    if not gates_pass:
        gates["3"] = {"pass": False, "evidence": "free OS feature does it"}
    f = factors or {k: {"score": score, "rung": rung, "evidence": urls(3, k)} for k in FACTORS}
    data = {"gates": gates, "founder_rule": {"pass": True, "price": "$6/month"}, "factors": f}
    data.update(extra or {})
    return data


@pytest.fixture
def board(tmp_path):
    run(tmp_path, "init")
    run(tmp_path, "idea", "add", "--id", "x", "--name", "X", "--problem", "Freelancers lose track of planned hours")
    return tmp_path


def board_json(root):
    return json.loads((Path(root) / ".skkil" / "board.json").read_text())


def test_help_exits_zero():
    assert subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True).returncode == 0


def test_failed_gate_drops(board):
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", idea_score(gates_pass=False)))
    r = board_json(board)["ideas"]["x"]["rounds"][-1]
    assert r["verdict"] == "drop" and r["dropped_by_gate"] == "3"


def test_free_product_is_dropped(board):
    data = idea_score(extra={"founder_rule": {"pass": False, "price": ""}})
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", data))
    assert board_json(board)["ideas"]["x"]["rounds"][-1]["dropped_by_gate"] == "founder"


def test_gate_two_needs_three_urls(board):
    data = idea_score()
    data["gates"]["2"]["urls"] = ["https://example.org/one"]
    p = run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", data), ok=False)
    assert p.returncode == 1 and "gate 2" in p.stderr + p.stdout


def test_high_score_without_evidence_is_capped(board):
    f = {k: {"score": 5, "rung": "E1", "evidence": []} for k in FACTORS}
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", idea_score(factors=f)))
    r = board_json(board)["ideas"]["x"]["rounds"][-1]
    assert all(r["score"][k] == 2 for k in FACTORS)
    assert r["verdict"] == "investigate"


def test_unsupported_rung_is_lowered(board):
    f = {k: {"score": 4, "rung": "E4", "evidence": urls(3, k)} for k in FACTORS}
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", idea_score(factors=f)))
    r = board_json(board)["ideas"]["x"]["rounds"][-1]
    assert r["rungs"]["push_now"] == "E3" and r["score"]["push_now"] == 3


def test_future_tense_claims_count_for_nothing(board):
    f = {k: {"score": 3, "rung": "E3", "evidence": urls(3, k)} for k in FACTORS}
    f["pay_signal"] = {"score": 4, "rung": "E4", "evidence": [
        {"claim": "Survey says they would pay $10", "url": "https://example.org/s", "kind": "commitment"}]}
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", idea_score(factors=f)))
    r = board_json(board)["ideas"]["x"]["rounds"][-1]
    assert r["score"]["pay_signal"] <= 2


def test_min_across_judges_and_spread(board):
    data = idea_score(score=4, rung="E4", extra={"judge_scores": {"j2": {"reach": 2}}})
    for k in FACTORS:
        data["factors"][k]["evidence"].append({"claim": "pilot user paid time", "kind": "commitment"})
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", data))
    r = board_json(board)["ideas"]["x"]["rounds"][-1]
    assert r["score"]["reach"] == 2 and "reach" in r["spread"]


def test_score_cannot_rise_without_new_evidence(board):
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "a.json", idea_score(score=2)))
    p = run(board, "idea", "score", "x", "--round", "2", "--from", write(board, "b.json", idea_score(score=3)), ok=False)
    assert p.returncode == 1 and "without new evidence" in p.stderr + p.stdout


def test_unchecked_gates_only_after_a_kill(board):
    data = idea_score(gates_pass=False)
    data["gates"]["2"] = {"pass": "unchecked"}
    run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "s.json", data))
    assert board_json(board)["ideas"]["x"]["rounds"][-1]["dropped_by_gate"] == "3"
    clean = idea_score()
    clean["gates"]["5"] = {"pass": "unchecked"}
    run(board, "idea", "add", "--id", "y", "--name", "Y", "--problem", "p")
    p = run(board, "idea", "score", "y", "--round", "1", "--from", write(board, "t.json", clean), ok=False)
    assert p.returncode == 1


def test_rounds_are_append_only(board):
    run(board, "idea", "score", "x", "--round", "2", "--from", write(board, "a.json", idea_score()))
    p = run(board, "idea", "score", "x", "--round", "1", "--from", write(board, "b.json", idea_score()), ok=False)
    assert p.returncode == 1


def critique(judge="critic", score=3, gates=True, ab=None, severity=2, independent=True):
    g = {f"G{i}": {"pass": True, "evidence": "lint clean"} for i in range(1, 9)}
    g["G8"] = {"pass": "na", "evidence": "English page"}
    if not gates:
        g["G2"] = {"pass": False, "evidence": "--text-3 on --surface-2 3.9:1"}
    dims = {k: {"score": score, "evidence": ".hero h1", "fix": "tighten" if score < 4 else ""} for k in DIMS}
    data = {"judge": judge, "independent": independent, "gates": g, "dims": dims,
            "findings": [{"severity": severity, "where": "hero", "standard": "one goal", "gap": "two primaries",
                          "fix": "make one secondary", "evidence": ".btn-primary x2"}],
            "keep": ["live week grid in hero"]}
    if ab:
        data["ab"] = ab
    return data


def brief(ok=True):
    items = {k: True for k in ["problem", "user", "workaround", "first_session", "screens", "states",
                               "appetite_nogos", "success_line", "pricing", "kill_criteria", "open_questions"]}
    if not ok:
        items["first_session"] = False
    return {"path": "brief.md", "items": items}


def review(ok=True):
    checks = {k: ok for k in ["headline_says_what", "one_goal", "claims_true", "scenario_covered",
                              "states_present", "copy_specific"]}
    return {"checks": checks, "decisions": ["headline stays: Plan the week. See where it went."]}


def start_loop(root, rounds=3):
    run(root, "design", "start", "home", "--goal", "Freelancers start a trial", "--max-rounds", str(rounds))
    run(root, "design", "brief", "home", "--from", write(root, "b.json", brief()))


def submit(root, n):
    art = Path(root) / f"r{n}.html"
    art.write_text("<html></html>")
    run(root, "design", "submit", "home", "--artifact", str(art))


def next_of(root):
    return run(root, "design", "next", "home").stdout


def test_brief_must_be_ready(board):
    run(board, "design", "start", "home", "--goal", "g")
    p = run(board, "design", "brief", "home", "--from", write(board, "b.json", brief(ok=False)), ok=False)
    assert p.returncode == 1 and "first_session" in p.stdout
    assert next_of(board).startswith("PLAN")


def test_author_cannot_judge_itself(board):
    start_loop(board)
    submit(board, 1)
    p = run(board, "design", "critique", "home", "--from", write(board, "c.json", critique(judge="rebecca")), ok=False)
    assert p.returncode == 1 and "own round" in p.stderr + p.stdout


def test_ship_needs_gates_dims_total_and_review(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c.json", critique(score=4, severity=1)))
    assert next_of(board).startswith("REVIEW")
    run(board, "design", "review", "home", "--from", write(board, "r.json", review()))
    assert next_of(board).startswith("STOP: ship bar met by round 1")


def test_severe_finding_blocks_ship(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c.json", critique(score=4, severity=3)))
    run(board, "design", "review", "home", "--from", write(board, "r.json", review()))
    assert next_of(board).startswith("REVISE")


def test_low_round_one_may_pivot_once(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c.json", critique(score=2)))
    run(board, "design", "review", "home", "--from", write(board, "r.json", review()))
    assert next_of(board).startswith("PIVOT")
    submit(board, 2)
    assert board_json(board)["designs"]["home"]["pivoted"] is True


def test_new_round_needs_blind_ab_and_must_win_both_orders(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c1.json", critique(score=3)))
    run(board, "design", "review", "home", "--from", write(board, "r1.json", review()))
    submit(board, 2)
    p = run(board, "design", "critique", "home", "--from", write(board, "c2.json", critique(score=4)), ok=False)
    assert p.returncode == 1 and "ab is required" in p.stderr + p.stdout
    split = critique(score=4, ab={"vs_round": 1, "order1": "this", "order2": "best"})
    run(board, "design", "critique", "home", "--from", write(board, "c2.json", split))
    assert board_json(board)["designs"]["home"]["best"] == 1


def test_gate_regression_cannot_replace_best(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c1.json", critique(score=3)))
    run(board, "design", "review", "home", "--from", write(board, "r1.json", review()))
    submit(board, 2)
    worse = critique(score=4, gates=False, ab={"vs_round": 1, "order1": "this", "order2": "this"})
    run(board, "design", "critique", "home", "--from", write(board, "c2.json", worse))
    d = board_json(board)["designs"]["home"]
    assert d["best"] == 1 and d["rounds"][1]["critique"]["regressed"] == ["G2"]


def test_polish_round_after_ship_with_severity_two_open(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c1.json", critique(score=4, severity=2)))
    run(board, "design", "review", "home", "--from", write(board, "r1.json", review()))
    assert next_of(board).startswith("POLISH")
    submit(board, 2)
    lose = critique(score=4, severity=2, ab={"vs_round": 1, "order1": "best", "order2": "this"})
    run(board, "design", "critique", "home", "--from", write(board, "c2.json", lose))
    run(board, "design", "review", "home", "--from", write(board, "r2.json", review()))
    assert next_of(board).startswith("STOP: ship bar met by round 1")


def test_self_judged_needs_higher_total(board):
    start_loop(board)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c.json", critique(score=3, severity=1, independent=False)))
    d = board_json(board)["designs"]["home"]
    assert d["rounds"][0]["critique"]["ship"] is False


def test_critique_must_say_if_independent(board):
    start_loop(board)
    submit(board, 1)
    data = critique()
    del data["independent"]
    p = run(board, "design", "critique", "home", "--from", write(board, "c.json", data), ok=False)
    assert p.returncode == 1 and "independent" in p.stderr + p.stdout


def test_cosmetic_findings_wait(board):
    start_loop(board)
    submit(board, 1)
    data = critique(score=3)
    data["findings"].append({"severity": 1, "where": "footer", "standard": "s", "gap": "g", "fix": "f", "evidence": "e"})
    run(board, "design", "critique", "home", "--from", write(board, "c.json", data))
    assert len(board_json(board)["designs"]["home"]["rounds"][0]["critique"]["findings"]) == 1


def test_solo_mode_skips_brief_and_review(board):
    run(board, "design", "start", "page", "--goal", "g", "--mode", "solo")
    art = Path(board) / "p.html"
    art.write_text("<html></html>")
    run(board, "design", "submit", "page", "--artifact", str(art))
    run(board, "design", "critique", "page", "--from", write(board, "c.json", critique(score=4, severity=1)))
    assert run(board, "design", "next", "page").stdout.startswith("STOP: ship bar met")


def test_no_best_keeps_going_until_cap(board):
    start_loop(board, rounds=3)
    for n in (1, 2):
        submit(board, n)
        run(board, "design", "critique", "home", "--from", write(board, f"c{n}.json", critique(score=3, gates=False)))
        run(board, "design", "review", "home", "--from", write(board, f"r{n}.json", review()))
    assert next_of(board).startswith("REVISE")
    submit(board, 3)
    run(board, "design", "critique", "home", "--from", write(board, "c3.json", critique(score=3, gates=False)))
    run(board, "design", "review", "home", "--from", write(board, "r3.json", review()))
    assert "highest scoring" in next_of(board)


def test_two_rounds_without_beating_best_stop(board):
    start_loop(board, rounds=5)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c1.json", critique(score=3)))
    run(board, "design", "review", "home", "--from", write(board, "r1.json", review()))
    for n in (2, 3):
        submit(board, n)
        lose = critique(score=3, ab={"vs_round": 1, "order1": "best", "order2": "tie"})
        run(board, "design", "critique", "home", "--from", write(board, f"c{n}.json", lose))
        run(board, "design", "review", "home", "--from", write(board, f"r{n}.json", review()))
    assert next_of(board).startswith("STOP: 2 rounds without beating round 1")


def test_round_cap_stops(board):
    start_loop(board, rounds=1)
    submit(board, 1)
    run(board, "design", "critique", "home", "--from", write(board, "c1.json", critique(score=3)))
    run(board, "design", "review", "home", "--from", write(board, "r1.json", review()))
    assert next_of(board).startswith("STOP: round cap 1")
