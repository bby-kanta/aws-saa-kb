# -*- coding: utf-8 -*-
# video04 台本ジェネレータ。python3 gen_script.py → ../script.md, ../voice/new_lines.json, lines_order.json, scenes_meta.json
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common
from common import SCENES, D
import scenes_pre, scenes_q1, scenes_q5, scenes_q6, scenes_end   # この順で SCENES に積まれる
from questions import QS, EXPECT, DBID
ROOT = os.path.dirname(HERE)
os.makedirs(f"{ROOT}/voice", exist_ok=True)

TITLE = "CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問"

# ---------- 数字・IP・CIDR の読み（VOICEVOX 用）
_U = ["", "イチ", "ニ", "サン", "ヨン", "ゴ", "ロク", "ナナ", "ハチ", "キュウ"]
def num_kana(n):
    n = int(n)
    if n == 0: return "ゼロ"
    out = ""
    h, r = divmod(n, 100); t, u = divmod(r, 10)
    if h: out += {1: "ヒャク", 3: "サンビャク", 6: "ロッピャク", 8: "ハッピャク"}.get(h, _U[h] + "ヒャク")
    if t: out += ("" if t == 1 else _U[t]) + "ジュウ"
    if u: out += _U[u]
    return out
def ip_kana(m):
    ip, pre = m.group(1), m.group(2)
    s = "テン".join(num_kana(x) for x in ip.split("."))
    return s + ("、スラッシュ" + num_kana(pre) if pre is not None else "")
_ipre = re.compile(r"(?<![0-9.])(\d{1,3}(?:\.\d{1,3})+)(?:/(\d{1,2}))?(?![0-9])")

# ---------- 読み置換（長い順・一括）。(読み, メモ) メモに「要確認」を含むものは耳で確認していない
R = {
 "::/0": ("コロンコロン、スラッシュ、ゼロ", "「コロンコロン」。要確認"),
 "ssmmessages": ("エスエスエム、メッセージズ", "要確認"), "ec2messages": ("イーシーツー、メッセージズ", "要確認"),
 "AWS Systems Manager": ("エーダブリューエス、システムズマネージャー", "要確認"), "Systems Manager": ("システムズマネージャー", "要確認"),
 "Site-to-Site VPN": ("サイトツーサイト、ブイピーエヌ", "要確認"), "Client VPN": ("クライアント、ブイピーエヌ", "要確認"),
 "Direct Connect": ("ダイレクトコネクト", "要確認"), "Transit Gateway": ("トランジットゲートウェイ", "要確認"),
 "Elastic IP": ("エラスティックアイピー", "要確認"), "Route 53": ("ルートフィフティースリー", "要確認"),
 "DynamoDB": ("ダイナモディービー", "要確認"), "Lambda": ("ラムダ", "要確認"), "Okta": ("オクタ", ""),
 "IPv4": ("アイピーブイフォー", "要確認"), "IPv6": ("アイピーブイシックス", "要確認"),
 "VPC": ("ブイピーシー", "ユーザー辞書に登録済み（accent 3）。要確認"), "VPN": ("ブイピーエヌ", "要確認"),
 "CIDR": ("サイダー", "「サイダー」と読ませる（普段の言い方に合わせる）。要確認"), "ENI": ("イーエヌアイ", ""),
 "IGW": ("アイジーダブリュー", "要確認"), "NAT": ("ナット", "「ナット」。要確認"), "NLB": ("エヌエルビー", ""), "ALB": ("エーエルビー", ""),
 "RDS": ("アールディーエス", ""), "EFS": ("イーエフエス", ""), "EC2": ("イーシーツー", ""), "ECR": ("イーシーアール", ""), "S3": ("エススリー", ""),
 "SSM": ("エスエスエム", ""), "IPAM": ("アイパム", "「アイパム」。要確認"), "ACL": ("エーシーエル", ""), "DNS": ("ディーエヌエス", ""),
 "SG": ("エスジー", ""), "AZ": ("エーゼット", "要確認"), "AWS": ("エーダブリューエス", ""), "IP": ("アイピー", ""), "DB": ("ディービー", ""),
 "PC": ("ピーシー", ""), "OK": ("オーケー", ""), "NG": ("エヌジー", ""), "SaaS": ("サース", "要確認"),
 "dev": ("開発", "字幕は dev のまま、ナレーションは「開発」"), "1a": ("ワンエー", "要確認"), "1c": ("ワンシイ", "要確認"),
 "true": ("有効", "字幕は true のまま"), "Amazon": ("アマゾン", ""), "ssm": ("エスエスエム", ""),
}
OPT = {"A": "エー", "B": "ビー", "C": "シイ", "D": "ディー"}
_keys = sorted(R, key=lambda k: -len(k))
_re = re.compile("|".join(re.escape(k) for k in _keys))
_opt = re.compile(r"(?<![A-Za-z0-9:./_-])([A-D])(?![A-Za-z0-9:._-])")
shown = set(); ipshown = []
def to_voice(d):
    def rep(m):
        shown.add(m.group(0)); return R[m.group(0)][0]
    v = _re.sub(rep, d)
    def ipf(m):
        ipshown.append(m.group(0))
        return ip_kana(m)
    v = _ipre.sub(ipf, v)
    return _opt.sub(lambda m: OPT[m.group(1)], v)
