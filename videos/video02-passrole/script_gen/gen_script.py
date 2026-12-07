# -*- coding: utf-8 -*-
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from scenes_data import SCENES
ROOT = "/workspace/hyperframes-aws/video02"

# ---------- 読み置換（長い順・一括置換）
R = {
 "iam:PassedToService": "アイアム、パストトゥーサービス",
 "iam:PassRole": "アイアム、パスロール", "PassRole": "パスロール",
 "sts:AssumeRole": "エスティーエス、アシュームロール", "AssumeRole": "アシュームロール",
 "sts:ExternalId": "エスティーエス、エクスターナルアイディー", "ExternalId": "エクスターナルアイディー",
 "aws:MultiFactorAuthPresent": "エーダブリューエス、マルチファクターオースプレゼント",
 "aws:PrincipalTag": "エーダブリューエス、プリンシパルタグ", "aws:ResourceTag": "エーダブリューエス、リソースタグ",
 "aws:RequestTag": "エーダブリューエス、リクエストタグ", "aws:SourceIp": "エーダブリューエス、ソースアイピー",
 "aws:RequestedRegion": "エーダブリューエス、リクエステッドリージョン", "aws:PrincipalOrgID": "エーダブリューエス、プリンシパルオーグアイディー",
 "ec2:RunInstances": "イーシーツー、ランインスタンシズ", "ec2:TerminateInstances": "イーシーツー、ターミネートインスタンシズ",
 "ec2.amazonaws.com": "イーシーツー、ドット、アマゾンエーダブリューエス、ドット、コム",
 "lambda.amazonaws.com": "ラムダ、ドット、アマゾンエーダブリューエス、ドット、コム",
 "terraform apply": "テラフォーム、アプライ", "Terraform": "テラフォーム",
 "AdministratorAccess": "アドミニストレーターアクセス", "PowerUserAccess": "パワーユーザーアクセス",
 "AmazonEC2FullAccess": "アマゾン、イーシーツー、フルアクセス",
 "IAM Identity Center": "アイアム、アイデンティティセンター",
 "RunInstances": "ランインスタンシズ", "BoolIfExists": "ブールイフエグジスツ", "StringEquals": "ストリングイコールズ",
 "AppRole": "アップロール", "AdminRole": "アドミンロール", "app-": "アップハイフン",
 "Step Functions": "ステップファンクションズ", "EventBridge Pipes": "イベントブリッジパイプス", "EventBridge": "イベントブリッジ",
 "CloudTrail": "クラウドトレイル", "CloudWatch": "クラウドウォッチ", "CodeBuild": "コードビルド", "Glue": "グルー",
 "Principal": "プリンシパル", "Condition": "コンディション", "Effect": "エフェクト", "Action": "アクション", "Resource": "リソース",
 "Allow": "アロー", "Deny": "ディナイ", "Bool": "ブール", "ABAC": "アバック", "IMDS": "アイエムディーエス", "IdP": "アイディーピー",
 "Okta": "オクタ", "SaaS": "サース", "SCP": "エスシーピー", "STS": "エスティーエス", "VPC": "ブイピーシー", "ENI": "イーエヌアイ",
 "EC2": "イーシーツー", "ECS": "イーシーエス", "S3": "エススリー", "MFA": "エムエフエー", "ARN": "アーン", "IAM": "アイアム",
 "CI": "シーアイ", "IP": "アイピー", "ID": "アイディー", "API": "エーピーアイ",
 "iam:CreateRole": "アイアム、クリエイトロール", "iam:AttachRolePolicy": "アイアム、アタッチロールポリシー", "AccessDenied": "アクセスデナイド", "AWS": "エーダブリューエス", "dev": "デブ",
 "true": "トゥルー", "false": "フォールス", "project": "プロジェクト", "Lambda": "ラムダ",
}
OPT = {"A": "エー", "B": "ビー", "C": "シイ", "D": "ディー"}
_keys = sorted(R, key=lambda k: -len(k))
_re = re.compile("|".join(re.escape(k) for k in _keys))
_opt = re.compile(r"(?<![A-Za-z0-9:./_-])([A-D])(?![A-Za-z0-9:._-])")
def to_voice(d, lid=None):
    v = _re.sub(lambda m: R[m.group(0)], d)
    v = _opt.sub(lambda m: OPT[m.group(1)], v)
    # アルファベットが続けて残っていないか（「Lambda」の語など上の辞書で処理）
    return v
