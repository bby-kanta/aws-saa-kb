#!/usr/bin/env python3
"""VOICEVOX (local engine) -> per-line wav + mora-based word timings.
Usage: python3 voice/synth.py s01 s02 s03   (scene prefixes; default = all)
Reads voice/all_lines.json (from script.md §4), applies voice/tts_fixes.json,
writes project/assets/voice/src/<id>.wav and voice/words/<id>.json.
"""
import json, sys, urllib.request, urllib.parse, wave, pathlib, subprocess, re
B='http://127.0.0.1:50021'; SPEAKER=3  # ずんだもん ノーマル
SPEED=1.32; PRE=0.12; POST=0.18; SR=44100; TARGET_LUFS=-16.0
root=pathlib.Path(__file__).resolve().parent.parent
lines=json.load(open(root/'voice/all_lines.json'))
fp=root/'voice/tts_fixes.json'; fixes=json.load(open(fp)) if fp.exists() else {}
pref=set(sys.argv[1:])
out=root/'project/assets/voice/src'; wd=root/'voice/words'; out.mkdir(parents=True,exist_ok=True); wd.mkdir(exist_ok=True)
def post(path, data=None, **p):
    r=urllib.request.Request(B+path+'?'+urllib.parse.urlencode(p),data=data,method='POST',headers={'Content-Type':'application/json'})
    return urllib.request.urlopen(r).read()
report=[]
for lid,text in lines:
    if pref and lid[:3] not in pref and lid not in pref: continue
    t=text
    for a,b in fixes.get(lid,[])+fixes.get("*",[]): t=t.replace(a,b)
    q=json.loads(post('/audio_query',speaker=SPEAKER,text=t))
    # 「パブリック」が「パブ／リック…」の2句に割れる行（q02a-05・q04a-05・q04d3-01）だけ、1句にまとめてアクセントを「パ'ブリック…」にする（音素は同じ）
    aps=q['accent_phrases']; merged=False
    for k in range(len(aps)-1):
        if ''.join(m['text'] for m in aps[k]['moras'])=='パブ' and ''.join(m['text'] for m in aps[k+1]['moras']).startswith('リック') and not aps[k].get('pause_mora'):
            aps[k]['moras']+=aps[k+1]['moras']; aps[k]['accent']=1; aps[k]['pause_mora']=aps[k+1].get('pause_mora'); del aps[k+1]; merged=True; break
    if merged:
        q['accent_phrases']=json.loads(post('/mora_data',data=json.dumps(aps).encode(),speaker=SPEAKER))
        q['kana']=q['kana']  # kana はエンジンの元の表記のまま（words の句は下で作り直す）
    q.update(speedScale=SPEED,prePhonemeLength=PRE,postPhonemeLength=POST,outputSamplingRate=SR,outputStereo=False)
    wav=post('/synthesis',data=json.dumps(q).encode(),speaker=SPEAKER)
    raw=out/f'{lid}.raw.wav'; raw.write_bytes(wav)
    # loudness: linear gain to TARGET_LUFS (measured with ebur128), keeps the voice untouched otherwise
    m=subprocess.run(['ffmpeg','-hide_banner','-i',str(raw),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1])
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',f'volume={TARGET_LUFS-I:.2f}dB,alimiter=limit=0.89',str(out/f'{lid}.wav')],check=True)
    raw.unlink()
    # mora timings (VOICEVOX lengths are pre-speed; divide by speedScale)
    tcur=PRE/SPEED; words=[]
    for ap in q['accent_phrases']:
        st=tcur
        for m in ap['moras']: tcur+=((m.get('consonant_length') or 0)+m['vowel_length'])/SPEED
        words.append({'text':''.join(m['text'] for m in ap['moras']),'start':round(st,3),'end':round(tcur,3)})
        if ap.get('pause_mora'): tcur+=ap['pause_mora']['vowel_length']/SPEED
    with wave.open(str(out/f'{lid}.wav')) as w: dur=w.getnframes()/w.getframerate()
    json.dump({'id':lid,'tts_text':t,'kana':q['kana'],'duration_s':round(dur,3),'words':words},open(wd/f'{lid}.json','w'),ensure_ascii=False,indent=1)
    report.append((lid,round(dur,2),len(t)))
    print(lid,f'{dur:.2f}s',q['kana'])
print('TOTAL',round(sum(r[1] for r in report),2))