fixes = json.load(open(f"{ROOT}/voice/tts_fixes.json")) if os.path.exists(f"{ROOT}/voice/tts_fixes.json") else {}
def voice_of(i, d, vo):
    v = to_voice(d) if vo is None else to_voice(vo)
    for a, b in fixes.get("*", []) + fixes.get(i, []): v = v.replace(a, b)
    return v

ALL = []
for sc in SCENES:
    for (i, d, vo) in sc["lines"]:
        ALL.append((i, d, voice_of(i, d, vo)))
left = [(i, re.findall(r"[A-Za-z][A-Za-z0-9:/\-\.]*", v)) for i, d, v in ALL if re.search(r"[A-Za-z]", v)]
assert not left, left
assert len({i for i, _, _ in ALL}) == len(ALL), "dup id"
assert len({s["id"] for s in SCENES}) == len(SCENES), "dup scene id"

# ---------- セット番号・個人名の禁止チェック（タイトル・ナレーション・画面）
BAN = re.compile(r"セット\s*[0-9０-９]|[0-9０-９]\s*セット|[Ss]et\s*[0-9]|set\d|勘太|久保寺|てつや|虫眼鏡")
bad = []
for sc in SCENES:
    for t in [sc["title"], sc.get("chapter") or ""]:
        if BAN.search(t): bad.append((sc["id"], t[:40]))
    for (i, d, vo) in sc["lines"]:
        if BAN.search(d) or (vo and BAN.search(vo)): bad.append((i, d[:40]))
assert not bad and not BAN.search(TITLE), bad
badscr = [(sc["id"], s[:40]) for sc in SCENES for s in sc["screen"] if BAN.search(s)]
assert not badscr, badscr

# ---------- 問題の原文（DB 由来はそのまま）と正解の整合
assert {n: QS[n][2] for n in QS} == EXPECT, {n: QS[n][2] for n in QS}
for sc in SCENES:
    m = re.match(r"q(\d\d)b$", sc["id"])
    if m: assert sc["title"].endswith(EXPECT[int(m.group(1))]), sc["id"]
    if sc.get("q"): assert sc["id"] == "q%02da" % sc["q"], sc["id"]

# ---------- 尺
DURF = f"{ROOT}/voice/dur_all.json"
DUR = json.load(open(DURF)) if os.path.exists(DURF) else {}
def est_line(v, i=None):
    if i in DUR: return DUR[i]          # VOICEVOX audio_query の mora 長（speedScale 1.32）。video03 の実測と ±1％で一致
    return 0.1138 * len(v) + 0.453
def dur(sc):
    if "fixed" in sc: return sc["fixed"]
    ls = [est_line(voice_of(i, d, vo), i) for (i, d, vo) in sc["lines"]]
    return sc["lead"] + sc["tail"] + sum(ls) + 0.4 * (len(ls) - 1) + sc.get("extra", 0)