fixes = json.load(open(f"{ROOT}/voice/tts_fixes.json"))
def voice_of(i, d, vo):
    v = to_voice(d) if vo is None else vo
    for a, b in fixes.get(i, []): v = v.replace(a, b)
    return v

ALL = []
for sc in SCENES:
    for (i, d, vo) in sc["lines"]:
        ALL.append((i, d, voice_of(i, d, vo)))
left = [(i, re.findall(r"[A-Za-z][A-Za-z0-9:/\-\.]*", v)) for i, d, v in ALL if re.search(r"[A-Za-z]", v)]
assert not left, left
assert len({i for i, _, _ in ALL}) == len(ALL), "dup id"

# ---------- 禁止チェック（セット番号）
BAN = re.compile(r"セット\s*[0-9０-９]|[0-9０-９]\s*セット|[Ss]et\s*[0-9]")
TITLE = "サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所"
bad = []
for sc in SCENES:
    for t in [sc["title"], sc.get("chapter") or "", sc["asset"]] + sc["screen"]:
        if BAN.search(t): bad.append((sc["id"], t[:40]))
    for (i, d, vo) in sc["lines"]:
        if BAN.search(d): bad.append((i, d[:40]))
assert not bad, bad
assert not BAN.search(TITLE)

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
def lo(sid): return sum(dd[s["id"]] for s in SCENES if s["id"].startswith(sid))

L = []; P = L.append
nlines = len(ALL); nsc = len(SCENES)
nnarr = len([s for s in SCENES if s["lines"]])
chars = sum(len(v) for _, _, v in ALL)

