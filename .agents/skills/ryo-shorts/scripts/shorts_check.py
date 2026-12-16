#!/usr/bin/env python3
"""Checks for a vertical short built from the ryo-shorts template (references/layout.md, references/motion.md).
Why: a short lives on its first seconds, its pace and its sound effects. hyperframes check covers the safe area,
overflow and contrast; this covers what it cannot see: length, the whispered hook starting at once, every sound
effect landing on a motion, the picture never standing still for more than 3 s, and text sizes for a phone.
Usage: python3 shorts_check.py videos/shorts/sNN-<topic>      (the short folder: script.md, sfx_plan.json, project/)
Exit: 0 = no errors, 1 = errors, 2 = could not run. Read-only. stdlib only.
Motion times are read from the built compositions: calls of the _shorts.js helpers and tl.to/from/fromTo/set.
Their time argument must be a number expression after build (cues like {{c01-02}} become numbers).
"""
import ast
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

MIN_S, MAX_S = 55.0, 59.5
HOOK_START_MAX = 0.3
SYNC_TOL = 0.1
STILL_MAX = 3.0
FONT_MIN, FONT_MIN_FIGURE = 40, 32
# helper -> index of its time argument (and the default when the argument is left out)
HELPERS = {"enterSlide": (1, 0.0), "enterRise": (1, 0.0), "enterCut": (1, 0.0), "pop": (1, None), "fadeIn": (1, None),
           "fadeOut": (1, None), "punch": (1, None), "slam": (1, None), "hl": (1, None), "shake": (1, None),
           "countUp": (3, None), "zoomTo": (2, None)}
CALL = re.compile(r"(?<![\w.])(" + "|".join(HELPERS) + r"|tl\.(?:to|from|fromTo|set))\s*\(")

errors = []


def err(rule, where, msg):
    errors.append(f"ERROR {rule} {where}: {msg}")


def split_args(text, start):
    """Arguments of the call whose '(' is at text[start - 1]; returns (args, end index)."""
    depth, quote, cur, args, i = 0, None, "", [], start
    while i < len(text):
        ch = text[i]
        if quote:
            cur += ch
            if ch == "\\":
                cur += text[i + 1]
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'`":
            quote = ch
            cur += ch
        elif ch in "([{":
            depth += 1
            cur += ch
        elif ch in ")]}":
            if depth == 0:
                args.append(cur.strip())
                return [a for a in args if a], i
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            args.append(cur.strip())
            cur = ""
        else:
            cur += ch
        i += 1
    return None, i


def num(expr):
    """Value of a number expression such as (1.25+0.70)+0.15, or None."""
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        return None
    ok = all(isinstance(n, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd))
             for n in ast.walk(tree))
    if not ok or any(isinstance(n, ast.Constant) and not isinstance(n.value, (int, float)) for n in ast.walk(tree)):
        return None
    return float(eval(compile(tree, "<expr>", "eval")))


def motion_times(html, where):
    script = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    script = re.sub(r"/\*shorts-js:start\*/.*?/\*shorts-js:end\*/", "", script, flags=re.S)  # the helper definitions
    script = re.sub(r"//[^\n]*", "", script)
    times = []
    for m in CALL.finditer(script):
        args, _ = split_args(script, m.end())
        if args is None:
            continue
        name = m.group(1)
        if name.startswith("tl."):
            if len(args) >= 2 and args[0] == "{}":  # tl.to({}, { duration }) keeps the scene length, not a motion
                continue
            expr = args[-1] if len(args) >= (4 if name == "tl.fromTo" else 3) else None
            default = None
        else:
            idx, default = HELPERS[name]
            expr = args[idx] if len(args) > idx else None
        if expr is None:
            if default is None:
                err("motion_time", where, f"{name}({', '.join(args)[:60]}) has no time")
                continue
            times.append(default)
            continue
        t = num(expr)
        if t is None:
            err("motion_time", where, f"cannot read the time 「{expr[:40]}」 of {name}(); use a number or a cue like {{{{c01-02}}}}")
        else:
            times.append(t)
    return times


class FontScan(HTMLParser):
    def __init__(self, where):
        super().__init__()
        self.where, self.stack = where, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        in_stage = any("s-stage" in c for c in self.stack) or "s-stage" in (a.get("class") or "")
        self.stack.append(a.get("class") or "")
        if tag in ("br", "img", "input", "meta", "link"):
            self.stack.pop()
        m = re.search(r"font-size\s*:\s*([\d.]+)px", a.get("style") or "")
        if m:
            lim = FONT_MIN_FIGURE if in_stage else FONT_MIN
            if float(m.group(1)) < lim:
                err("font_size", f"{self.where} #{a.get('id', tag)}", f"{m.group(1)}px; text is {lim}px or larger ({'figure in .s-stage' if in_stage else 'outside a zoomable figure'})")

    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()