t = 0.0; start = {}; dd = {}
for sc in SCENES:
    start[sc["id"]] = t; dd[sc["id"]] = dur(sc); t += dd[sc["id"]]
TOTAL = t
def mmss(x): x = int(round(x)); return f"{x//60}:{x%60:02d}"
def part(prefixes): return sum(dd[s["id"]] for s in SCENES if any(s["id"].startswith(p) for p in prefixes))
PARTS = [("タイトル", ["ttl"]), ("事前学習", ["p0"]), ("橋渡し", ["brg"])] + [(f"Q{n}", ["q%02d" % n]) for n in range(1, 12)] + [("まとめ", ["sum"]), ("クレジット", ["crd"])]
PLAN = {"タイトル": (10, 10), "事前学習": (300, 450), "橋渡し": (8, 10), "Q1": (140, 200), "Q2": (190, 260), "Q3": (200, 260), "Q4": (230, 300), "Q5": (330, 480),
        "Q6": (170, 220), "Q7": (150, 200), "Q8": (160, 200), "Q9": (150, 200), "Q10": (150, 200), "Q11": (170, 220), "まとめ": (70, 100), "クレジット": (8, 12)}
chars = sum(len(v) for _, _, v in ALL)
nq = len([s for s in SCENES if re.match(r"q\d\db$", s["id"])])
BT = chr(96)
def c(x): return BT + x + BT

L = []; P = L.append
P("# 台本 v1：AWS解説動画 第4弾（VPCネットワーク基礎・特別回、全11問＋事前学習）")
P("")
P(f"- タイトル（承認済み）: **{TITLE}**（企画 OK は 2026-12-13 1:42。企画の「9問」を「11問」に更新）")
P(f"- 段階: 台本（読み方まで）。音声合成・レンダリング・図の組み込みはしない。構成は {c('plan.md')}、決定事項は {c('build-notes.md')} が優先")
P(f"- 想定尺: **約{int(TOTAL//60)}分{int(round(TOTAL%60))}秒（{TOTAL:.0f}秒）**。すべて文字数からの推定（§6。誤差 ±10％程度）。シーン {len(SCENES)} 個（ナレーションあり {len([s for s in SCENES if s['lines']])}）、ナレーション {len(ALL)} 行・VOICEVOX 用 約{chars}字。企画の目安は約36〜42分（伸びても可）")
P(f"- 画面: 1920×1080、背景 {c('#F5F7FA')}（video02・video03 と同じ）。構成図は VPC → サブネット → ENI を必ず描く（虫眼鏡が作成済み。§8）。CIDR の数直線の図4枚（D2・D9・D10・D11）は虫眼鏡が作成済みの概念図（VPC・サブネット・ENI は描かない概念図）。概念カード・表カード・コードカードは対象外")
P(f"- 語り: 第三者（一人称にしない）。です・ます調。比喩は使わない。VOICEVOX ずんだもん（speaker 3）、話速 約1.32、クレジット {c('VOICEVOX:ずんだもん')}")
P("- **CIDR の説明と重複の例は /8・/16・/24 だけ**（勘太さん決定）。順番は「IP は 0〜255 の数字4つ」→「/ の数字は前から何個目までを固定するか」→「中に入るのは OK、区別すべき2つがかぶるのが NG」。例外は Q6 の /22（勉強DB の問題の選択肢のため）だけで、「3つ目の数字の途中まで固定」と短く説明する")
P("- **セット番号は、タイトル・ナレーション・画面・概要欄のどこにも出さない**（今回は「セット単位」ではない特別回）。個人名（勘太さん・てつや・虫眼鏡）も、ナレーションと画面には出さない。生成時に機械的に確認済み")
P("- 問題文・選択肢・正解: Q1〜Q5 はオリジナル（企画で OK 済み。数値は /8・/16・/24 に合わせた）。Q6〜Q11 は勉強DB（" + c("/home/box/study/aws-saa.db") + "）の問題文・選択肢を**一字一句そのまま**画面に出す（生成時に DB から読み込み）。DB の問題ID: " + "、".join(f"Q{n}＝q{i}" for n, i in DBID.items()) + "。正解は " + "、".join(f"Q{n} {EXPECT[n]}" for n in sorted(EXPECT)) + "。ナレーションは話し言葉に直したもので、原文のコピーではない（選択肢の意味は変えていない）")
P("- 事前学習: 勉強Bot（てつや）の特別レッスン「VPC ネットワーク基礎」（" + c("/home/box/study/special/vpc-basics-lesson.md") + "、KB の " + c("topics/vpc-basics.md") + " コミット bed7ed8）の 1〜5 節に沿う。Terraform のコード例と確認問題（Q1〜Q3）は動画では省略。**レッスンの数値のうち /17・/25・/20・/26・/28 などの表は /8・/16・/24 の方針に合わせて外した**（食い違いの一覧は §7）")
P("- 深掘り: Q1〜Q5＝虫眼鏡の12/13の説明と深掘りまとめ（/workspace/handoff/video04-network-deepdive.md）、公式ドキュメント。Q6・Q7＝12/10 の深掘りと KB " + c("topics/client-vpn.md") + "。Q8〜Q11＝KB のトピック（nat-gateway・egress-only-igw・vpc-endpoints）と公式ドキュメント")
P("")
P("---")
P("")
P("## 1. 読み方表")
P("")
P("ナレーション用テキストを作るときの置換規則（" + c("script_gen/gen_script.py") + " の辞書と同じ）。**「要確認」は、ずんだもんの読みを耳で確かめていない語**。" + c("audio_query") + " のカナ（アクセント句）で確かめた語は、§9 に分けて書いた。")
P("")
P("| 画面・台本での表記 | VOICEVOX用の読み | メモ |")
P("|---|---|---|")
for k in sorted(shown):
    P(f"| {k} | {R[k][0]} | {R[k][1]} |")
