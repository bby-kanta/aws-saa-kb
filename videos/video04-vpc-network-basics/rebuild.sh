#!/bin/bash
# video04: 音声差し替え後のタイムライン再生成（video03 の手順）。ログは /tmp/v04_*.log
set -e
cd /workspace/hyperframes-aws/video04/project
python3 tools/make_config.py
python3 tools/make_audio_request.py
DO_NOT_TRACK=1 node /workspace/tools/hyperframes-media-use/audio/scripts/audio.mjs --hyperframes . --request ./audio_request.json --out ./audio_meta.json --only tts > /tmp/v04_audio.log 2>&1
python3 -c "
import json;p='audio_meta.json';d=json.load(open(p));d['voice_credit']='VOICEVOX:ずんだもん';d['voice_id']='zundamon (VOICEVOX speaker 3, speedScale 1.32)';json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)"
python3 tools/scenes_v4.py > /tmp/v04_scenes.log
python3 tools/build.py > /tmp/v04_build.log 2>&1
cd ..
python3 ../tools/place_stings.py --video . > /tmp/v04_sting.log 2>&1
python3 ../tools/make_bgm.py --video . > /tmp/v04_bgm.log 2>&1
cd project
python3 tools/scenes_v4.py > /tmp/v04_scenes.log
python3 tools/build.py > /tmp/v04_build.log 2>&1
npx --yes hyperframes@0.10.15 check > ../check.log 2>&1
grep "TOTAL" -o /tmp/v04_build.log | head -1; tail -c 30 /tmp/v04_build.log; echo; tail -1 /tmp/v04_bgm.log; grep "error(s)" ../check.log
