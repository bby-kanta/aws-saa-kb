import json,re,sys
sys.path.insert(0,'../script_gen')
d=json.load(open('kana_all.json'))
V={}
for row,v in {'ア':'アカサタナハマヤラワガザダバパャ','イ':'イキシチニヒミリギジビピィ','ウ':'ウクスツヌフムユルグズブプュヴゥ','エ':'エケセテネヘメレゲゼデベペェ','オ':'オコソトノホモヨロゴゾドボポョォヲ'}.items():
    for c in v: V[c]=row
def norm(s):
    s=re.sub(r"[、。'_/ ?]","",s); out=''
    for ch in s:
        if ch=='ー' and out: out+=V.get(out[-1],'')
        else: out+=ch
    return out
terms=json.load(open('terms.json'))
res={}
for t,reading in terms.items():
    n=norm(reading.replace('、',''))
    for k,v in d.items():
        if reading.replace('、','') in v['text'].replace('、',''):
            # phrases with marks
            ph=[]; 
            for p in v['kana'].replace('、','/').split('/'):
                ph.append(p)
            # find phrases whose normalized join contains first/last chunk
            joined=[norm(p) for p in ph]
            full=''.join(joined); i=full.find(n)
            if i<0: continue
            acc=0; out=[]
            for p,j in zip(ph,joined):
                if acc+len(j)>i and acc<i+len(n): out.append(p)
                acc+=len(j)
            res[t]=(k,'/'.join(out)); break
    else: res[t]=None
for t,r in res.items(): print(t,'|',r)