P("| 選択肢の A / B / C / D | エー / ビー / シイ / ディー | 「シイ」は video01 から続く方針。要確認 |")
P("")
P("### 1-2. IP アドレス・CIDR の読み（自動変換）")
P("")
P("- 規則: 数字ごとに日本語の数詞、ドットは「テン」、0 は「ゼロ」、スラッシュは「、スラッシュ」で切って続けて読む。例: " + c("10.0.0.0/16") + " → 「ジュウテンゼロテンゼロテンゼロ、スラッシュジュウロク」、" + c("192.168.0.0/16") + " → 「ヒャクキュウジュウニテンヒャクロクジュウハチテンゼロテンゼロ、スラッシュジュウロク」、" + c("0.0.0.0/0") + " → 「ゼロテンゼロテンゼロテンゼロ、スラッシュゼロ」。**kana では確認、耳では未確認**（「ジュウテン」が「十点」のように聞こえないか、など）")
P("- 使った表記: " + "、".join(sorted(set(ipshown), key=lambda x: (len(x), x))))
P("")
P("### 1-3. 数字の読み（VOICEVOX にそのまま渡す。耳の確認対象）")
P("")
P("| 表記 | 備考 |")
P("|---|---|")
for a, b in [("1問目〜11問目", "「イチモンメ」〜「ジュウイチモンメ」。kana で確認（§9）。「8問目」が「ハチ／ハッ」のどちらで読まれるかは要確認"), ("251 / 256 / 254 / 252 / 300人", "「ニヒャクゴジュウイチ」など。kana で確認"), ("6万5536個 / 約1677万個 / 1024個", "kana で確認（§9）"), ("スラッシュ8 / 16 / 24 / 22", "「スラッシュハチ」「…ジュウロク」「…ニジュウヨン」「…ニジュウニ」。kana で確認"), ("5秒", "「ごびょう」")]:
    P(f"| {a} | {b} |")
