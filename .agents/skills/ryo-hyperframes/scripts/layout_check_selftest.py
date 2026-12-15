#!/usr/bin/env python3
"""layout_check.py の動作確認: 一時フォルダに小さな scenes-src（と timeline.built.json）を作り、合格と各ルールの失敗を確かめる。
Usage: python3 layout_check_selftest.py
Exit 0 = すべて期待どおり、1 = 期待と違うものがある。"""
import json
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

# タイムライン系: シーン尺 8 秒、行 scene-01 は 1.0〜4.0 秒。枠を出す → 2 倍へ寄る → 1 倍へ戻る → 枠を消す → パネルを消す。
BUILT = {"scenes": [{"id": "scene", "start": 10.0, "dur": 8.0}], "lines": {"scene-01": {"start": 11.0, "dur": 3.0}}}
TL_OK = """<template>
<div id="root"><div class="v-panel" id="p1" style="left:40px;top:160px;width:1840px;height:790px"><div class="cam" id="c1"><img src="assets/diagrams/x.png" width="1600" height="800"><div class="v-hl" id="h1" style="left:100px;top:100px;width:400px;height:300px;opacity:0"></div></div><div class="src" style="font-size:20px">出典</div></div>
<div class="k-t" id="t1" style="left:60px;top:960px;font-size:30px">本文</div></div>
</template>
<script>
fi("#p1", 0);
fi("#h1", {{scene-01}});
tl.to("#c1", { ...camP([100, 100, 800, 400], 1840, 790, 1600, 800), duration: 0.9 }, {{scene-01}} + 0.4);
tl.to("#c1", { ...camP([0, 0, 1600, 800], 1840, 790, 1600, 800), duration: 0.9 }, {{scene-01.end}});
fo("#h1", {{scene-01.end}} + 1.0);
fo("#p1", {{@dur}} - 0.5);
</script>
"""
TL_HL_LATE = TL_OK.replace('fi("#h1", {{scene-01}});', 'fi("#h1", {{scene-01}} + 1);')
TL_HL_GONE_DURING_ZOOM_OUT = TL_OK.replace('fo("#h1", {{scene-01.end}} + 1.0);', 'fo("#h1", {{scene-01.end}} + 0.2);')
TL_ZOOM_3X = TL_OK.replace("camP([100, 100, 800, 400]", "camP([100, 100, 533, 267]")
TL_FAST = TL_OK.replace("1600, 800), duration: 0.9 }, {{scene-01}} + 0.4", "1600, 800), duration: 0.5 }, {{scene-01}} + 0.4")
TL_NO_RESET = TL_OK.replace('tl.to("#c1", { ...camP([0, 0, 1600, 800], 1840, 790, 1600, 800), duration: 0.9 }, {{scene-01.end}});\n', "")
TL_UNKNOWN_CUE = TL_OK.replace('fi("#h1", {{scene-01}});', 'fi("#h1", {{nope-01}});')
TL_SMALL_TEXT = TL_OK.replace("top:960px;font-size:30px", "top:960px;font-size:20px")
TL_SMALL_STYLE = TL_OK.replace("<template>", "<template>\n<style>\n  .k-t { color: #222; }\n  .k-t { font-size: 20px; }\n</style>", 1)
TL_HALF = TL_OK.replace("width:1840px;height:790px", "width:1200px;height:790px")
TL_CARD = TL_HALF.replace('<div class="k-t"', '<div class="k-card" id="k1" style="left:1300px;top:160px;width:560px;height:400px">要点</div><div class="k-t"')
TL_ANNOTATION = TL_CARD.replace('id="k1"', 'id="k1" data-annotation-for="#h1"')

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
    ("timeline: frame, zoom in, zoom out, fade", TL_OK, 0, set(), BUILT),
    ("timeline: frame appears after the zoom-in starts", TL_HL_LATE, 1, {"zoom_without_highlight"}, BUILT),
    ("timeline: frame fades before the zoom-out ends", TL_HL_GONE_DURING_ZOOM_OUT, 1, {"zoom_without_highlight"}, BUILT),
    ("timeline: zoom 3x", TL_ZOOM_3X, 1, {"zoom_over_2x"}, BUILT),
    ("timeline: camera move 0.5 s", TL_FAST, 1, {"camera_move_too_fast"}, BUILT),
    ("timeline: no zoom-out before the panel fades", TL_NO_RESET, 1, {"camera_not_reset", "zoom_without_highlight"}, BUILT),
    ("timeline: unknown cue", TL_UNKNOWN_CUE, 1, {"timing_unresolved"}, BUILT),
    ("timeline: 20px text", TL_SMALL_TEXT, 1, {"text_below_23px"}, BUILT),
    ("timeline: 20px text in a <style> rule", TL_SMALL_STYLE, 1, {"text_below_23px"}, BUILT),
    ("timeline: summary card beside the diagram", TL_CARD, 1, {"diagram_not_fullscreen", "summary_card_beside_figure"}, BUILT),
    ("timeline: annotation card beside the diagram", TL_ANNOTATION, 1, {"diagram_not_fullscreen"}, BUILT),
]

bad = 0
for name, text, want_code, want_rules, *built in cases:
    with tempfile.TemporaryDirectory(prefix="layout-check-selftest-") as td:
        project = Path(td) / "project"
        (project / "scenes-src").mkdir(parents=True)
        (project / "scenes-src" / "scene.html").write_text(text, encoding="utf-8")
        if built:
            (project / "timeline.built.json").write_text(json.dumps(built[0]), encoding="utf-8")
        r = subprocess.run([sys.executable, str(CC), str(project)], capture_output=True, text=True)
        rules = {line.split()[1] for line in r.stdout.splitlines() if line.startswith("ERROR ")}
    ok = r.returncode == want_code and want_rules == rules
    bad += not ok
    print(("OK  " if ok else "NG  ") + f"{name}: exit {r.returncode} (want {want_code}), rules {sorted(rules)}" + ("" if ok else "\n" + r.stdout))
print(f"layout selftest: {'all as expected' if not bad else str(bad) + ' unexpected'}")
sys.exit(1 if bad else 0)
