import subprocess
import sys
from pathlib import Path

import design_lint as dl

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "design_lint.py"
TOKENS = ROOT / "assets" / "house" / "tokens.css"


def rules_of(path):
    return {f["rule"] for f in dl.lint([str(path)], []) if f["severity"] == "FAIL"}


def page(tmp_path, body, style="", lang="en", head_extra='<meta name="viewport" content="width=device-width, initial-scale=1">'):
    css = TOKENS.read_text()
    p = tmp_path / "index.html"
    p.write_text(f'<!doctype html><html lang="{lang}"><head>{head_extra}<style>{css}\n{style}</style></head><body>{body}</body></html>')
    return p


def test_help_exits_zero():
    assert subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True).returncode == 0


def test_house_tokens_pass():
    assert rules_of(TOKENS) == set()


def test_clean_page_passes(tmp_path):
    body = '<section class="hero"><h1>Plan the week</h1><a class="btn btn-primary" href="#">Start trial</a><a class="btn btn-secondary" href="#">See pricing</a></section>'
    assert rules_of(page(tmp_path, body)) == set()


def test_raw_colour_and_off_scale_values_fail(tmp_path):
    style = ".card { color: #333333; padding: 13px; font-size: 19px; transition: all .2s }"
    fails = rules_of(page(tmp_path, "<h1>x</h1>", style))
    assert {"raw-color", "off-scale-space", "off-scale-type", "transition-all"} <= fails


def test_two_primary_actions_in_hero_fail(tmp_path):
    body = '<section class="hero"><h1>x</h1><a class="btn-primary">A</a><a class="btn-primary">B</a></section>'
    assert "one-goal" in rules_of(page(tmp_path, body))


def test_low_contrast_token_fails(tmp_path):
    style = ":root { --text-3: oklch(0.75 0.01 255); }"
    assert "contrast" in rules_of(page(tmp_path, "<h1>x</h1>", style))


def test_missing_viewport_and_lang_fail(tmp_path):
    p = tmp_path / "bare.html"
    p.write_text("<html><head><style>body{margin:0}</style></head><body><h1>x</h1></body></html>")
    assert {"viewport", "lang"} <= rules_of(p)


def test_korean_page_needs_korean_typesetting(tmp_path):
    korean = "<h1>설정 오류를 연재 전에 찾아 드립니다</h1><p>" + "웹소설 작가를 위한 설정 검사기입니다. " * 5 + "</p>"
    p = tmp_path / "ko.html"
    p.write_text('<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
                 "<style>:focus-visible{outline:2px solid}@media (max-width:720px){body{margin:0}}</style></head>"
                 f"<body>{korean}</body></html>")
    assert {"ko-lang", "ko-keep-all"} <= rules_of(p)
    good = page(tmp_path, korean, lang="ko")
    assert not {"ko-lang", "ko-keep-all", "ko-line-height"} & rules_of(good)


def test_oklch_and_hex_parse_to_same_contrast():
    white = dl.parse_color("#ffffff")
    assert abs(dl.contrast(dl.parse_color("oklch(0 0 0)"), white) - 21) < 0.1
    assert abs(dl.contrast(dl.parse_color("#777777"), white) - 4.48) < 0.02


def all_rules_of(path):
    return {f["rule"]: f["severity"] for f in dl.lint([str(path)], [])}


def test_off_scale_radius_fails(tmp_path):
    assert "off-scale-radius" in rules_of(page(tmp_path, "<h1>x</h1>", ".card { border-radius: 10px }"))


def test_primary_to_pricing_anchor_is_a_dead_cta(tmp_path):
    body = '<section class="hero"><h1>x</h1><a class="btn btn-primary" href="#pricing">Start trial</a></section>'
    assert "dead-cta" in all_rules_of(page(tmp_path, body))


def test_faint_input_border_fails(tmp_path):
    style = ":root { --border-input: oklch(0.93 0.005 255); }"
    assert "border-contrast" in rules_of(page(tmp_path, "<h1>x</h1>", style))


def test_screen_reader_helper_may_use_one_pixel(tmp_path):
    style = ".sr-only { position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0 }"
    assert "off-scale-space" not in all_rules_of(page(tmp_path, "<h1>x</h1>", style))


def test_wrong_weekday_fails(tmp_path):
    body = "<h1>x</h1><p>Mon 8 Dec 2026</p><p>Tue 8 Dec 2026</p><p>12월 9일 (수)</p><p>© 2026</p>"
    found = [f for f in dl.lint([str(page(tmp_path, body))], []) if f["rule"] == "date-weekday"]
    assert len(found) == 1 and "Mon 8 Dec" in found[0]["message"]


def test_outside_click_closer_that_breaks_rerendered_menus_warns(tmp_path):
    js = "<script>document.addEventListener('click', e => { if (!menu.contains(e.target)) close(); }); menu.innerHTML = '<b>x</b>';</script>"
    assert "outside-click" in all_rules_of(page(tmp_path, "<h1>x</h1>" + js))


def test_rerendered_live_region_warns_but_a_status_message_does_not(tmp_path):
    js = "<script>document.getElementById('view').innerHTML = '<p>' + t + '</p>';</script>"
    body = '<h1>x</h1><div id="view" aria-live="polite"></div><p id="form-msg" aria-live="polite"></p>' + js
    found = [f for f in dl.lint([str(page(tmp_path, body))], []) if f["rule"] == "big-live-region"]
    assert len(found) == 1 and "#view" in found[0]["message"]


def test_table_without_mobile_layout_warns(tmp_path):
    body = "<h1>x</h1><table><tr><td>a</td></tr></table>"
    assert "table-mobile" in all_rules_of(page(tmp_path, body))
    stacked = "@media (max-width: 640px) { tr { display: block } }"
    assert "table-mobile" not in all_rules_of(page(tmp_path, body, stacked))


def test_inferred_year_accepts_any_year_on_the_page(tmp_path):
    body = "<h1>x</h1><p>Thu 10 Dec</p><pre>2025-01-02,2025-01-03,2025-01-04</pre><p>© 2026</p>"
    assert "date-weekday" not in rules_of(page(tmp_path, body))


def test_button_in_toast_with_only_a_text_colour_warns(tmp_path):
    bad = ".toast .btn { color: var(--on-accent) }"
    good = ".toast .btn { color: var(--on-accent); background: var(--accent) }"
    assert "inverse-button" in all_rules_of(page(tmp_path, "<h1>x</h1>", bad))
    assert "inverse-button" not in all_rules_of(page(tmp_path, "<h1>x</h1>", good))
