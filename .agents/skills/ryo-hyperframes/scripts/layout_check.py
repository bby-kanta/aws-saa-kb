#!/usr/bin/env python3
"""HyperFrames layout rule check: draw.io diagrams use the full canvas, connector arrows are orthogonal by default,
and camera / highlight rectangles stay inside the diagram image.
Why: detailed draw.io diagrams become unreadable when compressed into a split panel, and diagonal connector arrows are harder to follow
than horizontal/vertical elbow connectors. A camera rectangle (camP) or a .v-hl box that runs past the image edge shows
blank canvas or a frame cut off at the edge; video04 hit this after re-exporting draw.io images that came out shorter. A diagonal segment is allowed only when the connector explicitly carries data-allow-diagonal and data-diagonal-reason. These are static source checks, so they run quickly before snapshot review.
Usage: python3 layout_check.py [projectDir]   (projectDir = folder with scenes-src/; default: cwd)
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
    for e in errors:
        print(e)
    print(f"layout_check: {len(files)} scenes, {panel_count} diagram panels, {connector_count} connectors, {rect_count} camera/highlight rects, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