def main():
    global MIN_S, MAX_S
    args = [a for a in sys.argv[1:] if not a.startswith("--length=")]
    for a in sys.argv[1:]:
        if a.startswith("--length="):  # selftest only: --length=5:60
            MIN_S, MAX_S = (float(x) for x in a.split("=", 1)[1].split(":"))
    d = Path(args[0] if args else ".").resolve()
    p = d / "project"
    need = [p / "index.html", p / "timeline.built.json", d / "sfx_plan.json", p / "assets/sfx/bed.wav", p / "audio_meta.json"]
    missing = [str(x.relative_to(d)) for x in need if not x.exists()]
    if missing:
        print("shorts_check: missing " + ", ".join(missing) + " (run make_config, the voice, build.py, plan_sfx and make_sfx_bed first)", file=sys.stderr)
        return 2
    tb = json.loads((p / "timeline.built.json").read_text())
    plan = json.loads((d / "sfx_plan.json").read_text())
    total = float(tb["total_s"])

    if not MIN_S <= total <= MAX_S:
        err("length", "timeline.built.json", f"{total:.2f}s; a short is {MIN_S:g}–{MAX_S:g}s (tune lead / tail / gaps / extra, or the script)")
    hook = tb["lines"].get("hook-01")
    if hook is None:
        err("hook", "timeline.built.json", "no hook-01 line")
    elif hook["start"] > HOOK_START_MAX:
        err("hook", "timeline.built.json", f"the theme starts at {hook['start']:.2f}s; start it within {HOOK_START_MAX}s")
    meta = json.loads((p / "audio_meta.json").read_text())
    if not any(v["id"].startswith("hook-") for v in meta["voices"]):
        err("hook", "audio_meta.json", "no hook-* voice")
    if 'src="assets/sfx/bed.wav"' not in (p / "index.html").read_text():
        err("sfx", "index.html", "the sound-effect track assets/sfx/bed.wav is not on the timeline")
    if abs(float(plan["total_s"]) - total) > 0.05:
        err("sfx", "sfx_plan.json", f"made for {plan['total_s']}s but the video is {total}s; rerun plan_sfx.py and make_sfx_bed.py after build.py")

    motions = []  # absolute times
    css_rules = []
    for sc in tb["scenes"]:
        comp = p / "compositions" / f"{sc['id']}.html"
        if not comp.exists():
            err("scene", str(comp.relative_to(d)), "missing; run build.py")
            continue
        html = comp.read_text()
        where = f"compositions/{sc['id']}.html"
        motions += [round(sc["start"] + t, 3) for t in motion_times(html, where)]
        FontScan(where).feed(html)
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", "\n".join(re.findall(r"<style>(.*?)</style>", html, re.S))):
            m = re.search(r"font-size\s*:\s*([\d.]+)px", body)
            if m and float(m.group(1)) < FONT_MIN_FIGURE:
                css_rules.append((where, sel.strip().splitlines()[-1].strip(), m.group(1)))
    for where, sel, px in dict.fromkeys(css_rules):
        err("font_size", f"{where} {sel}", f"{px}px; text is {FONT_MIN_FIGURE}px or larger even inside a figure")

    motions.sort()
    for pl in plan["placements"]:
        near = min((abs(m - pl["t"]) for m in motions), default=None)
        if near is None or near > SYNC_TOL:
            err("sfx_sync", f"{pl['scene']} {pl['t']:.2f}s", f"`{pl['kind']}` {pl['anchor']} has no motion starting within {SYNC_TOL}s"
                + (f" (nearest {near:.2f}s away)" if near is not None else ""))
    points = sorted(set([0.0] + [s["start"] for s in tb["scenes"]] + motions))
    for a, b in zip(points, points[1:] + [total]):
        if b - a > STILL_MAX + 1e-6:
            sc = next((s["id"] for s in tb["scenes"] if s["start"] <= a < s["start"] + s["dur"]), "?")
            err("still", f"{sc} {a:.2f}–{b:.2f}s", f"nothing moves for {b - a:.2f}s; add a motion (zoom, highlight, pop) within {STILL_MAX:g}s")

    for e in errors:
        print(e)
    print(f"shorts_check: {total:.2f}s, {len(tb['scenes'])} cuts, {len(motions)} motions, {len(plan['placements'])} sound effects, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
