# -*- coding: utf-8 -*-
# video03 台本ジェネレータ。python3 gen_script.py → ../script.md, ../voice/new_lines.json, lines_order.json, scenes_meta.json
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scenes_pre
import scenes_q
from scenes_pre import SCENES, D
ROOT = os.path.dirname(HERE)
SETFILE = "/home/box/study/aws-saa-kb/sets/2026-12-07-set29.md"
os.makedirs(f"{ROOT}/voice", exist_ok=True)

# ---------- 読み置換（長い順・一括置換）。(読み, メモ) メモに「要確認」を含むものは耳で確認していない
R = {
 "com.amazonaws.global.cloudfront.origin-facing": ("コム、ドット、アマゾンエーダブリューエス、ドット、グローバル、ドット、クラウドフロント、ドット、オリジンフェーシング", "ドットの区切りが長くならないか。要確認"),
 "cloudfront.amazonaws.com": ("クラウドフロント、ドット、アマゾンエーダブリューエス、ドット、コム", "ドットの間が長くならないか。要確認"),
 "app.example.com": ("アップ、ドット、イグザンプル、ドット、コム", ""), "cdn.example.com": ("シーディーエヌ、ドット、イグザンプル、ドット、コム", ""),
 "example.com": ("イグザンプル、ドット、コム", ""),
 "AWS:SourceArn": ("エーダブリューエス、ソースアーン", "「ソースアーン」。要確認"),
 "aws:SourceIp": ("エーダブリューエス、ソースアイピー", "要確認"),
 "aws:SourceVpce": ("エーダブリューエス、ソースブイピーシーイー", "「ブイピーシーイー」。要確認"),
 "s3:GetObject": ("エススリー、ゲットオブジェクト", "要確認"),
 "kms:GenerateDataKey": ("ケーエムエス、ジェネレートデータキー", "長い。要確認"),
 "kms:Decrypt": ("ケーエムエス、ディクリプト", "「ディクリプト」。要確認"),
 "GetObject": ("ゲットオブジェクト", "要確認"), "Decrypt": ("ディクリプト", "要確認"),
 "origin_access_control_id": ("オリジンアクセスコントロールアイディー", "長い。区切り・アクセント。要確認"),
 "trusted_key_groups": ("トラステッドキーグループズ", "「トラステッド」をユーザー辞書に登録（accent 0）。辞書なしだと「トラス/テッド」と割れる。要確認"),
 "geo_restriction": ("ジオリストリクション", "「ジオ」「リストリクション」。要確認"),
 "restriction_type": ("リストリクションタイプ", "要確認"), "restrictions": ("リストリクションズ", "要確認"),
 "viewer_protocol_policy": ("ビューワープロトコルポリシー", "要確認"),
 "PriceClass_200": ("プライスクラス、にひゃく", "要確認"), "price_class": ("プライスクラス", "要確認"),
 "https-only": ("エイチティーティーピーエス、オンリー", "要確認"),
 "X-Forwarded-For": ("エックス、フォワーデッド、フォー", "「フォワーデッド」。要確認"),
 "CloudFront-Policy": ("クラウドフロント、ポリシー", ""), "Key-Pair-Id": ("キーペアアイディー", "要確認"),
 "Set-Cookie": ("セットクッキー", "要確認"),
 "us-east-1": ("ユーエス、イースト、ワン", "要確認"),
 "SSE-KMS": ("エスエスイー、ケーエムエス", "「エスエスイー」の切れ目。要確認"),
 "SSE-S3": ("エスエスイー、エススリー", "要確認"),
 "SigV4": ("シグブイフォー", "「シグブイフォー」。要確認"),
 "OAC": ("オーエーシー", "「オーエーシー」。要確認"), "OAI": ("オーエーアイ", "「オーエーアイ」。要確認"),
 "WCU": ("ダブリューシーユー", "ユーザー辞書に登録（accent 0）。辞書なしだと「ダブ/リュー…」と割れる。要確認"), "WAF": ("ワフ", "ユーザー辞書「ワフ」（video02 から引き継ぎ）。要確認"),
 "HLS": ("エイチエルエス", "要確認"),
 "CloudFront": ("クラウドフロント", "「クラウドフロント」。要確認"), "CloudTrail": ("クラウドトレイル", ""),
 "Secrets Manager": ("シークレッツマネージャー", "要確認"), "Route 53": ("ルートフィフティースリー", "要確認"),
 "Auto Scaling": ("オートスケーリング", "要確認"), "AWS Config": ("エーダブリューエス、コンフィグ", "要確認"),
 "Shield Standard": ("シールドスタンダード", "要確認"), "Shield Advanced": ("シールドアドバンスト", "要確認"), "Shield": ("シールド", "要確認"),
 "Bot Control": ("ボットコントロール", "要確認"), "Web ACL": ("ウェブエーシーエル", "「ウェブエーシーエル」。要確認"),
 "Pricing Calculator": ("プライシングカリキュレーター", ""),
 "SYN": ("シン", "「シンフラッド」。要確認"), "L3": ("レイヤースリー", "「エルスリー」だとエンジンが「エルス/リー」と割るので言い換え"), "L4": ("レイヤーフォー", ""), "403": ("ヨンマルサン", "「よんひゃくさん」ではなく「よんまるさん」。確認済み（kana）"), "443": ("ヨンヨンサン", "確認済み（kana）"),
 "Terraform": ("テラフォーム", "「テラフォーム」（video02 と同じ）。要確認"), "apply": ("アプライ", "要確認"),
 "CLOUDFRONT": ("クラウドフロント", ""), "REGIONAL": ("リージョナル", "要確認"),
 "Referer": ("リファラー", "要確認"), "Cookie": ("クッキー", "要確認"),
 "Principal": ("プリンシパル", ""), "Okta": ("オクタ", ""),
 "VPC": ("ブイピーシー", "ユーザー辞書に登録（accent 3）。video02 では「ブイピーシイ」に直した経緯あり。要確認"),
 "ALB": ("エーエルビー", ""), "SG": ("エスジー", ""), "ENI": ("イーエヌアイ", ""), "ARN": ("アーン", ""),
 "EC2": ("イーシーツー", ""), "S3": ("エススリー", ""), "KMS": ("ケーエムエス", ""),
 "TLS": ("ティーエルエス", ""), "DDoS": ("ディードス", "ユーザー辞書に登録（accent 0）。要確認"), "DNS": ("ディーエヌエス", ""),
 "IP": ("アイピー", ""), "ID": ("アイディー", ""), "API": ("エーピーアイ", ""), "URL": ("ユーアールエル", ""),
 "PDF": ("ピーディーエフ", ""), "CSS": ("シーエスエス", ""), "REST": ("レスト", ""), "AWS": ("エーダブリューエス", ""),
 "IAM": ("アイアム", ""), "JP": ("ジェイピー", ""), "TB": ("テラバイト", ""),
 "ACL": ("エーシーエル", ""), "PUT": ("プット", "要確認"), "DELETE": ("デリート", "要確認"), "GET": ("ゲット", "要確認"),
 "AccessDenied": ("アクセスデナイド", "要確認"), ".m3u8": ("エムスリーユーハチ", "要確認"), ".ts": ("ティーエス", "要確認"),
 "presigned": ("プリサインド", "要確認"), "locations": ("ロケーションズ", "要確認"), "Service": ("サービス", ""), "EC": ("イーシー", "「ECサイト」。要確認"),
}
OPT = {"A": "エー", "B": "ビー", "C": "シイ", "D": "ディー"}
_keys = sorted(R, key=lambda k: -len(k))
_re = re.compile("|".join(re.escape(k) for k in _keys))
_opt = re.compile(r"(?<![A-Za-z0-9:./_-])([A-D])(?![A-Za-z0-9:._-])")
shown = set()
def to_voice(d):
    def rep(m):
        shown.add(m.group(0)); return R[m.group(0)][0]
    v = _re.sub(rep, d)
    return _opt.sub(lambda m: OPT[m.group(1)], v)
