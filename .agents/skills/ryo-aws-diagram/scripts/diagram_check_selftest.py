#!/usr/bin/env python3
"""Self-test of diagram_check.py: python3 diagram_check_selftest.py (exit 0 = all cases behave as expected)."""
import subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("diagram_check.py")
MODEL = '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="2" value="a" vertex="1" parent="1"/></root></mxGraphModel>'
def esc(s): return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")
GOOD = f'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg" width="10px" height="10px" viewBox="0 0 10 10" content="{esc("<mxfile><diagram>" + MODEL + "</diagram></mxfile>")}"><g/></svg>'
NOCONTENT = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><g/></svg>'
EMPTY = GOOD.replace(esc('<mxCell id="2" value="a" vertex="1" parent="1"/>'), "")
PNG = b"\x89PNG\r\n\x1a\n"

def run(args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
    return r.returncode, r.stdout

def case(name, files, want_rc, want_rules=(), via="path"):
    with tempfile.TemporaryDirectory() as t:
        root = Path(t) / "video05-x"; d = root / "project" / "assets" / "diagrams"; d.mkdir(parents=True)
        for rel, data in files.items():
            p = (root / rel) if rel.startswith("project/") and not rel.startswith("project/assets/diagrams") else d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data if isinstance(data, bytes) else data.encode())
        rc, out = run(["--video", str(root)] if via == "video" else [str(d)])
    ok = rc == want_rc and all(f" {r} " in out for r in want_rules)
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"  rc={rc}\n{out}"))
    return ok

oks = [
    case("good svg", {"a.drawio.svg": GOOD}, 0),
    case("png beside its svg", {"a.drawio.svg": GOOD, "a.png": PNG}, 0),
    case("png alone", {"a.png": PNG}, 1, ["raster_only"]),
    case("jpg alone", {"a.jpg": b"x"}, 1, ["raster_only"]),
    case("plain svg", {"a.svg": NOCONTENT}, 1, ["plain_svg"]),
    case("drawio.svg without the draw.io data", {"a.drawio.svg": NOCONTENT}, 1, ["drawio_svg"]),
    case("drawio.svg with an empty diagram", {"a.drawio.svg": EMPTY}, 1, ["drawio_svg"]),
    case("scene uses a png", {"a.drawio.svg": GOOD, "a.png": PNG, "project/index.html": '<img src="assets/diagrams/a.png">'}, 1, ["raster_used"], via="video"),
    case("scene uses the svg", {"a.drawio.svg": GOOD, "project/index.html": '<img src="assets/diagrams/a.drawio.svg">'}, 0, via="video"),
    case("scene uses a missing svg", {"project/index.html": '<img src="assets/diagrams/b.drawio.svg">'}, 1, ["missing_used"], via="video"),
]
with tempfile.TemporaryDirectory() as t:
    d = Path(t) / "video03-old" / "project" / "assets" / "diagrams"; d.mkdir(parents=True); (d / "a.png").write_bytes(PNG)
    rc, out = run(["--video", str(d.parents[2])])
    ok = rc == 0 and "対象外" in out; oks.append(ok); print(("ok   " if ok else "FAIL ") + "video03 is exempt" + ("" if ok else "\n" + out))
print(f"diagram_check_selftest: {sum(oks)}/{len(oks)} ok")
sys.exit(0 if all(oks) else 1)