P("")
P("### 1-4. 画面と読みがずれる箇所（行ごとの上書き）")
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
P(c("answer_reveal") + " ✔ のシーン（" + "・".join("q%02db" % n for n in range(1, 12)) + "）の頭で、Regu「START!!」（約16秒）を切らずに全部流し、終わったら通常 BGM に戻す。最初の字幕は「正解は、◯です。」で、BGM のきっかけと合わせる。")
P("")
P("---")
P("")
P("## 3. ナレーション全文と画面")
P("")
P("各行は " + c("voice/new_lines.json") + " に対応する。「秒目安」は推定（" + c("0.1138秒×文字数＋0.45秒") + "。§6）。カウントダウン（" + c("*t") + "）とクレジットはナレーションなし。")
P("")
P("ID の規則: " + c("ttl") + " タイトル、" + c("p01") + "〜" + c("p08") + " 事前学習、" + c("brg") + " 橋渡し、" + c("q01") + "〜" + c("q11") + " 各問（a=問題文、t=カウントダウン、b=正解、c=陥りやすいポイント、d1〜=深掘り）、" + c("sum") + " まとめ、" + c("crd") + " クレジット。")
P("")
for sc in SCENES:
    P(f"### {sc['id'].upper()} {sc['title']}（推定 {dd[sc['id']]:.0f}秒）")
    P("")
    P(f"- {sc['asset']}")
    if sc["answer_reveal"]: P("- " + c("answer_reveal: true") + "（正解の BGM「START!!」）")
    P("- 画面:")
    for s in sc["screen"]: P(f"  - {s}")
    if sc.get("q"):
        stem, opts, ans = QS[sc["q"]]
        P(f"  - **問題文（{'勉強DB の原文そのまま' if sc['q'] in DBID else 'オリジナル'}。画面に全文を出す）**: {stem}")
        for k, tx in opts: P(f"    - **{k}.** {tx}")
        P(f"    - 正解: {ans}")
    if sc["lines"]:
        P("")
        P("| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |")
        P("|---|---:|---|---|")
        for (i, d, vo) in sc["lines"]:
            v = voice_of(i, d, vo)
            P(f"| {i} | {est_line(v, i):.1f} | {d} | {v} |")
    P("")