fixes = json.load(open(f"{ROOT}/voice/tts_fixes.json")) if os.path.exists(f"{ROOT}/voice/tts_fixes.json") else {}
def voice_of(i, d, vo):
    v = to_voice(d) if vo is None else vo
    for a, b in fixes.get("*", []) + fixes.get(i, []): v = v.replace(a, b)
    return v

ALL = []
for sc in SCENES:
    for (i, d, vo) in sc["lines"]:
        ALL.append((i, d, voice_of(i, d, vo)))
left = [(i, re.findall(r"[A-Za-z][A-Za-z0-9:/\-\.]*", v)) for i, d, v in ALL if re.search(r"[A-Za-z]", v)]
assert not left, left
assert len({i for i, _, _ in ALL}) == len(ALL), "dup id"

# ---------- セット番号の禁止チェック
BAN = re.compile(r"セット\s*[0-9０-９]|[0-9０-９]\s*セット|[Ss]et\s*[0-9]|set\d")
TITLE = "S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問"
bad = []
for sc in SCENES:
    for t in [sc["title"], sc.get("chapter") or ""] + sc["screen"]:
        if BAN.search(t): bad.append((sc["id"], t[:40]))
    for (i, d, vo) in sc["lines"]:
        if BAN.search(d): bad.append((i, d[:40]))
