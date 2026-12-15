#!/usr/bin/env python3
"""HyperFrames layout and timeline rule check for scenes-src (static; runs in seconds, before any snapshot review).
Layout: draw.io diagrams use the full canvas, connector arrows are orthogonal, camera / highlight rectangles stay inside the image.
Timeline: zoom <= 2x, a visible .v-hl whenever zoom > 1.2x, camera moves >= 0.8 s and back to 1x before the panel disappears,
on-screen text >= 23px, no framed summary card beside a diagram. Rule list and reasons: see the comments above each section.
Why: a detailed diagram compressed into a split panel becomes unreadable, diagonal arrows are hard to follow, and a camera or
.v-hl rectangle past the image edge shows blank canvas (video04, after re-exported PNGs came out shorter). The timeline rules are
the video rules in videos/README.md; they are judged on the GSAP timeline itself, so gaps shorter than a frame are not missed.
A diagonal segment is allowed only with data-allow-diagonal="true" and data-diagonal-reason.
Usage: python3 layout_check.py [projectDir]   (projectDir = folder with scenes-src/ and timeline.built.json; default: cwd)
Exit: 0 = no findings, 1 = findings, 2 = could not run. Read-only. stdlib only.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

MIN_DIAGRAM_WIDTH = 1760
MIN_DIAGRAM_HEIGHT = 700
ORTHOGONAL_TOLERANCE_PX = 2.0
RECT_TOLERANCE_PX = 2.0
NUM = r"-?(?:\d+\.\d+|\.\d+|\d+)"
CAMP = re.compile(r"camP\(\s*\[\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*\]\s*,\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*(?:,\s*(" + NUM + r")\s*)?\)")

errors = []
panel_count = 0
connector_count = 0
rect_count = 0


def err(rule, where, msg):
    errors.append(f"ERROR {rule} {where}: {msg}")


def diagonal_allowed(attrs):
    allow = attrs.get("data-allow-diagonal") or ""
    reason = attrs.get("data-diagonal-reason") or ""
    return allow == "true" and bool(reason.strip())


def style_px(style, key):
    m = re.search(rf"(?:^|;)\s*{re.escape(key)}\s*:\s*([0-9]+(?:\.[0-9]+)?)px", style)
    return float(m.group(1)) if m else None


class SceneParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.div_stack = []
        self.panels = []
        self.connectors = []
        self.cams = []  # {"id", "line", "img": (w, h) or None, "hls": [(id, style, line)]}
        self.cam_stack = []

    def _start(self, tag, attrs, self_closing=False):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if tag == "div":
            classes = set(attrs.get("class", "").split())
            panel = None
            if "v-panel" in classes:
                panel = {
                    "id": attrs.get("id", "(no id)"),
                    "style": attrs.get("style", ""),
                    "line": line,
                    "has_diagram": False,
                }
            self.div_stack.append(panel)
            if "cam" in classes:
                cam = {"id": attrs.get("id", "(no id)"), "line": line, "img": None, "hls": [], "depth": len(self.div_stack)}
                self.cams.append(cam)
                self.cam_stack.append(cam)
            elif "v-hl" in classes and self.cam_stack:
                self.cam_stack[-1]["hls"].append((attrs.get("id", "(no id)"), attrs.get("style", ""), line))
        elif tag == "img":
            if self.cam_stack and self.cam_stack[-1]["img"] is None:
                try:
                    self.cam_stack[-1]["img"] = (float(attrs["width"]), float(attrs["height"]))
                except (KeyError, ValueError):
                    pass
            src = attrs.get("src", "")
            if src.startswith("assets/diagrams/"):
                for panel in reversed(self.div_stack):
                    if panel is not None:
                        panel["has_diagram"] = True
                        break
        classes = set(attrs.get("class", "").split())
        is_connector = tag in {"line", "polyline"} or "marker-end" in attrs or bool(classes & {"ln", "line", "connector"})
        if tag in {"path", "line", "polyline"} and is_connector:
            self.connectors.append({"tag": tag, "attrs": attrs, "line": line, "id": attrs.get("id", "(no id)")})
        if self_closing and tag == "div" and self.div_stack:
            self._end("div")

    def handle_starttag(self, tag, attrs):
        self._start(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self._start(tag, attrs, self_closing=True)

    def _end(self, tag):
        if tag != "div" or not self.div_stack:
            return
        if self.cam_stack and self.cam_stack[-1]["depth"] == len(self.div_stack):
            self.cam_stack.pop()
        panel = self.div_stack.pop()
        if panel is not None:
            self.panels.append(panel)

    def handle_endtag(self, tag):
        self._end(tag)


TOKEN = re.compile(r"[AaCcHhLlMmQqSsTtVvZz]|-?(?:\d+\.\d+|\.\d+|\d+)")


def path_segments(d):
    tokens = TOKEN.findall(d)
    segments = []
    curved = False
    cur = None
    cmd = None
    i = 0
    while i < len(tokens):
        if re.fullmatch(r"[A-Za-z]", tokens[i]):
            cmd = tokens[i]
            if cmd in "CcSsQqTtAa":
                curved = True
            i += 1
            continue
        if cmd in ("M", "m", "L", "l"):
            if i + 1 >= len(tokens):
                break
            x = float(tokens[i])
            y = float(tokens[i + 1])
            if cmd.islower() and cur is not None:
                x += cur[0]
                y += cur[1]
            nxt = (x, y)
            if cmd in ("L", "l") and cur is not None:
                segments.append((cur, nxt))
            cur = nxt
            if cmd in ("M", "m"):
                cmd = "l" if cmd == "m" else "L"
            i += 2
        elif cmd in ("H", "h"):
            x = float(tokens[i]) + (cur[0] if cmd == "h" and cur is not None else 0)
            nxt = (x, cur[1] if cur is not None else 0.0)
            if cur is not None:
                segments.append((cur, nxt))
            cur = nxt
            i += 1
        elif cmd in ("V", "v"):
            y = float(tokens[i]) + (cur[1] if cmd == "v" and cur is not None else 0)
            nxt = (cur[0] if cur is not None else 0.0, y)
            if cur is not None:
                segments.append((cur, nxt))
            cur = nxt
            i += 1
        elif cmd in ("Z", "z"):
            i += 1
        else:
            i += 1
    return segments, curved


def check_connector(scene, connector):
    global connector_count
    connector_count += 1
    attrs = connector["attrs"]
    where = f"{scene}:{connector['line']}"
    label = connector["id"]
    if connector["tag"] == "path":
        segments, curved = path_segments(attrs.get("d", ""))
        if curved:
            err("curved_arrow", where, f"{label} uses a curve; use horizontal/vertical elbow segments")
        for (x1, y1), (x2, y2) in segments:
            if abs(x2 - x1) > ORTHOGONAL_TOLERANCE_PX and abs(y2 - y1) > ORTHOGONAL_TOLERANCE_PX and not diagonal_allowed(attrs):
                err("diagonal_arrow", where, f"{label} has diagonal segment ({x1:g},{y1:g}) → ({x2:g},{y2:g}); use a right-angle elbow or annotate the exception with data-allow-diagonal and data-diagonal-reason")
    elif connector["tag"] == "line":
        try:
            x1, y1, x2, y2 = (float(attrs.get(k, 0)) for k in ("x1", "y1", "x2", "y2"))
        except ValueError:
            return
        if abs(x2 - x1) > ORTHOGONAL_TOLERANCE_PX and abs(y2 - y1) > ORTHOGONAL_TOLERANCE_PX and not diagonal_allowed(attrs):
            err("diagonal_arrow", where, f"{label} is diagonal; use a right-angle elbow or annotate the exception with data-allow-diagonal and data-diagonal-reason")
    elif connector["tag"] == "polyline":
        nums = [float(x) for x in re.findall(r"-?(?:\d+\.\d+|\.\d+|\d+)", attrs.get("points", ""))]
        points = list(zip(nums[0::2], nums[1::2]))
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            if abs(x2 - x1) > ORTHOGONAL_TOLERANCE_PX and abs(y2 - y1) > ORTHOGONAL_TOLERANCE_PX and not diagonal_allowed(attrs):
                err("diagonal_arrow", where, f"{label} has diagonal segment ({x1:g},{y1:g}) → ({x2:g},{y2:g}); use a right-angle elbow or annotate the exception with data-allow-diagonal and data-diagonal-reason")


def outside(x, y, w, h, iw, ih):
    t = RECT_TOLERANCE_PX
    return x < -t or y < -t or (iw is not None and x + w > iw + t) or (ih is not None and y + h > ih + t)


def check_rects(scene, text, parser):
    global rect_count
    for m in CAMP.finditer(text):
        x, y, w, h, _, _, iw = (float(v) for v in m.groups()[:7])
        ih = float(m.group(8)) if m.group(8) else None
        rect_count += 1
        if outside(x, y, w, h, iw, ih):
            line = text.count("\n", 0, m.start()) + 1
            size = f"{iw:g}x{ih:g}" if ih is not None else f"width {iw:g}"
            err("rect_outside_image", f"{scene}:{line}", f"camera rect [{x:g}, {y:g}, {w:g}, {h:g}] runs past the image ({size}); re-measure it on the current PNG")
    for cam in parser.cams:
        if cam["img"] is None:
            continue
        iw, ih = cam["img"]
        for hid, style, line in cam["hls"]:
            vals = [style_px(style, k) for k in ("left", "top", "width", "height")]
            if None in vals:
                continue
            rect_count += 1
            if outside(*vals, iw, ih):
                x, y, w, h = vals
                err("rect_outside_image", f"{scene}:{line}", f"{hid} [{x:g}, {y:g}, {w:g}, {h:g}] runs past the image in {cam['id']} ({iw:g}x{ih:g}); re-measure it on the current PNG")


# ---- Timeline rules: diagram camera (camP), highlight frames, on-screen text size, summary cards beside a diagram ----
# Static analysis of the GSAP timeline in scenes-src: positions are resolved with timeline.built.json ({{line}}, {{line.end}}, {{@dur}}),
# opacity comes from fi/fo/fa/pop and tl.to/set/fromTo, camera zoom from camP(rect, W, H, iw, ih). Exact, so short gaps are not missed.
# Rules (videos/README.md, references/diagram-rules.md):
#   zoom_over_2x               a camera position zooms more than 2x the whole-diagram fit
#   zoom_without_highlight     zoom > 1.2x (moving in, holding, or moving out) while no .v-hl of that camera is visible (opacity >= 0.5)
#   camera_move_too_fast       a tl.to camera move shorter than 0.8 s
#   camera_not_reset           the panel disappears (fade out / scene end) while the last camera position is not 1x
#   text_below_23px            a font-size under 23px (.src labels are exempt)
#   summary_card_beside_figure a framed card is on screen beside a diagram (data-annotation-for and answer choice cards are exempt)
#   timing_unresolved          a time, zoom or opacity that cannot be resolved statically, so the rules above cannot be judged
ZOOM_MAX = 2.0
HL_ZOOM = 1.2
MIN_CAM_DUR = 0.8
FULL_TOL = 0.01
VISIBLE = 0.5
FONT_MIN_PX = 23.0
FONT_EXEMPT = re.compile(r"\.src$")
VOID_TAGS = {"img", "br", "hr", "input", "meta", "link", "path", "use", "source"}
HELPERS = {"fi": (0.0, 1.0, 0.35), "fa": (0.0, 1.0, 0.35), "pop": (0.0, 1.0, 0.3), "fo": (None, 0.0, 0.3)}  # (opacity before, after, fade s)
NUMLIT = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
NOT_CARD_CLASSES = {"v-panel", "k-dv", "cam", "k-chip", "k-box", "k-x", "k-v", "v-hl", "v-opt", "v-tbl", "k-principle"}
BORDER = re.compile(r"(?:^|;)\s*border(?:-(?:top|right|bottom|left))?\s*:\s*([^;]+)")
FONT_DECL = re.compile(r"font-size\s*:\s*([^;\"'}]+)|fontSize\s*[:=]\s*[\"']?([^,\"'};]+)")
INF = 1e18

timeline_counts = {"camp": 0, "moves": 0, "fonts": 0, "card_pairs": 0}


def _balanced(t, i, op, cl):
    d = 1
    for j in range(i, len(t)):
        if t[j] == op:
            d += 1
        elif t[j] == cl:
            d -= 1
            if d == 0:
                return t[i:j]
    return None


def _split_top(s):
    parts, d, cur = [], 0, ""
    for ch in s:
        if ch in "([{":
            d += 1
        elif ch in ")]}":
            d -= 1
        if ch == "," and d == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip() or parts:
        parts.append(cur)
    return [p.strip() for p in parts]


def _num(s):
    s = (s or "").strip()
    return float(s) if NUMLIT.match(s) else None


def _safe_arith(text):
    import ast

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return float(n.value)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            return a * b if isinstance(n.op, ast.Mult) else a / b
        raise ValueError("unsupported expression")

    v = ev(ast.parse(text.strip(), mode="eval"))
    if v != v or v in (float("inf"), float("-inf")):
        raise ValueError("not finite")
    return v


class Cues:
    """Resolve {{line}}, {{line.end}}, {{@dur}} to scene-local seconds with project/timeline.built.json."""

    def __init__(self, project):
        self.scenes, self.lines = {}, {}
        p = project / "timeline.built.json"
        if p.is_file():
            import json
            b = json.loads(p.read_text(encoding="utf-8"))
            self.scenes = {x["id"]: x for x in b["scenes"]}
            self.lines = b["lines"]

    def cue(self, k, sid):
        sc = self.scenes.get(sid)
        if sc is None:
            raise ValueError(f"scene {sid} not in timeline.built.json")
        if k == "@dur":
            return float(sc["dur"])
        lid, end = (k[:-4], True) if k.endswith(".end") else (k, False)
        if lid not in self.lines:
            raise ValueError(f"unknown cue {{{{{k}}}}}")
        ln = self.lines[lid]
        return round(ln["start"] + (ln["dur"] if end else 0) - sc["start"], 3)

    def time(self, expr, sid):
        bad = []

        def rep(m):
            try:
                return repr(self.cue(m.group(1), sid))
            except ValueError as ex:
                bad.append(str(ex))
                return "nan"

        e = re.sub(r"\{\{([@\w.-]+)\}\}", rep, expr.strip())
        if bad:
            raise ValueError("; ".join(bad))
        try:
            return _safe_arith(e)
        except (ValueError, SyntaxError, ZeroDivisionError, RecursionError):
            raise ValueError(f"cannot resolve time '{expr.strip()}'")


def _camp_zoom(inner):
    args = _split_top(inner)
    if len(args) != 5:
        return None, f"camP has {len(args)} args; need 5 (rect, W, H, iw, ih)"
    r = args[0]
    if not (r.startswith("[") and r.endswith("]")):
        return None, "camP 1st arg is not a literal [x, y, w, h]"
    vals = [_num(p) for p in _split_top(r[1:-1])] + [_num(p) for p in args[1:]]
    if len(vals) != 8 or None in vals:
        return None, "camP has a non-numeric argument"
    x, y, w, h, W, H, iw, ih = vals
    if min(w, h, W, H, iw, ih) <= 0:
        return None, "camP has a zero/negative size"
    return min(W / w, H / h) / min(W / iw, H / ih), None


def _obj_props(obj):
    o = obj.strip()
    if not (o.startswith("{") and o.endswith("}")):
        return None
    out = {}
    for p in _split_top(o[1:-1]):
        if p:
            k, sep, v = p.partition(":")
            out[k.strip()] = v.strip() if sep else None
    return out


def _opacity_css(style):
    m = re.search(r"(?:^|;)\s*opacity\s*:\s*([\d.]+)", style or "")
    return float(m.group(1)) if m else None


def _rect(style):
    def g(k):
        m = re.search(rf"(?:^|;)\s*{k}\s*:\s*(-?[\d.]+)px", style or "")
        return float(m.group(1)) if m else None
    return g("left"), g("top"), g("width"), g("height")


class Layout(HTMLParser):
    """Elements with id (classes, style, ancestors, text), top-level children of #root, and diagram images -> holder element."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.el, self.anc, self.text, self.top, self.diag, self.annot = [], {}, {}, {}, [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        st = a.get("style") or ""
        eid = a.get("id")
        if eid:
            self.el[eid] = (cls, st)
            self.anc[eid] = [x[1] for x in self.stack if x[1]]
            self.text[eid] = ""
            if "data-annotation-for" in a:
                self.annot.add(eid)
        if self.stack and self.stack[-1][1] == "root" and tag != "svg":
            self.top.append((eid, cls, st))
        if tag == "img" and "diagrams/" in (a.get("src") or ""):
            holder = next((x[1] for x in reversed(self.stack) if x[1] and {"v-panel", "k-dv"} & set(x[2])), None)
            holder = holder or next((x[1] for x in reversed(self.stack) if x[1] and x[1] != "root"), None)
            self.diag.append(holder)
        if tag not in VOID_TAGS:
            self.stack.append((tag, eid, cls))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS and self.stack:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.stack and self.stack[-1][0] == "style":
            return
        for x in self.stack:
            if x[1] in self.text:
                self.text[x[1]] += data