P("---")
P("")
P("## 4. VOICEVOX に渡すテキスト（行ごと）")
P("")
P(c("voice/new_lines.json") + "（" + c("[[id, text], ...]") + "）と " + c("voice/lines_order.json") + " に同じ内容を出力した。行ごとの個別修正は " + c("voice/tts_fixes.json") + "（" + c("*") + " は全行）。")
P("")
P("---")
P("")
P("## 5. 事実確認のメモ")
P("")
P("| 台本の主張 | 根拠 |")
P("|---|---|")
for a, b in [
 ("サブネットの大きさは /28〜/16。先頭4つと末尾1つの計5つが予約（.0 ネットワーク、.1 VPC ルーター、.2 DNS〔VPC の CIDR の先頭 +2〕、.3 将来用、末尾）。/24 は 256−5＝251。VPC の CIDR も /28〜/16", "公式 subnet-sizing / vpc-cidr-blocks、勉強Bot のレッスン（1-3 節）。台本では /28 の数値は出さず「/16 より大きい範囲は使えない」と言う"),
 ("サブネットは 1 つの AZ に収まる、同じ VPC のサブネットは重ならない、VPC の範囲の中", "公式 configure-subnets / subnet-sizing、レッスン 2 節"),
 ("ENI を持つもの：EC2、RDS、ALB/NLB、NAT ゲートウェイ、VPC 内の Lambda、インターフェイス型エンドポイント、Client VPN、EFS のマウントターゲット。ゲートウェイ型は ENI なし", "公式（RDS は USER_VPC、EFS は efs-networking、Client VPN は what-is、他は sources.md の B）、レッスン 3 節"),
 ("サブネットは同時に1つのルートテーブル、共有できる、明示しなければメイン。いちばん細かい範囲のルートが優先。local ルート", "公式 subnet-route-tables / route-tables-priority、レッスン 4 節"),
 ("VPC ピアリングは一致・重複する CIDR の VPC 同士では作れない（複数 CIDR のうち1つでも重なれば不可）。Transit Gateway は同一・重複する CIDR の VPC 間のルーティングに対応しない", "公式 vpc-peering-basics / tgw-vpc-attachments"),
 ("VPC と本社（VPN／Direct Connect）の重複：公式は「重ならない CIDR を使うことを推奨」。re:Post の公式トラブルシューティングは「本社のサブネットが VPC の CIDR と重なると、経路の衝突が起きることがある」と書く。重なったときに何が起きるかの細かい明文はないので、台本は「VPC 内宛ては local が優先され本社の同じ範囲には届かない」「公式が勧める」と言い、「作れない」とは言わない", "公式 vpn-connection-requirements / route-tables-priority、re:Post vpn-subnets-not-reaching-aws-resources"),
 ("Client VPN：クライアント CIDR は VPC・手で追加するルートと重ならない、/22 と同じか大きく /12 まで、作成後に変更できない。関連付けたサブネットに Client VPN の ENI が作られる。複数サブネットを関連付けるときは別々の AZ（2つ以上を推奨）", "公式 cvpn-getting-started / what-is / cvpn-working-target"),
 ("NAT ゲートウェイはパブリックサブネットに置き ENI と Elastic IP を持つ。AZ ごとに置き、同じ AZ のルートテーブルから向ける", "公式 nat-gateway-basics、DB q92（解説欄は空）、KB topics/nat-gateway.md"),
 ("送信専用 IGW は IPv6 専用、外から始まる接続を拒否、ステートフル、セキュリティグループは付けられない（サブネットのネットワーク ACL で制御）、追加料金なし。IPv6 アドレスはグローバルに一意で、初期状態で公開", "公式 egress-only-internet-gateway、DB q83 の解説"),
 ("ゲートウェイ型は S3 と DynamoDB、追加料金なし、ルートテーブルにプレフィックスリスト宛ての行。インターフェイス型はサブネットごとに ENI、時間とデータ処理の料金、private DNS には VPC の DNS ホスト名と DNS 解決が必要", "公式 gateway-endpoints / vpce-interface、DB q65・q106、KB topics/vpc-endpoints.md"),
 ("VPC エンドポイントと Client VPN のエンドポイントは別物（共通点はサブネットに ENI ができること）", "虫眼鏡の説明（12/13 0:50）、深掘りまとめ §1"),
 ("/8 は約1677万個（256³）、/16 は6万5536個（256²）、/24 は256個", "算術。図 D2（虫眼鏡）と同じ"),
]: P(f"| {a} | {b} |")
P("")
P("---")
P("")
P("## 6. 尺の内訳")
P("")
P("- 推定式: 1行の長さは、VOICEVOX の audio_query（speedScale 1.32）の mora 長の合計（voice/dur_all.json。音声は合成していない）。video03 で同じ方法の推定が、実測 1942 秒に対して 1936 秒だった。dur_all.json がないときは 1行 ≒ 0.1138秒 × 文字数＋0.453秒。シーン長 ＝ lead ＋ tail ＋ 各行の合計 ＋ 行間 0.4秒 ×（行数−1）＋ 問題文シーンの追加ポーズ 2.5秒。カウントダウンは固定5秒、クレジットは固定10秒。")
P("")
P("| パート | 推定秒 | 目安 |")
P("|---|---:|---|")
for n, pf in PARTS:
    lo, hi = PLAN[n]; v = part(pf)
    P(f"| {n} | {v:.0f} | {lo}〜{hi} |")
