# -*- coding: utf-8 -*-
# voice/kana_all.json（yomi_check.py の出力）から、script.md の §9「読みの確認結果」を作って差し込む。
import json, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(f"{ROOT}/voice/kana_all.json"))
V = {}
for row, v in {'ア':'アカサタナハマヤラワガザダバパャ','イ':'イキシチニヒミリギジビピィ','ウ':'ウクスツヌフムユルグズブプュヴゥ','エ':'エケセテネヘメレゲゼデベペェ','オ':'オコソトノホモヨロゴゾドボポョォヲ'}.items():
    for c in v: V[c] = row
def norm(s):
    s = re.sub(r"[、。'_/ ?]", "", s); out = ''
    for ch in s:
        if ch == 'ー' and out: out += V.get(out[-1], '')
        else: out += ch
    return out
bad = []; ntok = 0
for k, v in d.items():
    kn = norm(v['kana'])
    for t in re.findall(r"[ァ-ヴー]{3,}", v['text']):
        ntok += 1
        if norm(t) not in kn: bad.append((k, t))
OK = ["CloudFront（クラウドフロント）", "OAC（オーエーシー）", "OAI（オーエーアイ）", "SigV4（シグブイフォー）", "SSE-KMS（エスエスイー、ケーエムエス）", "SSE-S3", "HLS", "Terraform / apply", "cloudfront.amazonaws.com（ドット区切り。1句ずつ）",
      "price_class / geo_restriction / restriction_type / viewer_protocol_policy / origin_access_control_id（1つの語として読まれる）", "WAF / Web ACL（ウェブエーシーエル）/ Shield / Bot Control", "Referer（リファラー）/ Cookie（クッキー）/ Set-Cookie / Key-Pair-Id",
      "Secrets Manager / Route 53 / Auto Scaling / AWS Config", "kms:Decrypt / s3:GetObject / aws:SourceIp / aws:SourceVpce", "403（ヨンマルサン）/ 443（ヨンヨンサン）", "presigned / locations / REGIONAL / AccessDenied / PUT / DELETE", ".ts（ティーエス）/ .m3u8（エムスリーユーハチ）"]
DICT = ["VPC（ブイピーシー）— 辞書なしだと文脈によって「ブ/ピ/スィ」のように3つに割れた。ユーザー辞書に登録（accent 3）。video02 では「ブイピーシイ」と書き換えて回避していた",
        "WCU（ダブリューシーユー）— 辞書なしだと「ダブ/リュー…」と割れた。ユーザー辞書に登録（accent 0）",
        "trusted_key_groups（トラステッドキーグループズ）— 辞書なしだと「トラス/テッド…」と割れた。「トラステッド」をユーザー辞書に登録（accent 0）",
        "DDoS（ディードス）— 辞書なしだと「ディー/ドス」の2句。ユーザー辞書に登録（accent 0）",
        "L3 / L4 — 「エルスリー」だと「エルス/リー」と割れるので、「レイヤースリー」「レイヤーフォー」に言い換え（字幕は L3・L4 のまま）",
        "403 — そのまま渡すと「ヨンヒャクサン」。「ヨンマルサン」に置き換え。443（ポート）も「ヨンヨンサン」に置き換え"]
WORRY = ["com.amazonaws.global.cloudfront.origin-facing — ドットごとに句が割れる長い読み（約10秒）。l03-03 の1か所だけ。耳で聴いて長すぎないか",
         "AWS:SourceArn（エーダブリューエス、ソースアーン）/ aws:SourceIp / aws:SourceVpce — 「エーダブリューエス」と後ろが別の句。アクセントが不自然でないか",
         "kms:GenerateDataKey（ケーエムエス、ジェネレートデータキー）— 2句に割れる。長い",
         "X-Forwarded-For（エックス、フォワーデッド、フォー）— 3句。「フォワーデッド」の発音",
         "us-east-1（ユーエス、イースト、ワン）— 3句。「ワン」が浮かないか",
         "PDF（ピーディーエフ）— 「ピー/ディーエフ」の2句に割れる（軽微）",
         "選択肢 C を「シイ」と読ませる（video01 以来の方針。「シ'イワ」と1句で読まれる。生の「C」は「シ'イ/ワ'」と割れる）",
         "SYN（シン）フラッド — 「シ'ン/フラ'ッド」の2句。聞き取れるか",
         "エッジロケーション / オリジン / キャッシュヒット など一般のカタカナ語 — kana は意図どおりだが、アクセント位置は耳でしか判断できない",
         "約0.6ドル（れいてんろくドル）、X-Forwarded-For の続く一文など、長い1文の抑揚",
         "ずんだもんの声で、全207行を通して聴いていない（音声は1行も合成していない）"]
L = ["## 9. 読みの確認結果（VOICEVOX audio_query）", "",
     "**耳では聴いていない。** VOICEVOX エンジン 0.26.2（:50021、speaker 3）の `audio_query` で、全 %d 行のカナとアクセント句を取得して確かめた（`voice/yomi_check.py`、結果は `voice/kana_all.json`。音声の合成はしていない）。" % len(d), "",
     "- 自動チェック: 台本のカタカナ語（3字以上）%d 個が、すべてそのままカナになっているか確認 → **不一致 %d 個**%s" % (ntok, len(bad), ("（" + "、".join(f"{k}:{t}" for k, t in bad) + "）") if bad else ""),
     "- 確認できるのは「意図したカナで読まれるか」と「アクセント句の割れ方」まで。**アクセントの高低や聞こえ方の自然さは、耳で聴かないと分からない**。", "",
     "### 9-1. kana で確認した語（意図どおりに読まれる）", ""] + [f"- {x}" for x in OK] + ["", "### 9-2. 割れたり読み違いそうだったので、辞書・置換で直した語（直したあとの kana で確認済み）", ""] + [f"- {x}" for x in DICT] + \
    ["", "ユーザー辞書は `voice/user_dict.json`（エンジンの現在の辞書を書き出したもの。video02 の語も含む。追加した4語は VPC・WCU・トラステッド・DDoS）。**本制作では、エンジンの辞書にこの4語が入っていることを先に確かめる**（エンジンを再起動・入れ替えたら登録し直す。登録の手順は build-notes.md）。", "",
     "### 9-3. 耳で聴くまで未確認の語・懸念", ""] + [f"- {x}" for x in WORRY] + [""]
p = f"{ROOT}/script.md"; s = open(p, encoding="utf-8").read()
assert "<!--YOMI-SECTION-->" in s
open(p, "w", encoding="utf-8").write(s.replace("<!--YOMI-SECTION-->", "\n".join(L)))
print("bad", bad, "tokens", ntok)
