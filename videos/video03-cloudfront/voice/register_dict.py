#!/usr/bin/env python3
"""video03 用：VOICEVOX エンジンのユーザー辞書に4語を登録する（すでにあれば何もしない）。本制作の最初に実行する。"""
import urllib.request, urllib.parse, json
B = 'http://127.0.0.1:50021'
have = {v['surface'] for v in json.load(urllib.request.urlopen(B + '/user_dict')).values()}
for s, a in [('ブイピーシー', 3), ('ダブリューシーユー', 0), ('トラステッド', 0), ('ディードス', 0)]:
    if s in have: print('exists', s); continue
    q = urllib.parse.urlencode({'surface': s, 'pronunciation': s, 'accent_type': a, 'word_type': 'PROPER_NOUN', 'priority': 8})
    urllib.request.urlopen(urllib.request.Request(B + '/user_dict_word?' + q, data=b'', method='POST')); print('added', s)
