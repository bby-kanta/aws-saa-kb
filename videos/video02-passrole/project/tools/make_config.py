#!/usr/bin/env python3
"""script_gen/scenes_data.py（台本）→ timeline.config.json。表示用テキスト＝字幕。"""
import json, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P.parent / "script_gen"))
from scenes_data import SCENES
scenes, caps, chapters = [], {}, []
QOPT = {"q1a": ["q1a-03"], "q2a": ["q2a-05", "q2a-06", "q2a-07", "q2a-08"], "q3a": ["q3a-04"],
        "q4a": ["q4a-06", "q4a-07", "q4a-08", "q4a-09"], "q5a": ["q5a-04", "q5a-05", "q5a-06", "q5a-07"]}
for sc in SCENES:
    sid = sc["id"]
    e = {"id": sid, "src": f"scenes-src/{sid}.html", "chrome": sc["chrome"], "lines": [l[0] for l in sc["lines"]]}
    if "fixed" in sc:
        e["fixed"] = sc["fixed"]
    else:
        e["lead"] = sc["lead"]; e["tail"] = sc["tail"]
    if sc["answer_reveal"]: e["answer_reveal"] = True
    if sid in QOPT:
        e["extend_under"] = sid[:2] + "t"
        opts = QOPT[sid]
        g = {opts[0]: 1.0}
        for o in opts[1:]: g[o] = 0.5
        last = e["lines"][-1]; g[last] = 0.6
        e["gaps"] = g
    if sid.endswith("t") and sid[0] == "q" and len(sid) == 3:
        e.update({"overlay": True, "z": 40})
    scenes.append(e)
    for (i, d, vo) in sc["lines"]: caps[i] = d
    if sc.get("chapter"): chapters.append({"title": sc["chapter"], "at": sid})
cfg = {"_note": "video02 本制作。script_gen/scenes_data.py から tools/make_config.py で生成（手で編集しない）",
       "fps": 30, "gap": 0.4, "topbar": "サービスにロールを渡すのはPassRole",
       "scenes": scenes, "captions": caps,
       "bgm": {"src": "assets/bgm/bed.wav", "speech_volume": 0.125, "idle_volume": 0.2,
               "license": "OpenTracks 音源（bgm_playlist.json の credits_text）。OpenTracks 音源利用ライセンス"},
       "chapters": chapters}
(P / "timeline.config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
print(len(scenes), "scenes", len(caps), "captions", len(chapters), "chapters")