P("# 台本 v1：AWS解説動画 第2弾（PassRole を主題に、全5問＋事前学習）")
P("")
P(f"- タイトル（承認済み）: **{TITLE}**")
P("- 段階: 台本（Stage 2。音声合成・レンダリング・図の描き直しはしない）。構成は `plan.md`（承認済み）に準拠")
P(f"- 想定尺: **約{int(TOTAL//60)}分{int(round(TOTAL%60))}秒（{TOTAL:.0f}秒）**。すべて文字数からの推定（§6 に根拠。誤差 ±10％程度）。シーン {nsc} 個（ナレーションあり {nnarr}、カウントダウン・クレジット等のナレーションなし {nsc-nnarr}）、ナレーション {nlines} 行・VOICEVOX 用 約{chars}字")
P("- 画面: 1920×1080、背景 `#F5F7FA`。構成図には **必ず VPC 枠 → サブネット枠 → EC2 ＋ ENI** を描く（ゲートウェイ型エンドポイントは ENI なし・ルートテーブルへの関連付け、インターフェイス型だけ ENI あり。概念カード・コードカードは除外）")
P("- 語り: 第三者（一人称にしない）。です・ます調。比喩は使わない。VOICEVOX ずんだもん、話速 約1.32、クレジット `VOICEVOX:ずんだもん`")
P("- **セット番号は、タイトル・ナレーション・画面・概要欄のどこにも出さない**（勘太さんの管理用の概念）。台本の生成時に、番号付きの「セット」表記が無いことを機械的に確認済み。「許可セット」（IAM Identity Center の用語）は番号がないので使ってよい")
P("- 問題文: 勉強Bot の原文（`voice/questions.json`。DB の question_id 11・29・30・31・32）を、画面にそのまま出す。ナレーションは話し言葉に直したもので、原文のコピーではない（video01 と同じ）")
P("- 事前学習: 勉強Bot のレッスン（`/home/box/study/narration/set08_passrole_lesson.md`）に忠実。「このセットの5問」などの表現は「この動画の5問」に言い換えた。冒頭の「はじめに」は動画用に3行へ短縮")
P("- 深掘り（Q2 ほか）: 図Bot ・勉強Bot の 2026/12/07 の会話に基づく（`notes-passrole.md`）。Q4 の図は図Bot が描いた `/workspace/diagrams/externalid-without.png` と `externalid-with.png`（なし → あり の順）")
P("")
P("制作時は、画面表示・テロップは英字のままにする。VOICEVOX に渡すのは「VOICEVOX用」列だけ。")
P("")
P("---")
P("")
P("## 1. 読み方表")
P("")
P("ナレーション用テキストを作るときの置換規則（`script_gen/gen_script.py` の辞書と同じ）。**「要確認」は、ずんだもんの読みを耳で確かめていない語**。§8 に一覧。")
P("")
P("| 画面・台本での表記 | VOICEVOX用の読み | メモ |")
P("|---|---|---|")
UNSURE = {
 "sts:AssumeRole": "「アシューム」か「アサーム」か。要確認", "AssumeRole": "同上。要確認",
 "iam:PassRole": "「パスロール」の区切り・アクセント。要確認", "PassRole": "同上。要確認",
 "iam:PassedToService": "長い。「パストトゥーサービス」の切れ目。要確認",
 "aws:MultiFactorAuthPresent": "非常に長い。「マルチファクターオースプレゼント」。要確認",
 "sts:ExternalId": "要確認", "ExternalId": "要確認（「エクスターナル」の語頭）",
 "AppRole": "「アップロール」が upload に聞こえないか。要確認", "AdminRole": "要確認", "app-": "「アップハイフン」。要確認",
 "ABAC": "「アバック」。要確認", "IMDS": "要確認", "IdP": "「アイディーピー」。要確認", "Okta": "「オクタ」。要確認",
 "Terraform": "「テラフォーム」。要確認", "terraform apply": "要確認",
 "AdministratorAccess": "要確認", "PowerUserAccess": "要確認", "AmazonEC2FullAccess": "要確認",
 "BoolIfExists": "要確認", "StringEquals": "要確認", "Bool": "「ブール」。要確認", "SaaS": "「サース」。要確認",
 "ec2.amazonaws.com": "ドットの間が長くならないか。要確認", "lambda.amazonaws.com": "同上。要確認",
 "aws:PrincipalTag": "要確認", "aws:ResourceTag": "要確認", "aws:RequestTag": "要確認",
 "aws:SourceIp": "要確認", "aws:RequestedRegion": "要確認", "aws:PrincipalOrgID": "要確認",
 "ec2:RunInstances": "要確認", "RunInstances": "要確認", "ec2:TerminateInstances": "要確認",
 "true": "「トゥルー」。要確認", "false": "「フォールス」。要確認", "Principal": "要確認",
 "Step Functions": "要確認", "EventBridge Pipes": "要確認", "Glue": "「グルー」。要確認",
 "iam:CreateRole": "要確認", "iam:AttachRolePolicy": "要確認", "AccessDenied": "「アクセスデナイド」。要確認", "dev": "「デブ」（video01 と同じ）。要確認", "C（選択肢）": "「シイ」にする（video01 の方針）",
}
used = [k for k in _keys if any(k in d for _, d, _ in ALL) or any(k in v for v in [])]
shown = []
for k in _keys:
    if any(re.search(re.escape(k), d) for _, d, _ in ALL):
        shown.append(k)
for k in sorted(shown):
    P(f"| {k} | {R[k]} | {UNSURE.get(k, '')} |")
P("| 選択肢の A / B / C / D | エー / ビー / シイ / ディー | 「シイ」は video01 と同じ方針。要確認 |")
P("")
P("### 1-2. 数字の読み（VOICEVOX にそのまま渡す。耳の確認対象）")
P("")
P("| 表記 | 備考 |")
P("|---|---|")
for a, b in [("1問目〜5問目", "「いちもんめ」「にもんめ」…と読まれる想定。要確認"), ("5問", "「ごもん」"), ("2か所", "「にかしょ」。要確認"), ("1つ目・2つ目・3つ目", "「ひとつめ」…。要確認"), ("1番・2番・3番（Q4 の図の番号）", "「いちばん」…。「一番大事」と区別がつくか。要確認"), ("5秒", "「ごびょう」"), ("3行", "「さんぎょう」")]:
    P(f"| {a} | {b} |")
