#!/usr/bin/env python3
"""voice/dur_all.json の推定秒から、build/check 用の仮 audio_meta.json を作る。
box が実音声を合成したあと、本物の audio_meta.json（path と words 入り）に差し替える。"""
import json, pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent
ROOT = P.parent
sys.path.insert(0, str(ROOT / "script_gen"))
import scenes_pre, scenes_q1, scenes_q5, scenes_q6, scenes_end  # noqa: F401
from common import SCENES

dur = json.loads((ROOT / "voice/dur_all.json").read_text())
ids = []
for sc in SCENES:
    ids.extend(l[0] for l in sc["lines"])
missing = [i for i in ids if i not in dur]
if missing:
    raise SystemExit("dur_all.json に無い行: " + ",".join(missing[:10]))
meta = {
  "_note": "仮 audio_meta。voice/dur_all.json の推定秒。box が実音声合成後に差し替える",
  "tts_provider": "VOICEVOX (planned)",
  "voice_id": "zundamon",
  "voice_credit": "VOICEVOX:ずんだもん",
  "voices": [{"id": i, "duration_s": float(dur[i]), "words": []} for i in ids]
}
(P / "audio_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
print(len(ids), "voices", round(sum(float(dur[i]) for i in ids), 2), "sec")