def analyze_scene(name, text, cues):
    """Parse one scene: element tree, timeline events (opacity / camera), problems."""
    sid = Path(name).stem
    k = text.find("<script")
    body, scr = (text[:k], text[k:]) if k >= 0 else (text, "")
    lay = Layout()
    lay.feed(body)
    helpers = dict(HELPERS)
    m = re.search(r"const fo = \(s, t(?:, d = ([\d.]+))?\) =>", scr)
    if m and m.group(1):
        helpers["fo"] = (None, 0.0, float(m.group(1)))
    events, problems = [], []
    for m in re.finditer(r"(?<![\w.$])(tl\.(?:to|set|fromTo)|fi|fo|fa|pop)\s*\(", scr):
        if re.search(r"\b(const|let|var|function)\s*$", scr[max(0, m.start() - 12):m.start()]):
            continue
        kind = m.group(1)
        inner = _balanced(scr, m.end(), "(", ")")
        ln = text.count("\n", 0, max(k, 0) + m.start()) + 1
        where = f"{name}:{ln}"
        if inner is None:
            problems.append((where, "unbalanced parentheses"))
            continue
        a = _split_top(inner)
        tg = re.fullmatch(r"""["']#([\w-]+)["']""", a[0])
        if not tg:
            continue  # e.g. tl.to({}, ...) that only sets the scene length
        ev = {"kind": kind, "target": tg.group(1), "line": ln, "where": where, "zoom": None, "dur": 0.0, "camp": False}
        try:
            ev["t"] = cues.time(a[-1], sid)
        except ValueError as e:
            ev["t"] = None
            ev["terr"] = str(e)
        if "camP" in inner:
            ev["camp"] = True
            timeline_counts["camp"] += 1
            ci = inner.index("(", inner.find("camP", len(a[0]))) + 1
            cz = _balanced(inner, ci, "(", ")")
            if kind not in ("tl.to", "tl.set"):
                problems.append((where, f"camP inside {kind} is not supported; use tl.to or tl.set"))
            z, why = _camp_zoom(cz) if cz is not None else (None, "unbalanced camP(...)")
            ev["zoom"], ev["zoom_err"] = z, why
            if kind == "tl.to":
                props = _obj_props(a[1]) if len(a) >= 3 else None
                ev["dur"] = _num(props.get("duration")) if props and props.get("duration") is not None else None
                if ev["dur"] is None:
                    ev["dur_err"] = "camera move duration is not a literal number"
        elif kind in helpers:
            b4, af, d = helpers[kind]
            if kind == "fo" and len(a) >= 3 and _num(a[2]) is not None:
                d = _num(a[2])
            ev["op"] = (b4, af, d)
        elif len(a) >= 3:
            to = _obj_props(a[2] if kind == "tl.fromTo" else a[1])
            fr = _obj_props(a[1]) if kind == "tl.fromTo" else None
            if to and "opacity" in to:
                af = _num(to["opacity"])
                b4 = _num(fr["opacity"]) if fr and fr.get("opacity") is not None else None
                d = 0.0 if kind == "tl.set" else (_num(to["duration"]) if to.get("duration") is not None else None)
                if af is None or d is None:
                    ev["op_err"] = "opacity/duration is not a literal number"
                else:
                    ev["op"] = (b4, af, d)
        events.append(ev)
    return {"name": name, "sid": sid, "text": text, "lay": lay, "events": events, "problems": problems,
            "dur": float(cues.scenes[sid]["dur"]) if sid in cues.scenes else None}