assert not bad and not BAN.search(TITLE), bad

# ---------- 問題の原文（勉強Bot のセットから）
src = open(SETFILE, encoding="utf-8").read()
QS = {}
for n in range(1, 6):
    blk = re.search(rf"^## Q{n}\n(.*?)(?=^## Q{n+1}\n|\Z)", src, re.S | re.M).group(1)
    paras = [p.strip() for p in blk.split("\n\n")]
    stem = [p for p in paras if p and not p.startswith("- 問題 ID") and not p.startswith("- 関連トピック") and not p.startswith("- **A.**")][0]
    opts = re.findall(r"^- \*\*([A-D])\.\*\* (.+)$", blk, re.M)
    ans = re.search(r"\*\*正解\*\*: ([A-D])", blk).group(1)
    assert len(opts) == 4
    QS[n] = (stem, opts, ans)
EXPECT = {1: "B", 2: "D", 3: "A", 4: "C", 5: "B"}
assert {n: QS[n][2] for n in QS} == EXPECT
for sc in SCENES:   # 正解シーンの文字が原文と合っているか
    m = re.match(r"q(\d)b$", sc["id"])
    if m: assert sc["title"].endswith(EXPECT[int(m.group(1))]), sc["id"]

# ---------- 尺
def est_line(v): return 0.1138 * len(v) + 0.453
def dur(sc):
    if "fixed" in sc: return sc["fixed"]
    ls = [est_line(voice_of(i, d, vo)) for (i, d, vo) in sc["lines"]]
    return sc["lead"] + sc["tail"] + sum(ls) + 0.4 * (len(ls) - 1) + sc.get("extra", 0)
t = 0.0; start = {}; dd = {}
for sc in SCENES:
    start[sc["id"]] = t; dd[sc["id"]] = dur(sc); t += dd[sc["id"]]
TOTAL = t
def mmss(x): x = int(round(x)); return f"{x//60}:{x%60:02d}"
def part(prefixes): return sum(dd[s["id"]] for s in SCENES if any(s["id"].startswith(p) for p in prefixes))
PARTS = [("タイトル", ["ttl"]), ("事前学習（e01〜l05）", ["e0", "l0"]), ("橋渡し", ["brg"]),
         ("Q1", ["q1"]), ("Q2", ["q2"]), ("Q3", ["q3"]), ("Q4", ["q4"]), ("Q5", ["q5"]), ("まとめ", ["sum"]), ("クレジット", ["crd"])]
PLAN = {"タイトル": (10, 10), "事前学習（e01〜l05）": (210, 270), "橋渡し": (8, 10), "Q1": (180, 220), "Q2": (420, 510), "Q3": (210, 260),
        "Q4": (160, 200), "Q5": (300, 380), "まとめ": (60, 80), "クレジット": (8, 12)}
chars = sum(len(v) for _, _, v in ALL)