P("")
P("---")
P("")
P("## 2. シーン一覧")
P("")
P("| id | シーン | 章（YouTube チャプター） | 推定秒 | 開始（推定） | answer_reveal | 備考 |")
P("|---|---|---|---:|---:|:---:|---|")
for sc in SCENES:
    note = "ナレーションなし・固定5秒" if sc["id"].endswith("t") and "fixed" in sc and sc["fixed"] == 5.0 else ("ナレーションなし・固定" if "fixed" in sc else "")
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
P("各行は `voice/new_lines.json` の `lines[]` に対応する。「秒目安」は推定（`0.1138秒×文字数＋0.45秒`。§6）。カウントダウン（`*t`）とクレジットはナレーションなし。")
P("")
P("ID の規則: `ttl` タイトル、`l01`〜`l06` 事前学習、`brg` 橋渡し、`q1`〜`q5` 各問（a=問題文、t=カウントダウン、b=正解、c=陥りやすいポイント、d=深掘り。Q2 の深掘りは `q2d1`〜`q2d5`、Q4 の深掘りは `q4d1`〜`q4d2`）、`sum` まとめ、`crd` クレジット。")
P("")
for sc in SCENES:
    P(f"### {sc['id'].upper()} {sc['title']}（推定 {dd[sc['id']]:.0f}秒）")
    P("")
    P(f"- 図・資産: {sc['asset']}")
    if sc["answer_reveal"]: P("- `answer_reveal: true`（正解の BGM「START!!」）")
    P("- 画面:")
    for s in sc["screen"]: P(f"  - {s}")
    P("")
    if sc["lines"]:
        P("| id | 秒目安 | 表示用 | VOICEVOX用 |")
        P("|---|---:|---|---|")
        for (i, d, vo) in sc["lines"]:
            v = voice_of(i, d, vo)
            P(f"| {i} | {est_line(v):.1f} | {d} | {v} |")
        P("")
P("---")
P("")
P("## 4. VOICEVOX に渡すテキスト（行ごと）")
P("")
P("`voice/new_lines.json`（`[[id, text], ...]`）と `voice/lines_order.json` に同じ内容を出力した。行ごとの個別修正は `voice/tts_fixes.json`（今回は空。試聴後に必要なら追加）。")
P("")
P("---")
P("")
P("## 5. 事実確認のメモ")
P("")
P("| 台本の主張 | 根拠・確認 |")
P("|---|---|")
for a, b in [
 ("EC2 の起動時にインスタンスプロファイルを指定するには、起動する人に iam:PassRole が要る。起動後にロールを付け替える（ReplaceIamInstanceProfileAssociation）ときも同じ", "AWS 公式「IAM roles for Amazon EC2」・「Granting a user permissions to pass a role to an AWS service」。**一致**"),
 ("ロールの信頼ポリシーには、サービス（ec2.amazonaws.com など）を書く。開発者を足すと、開発者が sts:AssumeRole でロールそのものになれる", "公式「Creating a role to delegate permissions to an AWS service」。**一致**"),
 ("iam:PassedToService で、渡し先のサービスを絞れる（条件キー）", "公式「IAM and AWS STS condition context keys」。**一致**"),
 ("サービスリンクロールは、ふつう PassRole が要らない", "AWS が作成・管理するため。ただしサービスによっては、作成時にサービスリンクロールを明示的に指定する場合に PassRole が要る例がある。台本は「ふつうは不要」と控えめに言う。**一部要確認のため言い切らない**"),
 ("PowerUserAccess は IAM がほぼ使えない（iam:CreateServiceLinkedRole など一部のみ）。AdministratorAccess は iam:* を含む", "AWS 管理ポリシーの定義。**一致**"),
 ("aws:MultiFactorAuthPresent は、フェデレーション（IdP 経由）のセッションと、長期のアクセスキーのリクエストには入らない。Deny には Bool ではなく BoolIfExists を使う", "公式「AWS global condition context keys」の aws:MultiFactorAuthPresent：「This key is not present when… long-term credentials」、フェデレーション ID は別の扱い。**一致**。**勉強Bot の説明と図Bot の会話に「Okta でログインしたら MFA キーが入る」と取れる部分があれば誤り**（本台本は入らないと明記）"),
 ("sts:ExternalId は、SaaS 事業者が顧客ごとに発行する値。顧客自身が選ぶ値ではない。防ぐのは、事業者の正規の機能を別の顧客が悪用する混乱した代理問題。事業者自体の乗っ取りは防げない", "公式「Access to AWS accounts owned by third parties」。**一致**"),
 ("ABAC は aws:PrincipalTag/キー と ec2:ResourceTag/キー（または aws:ResourceTag/キー）を条件で比べる。ポリシー変数 ${aws:PrincipalTag/project}", "公式「Define permissions based on attributes with ABAC」。**一致**"),
 ("RunInstances でのタグ制御は、作成時のタグを見る aws:RequestTag が別に要る。タグを付ける権限（ec2:CreateTags）を絞らないと、自分に別プロジェクトのタグを付けて権限を広げられる", "公式 ABAC チュートリアル。**一致**"),
 ("会社の例（Okta のグループ → 許可セット → セッションタグ project）", "勉強Bot が過去の会話で説明した構成（`user_profile` の Okta・IAM Identity Center の利用）に基づく例。**勘太さんの実際の運用と合っているか、確認してほしい**（q5d-05）。合わなければ、この1行だけ削除しても他は変わらない"),
 ("Lambda の作成時、実行ロールの ARN を渡すと PassRole が確認される。Terraform の apply を実行する人・CI のロールに PassRole が要る", "公式 Lambda の実行ロール・Terraform の AWS プロバイダーの挙動（API を呼ぶだけ）。**一致**"),
]:
    P(f"| {a} | {b} |")