def _union(iv):
    out = []
    for a, b in sorted((a, b) for a, b in iv if b > a + 1e-9):
        if out and a <= out[-1][1] + 1e-6:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _intersect(x, y):
    return _union([(max(a, c), min(b, d)) for a, b in x for c, d in y if min(b, d) > max(a, c) + 1e-9])


def _subtract(x, y):
    out = []
    for a, b in x:
        cur = a
        for c, d in sorted(y):
            if d <= cur or c >= b:
                continue
            if c > cur:
                out.append((cur, c))
            cur = max(cur, d)
        if cur < b:
            out.append((cur, b))
    return out


def _opacity_segments(events, target, css_initial):
    """[(start, end, opacity | ("ramp", from, to))] for one element; None if a time is unresolved."""
    evs = [e for e in events if e["target"] == target and "op" in e]
    if any(e["t"] is None for e in evs):
        return None
    evs.sort(key=lambda e: e["t"])
    init = next((e["op"][0] for e in evs if e["op"][0] is not None), css_initial)
    cur = 1.0 if init is None else init
    segs, cur_t = [], -INF
    for e in evs:
        b4, af, d = e["op"]
        t0 = e["t"]
        if t0 > cur_t:
            segs.append((cur_t, t0, cur))
        start = b4 if b4 is not None else cur
        if d and d > 0 and start != af:
            segs.append((t0, t0 + d, ("ramp", start, af)))
        cur, cur_t = af, t0 + (d or 0)
    segs.append((cur_t, INF, cur))
    return segs


