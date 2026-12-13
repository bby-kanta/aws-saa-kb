#!/usr/bin/env python3
"""VOICEVOX audio_query の mora 長から、行ごとの読み上げ秒数を求める（音声は合成しない）。speedScale=1.32。出力: voice/dur_all.json {id: sec}"""
import json, sys, urllib.request, urllib.parse, pathlib
B='http://127.0.0.1:50021'; SP=3; SPEED=1.32
root=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parent.parent
lines=json.load(open(root/'voice/new_lines.json'))
def aq(t):
    r=urllib.request.Request(B+'/audio_query?'+urllib.parse.urlencode({'speaker':SP,'text':t}),data=b'',method='POST')
    return json.loads(urllib.request.urlopen(r).read())
out={}
for lid,t in lines:
    q=aq(t); s=q['prePhonemeLength']+q['postPhonemeLength']
    for ap in q['accent_phrases']:
        for m in ap['moras']: s+=(m.get('consonant_length') or 0)+m['vowel_length']
        if ap.get('pause_mora'): s+=ap['pause_mora']['vowel_length']
    out[lid]=round(s/SPEED,2)
json.dump(out,open(root/'voice/dur_all.json','w'),ensure_ascii=False)
print(len(out), round(sum(out.values())), 'sec for lines (no gaps)')
