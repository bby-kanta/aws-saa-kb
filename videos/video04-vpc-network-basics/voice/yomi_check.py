#!/usr/bin/env python3
"""VOICEVOX audio_query で、全行の読み（kana・アクセント句）を取得する。音声は合成しない（読み取りのみ）。
出力: voice/kana_all.json  {id: {"text":..., "kana":..., "phrases":[...]}}"""
import json, urllib.request, urllib.parse, pathlib
B = 'http://127.0.0.1:50021'; SPEAKER = 3
root = pathlib.Path(__file__).resolve().parent.parent
lines = json.load(open(root / 'voice/new_lines.json'))
def aq(t):
    r = urllib.request.Request(B + '/audio_query?' + urllib.parse.urlencode({'speaker': SPEAKER, 'text': t}), data=b'', method='POST')
    return json.loads(urllib.request.urlopen(r).read())
out = {}
for lid, t in lines:
    q = aq(t)
    ph = [''.join(m['text'] for m in ap['moras']) + f"[{ap['accent']}/{len(ap['moras'])}]" for ap in q['accent_phrases']]
    out[lid] = {'text': t, 'kana': q['kana'], 'phrases': ph}
json.dump(out, open(root / 'voice/kana_all.json', 'w'), ensure_ascii=False, indent=1)
print(len(out))