def _above(segs, thr):
    """Intervals where a piecewise-linear value is above thr; segs = [(a, b, v1, v2)]."""
    out = []
    for a, b, v1, v2 in segs:
        if v1 is None:
            continue
        if v1 > thr and v2 > thr:
            out.append((a, b))
        elif min(v1, v2) <= thr < max(v1, v2):
            tc = a + (b - a) * (thr - v1) / (v2 - v1)
            out.append((tc, b) if v2 > thr else (a, tc))
    return _union(out)


def visible(s, eid, with_ancestors=False):
    """Intervals where eid (and, optionally, every ancestor) has opacity >= 0.5; None if unresolved."""
    lay = s["lay"]
    ids = [eid] + ([x for x in lay.anc.get(eid, []) if x != "root"] if with_ancestors else [])
    out = [(-INF, INF)]
    for i in ids:
        segs = _opacity_segments(s["events"], i, _opacity_css(lay.el.get(i, ([], ""))[1]))
        if segs is None:
            return None
        flat = [(a, b, *(o[1:] if isinstance(o, tuple) else (o, o))) for a, b, o in segs]
        out = _intersect(out, _above(flat, VISIBLE - 1e-9))
    return out


def camera_states(cam_events):
    """[(start, end, zoom_start, zoom_end, event)] for one camera."""
    segs, cur_end, cur = [], -INF, None
    for e in sorted(cam_events, key=lambda e: e["t"]):
        d = 0.0 if e["kind"] == "tl.set" else e["dur"]
        prev = cur if cur is not None else (e["zoom"] if e["kind"] == "tl.set" else 1.0)  # no transform before the first tl.to = whole image
        if e["t"] > cur_end:
            segs.append((cur_end, e["t"], prev, prev, None))
        if d > 0:
            segs.append((e["t"], e["t"] + d, prev, e["zoom"], e))
        cur, cur_end = e["zoom"], e["t"] + d
    segs.append((cur_end, INF, cur, cur, None))
    return segs


