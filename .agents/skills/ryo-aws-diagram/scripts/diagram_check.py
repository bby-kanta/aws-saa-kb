#!/usr/bin/env python3
"""Diagram delivery check: diagrams are delivered as .drawio.svg (an SVG that carries the draw.io source), never as a raster image alone.
Why: a PNG cannot be reopened and edited; a .drawio.svg shows as an image on GitHub and in the video (<img src="...drawio.svg"> renders correctly in
headless Chrome / HyperFrames, text and icons included) and can still be opened in draw.io.
Usage:
  python3 diagram_check.py                      run from the KB root: diagrams/ and videos/*/project/assets/diagrams/
  python3 diagram_check.py PATH [PATH ...]      PATH = a folder (searched recursively) or a file; always checked, no exemption
  python3 diagram_check.py --video DIR [...]    DIR = a video folder (videoNN or videoNN-slug; project/assets/diagrams + the scenes that use it)
Rules (rule names in the output):
  drawio_svg     every *.drawio.svg has an embedded mxfile (the content attribute of <svg>, plain or compressed) with at least one drawn cell
                 and a size (width/height or viewBox) -- i.e. draw.io can reopen it
  plain_svg      an *.svg that is not *.drawio.svg is not allowed in a diagrams folder (it cannot be reopened in draw.io)
  raster_only    a .png/.jpg/.jpeg/.gif/.webp/.bmp must have a sibling <same name>.drawio.svg (a raster beside its source is only a preview)
  drawio_source  a *.drawio source must be a readable mxfile / mxGraphModel
  raster_used    a video scene (index.html, compositions/*.html, scenes-src/*.html) must not use a raster or a plain .svg from assets/diagrams/;
                 use the .drawio.svg
  missing_used   a scene refers to a diagram file that does not exist
Videos before the rule existed (video01-video04) are not checked (printed as 対象外): LEGACY_MAX_VIDEO below.
Exit: 0 = no errors, 1 = errors, 2 = could not run. Read-only. stdlib only.
Output: one line per finding "ERROR <rule> <where>: <message>", last line "diagram_check: ...".
"""
import argparse, base64, re, sys, urllib.parse, zlib
import xml.etree.ElementTree as ET
from pathlib import Path

LEGACY_MAX_VIDEO = 4          # video01-video04 were made before the rule: not checked
RASTER = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}
SCENE_GLOBS = ("index.html", "compositions/*.html", "scenes-src/*.html")
REF = re.compile(r'''assets/diagrams/([^"'\s)?#]+)''')

def video_no(p):
    m = re.match(r"video(\d+)", Path(p).name)
    return int(m.group(1)) if m else None

def _graph_cells(model):
    """Number of drawn cells (mxCell other than the two root cells) of an mxGraphModel element."""
    return sum(1 for c in model.iter("mxCell") if c.get("id") not in ("0", "1"))

def _model_of(diagram):
    m = diagram.find("mxGraphModel")
    if m is not None:
        return m
    text = (diagram.text or "").strip()
    if not text:
        return None
    raw = zlib.decompress(base64.b64decode(text), -15)
    return ET.fromstring(urllib.parse.unquote(raw.decode("utf-8")))

def drawio_content(mxfile_text):
    """Parse the draw.io payload; returns (diagram count, drawn cells). Raises ValueError with a short reason."""
    try:
        root = ET.fromstring(mxfile_text)
    except ET.ParseError as e:
        raise ValueError(f"embedded draw.io data is not XML ({e})")
    if root.tag == "mxGraphModel":
        return 1, _graph_cells(root)
    if root.tag != "mxfile":
        raise ValueError(f"embedded data starts with <{root.tag}>, not <mxfile>")
    diagrams = root.findall("diagram")
    if not diagrams:
        raise ValueError("<mxfile> has no <diagram>")
    cells = 0
    for d in diagrams:
        try:
            m = _model_of(d)
        except Exception as e:
            raise ValueError(f"cannot read a <diagram> ({type(e).__name__}: {e})")
        if m is not None:
            cells += _graph_cells(m)
    return len(diagrams), cells

def check_drawio_svg(f, err):
    try:
        root = ET.parse(f).getroot()
    except ET.ParseError as e:
        err("drawio_svg", f, f"not a readable SVG ({e})"); return False
    if not root.tag.endswith("}svg") and root.tag != "svg":
        err("drawio_svg", f, f"root element is <{root.tag}>, not <svg>"); return False
    content = root.get("content")
    if not content:
        err("drawio_svg", f, "no content= attribute on <svg>: the draw.io source is not embedded (export with draw.io --embed-diagram; render-drawio.sh X.drawio X.drawio.svg does it)"); return False
    try:
        _, cells = drawio_content(content)
    except ValueError as e:
        err("drawio_svg", f, str(e)); return False
    if cells < 1:
        err("drawio_svg", f, "the embedded diagram has no cells (empty diagram)"); return False
    if not ((root.get("width") and root.get("height")) or root.get("viewBox")):
        err("drawio_svg", f, "no width/height or viewBox"); return False
    return True

