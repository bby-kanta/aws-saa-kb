#!/usr/bin/env python3
"""script_gen/scenes_pre.py + scenes_q.py（台本）→ timeline.config.json。表示用テキスト＝字幕。"""
import json, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P.parent / "script_gen"))
import scenes_q  # noqa: F401  （scenes_pre.SCENES に Q2〜まとめを追加する）
from scenes_pre import SCENES
scenes, caps, chapters = [], {}, []
QOPT = {f"q{n}a": [f"q{n}a-0{k}" for k in (4, 5, 6, 7)] for n in range(1, 6)}
for sc in SCENES:
    sid = sc["id"]
    e = {"id": sid, "src": f"scenes-src/{sid}.html", "chrome": sc["chrome"], "lines": [l[0] for l in sc["lines"]]}
    if sc.get("fixed"):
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
cfg = {"_note": "video03 本制作。script_gen/scenes_pre.py・scenes_q.py から tools/make_config.py で生成（手で編集しない）",
       "fps": 30, "gap": 0.4, "topbar": "S3はOAC、ALBはSGとカスタムヘッダー",
       "scenes": scenes, "captions": caps,
       "bgm": {"src": "assets/bgm/bed.wav", "speech_volume": 0.125, "idle_volume": 0.2,
               "license": "OpenTracks 音源（bgm_playlist.json の credits_text）。OpenTracks 音源利用ライセンス"},
       "chapters": chapters}
(P / "timeline.config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
print(len(scenes), "scenes", len(caps), "captions", len(chapters), "chapters")
for c in chapters: print(" ", c["at"], c["title"])
