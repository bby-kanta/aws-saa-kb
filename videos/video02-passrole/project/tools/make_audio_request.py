#!/usr/bin/env python3
"""timeline.config.json の全ライン → audio_request.json（recording ライン）を再生成する。
words は ../voice/words/<id>.json（synth.py が VOICEVOX のモーラ長から作る）。
BGM はローカルで bed.wav を作る運用なので、ここでは bgm を入れない（--bgm で MusicGen 生成依頼を含める）。"""
import json, sys, pathlib
P=pathlib.Path(__file__).resolve().parent.parent; W=P.parent/'voice/words'
cfg=json.load(open(P/'timeline.config.json'))
lines=[]
for s in cfg['scenes']:
    for lid in s['lines']:
        w=json.load(open(W/f'{lid}.json'))
        lines.append({'id':lid,'audio':f'assets/voice/src/{lid}.wav','words':w['words']})
req={'provider':'kokoro','lang':'ja','speed':1.0,'lines':lines}
if '--bgm' in sys.argv:
    req['bgm']={'mode':'generate','prompt':'calm minimal lo-fi electronic background for a technical explainer, soft warm pads, gentle muted piano, light steady beat, no vocals, unobtrusive, 90 bpm'}
json.dump(req,open(P/'audio_request.json','w'),ensure_ascii=False,indent=1)
print(len(lines),'lines')
