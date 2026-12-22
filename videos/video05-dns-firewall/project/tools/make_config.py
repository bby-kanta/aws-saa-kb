#!/usr/bin/env python3
"""script_gen/scenes_data.py（台本）→ timeline.config.json。表示用テキスト＝字幕。"""
import json, re, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P.parent / "script_gen"))
from scenes_data import SCENES

scenes, caps, chapters = [], {}, []
QOPT = {
    "q01a": ["q01a-04", "q01a-05", "q01a-06", "q01a-07"],
    "q02a": ["q02a-04", "q02a-05", "q02a-06", "q02a-07"],
    "q03a": ["q03a-04", "q03a-05", "q03a-06", "q03a-07"],
    "q04a": ["q04a-03", "q04a-04", "q04a-05", "q04a-06"],
    "q05a": ["q05a-04", "q05a-05", "q05a-06", "q05a-07"],
}
for sc in SCENES:
    sid = sc["id"]
    e = {"id": sid, "src": f"scenes-src/{sid}.html", "chrome": sc["chrome"], "lines": [l[0] for l in sc["lines"]]}
    if "fixed" in sc:
        e["fixed"] = sc["fixed"]
    else:
        e["lead"] = sc["lead"]
        e["tail"] = sc["tail"]
    if sc.get("extra"):
        e["extra"] = sc["extra"]
    if sc.get("answer_reveal"):
        e["answer_reveal"] = True
    if sid in QOPT:
        e["extend_under"] = sid[:3] + "t"
        opts = QOPT[sid]
        g = {opts[0]: 1.0}
        for o in opts[1:]:
            g[o] = 0.5
        g[e["lines"][-1]] = 0.6
        e["gaps"] = g
    if re.fullmatch(r"q\d{2}t", sid):
        e.update({"overlay": True, "z": 40})
    scenes.append(e)
    for (i, d, vo) in sc["lines"]:
        caps[i] = d
    if sc.get("chapter"):
        chapters.append({"title": sc["chapter"], "at": sid})

cfg = {
    "_note": "video05。script_gen/scenes_data.py から tools/make_config.py で生成（手で編集しない）",
    "fps": 30,
    "gap": 0.4,
    "topbar": "Route 53 Resolver DNS Firewall",
    "scenes": scenes,
    "captions": caps,
    "chapters": chapters,
    "bgm": {
        "src": "assets/bgm/bed.wav",
        "speech_volume": 0.125,
        "idle_volume": 0.2,
        "license": "OpenTracks 音源（bgm_playlist.json の credits_text）。OpenTracks 音源利用ライセンス",
    },
}
(P / "timeline.config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
print(len(scenes), "scenes", len(caps), "captions", len(chapters), "chapters")