def check_drawio_source(f, err):
    try:
        root = ET.parse(f).getroot()
    except ET.ParseError as e:
        err("drawio_source", f, f"not readable XML ({e})"); return
    if root.tag not in ("mxfile", "mxGraphModel"):
        err("drawio_source", f, f"root element is <{root.tag}>, not <mxfile>")

def check_dir(d, err, counts):
    for f in sorted(p for p in d.rglob("*") if p.is_file()):
        name = f.name.lower()
        if name.endswith(".drawio.svg"):
            counts["svg"] += 1
            check_drawio_svg(f, err)
        elif name.endswith(".svg"):
            err("plain_svg", f, "an SVG without the embedded draw.io source cannot be reopened in draw.io; deliver it as NAME.drawio.svg")
        elif f.suffix.lower() in RASTER:
            counts["raster"] += 1
            if not f.with_name(f.stem + ".drawio.svg").is_file():
                err("raster_only", f, f"raster image with no {f.stem}.drawio.svg beside it; deliver the diagram as .drawio.svg (PNG alone is not allowed)")
        elif name.endswith(".drawio"):
            check_drawio_source(f, err)

def check_video(v, err, counts):
    """v = a video folder. Returns False when the video is exempt."""
    n = video_no(v)
    if n is not None and n <= LEGACY_MAX_VIDEO:
        return False
    P = v / "project"
    dd = P / "assets" / "diagrams"
    if dd.is_dir():
        check_dir(dd, err, counts)
    used = {}
    for pat in SCENE_GLOBS:
        for h in sorted(P.glob(pat)):
            for ref in set(REF.findall(h.read_text(encoding="utf-8", errors="replace"))):
                used.setdefault(urllib.parse.unquote(ref), []).append(h)
    for ref, hs in sorted(used.items()):
        where = hs[0] if len(hs) == 1 else f"{hs[0]} (+{len(hs) - 1} more scene(s))"
        if ref.lower().endswith(".drawio.svg"):
            if not (dd / ref).is_file(): err("missing_used", where, f"assets/diagrams/{ref} does not exist")
        elif ref.lower().endswith(tuple(RASTER) + (".svg",)):
            err("raster_used", where, f"uses assets/diagrams/{ref}; use the .drawio.svg of the diagram")
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--video", action="append", default=[])
    a = ap.parse_args()
    errors, exempt = [], []
    counts = {"svg": 0, "raster": 0}
    def err(rule, where, msg):
        errors.append(f"ERROR {rule} {where}: {msg}")
    targets, videos = [Path(p) for p in a.paths], [Path(p) for p in a.video]
    if not targets and not videos:
        kb = Path.cwd()
        if (kb / "diagrams").is_dir(): targets.append(kb / "diagrams")
        videos += sorted(p for p in (kb / "videos").glob("video*") if p.is_dir())
        if not targets and not videos:
            print("diagram_check: nothing to check (run from the KB root, or pass PATH / --video)", file=sys.stderr); return 2
    for t in targets:
        if t.is_dir(): check_dir(t, err, counts)
        elif t.is_file():
            if t.name.lower().endswith(".drawio.svg"): counts["svg"] += 1; check_drawio_svg(t, err)
            elif t.suffix.lower() in RASTER and t.with_name(t.stem + ".drawio.svg").is_file(): counts["raster"] += 1
            else: err("raster_only" if t.suffix.lower() in RASTER else "plain_svg", t, "not a .drawio.svg (and no .drawio.svg beside it)")
        else:
            print(f"diagram_check: {t} not found", file=sys.stderr); return 2
    for v in videos:
        if not v.is_dir():
            print(f"diagram_check: {v} not found", file=sys.stderr); return 2
        if not check_video(v.resolve(), err, counts): exempt.append(v.name)
    for e in errors: print(e)
    note = f", 対象外 {len(exempt)} video(s) (video01-video{LEGACY_MAX_VIDEO:02d}: made before the rule)" if exempt else ""
    print(f"diagram_check: {counts['svg']} .drawio.svg, {counts['raster']} raster preview(s){note}, {len(errors)} error(s)")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