L = []; P = L.append
P("# 台本 v1：AWS解説動画 第3弾（CloudFront のオリジン保護とアクセス制限、全5問＋事前学習）")
P("")
P(f"- タイトル（承認済み・案2）: **{TITLE}**")
P("- 段階: 台本（読み方まで）。音声合成・レンダリング・図の組み込みはしない。構成は `plan.md`、決定事項は `build-notes.md` の「企画の決定（2026-12-09）」が優先")
P(f"- 想定尺: **約{int(TOTAL//60)}分{int(round(TOTAL%60))}秒（{TOTAL:.0f}秒）**。すべて文字数からの推定（§6。誤差 ±10％程度）。シーン {len(SCENES)} 個（ナレーションあり {len([s for s in SCENES if s['lines']])}）、ナレーション {len(ALL)} 行・VOICEVOX 用 約{chars}字")
P("- 画面: 1920×1080、背景 `#F5F7FA`（video02 と同じ）。構成図は、plan.md の方針どおり ALB・EC2・アプリが出る図に VPC → サブネット → ENI を描く（虫眼鏡に依頼中）。S3・KMS・CloudFront だけの概念図（#3・#7・#8・#9・#14・#15・#21）は VPC なしの既存の図をそのまま使う（勘太さん決定）。概念カード・表カード・コードカードは対象外")
P("- 語り: 第三者（一人称にしない）。です・ます調。比喩は使わない。VOICEVOX ずんだもん（speaker 3）、話速 約1.32、クレジット `VOICEVOX:ずんだもん`")
P("- **セット番号は、タイトル・ナレーション・画面・概要欄のどこにも出さない**。生成時に、番号付きの「セット」表記が無いことを機械的に確認済み")
P("- 問題文・選択肢・正解: 画面には、勉強Bot（てつや）の原文を**一字一句そのまま**出す。原文は KB の `sets/` にある 2026-12-07 出題分のファイル（元の出題と同じ内容）から読み取り、このファイルの各問題文のシーンに全文を載せた。正解は Q1 B、Q2 D、Q3 A、Q4 C、Q5 B（原文と一致を機械的に確認済み）。ナレーションは話し言葉に直したもので、原文のコピーではない（video01・video02 と同じ。選択肢の意味は変えていない）")
P("- 事前学習: 勉強Bot のレッスン「CloudFront のオリジンを守る、利用者を絞る」（2026/12/07 23:04。勉強Bot の問題ページ `canvas e0c4b6b3…` の事前学習の節と同文）に忠実。冒頭に「エッジロケーションとは」「オリジンとは」を足した（虫眼鏡の KB `topics/cloudfront.md` の記述）。「このセットの5問」の類は「この内容で5問」に言い換え")
P("- 深掘り: Q1＝ほかの選択肢を1つずつ切る＋OAC の両側設定（虫眼鏡 12/08 21:36）。Q2＝12/09 の虫眼鏡の会話（前段に置く意味・エッジで止める良さ・費用感・WAF の WCU 分散・2回通さない工夫）。Q3＝URL と Cookie の流れ（虫眼鏡 12/08 21:50）。Q4＝price_class との対比。Q5＝OAI と OAC（12/08 21:56）＋ SSE-KMS で良くなること（12/09 00:05）")
P("- **図は未完成**: 各シーンの「使う図」は plan.md の図の番号と名前。ファイルのパスは、虫眼鏡の図ができてから差し込む。")
P("")
P("---")
P("")
P("## 1. 読み方表")
P("")
P("ナレーション用テキストを作るときの置換規則（`script_gen/gen_script.py` の辞書と同じ）。**「要確認」は、ずんだもんの読みを耳で確かめていない語**。`audio_query` のカナ（アクセント句）で確かめた語は、§9 に分けて書いた。video02 から引き継いだ語は同じ読みを使う。")
P("")
P("| 画面・台本での表記 | VOICEVOX用の読み | メモ |")
P("|---|---|---|")
for k in sorted(shown):
    P(f"| {k} | {R[k][0]} | {R[k][1]} |")
