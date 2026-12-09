import json,sys,urllib.request,urllib.parse
def kana(t):
    r=urllib.request.Request('http://127.0.0.1:50021/audio_query?'+urllib.parse.urlencode({'speaker':3,'text':t}),data=b'',method='POST')
    return json.loads(urllib.request.urlopen(r).read())['kana']
for t in sys.argv[1:]: print(t,'=>',kana(t))