P("")
P("---")
P("")
P("## 6. 尺の内訳")
P("")
P("### 6-1. 推定方法")
P("")
P("- video01 の実測から、1行の長さ ≒ **0.1138秒 × 文字数（VOICEVOX 用）＋ 0.45秒**（speedScale 1.32、前後の無音込み）。シーン長 ＝ lead ＋ tail ＋ 各行の合計 ＋ 行間 0.4秒 × (行数−1) ＋ 問題文シーンの追加ポーズ 2.5秒。カウントダウンは5.0秒固定、クレジットは8.0秒固定。")
P("- すべて推定（誤差 ±10％程度）。音声を作ったあとの実測値で正す。")
P("")
P("### 6-2. ブロック別")
P("")
P("| ブロック | 推定秒 | 開始（推定） | plan の目安 |")
P("|---|---:|---:|---|")
blocks = [("タイトル", ["ttl"], "10"), ("事前学習（L01〜L06）", ["l0"], "270〜360"), ("橋渡し", ["brg"], "8〜10"), ("Q1", ["q1"], "150〜180"), ("Q2", ["q2"], "420〜510"), ("Q3", ["q3"], "150〜180"), ("Q4", ["q4"], "200〜240"), ("Q5", ["q5"], "150〜180"), ("まとめ", ["sum"], "55〜70"), ("クレジット", ["crd"], "8〜12")]
bsum = {}
for n, pre, pl in blocks:
    ids = [s["id"] for s in SCENES if s["id"].startswith(tuple(pre))]
    tt = sum(dd[i] for i in ids); bsum[n] = tt
    P(f"| {n} | {tt:.0f} | {mmss(start[ids[0]])} | {pl} |")
P(f"| **合計** | **{TOTAL:.0f}（{int(TOTAL//60)}分{int(round(TOTAL%60))}秒）** | | 24〜28分 |")
P("")
P("### 6-3. 事前学習の内訳")
P("")
P("| シーン | 推定秒 |")
P("|---|---:|")
for s in SCENES:
    if s["id"].startswith("l0"): P(f"| {s['id'].upper()} {s['title']} | {dd[s['id']]:.0f} |")