P("| 選択肢の A / B / C / D | エー / ビー / シイ / ディー | 「シイ」は video01 と同じ方針。要確認 |")
P("")
P("### 1-2. 数字の読み（VOICEVOX にそのまま渡す。耳の確認対象）")
P("")
P("| 表記 | 備考 |")
P("|---|---|")
for a, b in [("1問目〜5問目", "「イチモンメ」「ニモンメ」「サンモンメ」「ヨンモンメ」「ゴモンメ」。kana で確認済み"), ("5つ・4つ", "「イツツ」「ヨッツ」。kana で確認済み"), ("1つ目〜3つ目", "「ヒトツメ」「フタツメ」「ミッツメ」。kana で確認済み"),
             ("5秒", "「ごびょう」"), ("403", "「よんまるさん」と読ませる（そのまま渡すと「よんひゃくさん」）。kana で確認済み"), ("443（ポート）", "「よんよんさん」と読ませる。kana で確認済み"), ("200", "「にひゃく」。kana で確認済み"),
             ("1500 / 3000 / 5000", "「センゴヒャク」「サンゼン」「ゴセン」。kana で確認済み"), ("1000万", "「センマン」。kana で確認済み"), ("2022年12月 / 2023年1月", "「ニセンニジュウニネン ジュウニガツ」「ニセンニジュウサンネン イチガツ」。kana で確認済み"), ("約0.6ドル", "「ヤク レエテン ロクドル」（「れいてんろく」）。kana では確認、耳では未確認"), ("100万件", "「ヒャクマンゲン」。kana で確認済み"), ("1テラバイト", "「イッテラバイト」。kana で確認済み")]:
    P(f"| {a} | {b} |")
P("")
P("### 1-3. 画面と読みがずれる箇所（行ごとの上書き）")
P("")
P("次の行は、画面（字幕）の表記とナレーションの読みを変えている（`/static/*` のようなパスや、ドットだらけの名前を、聞き取りやすい言い方にするため）。")
P("")
P("| 行 | 字幕（表示用） | ナレーション |")
P("|---|---|---|")
for sc in SCENES:
    for (i, d, vo) in sc["lines"]:
        if vo is not None: P(f"| {i} | {d[:48]}… | {vo[:48]}… |")
P("")
P("---")
P("")
P("## 2. シーン一覧")
P("")
P("| id | シーン | 章（YouTube チャプター） | 推定秒 | 開始（推定） | answer_reveal | 備考 |")
P("|---|---|---|---:|---:|:---:|---|")
for sc in SCENES:
    note = "ナレーションなし・固定5秒" if sc["id"].endswith("t") and sc.get("fixed") == 5.0 else ("ナレーションなし・固定" if "fixed" in sc else "")
    P(f"| {sc['id']} | {sc['title']} | {sc.get('chapter') or ''} | {dd[sc['id']]:.0f} | {mmss(start[sc['id']])} | {'✔' if sc['answer_reveal'] else ''} | {note} |")
P("")
P(f"合計 **{TOTAL:.0f}秒（{int(TOTAL//60)}分{int(round(TOTAL%60))}秒）**。")
P("")
P("`answer_reveal` ✔ のシーン（q1b・q2b・q3b・q4b・q5b）の頭で、Regu「START!!」（約16秒）を切らずに全部流し、終わったら通常 BGM に戻す。最初の字幕は「正解は、◯です。」で、BGM のきっかけと合わせる。")
P("")
P("---")
P("")
P("## 3. ナレーション全文と画面")
P("")
P("各行は `voice/new_lines.json` に対応する。「秒目安」は推定（`0.1138秒×文字数＋0.45秒`。§6）。カウントダウン（`*t`）とクレジットはナレーションなし。")
P("")
P("ID の規則: `ttl` タイトル、`e01`〜`e02` 事前学習の頭（エッジとオリジン）、`l01`〜`l05` 事前学習、`brg` 橋渡し、`q1`〜`q5` 各問（a=問題文、t=カウントダウン、b=正解、c=陥りやすいポイント、d=深掘り）、`sum` まとめ、`crd` クレジット。")
P("")
for sc in SCENES:
    P(f"### {sc['id'].upper()} {sc['title']}（推定 {dd[sc['id']]:.0f}秒）")
    P("")
    P(f"- {sc['asset']}")
    if sc["answer_reveal"]: P("- `answer_reveal: true`（正解の BGM「START!!」）")
    P("- 画面:")
    for s in sc["screen"]: P(f"  - {s}")
    if sc.get("q"):
        stem, opts, ans = QS[sc["q"]]
        P(f"  - **問題文（原文そのまま。画面に全文を出す）**: {stem}")
        for k, tx in opts: P(f"    - **{k}.** {tx}")
        P(f"    - 正解（原文）: {ans}")
    if sc["lines"]:
        P("")
        P("| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |")
        P("|---|---:|---|---|")
        for (i, d, vo) in sc["lines"]:
            v = voice_of(i, d, vo)
            P(f"| {i} | {est_line(v):.1f} | {d} | {v} |")
    P("")
