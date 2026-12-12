#!/usr/bin/env python3
"""design_lint: the mechanical half of skkil's design gates (G1 tokens, G2 contrast, G3 one goal,
G6 responsive basics, G7 states, G8 Korean). Run it on every page you build; fix every FAIL, read every WARN.

  python scripts/design_lint.py index.html [more files or folders] [--json] [--allow RULE ...]
  python scripts/design_lint.py --rules

What it reads: HTML (inline <style>, style="" attributes, markup) and CSS files. Custom properties on :root
(and on [data-theme=dark] or .dark) are the tokens; every other colour, spacing and font-size must use them.
Contrast is computed from the token values (hex, rgb, hsl, oklch), so name text and surface tokens the house
way (--text, --text-2, --text-3 on --bg, --surface, --surface-2; --on-accent on --accent; --accent-text on --bg).
Exit code 1 if any FAIL remains after --allow.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from collections import defaultdict
from pathlib import Path

SPACE_SCALE = {0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160}
SPACE_NEAR = {1, 2, 3, 6, 20, 40, 56, 80, 112, 192, 240}
TYPE_SCALE = {12, 13, 14, 15, 16, 17, 18, 20, 21, 24, 28, 30, 32, 36, 40, 44, 48, 56, 60, 64, 72, 80, 88, 96}
RADIUS_OK = {0, 2, 4, 6, 8, 12, 16, 20, 24, 999, 9999}
TEXT_TOKENS = ["--text", "--text-2", "--text-3"]
SURFACE_TOKENS = ["--bg", "--surface", "--surface-2"]
HANGUL = re.compile(r"[가-힣]")
COLOR_LIT = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\([^)]*\)")
PX = re.compile(r"(-?\d*\.?\d+)px")
REM = re.compile(r"(-?\d*\.?\d+)rem")

RULES = {
    "raw-color": ("FAIL", "G1", "colour literal outside the tokens", "add a token in :root and use var(--token)"),
    "off-scale-space": ("FAIL", "G1", "margin/padding/gap off the spacing scale 4 8 12 16 24 32 48 64 96 128 160", "use the nearest scale step (or a --space-* token)"),
    "near-scale-space": ("WARN", "G1", "spacing value between scale steps", "prefer a scale step unless this is optical alignment"),
    "off-scale-radius": ("FAIL", "G1", "border-radius off the radius scale 4 6 8 12 16 (or pill)", "use a --radius-* token"),
    "off-scale-type": ("FAIL", "G1", "font-size off the type scale", "use a --text-* token"),
    "too-many-sizes": ("WARN", "G1", "more than 8 distinct font sizes", "collapse to display, h2, h3, lede, body, small, label"),
    "families": ("FAIL", "G1", "more than one text family (plus one mono)", "one grotesque (Inter, Geist or Pretendard) and an optional mono; a product's content material face goes in the --font-material token, used only inside the product visual"),
    "contrast": ("FAIL", "G2", "token pair below the contrast floor", "darken the text token or lighten the surface until it passes"),
    "pure-black-white": ("WARN", "G2", "pure #000 or #fff text token", "use a tinted near-black / near-white"),
    "one-goal": ("FAIL", "G3", "more than one primary-styled action in the hero", "one primary; make the others secondary or a link"),
    "many-primaries": ("WARN", "G3", "many primary-styled actions on one screen", "one primary per view; repeated row actions are secondary or ghost"),
    "dead-cta": ("WARN", "G3", "a primary action that only scrolls the page or points to a page this deliverable lacks", "lead to a real next step: a signup form or dialog on the page, or the real url"),
    "border-contrast": ("FAIL", "G2", "input and control borders below 3:1 against the page", "darken --border-input and use it for inputs, checkboxes and selects"),
    "primary-per-section": ("WARN", "G3", "more than one primary-styled action in a section", "one primary per view"),
    "no-h1": ("FAIL", "G3", "no h1 on the page", "an h1 that says what the product does"),
    "viewport": ("FAIL", "G6", "no responsive viewport meta", '<meta name="viewport" content="width=device-width, initial-scale=1">'),
    "no-media": ("WARN", "G6", "no media queries; the layout may not adapt", "add a mobile breakpoint (~720px)"),
    "input-size": ("FAIL", "G6", "form control font-size below 16px (iOS zooms the page)", "16px on inputs, at least on mobile"),
    "fixed-width": ("WARN", "G6", "fixed width over 390px without max-width", "use max-width or a fluid width"),
    "focus": ("FAIL", "G7", "no visible focus style", ":focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }"),
    "outline-none": ("WARN", "G7", "outline removed", "replace with a :focus-visible ring"),
    "hover-media": ("WARN", "G7", "hover styles outside @media (hover: hover)", "wrap hover rules so touch devices don't stick"),
    "transition-all": ("FAIL", "G7", "transition: all", "list the properties: transform, opacity, background-color"),
    "reduced-motion": ("WARN", "G7", "motion without a prefers-reduced-motion path", "@media (prefers-reduced-motion: reduce) { ... }"),
    "important": ("WARN", "G1", "!important outside the reduced-motion block", "fix the specificity instead"),
    "lang": ("FAIL", "G8", "no lang attribute on <html>", 'lang="en" or lang="ko"'),
    "ko-lang": ("FAIL", "G8", "Korean text but lang is not ko", '<html lang="ko">'),
    "ko-keep-all": ("FAIL", "G8", "Korean text without word-break: keep-all", "body { word-break: keep-all; overflow-wrap: break-word }"),
    "ko-font": ("WARN", "G8", "Korean text without Pretendard", '"Pretendard Variable", Pretendard, ... in the stack'),
    "ko-line-height": ("FAIL", "G8", "Korean body line-height below 1.6", "1.6-1.75 for Korean body text"),
    "light-weight": ("WARN", "G1", "font-weight below 400", "400 or more; light weights read poorly, Hangul worst"),
    "heavy-display": ("WARN", "G1", "headline weight 700+", "600 with negative tracking reads more refined"),
    "date-weekday": ("FAIL", "G4", "a date whose weekday is wrong for its year", "fix the weekday or the date; sample data must be internally true"),
    "skip-link": ("WARN", "G7", "no skip link to the main content", '<a class="skip" href="#main">Skip to content</a> as the first focusable element'),
    "big-live-region": ("WARN", "G7", "a large aria-live or status region (screen readers re-read all of it on each change)", "announce a short message in a small visually-hidden status element instead"),
    "table-mobile": ("WARN", "G6", "a table with no mobile layout", "under ~640px stack each row as a labelled block, or keep tables to 2-3 narrow columns"),
    "outside-click": ("WARN", "G7", "an outside-click closer that checks contains(e.target) on a page that replaces element content", "a click handler that re-renders a menu detaches e.target, so the closer fires: check e.composedPath() or stop propagation inside the menu"),
    "inverse-button": ("WARN", "G2", "a button inside a toast, popover or dark bar that overrides its text colour but not its background", "give buttons on inverted surfaces their own colour and background pair"),
    "script-syntax": ("FAIL", "G7", "an inline script that does not parse", "fix the syntax error node reports"),
    "measure": ("WARN", "G1", "no line-length limit for text (ch or em max-width)", "max-width: 65ch (Latin) or 36em (Korean)"),
}


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def oklch_to_rgb(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b
    l3, m3, s3 = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3
    g = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3
    bb = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3
    return tuple(lin_to_srgb(x) for x in (r, g, bb))


def parse_num(tok, scale=1.0):
    tok = tok.strip()
    if tok.endswith("%"):
        return float(tok[:-1]) / 100 * scale
    if tok.endswith("deg"):
        tok = tok[:-3]
    return float(tok)


def parse_color(value):
    v = value.strip().lower()
    m = re.fullmatch(r"#([0-9a-f]{3,8})", v)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (r, g, b, a)
    m = re.fullmatch(r"(rgba?|hsla?|oklch)\((.*)\)", v)
    if not m:
        return {"white": (1, 1, 1, 1), "black": (0, 0, 0, 1)}.get(v)
    kind, body = m.groups()
    parts = re.split(r"[\s,/]+", body.strip())
    try:
        alpha = 1.0
        if kind.startswith("rgb"):
            r, g, b = (parse_num(p, 255) / 255 if not p.endswith("%") else parse_num(p) for p in parts[:3])
            if len(parts) > 3:
                alpha = parse_num(parts[3])
            return (r, g, b, alpha)
        if kind.startswith("hsl"):
            hh, s, l = parse_num(parts[0]), parse_num(parts[1]) / (1 if parts[1].endswith("%") else 100), parse_num(parts[2]) / (1 if parts[2].endswith("%") else 100)
            s, l = (s, l) if parts[1].endswith("%") else (s, l)
            cc = (1 - abs(2 * l - 1)) * s
            x = cc * (1 - abs((hh / 60) % 2 - 1))
            mm = l - cc / 2
            seg = int(hh // 60) % 6
            r, g, b = [(cc, x, 0), (x, cc, 0), (0, cc, x), (0, x, cc), (x, 0, cc), (cc, 0, x)][seg]
            if len(parts) > 3:
                alpha = parse_num(parts[3])
            return (r + mm, g + mm, b + mm, alpha)
        l = parse_num(parts[0]) if parts[0].endswith("%") else float(parts[0])
        c = float(parts[1].rstrip("%")) * (0.004 if parts[1].endswith("%") else 1)
        h = 0.0 if parts[2] == "none" else parse_num(parts[2])
        if len(parts) > 3:
            alpha = parse_num(parts[3])
        r, g, b = oklch_to_rgb(l, c, h)
        return (r, g, b, alpha)
    except (ValueError, IndexError):
        return None


def luminance(rgb):
    r, g, b = (srgb_to_lin(max(0.0, min(1.0, x))) for x in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def blend(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def contrast(fg, bg):
    if fg[3] < 1:
        fg = blend(fg, bg)
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


class Lint:
    def __init__(self, allow):
        self.allow = set(allow)
        self.findings = []

    def add(self, rule, path, line, detail):
        if rule in self.allow:
            return
        sev, gate, msg, fix = RULES[rule]
        self.findings.append({"rule": rule, "severity": sev, "gate": gate, "file": str(path), "line": line,
                              "message": msg + (f": {detail}" if detail else ""), "fix": fix})


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), css, flags=re.S)


def iter_rules(css, offset=0):
    css = strip_comments(css)
    stack = []
    buf_start = 0
    selector_start = 0
    i = 0
    while i < len(css):
        ch = css[i]
        if ch == "{":
            sel = css[selector_start:i].strip()
            stack.append((sel, i + 1))
            selector_start = i + 1
        elif ch == "}":
            if stack:
                sel, start = stack.pop()
                body = css[start:i]
                if "{" not in body:
                    ctx = [s for s, _ in stack]
                    yield sel, body, ctx, offset + start
            selector_start = i + 1
        elif ch == ";" and not stack:
            selector_start = i + 1
        i += 1
    _ = buf_start


def declarations(body):
    for part in body.split(";"):
        if ":" in part:
            prop, val = part.split(":", 1)
            yield prop.strip().lower(), val.strip()


def collect(paths):
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files += [f for f in p.rglob("*") if f.suffix.lower() in {".html", ".htm", ".css"} and "node_modules" not in f.parts]
        elif p.exists():
            files.append(p)
    return files


def lint(paths, allow):
    L = Lint(allow)
    files = collect(paths)
    if not files:
        print("design_lint: no .html or .css files found", file=sys.stderr)
        sys.exit(2)
    css_chunks, html_docs = [], []
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix.lower() == ".css":
            css_chunks.append((f, text, 0, text))
        else:
            html_docs.append((f, text))
            for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, flags=re.S | re.I):
                css_chunks.append((f, m.group(1), m.start(1), text))
    tokens = defaultdict(dict)
    rules = []
    for f, css, off, full in css_chunks:
        for sel, body, ctx, start in iter_rules(css, off):
            rules.append((f, sel, body, ctx, line_of(full, start)))
            for prop, val in declarations(body):
                if prop.startswith("--"):
                    theme = "dark" if re.search(r"dark", sel + " ".join(ctx)) else "ko" if ":lang(ko)" in sel else "light"
                    if re.search(r":root|html|\[data-theme|\.dark|\.light|body", sel):
                        tokens[theme][prop] = val
    check_css(L, rules)
    check_tokens(L, tokens, files[0])
    for f, text in html_docs:
        check_html(L, f, text, rules, tokens)
    return L.findings


def check_css(L, rules):
    sizes, families = set(), set()
    has_focus = has_media = has_reduced = has_motion = has_measure = False
    hover_outside = 0
    for f, sel, body, ctx, line in rules:
        ctxs = " ".join(ctx).lower()
        reduced = "prefers-reduced-motion" in ctxs
        if "@media" in ctxs:
            has_media = True
        if reduced:
            has_reduced = True
        if ":focus-visible" in sel or ":focus" in sel:
            has_focus = True
        if ":hover" in sel and "hover: hover" not in ctxs.replace("hover:hover", "hover: hover"):
            hover_outside += 1
        is_root = bool(re.search(r":root|\[data-theme|\.dark\b", sel))
        helper = bool(re.search(r"sr-only|visually-hidden|screen-reader", sel))
        decl = dict(declarations(body))
        if re.search(r"(toast|snackbar|popover|tooltip|inverse|dark|banner)[\w-]*\s+[^,{]*(\bbutton\b|\.btn\b|\.button\b|\bbutton:|\.btn[\w-]*)", sel) and "color" in decl and not any(k in decl for k in ("background", "background-color")):
            L.add("inverse-button", f, line, sel)
        for prop, val in declarations(body):
            low = val.lower()
            if prop.startswith("--"):
                continue
            if "!important" in low and not reduced:
                L.add("important", f, line, f"{sel} {{ {prop} }}")
            if prop in ("transition", "transition-property") and re.search(r"\ball\b", low):
                L.add("transition-all", f, line, sel)
            if prop.startswith(("transition", "animation")) and "none" not in low and not reduced:
                has_motion = True
            if prop in ("outline", "outline-style") and low in ("none", "0") and ":focus-visible" not in sel:
                L.add("outline-none", f, line, sel)
            if prop == "max-width" and re.search(r"\d(ch|em)\b|var\(--(prose|measure)", low):
                has_measure = True
            if not is_root and prop in ("color", "background", "background-color", "border", "border-color",
                                        "border-top", "border-bottom", "border-left", "border-right", "fill",
                                        "stroke", "box-shadow", "outline", "outline-color", "text-decoration-color"):
                for m in COLOR_LIT.finditer(val):
                    lit = m.group(0).lower()
                    if lit in ("rgba(0,0,0,0)", "rgba(0, 0, 0, 0)"):
                        continue
                    L.add("raw-color", f, line, f"{sel} {{ {prop}: {lit} }}")
            if prop in ("border-radius", "border-top-left-radius", "border-top-right-radius", "border-bottom-left-radius", "border-bottom-right-radius") and "var(" not in low:
                for m in PX.finditer(val):
                    if float(m.group(1)) not in RADIUS_OK:
                        L.add("off-scale-radius", f, line, f"{sel} {{ {prop}: {val} }}")
            if not helper and re.fullmatch(r"(margin|padding)(-(top|right|bottom|left|inline|block)(-(start|end))?)?|gap|row-gap|column-gap", prop):
                for m in PX.finditer(val):
                    n = abs(float(m.group(1)))
                    if n in SPACE_SCALE:
                        continue
                    L.add("near-scale-space" if n in SPACE_NEAR else "off-scale-space", f, line, f"{sel} {{ {prop}: {val} }}")
                for m in REM.finditer(val):
                    n = abs(float(m.group(1))) * 16
                    if n not in SPACE_SCALE and n not in SPACE_NEAR:
                        L.add("off-scale-space", f, line, f"{sel} {{ {prop}: {val} }}")
            if prop == "font-size" and "var(" not in low and "clamp" not in low and "inherit" not in low:
                n = None
                m = PX.search(val)
                if m:
                    n = float(m.group(1))
                else:
                    m = REM.search(val)
                    if m:
                        n = float(m.group(1)) * 16
                if n is not None:
                    sizes.add(n)
                    if n not in TYPE_SCALE:
                        L.add("off-scale-type", f, line, f"{sel} {{ font-size: {val} }}")
                    if re.search(r"\b(input|select|textarea)\b", sel) and n < 16:
                        L.add("input-size", f, line, sel)
            if prop == "font-family":
                first = val.split(",")[0].strip().strip("'\"").lower()
                if first and not first.startswith("var(") and not re.search(r"mono|code|courier|consol", first) and first not in ("inherit", "system-ui", "-apple-system"):
                    families.add(first)
            if prop == "font-weight":
                try:
                    w = int(re.sub(r"[^0-9]", "", val) or 400)
                except ValueError:
                    w = 400
                if w < 400:
                    L.add("light-weight", f, line, f"{sel} {{ font-weight: {val} }}")
                if w >= 700 and re.search(r"\bh1\b|display|hero", sel):
                    L.add("heavy-display", f, line, f"{sel} {{ font-weight: {val} }}")
            if prop in ("width", "min-width") and (m := PX.fullmatch(val.strip())) and float(m.group(1)) > 390:
                L.add("fixed-width", f, line, f"{sel} {{ {prop}: {val} }}")
    if len(sizes) > 8:
        L.add("too-many-sizes", rules[0][0], 0, f"{len(sizes)} literal sizes")
    if len(families) > 1:
        L.add("families", rules[0][0], 0, ", ".join(sorted(families)))
    if rules and not has_focus:
        L.add("focus", rules[0][0], 0, "")
    if rules and not has_media:
        L.add("no-media", rules[0][0], 0, "")
    if has_motion and not has_reduced:
        L.add("reduced-motion", rules[0][0], 0, "")
    if hover_outside:
        L.add("hover-media", rules[0][0], 0, f"{hover_outside} rule(s)")
    if rules and not has_measure:
        L.add("measure", rules[0][0], 0, "")


def resolve(tok, value, depth=0):
    if depth > 6 or value is None:
        return value
    m = re.fullmatch(r"\s*var\((--[\w-]+)(?:\s*,\s*([^)]*))?\)\s*", value)
    if m:
        return resolve(tok, tok.get(m.group(1), m.group(2)), depth + 1)
    return value


def check_tokens(L, tokens, where):
    for theme, raw in tokens.items():
        if theme == "ko":
            continue
        tok = dict(tokens.get("light", {}))
        tok.update(raw)
        col = {k: parse_color(resolve(tok, v) or "") for k, v in tok.items()}
        col = {k: v for k, v in col.items() if v}
        for t in TEXT_TOKENS + ["--accent-text"]:
            c = col.get(t)
            if not c:
                continue
            if c[3] == 1 and (c[:3] in ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0))):
                L.add("pure-black-white", where, 0, f"{theme} {t}")
            for s in SURFACE_TOKENS if t != "--accent-text" else ["--bg"]:
                bg = col.get(s)
                if not bg:
                    continue
                ratio = contrast(c, bg if bg[3] == 1 else blend(bg, col.get("--bg", (1, 1, 1, 1))))
                if ratio < 4.5:
                    L.add("contrast", where, 0, f"{theme}: {t} on {s} = {ratio:.2f}:1 (needs 4.5)")
        if col.get("--on-accent") and col.get("--accent"):
            ratio = contrast(col["--on-accent"], col["--accent"])
            if ratio < 4.5:
                L.add("contrast", where, 0, f"{theme}: --on-accent on --accent = {ratio:.2f}:1 (needs 4.5)")
        if col.get("--border-input") and col.get("--bg"):
            ratio = contrast(col["--border-input"], col["--bg"])
            if ratio < 3:
                L.add("border-contrast", where, 0, f"{theme}: --border-input on --bg = {ratio:.2f}:1 (needs 3)")
        if col.get("--accent") and col.get("--bg"):
            ratio = contrast(col["--accent"], col["--bg"])
            if ratio < 3:
                L.add("contrast", where, 0, f"{theme}: --accent on --bg = {ratio:.2f}:1 (UI needs 3)")


def visible_text(html):
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", " ", html)


WEEKDAYS_EN = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
WEEKDAYS_KO = {"월": 0, "화": 1, "수": 2, "목": 3, "금": 4, "토": 5, "일": 6}
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
WD = r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.?"
MO = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
DATE_PATTERNS = [
    (re.compile(WD + r",?\s+(\d{1,2})\s+" + MO + r"(?:,?\s+(20\d\d))?"), "wdm"),
    (re.compile(WD + r",?\s+" + MO + r"\s+(\d{1,2})(?:,?\s+(20\d\d))?"), "wmd"),
    (re.compile(r"(?:(20\d\d)년\s*)?(\d{1,2})월\s*(\d{1,2})일\s*\(?([월화수목금토일])(?:\)|요일)"), "ko"),
]


def _weekday(year, month, day):
    try:
        return date(year, month, day).weekday()
    except ValueError:
        return None


def check_dates(L, f, text):
    plain = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    years = re.findall(r"\b(20\d\d)\b", re.sub(r"<[^>]+>", " ", plain))
    page_year = int(max(set(years), key=years.count)) if years else None
    seen = set()
    for pat, kind in DATE_PATTERNS:
        for m in pat.finditer(plain):
            if kind == "ko":
                y, mo, d, wd = m.group(1), int(m.group(2)), int(m.group(3)), WEEKDAYS_KO[m.group(4)]
            elif kind == "wdm":
                wd, d, mo, y = WEEKDAYS_EN[m.group(1).lower()], int(m.group(2)), MONTHS[m.group(3).lower()], m.group(4)
            else:
                wd, mo, d, y = WEEKDAYS_EN[m.group(1).lower()], MONTHS[m.group(2).lower()], int(m.group(3)), m.group(4)
            year = int(y) if y else page_year
            if year is None or (m.group(0), year) in seen:
                continue
            seen.add((m.group(0), year))
            try:
                real = date(year, mo, d).weekday()
            except ValueError:
                L.add("date-weekday", f, line_of(text, m.start()), f"{m.group(0)} is not a date in {year}")
                continue
            if not y and any(_weekday(int(o), mo, d) == wd for o in set(years)):
                continue
            if real != wd:
                L.add("date-weekday", f, line_of(text, m.start()), f"{m.group(0).strip()} ({year}{'' if y else ', the page year'}) is a {date(year, mo, d).strftime('%A')}")


def element_text(text, start):
    tag = re.match(r"<([a-zA-Z0-9]+)", text[start:]).group(1)
    depth, i = 0, start
    for t in re.finditer(r"<(/?)" + tag + r"\b[^>]*?(/?)>", text[start:], re.I):
        if t.group(2):
            continue
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return text[start:start + t.end()]
    return text[start:start + 2000]


def check_scripts(L, f, text):
    scripts = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", text, re.S | re.I) if "src=" not in m.group(1)]
    js = "\n".join(body for _, _, body in scripts)
    if re.search(r"addEventListener\(\s*['\"](click|pointerdown|mousedown)", js) and re.search(r"\.contains\(\s*(e|ev|evt|event)\.target\s*\)", js) and re.search(r"\.(innerHTML|replaceChildren|textContent)\s*=|replaceChildren\(", js) and "composedPath" not in js:
        L.add("outside-click", f, 1, "")
    node = shutil.which("node")
    if not node:
        return
    for start, attrs, body in scripts:
        if re.search(r'type=["\'](?!module|text/javascript|application/javascript)', attrs) or not body.strip():
            continue
        suffix = ".mjs" if "module" in attrs else ".js"
        with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False) as tmp:
            tmp.write(body)
        try:
            r = subprocess.run([node, "--check", tmp.name], capture_output=True, text=True, timeout=20)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
        if r.returncode != 0:
            msg = next((ln for ln in r.stderr.splitlines() if "Error" in ln), r.stderr.strip()[:120])
            L.add("script-syntax", f, line_of(text, start), msg)


def check_html(L, f, text, rules, tokens):
    if not re.search(r'<meta[^>]+name=["\']viewport', text, re.I):
        L.add("viewport", f, 1, "")
    m = re.search(r"<html[^>]*>", text, re.I)
    lang = re.search(r'lang=["\']([\w-]+)', m.group(0)).group(1).lower() if m and re.search(r"lang=", m.group(0)) else None
    if m and not lang:
        L.add("lang", f, line_of(text, m.start()), "")
    if not re.search(r"<h1\b", text, re.I):
        L.add("no-h1", f, 1, "")
    body_text = visible_text(text)
    if len(HANGUL.findall(body_text)) >= 20:
        if lang and not lang.startswith("ko"):
            L.add("ko-lang", f, 1, f"lang={lang}")
        css_all = " ".join(body for _, _, body, _, _ in rules).lower()
        if "keep-all" not in css_all:
            L.add("ko-keep-all", f, 1, "")
        if "pretendard" not in css_all and "pretendard" not in text.lower():
            L.add("ko-font", f, 1, "")
        lh = None
        for _, sel, body, ctx, _ in rules:
            for prop, val in declarations(body):
                if prop == "--lh-body" and (":lang(ko)" in sel or lh is None):
                    lh = val
                if prop == "line-height" and re.fullmatch(r"(html|body|:root|body:lang\(ko\)|:lang\(ko\) body|p)", sel.strip()) and lh is None:
                    lh = val
        try:
            if lh is not None and "var(" not in lh and float(re.sub(r"[^0-9.]", "", lh)) < 1.6:
                L.add("ko-line-height", f, 1, f"line-height {lh}")
        except ValueError:
            pass
    primary = re.compile(r'class=["\'][^"\']*\b(btn-primary|button-primary|primary-button|cta-primary|is-primary|primary)\b[^"\']*["\']', re.I)
    sections = re.split(r"<section\b", text, flags=re.I)
    for i, chunk in enumerate(sections[1:], 1):
        n = len(primary.findall(chunk.split("</section>")[0]))
        if n > 1:
            L.add("one-goal" if i == 1 else "primary-per-section", f, line_of(text, text.find(chunk)), f"{n} primary actions")
    total = len(primary.findall(text))
    if len(sections) == 1 and total > 3:
        L.add("many-primaries", f, 1, f"{total} primary-styled elements")
    check_dates(L, f, text)
    check_scripts(L, f, text)
    if re.search(r"<(nav|header)\b", text, re.I) and len(sections) > 2 and not re.search(r"<a\b[^>]*>[^<]*(skip|본문)", text, re.I):
        L.add("skip-link", f, 1, "")
    for m in re.finditer(r"<[a-zA-Z0-9]+\b[^>]*(aria-live=[\"'](polite|assertive)|role=[\"'](status|alert|log))[^>]*>", text, re.I):
        n = len(visible_text(element_text(text, m.start())).split())
        ident = re.search(r'\bid=["\']([\w-]+)', m.group(0))
        small = re.match(r"<(p|span|output|small|strong|em)\b", m.group(0), re.I) or re.search(r"msg|message|status|toast|alert|announce|sr-only|visually-hidden|count|result", m.group(0), re.I)
        filled = n == 0 and ident and not small and re.search(r"['\"#]" + re.escape(ident.group(1)) + r"['\"]", text) and re.search(r"innerHTML\s*[+]?=\s*[`'\"][^`'\"]*<", text)
        if n > 60:
            L.add("big-live-region", f, line_of(text, m.start()), f"about {n} words")
        elif filled:
            L.add("big-live-region", f, line_of(text, m.start()), f"#{ident.group(1)} is filled by script; a re-rendered live region is read again in full")
    if re.search(r"<table\b", text, re.I):
        mobile = any(re.search(r"max-width", " ".join(ctx)) and re.search(r"\b(table|thead|tbody|tr|td|th)\b", sel) for _, sel, _, ctx, _ in rules)
        if not mobile:
            L.add("table-mobile", f, line_of(text, text.lower().find("<table")), "")
    single = not any(x.suffix.lower() in (".html", ".htm") and x != f for x in f.parent.glob("*.htm*"))
    for m in re.finditer(r"<a\b[^>]*>", text, re.I):
        tag = m.group(0)
        if not primary.search(tag):
            continue
        href = re.search(r'href=["\']([^"\']*)["\']', tag)
        h = href.group(1) if href else ""
        if h in ("", "#") or re.fullmatch(r"#(pricing|price|plans|top)", h) or (single and h.startswith("/") and not h.startswith("//")):
            L.add("dead-cta", f, line_of(text, m.start()), f'href="{h}"')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--allow", nargs="*", default=[], help="rule ids the brief explicitly allows")
    ap.add_argument("--rules", action="store_true", help="print the rule catalogue and exit")
    a = ap.parse_args()
    if a.rules:
        for rid, (sev, gate, msg, fix) in RULES.items():
            print(f"{sev:<4} {gate} {rid:<20} {msg}\n      fix: {fix}")
        return
    if not a.paths:
        ap.error("give at least one file or folder")
    findings = lint(a.paths, a.allow)
    fails = [x for x in findings if x["severity"] == "FAIL"]
    if a.json:
        print(json.dumps({"fails": len(fails), "warns": len(findings) - len(fails), "findings": findings}, ensure_ascii=False, indent=1))
    else:
        for x in sorted(findings, key=lambda x: (x["severity"] != "FAIL", x["gate"], x["rule"])):
            loc = f"{x['file']}:{x['line']}" if x["line"] else x["file"]
            print(f"{x['severity']} {x['gate']} {x['rule']:<18} {loc}  {x['message']}\n      fix: {x['fix']}")
        gates = sorted({x["gate"] for x in fails})
        print(f"\n{len(fails)} FAIL, {len(findings) - len(fails)} WARN" + (f" (gates failing: {', '.join(gates)})" if gates else " (mechanical gates pass)"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
