#!/usr/bin/env python3
"""layout_check.py の動作確認: 一時フォルダに小さな scenes-src を作り、合格と各ルールの失敗を確かめる。
Usage: python3 layout_check_selftest.py
Exit 0 = すべて期待どおり、1 = 期待と違うものがある。"""
import subprocess
import sys
import tempfile
from pathlib import Path

CC = Path(__file__).resolve().parent / "layout_check.py"

OK = """<template>
<div id="root"><div class="v-panel" id="dp" style="left:40px;top:160px;width:1840px;height:790px"><div class="cam"><img src="assets/diagrams/example.png"></div></div></div>
<svg><path id="a1" d="M100 100 L300 100 L300 240 L500 240" marker-end="url(#a)"/></svg>
</template>
"""
SMALL = OK.replace("width:1840px;height:790px", "width:900px;height:500px")
DIAGONAL = OK.replace("M100 100 L300 100 L300 240 L500 240", "M100 100 L300 140")
CURVED = OK.replace("M100 100 L300 100 L300 240 L500 240", "M100 100 C150 140 200 140 250 100")
UNMARKED_LINE = OK.replace('<path id="a1" d="M100 100 L300 100 L300 240 L500 240" marker-end="url(#a)"/>', '<line id="l1" x1="100" y1="100" x2="300" y2="140" />')
ALLOWED_DIAGONAL = DIAGONAL.replace('marker-end="url(#a)"', 'marker-end="url(#a)" data-allow-diagonal="true" data-diagonal-reason="直角経路が接続先をまたぐため"')
MISSING_REASON = DIAGONAL.replace('marker-end="url(#a)"', 'marker-end="url(#a)" data-allow-diagonal="true"')
VALUELESS_ALLOW = DIAGONAL.replace('marker-end="url(#a)"', 'marker-end="url(#a)" data-allow-diagonal data-diagonal-reason="直角経路が接続先をまたぐため"')
CAM_OK = OK.replace('<div class="cam"><img src="assets/diagrams/example.png"></div>', '<div class="cam" id="c1"><img src="assets/diagrams/example.png" width="1600" height="800"><div class="v-hl" id="h1" style="left:100px;top:100px;width:400px;height:300px"></div></div>') + '<script>tl.to("#c1", { ...camP([100, 100, 800, 400], 1840, 790, 1600, 800), duration: 0.9 }, 1);</script>'
CAM_OUT = CAM_OK.replace("camP([100, 100, 800, 400]", "camP([100, 500, 800, 400]")
HL_OUT = CAM_OK.replace("left:100px;top:100px;width:400px;height:300px", "left:1300px;top:100px;width:400px;height:300px")
YES_ALLOW = DIAGONAL.replace('marker-end="url(#a)"', 'marker-end="url(#a)" data-allow-diagonal="yes" data-diagonal-reason="直角経路が接続先をまたぐため"')

cases = [
    ("orthogonal connector and full-screen diagram", OK, 0, set()),
    ("small diagram", SMALL, 1, {"diagram_not_fullscreen"}),
    ("diagonal connector", DIAGONAL, 1, {"diagonal_arrow"}),
    ("curved connector", CURVED, 1, {"curved_arrow"}),
    ("diagonal line without a marker", UNMARKED_LINE, 1, {"diagonal_arrow"}),
    ("annotated diagonal exception", ALLOWED_DIAGONAL, 0, set()),
    ("diagonal exception without a reason", MISSING_REASON, 1, {"diagonal_arrow"}),
    ("valueless diagonal allowance", VALUELESS_ALLOW, 1, {"diagonal_arrow"}),
    ("non-true diagonal allowance", YES_ALLOW, 1, {"diagonal_arrow"}),
    ("camera and highlight inside the image", CAM_OK, 0, set()),
    ("camera rect past the image", CAM_OUT, 1, {"rect_outside_image"}),
    ("highlight past the image", HL_OUT, 1, {"rect_outside_image"}),
]

bad = 0
for name, text, want_code, want_rules in cases:
    with tempfile.TemporaryDirectory(prefix="layout-check-selftest-") as td:
        project = Path(td) / "project"
        (project / "scenes-src").mkdir(parents=True)
        (project / "scenes-src" / "scene.html").write_text(text, encoding="utf-8")
        r = subprocess.run([sys.executable, str(CC), str(project)], capture_output=True, text=True)
        rules = {line.split()[1] for line in r.stdout.splitlines() if line.startswith("ERROR ")}
    ok = r.returncode == want_code and want_rules <= rules
    bad += not ok
    print(("OK  " if ok else "NG  ") + f"{name}: exit {r.returncode} (want {want_code}), rules {sorted(rules)}" + ("" if ok else "\n" + r.stdout))
print(f"layout selftest: {'all as expected' if not bad else str(bad) + ' unexpected'}")
sys.exit(1 if bad else 0)