P("---")
P("")
P("## 4. VOICEVOX に渡すテキスト（行ごと）")
P("")
P("`voice/new_lines.json`（`[[id, text], ...]`）と `voice/lines_order.json` に同じ内容を出力した。行ごとの個別修正は `voice/tts_fixes.json`（`*` は全行）。")
P("")
P("---")
P("")
P("## 5. 事実確認のメモ")
P("")
P("| 台本の主張 | 根拠 |")
P("|---|---|")
for a, b in [
 ("OAC を指定すると CloudFront が SigV4 で署名。バケットポリシーは Service＝cloudfront.amazonaws.com＋AWS:SourceArn。パブリックアクセスのブロックは有効のまま。SSE-KMS はキーポリシーも。OAI は SSE-KMS 非対応。静的ウェブサイトのエンドポイントは OAC で守れない", "勉強Bot のレッスン（事前学習）と問題 Q1・Q5 の解説（原文）。KB `topics/cloudfront-origin-protection.md`"),
 ("OAC は ALB 非対応。SG の送信元は com.amazonaws.global.cloudfront.origin-facing（AWS が自動更新）。ほかの人の CloudFront も同じ IP なので、カスタムヘッダーをリスナールールで確認。WAF・地理的制限は CloudFront を通る分にしか効かない", "レッスンと Q2 の解説（原文）。KB `topics/cloudfront.md`"),
 ("署名付き URL（ファイルごとに URL が変わる）／署名付き Cookie（URL が変わらない）。署名を確かめるのは CloudFront。Cookie のドメインは CloudFront のドメインと合わせる。Set-Cookie は CloudFront-Policy（または Expires）・Signature・Key-Pair-Id の3つ", "Q3 の解説（原文）、KB `topics/cloudfront-origin-protection.md`「署名付き URL と署名付き Cookie のインフラの流れ」（虫眼鏡 12/08 21:50）"),
 ("geo_restriction は whitelist／blacklist、追加料金なし。price_class は制限ではない。Route 53 の位置情報は名前解決だけ。ALB に届くのはエッジからの通信", "Q4 の解説（原文）"),
 ("OAI と OAC の違い（Principal、SigV4、SSE-KMS、2022年12月以降のリージョン、PUT/DELETE）", "KB `topics/cloudfront-origin-protection.md`「OAI と OAC の違い」（虫眼鏡 12/08 21:56）"),
 ("SSE-KMS で良くなること4つと注意点（S3 は 2023年1月以降は既定で SSE-S3、権限の層が増える、CloudTrail、ローテーション・無効化、クロスアカウント、KMS の料金・上限・バケットキー）", "KB `topics/s3-encryption.md`（虫眼鏡 12/09 00:05）"),
 ("CloudFront なし／ありの比較、4つの利点、エッジで止める良さ、費用感（AWS オリジン→CloudFront の転送は無料、常時無料枠は月 1TB・1000万リクエスト）", "KB `topics/cloudfront.md`「ALB の前段に CloudFront を置く理由」（虫眼鏡 12/09 00:18〜00:33）"),
 ("WAF の WCU 上限 1500 は Web ACL ごと（合計 3000、申請で最大 5000、超過分は追加料金）、CLOUDFRONT スコープは us-east-1、注意点3つ、2回通さない3つの工夫、リクエスト料金の目安は100万件あたり約0.6ドル", "同 `topics/cloudfront.md`（虫眼鏡 12/09 00:26・00:31）。**料金・上限の数字は KB の記述をそのまま使っており、AWS 公式での再確認はしていない**"),
 ("エッジロケーション・オリジンの説明", "KB `topics/cloudfront.md`「エッジロケーションとは」「オリジンとは」"),
]: P(f"| {a} | {b} |")
P("")
P("---")
P("")
P("## 6. 尺の内訳")
P("")
P("- 推定式（video01・video02 の実測から）: 1行 ≒ 0.1138秒 × 文字数（VOICEVOX 用）＋ 0.453秒。シーン長 ＝ lead ＋ tail ＋ 各行の合計 ＋ 行間 0.4秒 ×（行数−1）＋ 問題文シーンの追加ポーズ 2.5秒。カウントダウンは固定5秒、クレジットは固定10秒。")
P("")
P("| パート | 推定秒 | plan.md の目安 |")
P("|---|---:|---|")
for n, pf in PARTS:
    lo, hi = PLAN[n]; v = part(pf)
    P(f"| {n} | {v:.0f} | {lo}〜{hi} |")