def _fmt(iv):
    return ", ".join(f"{max(a, 0.0):.2f}–{b:.2f}s" for a, b in iv[:3])


def check_cameras(s):
    lay, events, name = s["lay"], s["events"], s["name"]
    unresolved = set(s["problems"])
    for e in events:
        if e["camp"] and e.get("zoom_err"):
            unresolved.add((e["where"], e["zoom_err"]))
        elif e["camp"] and e["zoom"] > ZOOM_MAX + 1e-9:
            err("zoom_over_2x", e["where"], f"camera zoom {e['zoom']:.2f}x is more than {ZOOM_MAX:g}x the whole-diagram fit")
        if e["camp"] and e["kind"] == "tl.to":
            timeline_counts["moves"] += 1
            if e.get("dur_err"):
                unresolved.add((e["where"], e["dur_err"]))
            elif e["dur"] < MIN_CAM_DUR - 1e-9:
                err("camera_move_too_fast", e["where"], f"camera move lasts {e['dur']:g}s; use at least {MIN_CAM_DUR:g}s")
    for c, (cls, _) in lay.el.items():
        if "cam" not in cls:
            continue
        ce = [e for e in events if e["target"] == c and e["camp"]]
        if not ce:
            continue
        broken = [e for e in ce if e["t"] is None or e["zoom"] is None or e["dur"] is None]
        if broken:
            unresolved.update((e["where"], e.get("terr") or e.get("zoom_err") or e.get("dur_err")) for e in broken)
            continue
        ce.sort(key=lambda e: e["t"])
        pan = next((x for x in reversed(lay.anc.get(c, [])) if "v-panel" in lay.el.get(x, ([], ""))[0]), c)
        label = f"{name} #{c}"
        pvis = visible(s, pan)
        if pvis is None:
            unresolved.add((label, f"visibility of #{pan} cannot be resolved"))
            continue
        if s["dur"] is not None:
            pvis = _intersect(pvis, [(-INF, s["dur"])])
        states = camera_states(ce)
        # zoomed = moving towards a position above 1.2x, holding it, or moving out until the zoom is back at 1.2x
        zoomed = _union([(a, b) for a, b, z1, z2, e in states if z2 > HL_ZOOM + 1e-9] + _above([x[:4] for x in states], HL_ZOOM + 1e-9))
        zoomed = _intersect(zoomed, pvis)
        if zoomed:
            hls = [h for h, (hc, _) in lay.el.items() if "v-hl" in hc and (c in lay.anc.get(h, []) or pan in lay.anc.get(h, []))]
            hl_iv, ok = [], True
            for h in hls:
                hv = visible(s, h)
                if hv is None:
                    unresolved.add((label, f"visibility of .v-hl #{h} cannot be resolved"))
                    ok = False
                else:
                    hl_iv += hv
            gaps = [(a, b) for a, b in _subtract(zoomed, _union(hl_iv)) if b - a > 0.05] if ok else []
            if gaps:
                err("zoom_without_highlight", label, f"zoom > {HL_ZOOM:g}x without a visible .v-hl at {_fmt(gaps)}"
                    + ("" if hls else " (the panel has no .v-hl)") + "; show the frame before zooming in and keep it until the zoom-out ends")
        holders = {c, pan, *[x for x in lay.anc.get(c, []) if x]}
        fades = [e for e in events if e["target"] in holders and "op" in e and e["op"][1] == 0.0 and e["kind"] != "tl.fromTo"]
        if any(e["t"] is None for e in fades):
            unresolved.add((label, "a fade-out time of the panel cannot be resolved"))
            continue
        ends = sorted(e["t"] for e in fades) + ([s["dur"]] if s["dur"] is not None else [])
        for td in ends:
            if not any(a <= td - 1e-3 < b for a, b in pvis):
                continue
            last = [e for e in ce if e["t"] <= td + 1e-9]
            if last and last[-1]["zoom"] > 1.0 + FULL_TOL:
                err("camera_not_reset", label, f"the last camera position ({last[-1]['zoom']:.2f}x, line {last[-1]['line']}) is not 1x when the panel disappears at {td:.2f}s; zoom back out first")
    for where, msg in sorted(unresolved):
        err("timing_unresolved", where, msg)


