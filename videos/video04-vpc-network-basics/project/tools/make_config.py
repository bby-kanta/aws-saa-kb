#!/usr/bin/env python3
"""script_gen/*.py（video04 の台本）→ timeline.config.json。表示用テキスト＝字幕。"""
import json, re, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P.parent / "script_gen"))
import scenes_pre, scenes_q1, scenes_q5, scenes_q6, scenes_end  # noqa: F401
from common import SCENES

scenes, caps, chapters = [], {}, []
for sc in SCENES:
    sid = sc["id"]
    e = {"id": sid, "src": f"scenes-src/{sid}.html", "chrome": sc["chrome"], "lines": [l[0] for l in sc["lines"]]}
    if sc.get("fixed"):
        e["fixed"] = sc["fixed"]
    else:
        e["lead"] = sc["lead"]; e["tail"] = sc["tail"]
    if sc.get("extra"):
        e["extra"] = sc["extra"]
    if sc.get("answer_reveal"):
        e["answer_reveal"] = True
    if re.fullmatch(r"q\d{2}a", sid):
        tid = sid[:-1] + "t"
        e["extend_under"] = tid
        # gaps は付けない：design.json の duration は 0.4 秒の標準ギャップで計算されている
    if re.fullmatch(r"q\d{2}t", sid):
        e.update({"overlay": True, "z": 40})
    scenes.append(e)
    for (i, disp, _vo) in sc["lines"]:
        caps[i] = disp
    if sc.get("chapter"):
        chapters.append({"title": sc["chapter"], "at": sid})

cfg = {"_note": "video04 本制作。script_gen/*.py から tools/make_config.py で生成（手で編集しない）",
       "fps": 30, "gap": 0.4, "topbar": "CIDRは重ねない、IPを持つのはENI",
       "scenes": scenes, "captions": caps, "chapters": chapters,
       "bgm": {"src": "assets/bgm/bed.wav", "speech_volume": 0.125, "idle_volume": 0.2,
               "license": "OpenTracks 音源（bgm_playlist.json の credits_text）。OpenTracks 音源利用ライセンス"}}
(P / "timeline.config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
print(len(scenes), "scenes", len(caps), "captions", len(chapters), "chapters")