P(f"| **合計** | **{TOTAL:.0f}（{int(TOTAL//60)}分{int(round(TOTAL%60))}秒）** | 1570〜1950（約26〜32分） |")
P("")
P("---")
P("")
P("## 7. 決定事項・判断が要るところ")
P("")
P("- 深掘りの厚さは Q2 が最大、次が Q5（plan.md どおり）。Q2 は plan の⑥つの段を7シーン（d1〜d7）に分けた。Q5 は4シーン。")
P("- 補強問題は入れない（5問すべて、深掘りが主役になる厚さがある。Q4 がいちばん薄いが、price_class の対比と B・D の切り分けで足りると判断）。")
P("- Q5 の図 #20 は、虫眼鏡が「呼び出し元を CloudFront にした版」を描き直し中。台本は「CloudFront に両方の権限がある場合／s3:GetObject だけの場合」と読むように書いてある。**できあがった図の見た目が違えば、q5d3-04 を直す**。")
P("- Q5 の陥りやすいポイント（q5c）は、勘太さんの誤答メモ（「S3につけるのは違和感」）を、画面にもナレーションにも直接は出さず、「違和感がある」という一般的な引っかかりとして言い換えた。")
P("- 事前学習の署名付き URL／Cookie の図（#5・#6）は使わず、レッスンの表を4行のカードで出す（Q3 で #10・#11 を使うので重複を避ける）。")
P("- 試作は作らない（勘太さん決定）。台本の OK のあと、そのまま本制作。")
P("")
P("---")
P("")
P("## 8. 図の使用一覧（plan.md の番号）")
P("")
P("| 図 | 使うシーン | 状態 |")
P("|---|---|---|")
use = {}
for sc in SCENES:
    for n, name in D.items():
        if name in sc["asset"]: use.setdefault(n, []).append(sc["id"])
for n in sorted(use): P(f"| {D[n]} | {'、'.join(use[n])} | {'既存そのまま' if '既存' in D[n] else ('新規・待ち' if '新規' in D[n] else '描き直し待ち')} |")
P("")
P("- 虫眼鏡に依頼中の10枚: 描き直し（ENI 追加）#2・#4・#10・#11・#18・#19、#1（VPC・サブネット・ALB の ENI）、#12（アプリを VPC のサブネットに、ENI）、#20（呼び出し元を CloudFront に）、新規 #22。")
P("")
P("<!--YOMI-SECTION-->")
open(f"{ROOT}/script.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump([[i, v] for (i, d, v) in ALL], open(f"{ROOT}/voice/new_lines.json", "w"), ensure_ascii=False, indent=0)
json.dump([["new", i] for (i, d, v) in ALL], open(f"{ROOT}/voice/lines_order.json", "w"), ensure_ascii=False)
meta = [{"id": s["id"], "title": s["title"], "chapter": s.get("chapter"), "answer_reveal": s["answer_reveal"], "fixed": s.get("fixed"), "chrome": s["chrome"],
         "est_start": round(start[s["id"]], 1), "est_dur": round(dd[s["id"]], 1), "lines": [i for (i, d, vo) in s["lines"]]} for s in SCENES]
json.dump({"title": TITLE, "total_est": TOTAL, "scenes": meta}, open(f"{ROOT}/voice/scenes_meta.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", round(TOTAL), mmss(TOTAL), "scenes", len(SCENES), "lines", len(ALL), "chars", chars)
for n, pf in PARTS: print(n, round(part(pf)), PLAN[n])