P(f"| **事前学習 計** | **{bsum['事前学習（L01〜L06）']:.0f}** |")
P("")
P("### 6-4. 各問の内訳")
P("")
P("| 問 | 問題文 | カウントダウン | 正解 | 陥りやすいポイント | 深掘り | 計 |")
P("|---|---:|---:|---:|---:|---:|---:|")
for q in "12345":
    pre = "q" + q
    a = dd[pre + "a"]; tt_ = dd[pre + "t"]; b = dd[pre + "b"]; c = dd[pre + "c"]
    d_ = sum(dd[s["id"]] for s in SCENES if s["id"].startswith(pre + "d"))
    P(f"| Q{q} | {a:.0f} | {tt_:.0f} | {b:.0f} | {c:.0f} | {d_:.0f} | {a+tt_+b+c+d_:.0f} |")
P("")
P("### 6-5. YouTube チャプター（推定。実測で直す）")
P("")
P("概要欄用。0:00 から始まり、3つ以上、各10秒以上。セット番号は出さない。")
P("")
chap = []
for s in SCENES:
    if s.get("chapter"): chap.append((start[s["id"]], s["chapter"]))
for st, nm in chap: P(f"{mmss(st)} {nm}")
P("")
P("---")
P("")
P("## 7. 決定事項・判断が要るところ")
P("")
P("- 事前学習 = 地図、Q2 = 今日の会話（その地図の使い方と、地図に載っていない所）、と役割を分けた。事前学習 §4（L04）に「2か所の許可」「よくある間違い」「見分け方」を残し、Q2 の深掘りは、思い込み（EC2 に最初から付いている）・IMDS と使い続けること・EC2 以外のサービス・Terraform と iam:*・PassRole の書き場所・信頼ポリシーに開発者が要らない理由、に集中した。重なる所（2か所の許可）は、Q2 深掘り⑤の最初に「もう一度確認」と明示して短くした。")
P("- Q3・Q5 は問題を足さず、深掘りを厚くした（Q3＝Allow と Deny の2つの型、BoolIfExists、フェデレーション・長期キーでは入らないこと。Q5＝ABAC のしくみ、タグの出どころ、RunInstances と RequestTag、タグを付ける権限の絞り）。補強問題は追加していない。")
P("- Q4 は図Bot の2枚（なし → あり）を深掘りの中心にした。図は編集せず、そのまま使う（1枚＝1図）。")
P("- 描き直しが必要な図（VPC・サブネット・ENI を入れる）: Q2 正解・Q2 深掘り①②③⑤・L03・L04・Q1 深掘り・Q3 深掘り・Q5 正解・Q5 深掘り。**このターンでは描かない**（台本 OK のあと）。既存の `passrole-two-sided-check.png` には「Q5 の選択肢 A」という文字があるので、描き直しのときに外す。")
P("")
P("---")
P("")
P("## 8. 読みで耳の確認が要る語")
P("")
P("**まだ音声を作っていないので、どの読みも耳で確認していない。** 合成後に最初の試聴で次の語を聞く。")
P("")
P("| 語 | 渡す読み | 気になる点 |")
P("|---|---|---|")
for k in sorted(shown):
    u = UNSURE.get(k)
    if u: P(f"| {k} | {R[k]} | {u.replace('。要確認','').replace('要確認','アクセント・区切り')} |")
P("")
open(f"{ROOT}/script.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

json.dump([[i, v] for (i, d, v) in ALL], open(f"{ROOT}/voice/new_lines.json", "w"), ensure_ascii=False, indent=0)
json.dump([["new", i] for (i, d, v) in ALL], open(f"{ROOT}/voice/lines_order.json", "w"), ensure_ascii=False)
meta = [{"id": s["id"], "title": s["title"], "chapter": s.get("chapter"), "answer_reveal": s["answer_reveal"],
         "fixed": s.get("fixed"), "chrome": s["chrome"], "est_start": round(start[s["id"]], 1), "est_dur": round(dd[s["id"]], 1),
         "lines": [i for (i, d, vo) in s["lines"]]} for s in SCENES]
json.dump({"title": TITLE, "total_est": TOTAL, "scenes": meta}, open(f"{ROOT}/voice/scenes_meta.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", TOTAL, mmss(TOTAL), "scenes", nsc, "lines", nlines, "chars", chars)
for n, v in bsum.items(): print(n, round(v))