def _css_rules(text):
    """[(selector, declarations, offset of the declarations in text)] from <style> blocks, or from the whole text of a .css file."""
    blocks = [(m.start(1), m.group(1)) for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S)] if "<style" in text else [(0, text)]
    out = []
    for base, css in blocks:
        css = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)  # blank out comments, keep offsets
        out += [(m.group(1).strip(), m.group(2), base + m.start(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)]
    return out


def _font_px(val):
    m = re.fullmatch(r"([\d.]+)px", val.strip())
    return float(m.group(1)) if m else None


def check_fonts(files):
    """text_below_23px: CSS rules (in .css files and <style>) and inline style / JS font sizes."""
    texts = {f: f.read_text(encoding="utf-8", errors="replace") for f in files}
    used = set()
    for t in texts.values():
        for c in re.findall(r'class=["\']([^"\']*)', t):
            used.update(c.split())
    for f, t in texts.items():
        name = f.name
        for sel, decl, at in _css_rules(t):
            for m in FONT_DECL.finditer(decl):
                where = f"{name}:{t.count(chr(10), 0, at + m.start()) + 1}"
                cls = re.findall(r"\.([\w-]+)", sel)
                if cls and not all(c in used for c in cls):
                    continue  # rule for a class the markup never uses
                timeline_counts["fonts"] += 1
                if any(FONT_EXEMPT.search(x.strip()) for x in sel.split(",")):
                    continue
                val = m.group(1) or m.group(2)
                px = _font_px(val)
                if px is None:
                    err("text_below_23px", where, f"'{sel[:40]}' font-size {val.strip()} is not in px; use px so it can be checked")
                elif px < FONT_MIN_PX - 1e-9:
                    err("text_below_23px", where, f"'{sel[:40]}' font-size {px:g}px; on-screen text must be at least {FONT_MIN_PX:g}px")
        if f.suffix == ".css":
            continue
        body = re.sub(r"<style[^>]*>.*?</style>", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
        for ln, line in enumerate(body.splitlines(), 1):
            for m in FONT_DECL.finditer(line):
                timeline_counts["fonts"] += 1
                tag = line[line.rfind("<", 0, m.start()):m.start()]
                cls = re.search(r'class=["\']([^"\']*)', tag)
                if cls and any(FONT_EXEMPT.search("." + c) for c in cls.group(1).split()):
                    continue
                val = m.group(1) or m.group(2)
                px = _font_px(val)
                if px is None:
                    err("text_below_23px", f"{name}:{ln}", f"font-size {val.strip()} is not in px; use px so it can be checked")
                elif px < FONT_MIN_PX - 1e-9:
                    err("text_below_23px", f"{name}:{ln}", f"font-size {px:g}px; on-screen text must be at least {FONT_MIN_PX:g}px")


def _has_border(decls):
    for m in BORDER.finditer(decls or ""):
        val = m.group(1).strip()
        if not (val in ("0", "none") or val.startswith(("none", "0 ", "0px"))):
            return True
    return False


def _css_map(text):
    out = {}
    for sel, body, _ in _css_rules(text):
        for one in sel.split(","):
            out[one.strip()] = out.get(one.strip(), "") + ";" + body
    return out


def _beside(card, diag):
    """Vertical ranges overlap by > 30% of the smaller height and horizontal ranges overlap by < 50% of the smaller width.
    Unknown geometry counts as beside."""
    cl, ct, cw, ch = card
    dl, dt, dw, dh = diag
    if None in card or None in diag:
        return True
    vo = min(ct + ch, dt + dh) - max(ct, dt)
    ho = min(cl + cw, dl + dw) - max(cl, dl)
    return vo > 0.3 * min(ch, dh) and ho < 0.5 * min(cw, dw)


def _center_inside(inner, outer):
    il, it, iw, ih = inner
    ol, ot, ow, oh = outer
    if None in (il, it, ol, ot, ow, oh):
        return False
    cx, cy = il + (iw or 0) / 2, it + (ih or 0) / 2
    return ol - 2 <= cx <= ol + ow + 2 and ot - 2 <= cy <= ot + oh + 2


def _answer_choice_cards(lay, cands):
    """In an answer scene (title 正解と理由), a card holding the 「正解 X」 chip or an option letter badge (.k-box A-D) is a choice card."""
    if not any("正解と理由" in lay.text.get(i, "") for i, (cls, _) in lay.el.items() if "v-title" in cls):
        return set()
    chips = [i for i, (cls, _) in lay.el.items()
             if re.match(r"\s*正解\s*[A-DＡ-Ｄ]", lay.text.get(i, "")) or ("k-box" in cls and re.fullmatch(r"\s*[A-DＡ-Ｄ]\s*", lay.text.get(i, "")))]
    return {c for c in cands if any(m != c and _center_inside(_rect(lay.el[m][1]), _rect(lay.el[c][1])) for m in chips)}


def check_side_cards(s, common_css):
    lay = s["lay"]
    holders = sorted({h for h in lay.diag if h})
    if not holders:
        return
    css = dict(common_css)
    for k, v in _css_map("\n".join(re.findall(r"<style[^>]*>.*?</style>", s["text"], re.S))).items():
        css[k] = css.get(k, "") + v
    cands = [i for i, (cls, _) in lay.el.items() if any("card" in c for c in cls)]
    for i, cls, st in lay.top:
        if not i or i in cands or i in holders or set(cls) & NOT_CARD_CLASSES:
            continue
        if _has_border(";".join(css.get("." + c, "") for c in cls) + ";" + st) and lay.text.get(i, "").strip():
            cands.append(i)
    skip = _answer_choice_cards(lay, cands) | lay.annot
    cands = [c for c in cands if c not in skip and c not in holders]
    if not cands:
        return
    dvis = []
    for h in holders:
        hv = visible(s, h, with_ancestors=True)
        if hv is None:
            err("timing_unresolved", f"{s['name']} #{h}", "diagram visibility cannot be resolved")
        else:
            dvis.append((h, hv))
    for c in cands:
        cv = visible(s, c, with_ancestors=True)
        if cv is None:
            err("timing_unresolved", f"{s['name']} #{c}", "card visibility cannot be resolved")
            continue
        for h, hv in dvis:
            if not _beside(_rect(lay.el[c][1]), _rect(lay.el.get(h, ([], ""))[1])):
                continue
            timeline_counts["card_pairs"] += 1
            both = _intersect(cv, hv)
            if s["dur"] is not None:
                both = _intersect(both, [(-INF, s["dur"])])
            both = [(a, b) for a, b in both if b - a > 0.05]
            if both:
                err("summary_card_beside_figure", f"{s['name']} #{c}", f"card is on screen beside diagram #{h} at {_fmt(both)}; move the summary to the next slide (or mark a one-point annotation with data-annotation-for)")


def main():
    global panel_count
    project = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    scenes_dir = project / "scenes-src"
    if not scenes_dir.is_dir():
        print(f"layout_check: {scenes_dir} not found", file=sys.stderr)
        return 2
    files = sorted(scenes_dir.glob("*.html"))
    for path in files:
        parser = SceneParser()
        text = path.read_text(encoding="utf-8", errors="replace")
        parser.feed(text)
        parser.close()
        check_rects(path.name, text, parser)
        for panel in parser.panels:
            if not panel["has_diagram"]:
                continue
            panel_count += 1
            width = style_px(panel["style"], "width")
            height = style_px(panel["style"], "height")
            if width is None or height is None:
                err("diagram_not_fullscreen", f"{path.name}:{panel['line']}", f"{panel['id']} has no static width/height")
            elif width < MIN_DIAGRAM_WIDTH or height < MIN_DIAGRAM_HEIGHT:
                err(
                    "diagram_not_fullscreen",
                    f"{path.name}:{panel['line']}",
                    f"{panel['id']} is {width:g}x{height:g}px; magnifier diagrams must use at least {MIN_DIAGRAM_WIDTH}x{MIN_DIAGRAM_HEIGHT}px of the 1920x1080 canvas",
                )
        for connector in parser.connectors:
            check_connector(path.name, connector)
    try:
        cues = Cues(project)
    except (ValueError, KeyError, OSError) as e:
        print(f"layout_check: cannot read {project / 'timeline.built.json'}: {e}", file=sys.stderr)
        return 2
    common_css = {}
    for css in sorted(scenes_dir.glob("*.css")):
        for k, v in _css_map(css.read_text(encoding="utf-8", errors="replace")).items():
            common_css[k] = common_css.get(k, "") + v
    for path in files:
        s = analyze_scene(path.name, path.read_text(encoding="utf-8", errors="replace"), cues)
        check_cameras(s)
        check_side_cards(s, common_css)
    check_fonts(files + sorted(scenes_dir.glob("*.css")) + [p for p in [project / "index.html"] if p.is_file()])
    for e in errors:
        print(e)
    c = timeline_counts
    print(f"layout_check: {len(files)} scenes, {panel_count} diagram panels, {connector_count} connectors, {rect_count} camera/highlight rects, "
          f"{c['camp']} camP calls ({c['moves']} moves), {c['fonts']} font sizes, {c['card_pairs']} card/diagram pairs, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