P(f"| **合計** | **{TOTAL:.0f}（{int(TOTAL//60)}分{int(round(TOTAL%60))}秒）** | 企画の目安 約2,150〜2,500（約36〜42分。伸びても可） |")
P("")
P("---")
P("")
P("## 7. 決定事項・判断が要るところ")
P("")
P("- 企画の決定: 11問、並びは Q1〜Q5 オリジナル → Q6・Q7 Client VPN（q133・q134 を隣に）→ Q8 NAT（q92）→ Q9 送信専用 IGW（q83、NAT との対）→ Q10 S3 ゲートウェイ型（q65）→ Q11 インターフェイス型（q106）。試作は省く。補強問題は不要（全問に深掘りの厚みがある）。")
P("- 事前学習は、てつやの特別レッスンの 1〜5 節。節の並びは「地図 → CIDR → 予約5個 → サブネット → ENI → ルートテーブル → 重複（予告）」。コード例・確認問題は省略。")
P("- **レッスンとの食い違い（/8・/16・/24 の方針で外した）**: ①1-2 節の /20・/26・/28 の個数の表、「プレフィックス長が1大きいと半分」（/17・/23 を使うため）②1-3 節の /26・/28 の使える数（59・11）③サブネットの大きさ /28〜/16 は「/16 より大きい範囲は使えない」とだけ言う ④5-2 節の表の /25・/17・/22 の例（/22 は Q6 の問題の選択肢のためそこだけ使う）。重複の例は、レッスンの表の考え方（OK／NG の対）を /8・/16・/24 の組に置き換えた。レッスンの数値に誤りはなく、方針に合わせて省いたもの。")
P("- Q5 の NG 例のうち、サブネット同士の入れ子（10.0.○.○ と 10.0.10.○）と同じサブネットの二重作成は、虫眼鏡の図 D2・D9〜D11 に描かれていないので、図 D21 を新規で頼む。")
P("- Q6 だけ /22 を使う（問題の原文）。「3つ目の数字の途中まで固定、0〜3 の4つ分、1024個」と短く説明し、覚えなくてよいと言う。")
P("- Q7 の選択肢 C（Transit Gateway）：公式の Client VPN 管理者ガイド「Transit Gateway integration with Client VPN」に、Client VPN エンドポイントを Transit Gateway に直接つなぐ方法がある。以前の台本の「直接つなげるものではない」は誤りだったので、q07c-02 を「この問題のエンドポイントは VPC のサブネットに関連付けている。その場合の入口は関連付けたサブネットの ENI」という言い方に直した（正解 D は変わらない）。")
P("- Client VPN の関連付けサブネットの条件は、公式（cvpn-working-target）で「/27 以上、空き IP アドレス 20 個以上を常に確保」。虫眼鏡の「空き 8 個」は公式では見つからなかった。台本は数字を出していないので変更なし。")
P("- 「PrivateLink は CIDR が重なっていても使える」は公式で確認できなかったので、台本に入れていない。")
P("- Q5 の IPAM と NAT による変換は公式で確認した。IPAM は「重なる IP 範囲がないようにする」ための割り当て（IPAM ユーザーガイド）。重なるネットワーク同士の通信は、プライベート NAT ゲートウェイで別の範囲に変換できる（VPC ユーザーガイド nat-gateway-scenarios、ホワイトペーパー）。q05d7-04 を「プライベート NAT ゲートウェイなどで、別の範囲に変換する構成が使えます」に直した。")
P("- チェックスクリプト R6 は、5 問より多くても通るように直した（2026-12-13、勘太さん OK）。")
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
for n in sorted(use):
    nm = D[n]; st = "完成（虫眼鏡）" if "完成" in nm else ("カード（図の依頼なし）" if "カード" in nm else "完成（虫眼鏡）")
    P(f"| {nm.split('（')[0]} | {'、'.join(use[n])} | {st} |")
P("")
P("<!--YOMI-SECTION-->")
open(f"{ROOT}/script.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump([[i, v] for (i, d, v) in ALL], open(f"{ROOT}/voice/new_lines.json", "w"), ensure_ascii=False, indent=0)
json.dump([["new", i] for (i, d, v) in ALL], open(f"{ROOT}/voice/lines_order.json", "w"), ensure_ascii=False)
meta = [{"id": s["id"], "title": s["title"], "chapter": s.get("chapter"), "answer_reveal": s["answer_reveal"], "fixed": s.get("fixed"), "chrome": s["chrome"],
         "est_start": round(start[s["id"]], 1), "est_dur": round(dd[s["id"]], 1), "lines": [i for (i, d, vo) in s["lines"]]} for s in SCENES]
json.dump({"title": TITLE, "total_est": TOTAL, "scenes": meta}, open(f"{ROOT}/voice/scenes_meta.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", round(TOTAL), mmss(TOTAL), "scenes", len(SCENES), "lines", len(ALL), "chars", chars, "questions", nq)
for n, pf in PARTS: print(n, round(part(pf)), PLAN[n])
