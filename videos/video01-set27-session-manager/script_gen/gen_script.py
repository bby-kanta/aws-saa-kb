# -*- coding: utf-8 -*-
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from scenes_data import SCENES
ROOT = "/workspace/hyperframes-aws/video01"
v1 = open(f"{ROOT}/script_v1.md", encoding="utf-8").read().split("\n")
tb = json.load(open(f"{ROOT}/project/timeline.built.json"))
al = dict(json.load(open(f"{ROOT}/voice/all_lines.json")))

# ---- 読み方表（v1 + 追加）
def v1_section(start_pat, end_pat):
    s = next(i for i, l in enumerate(v1) if re.match(start_pat, l))
    e = next(i for i, l in enumerate(v1) if i > s and re.match(end_pat, l))
    return v1[s:e]
rt_old = [l for l in v1_section(r"^## 1\.", r"^## 2\.") if l.startswith("|") and not l.startswith("|---") and "画面・台本での表記" not in l]
read_old = []
for l in rt_old:
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    read_old.append((c[0], c[1]))
read_new = [
 ("ssm（小文字）", "エスエスエム", "新"),
 ("ssmmessages", "エスエスエムメッセージーズ", "新・要確認"),
 ("ec2messages", "イーシーツーメッセージーズ", "新・要確認"),
 ("EC2 Instance Connect", "イーシーツー、インスタンスコネクト", "新・要確認"),
 ("EIC（画面の略称のみ。ナレーションでは言わない）", "（読まない）", "新"),
 ("ssm:StartSession", "エスエスエム、スタートセッション", "新・要確認"),
 ("StartSession", "スタートセッション", "新"),
 ("TerminateSession", "ターミネートセッション", "新"),
 ("ssm:resourceTag/Env", "エスエスエム、リソースタグ、スラッシュ、エンブ", "新・要確認"),
 ("Env", "エンブ", "新・要確認"),
 ("dev", "デブ", "新・要確認"),
 ("prod", "プロッド", "新・要確認"),
 ("dev-developer", "デブデベロッパー", "新・要確認"),
 ("prod-operator", "プロッドオペレーター", "新・要確認"),
 ("AmazonSSMManagedInstanceCore", "アマゾン、エスエスエム、マネージドインスタンスコア", "新・要確認"),
 ("Systems Manager", "システムズマネージャー", "新"),
 ("IAM", "アイアム", "新"),
 ("IAM Identity Center", "アイアム、アイデンティティセンター", "新"),
 ("Okta", "オクタ", "新・要確認"),
 ("aws ssm start-session", "エーダブリューエス、エスエスエム、スタートセッション", "新"),
 ("Elastic IP", "エラスティックアイピー", "新"),
 ("ACL / ネットワークACL", "エーシーエル / ネットワークエーシーエル", "新"),
 ("NAT / NATゲートウェイ", "ナット / ナットゲートウェイ", "新"),
 ("DNS / プライベートDNS", "ディーエヌエス / プライベートディーエヌエス", "新"),
 ("Terraform", "テラフォーム", "新"),
 ("SCP", "エスシーピー", "新"),
 ("OU", "オーユー", "新"),
 ("DynamoDB", "ダイナモディービー", "新"),
 ("ETL", "イーティーエル", "新"),
 ("AZ", "エーゼット", "新"),
 ("Auto Scaling", "オートスケーリング", "新"),
 ("RDP", "アールディーピー", "新"),
 ("Amazon Linux 2 / Amazon Linux 2023", "アマゾンリナックスツー / アマゾンリナックス、にせんにじゅうさん", "新"),
 ("ゲートウェイ型", "ゲートウェイがた", "新・要確認（「かた」と読まれないか）"),
 ("インターフェイス型", "インターフェイスがた", "新・要確認（同上）"),
 ("443番 / 22番 / 3389番", "よんひゃくよんじゅうさんばん / にじゅうにばん / サンサンハチキュウバン", "新・要確認（3389 は数字のままだと「さんぜんさんびゃく…」になるため）"),
 ("ID（インスタンスID）", "アイディー", "新"),
 ("Resource / Condition（ポリシーの要素名）", "リソース / コンディション", "新"),
 ("0件", "ゼロ件（「ゼロけん」だと「ゼロケ／ンデ」と切れるため）", "新"),
 ("一式", "いっしき", "新"),
 ("C（選択肢）", "シイ（VOICEVOX用のみ。「シー」だとアクセントが不自然なため）", "既存の tts_fixes 方針をここで固定"),
]
# 変換規則（長い順）
rules = {}
for k, v in read_old:
    if "/" in k and k.startswith("A /"): continue
    rules[k.replace("HTTPS / https", "HTTPS")] = v
rules["https"] = "エイチティーティーピーエス"
for k, v, _ in read_new:
    if k.startswith("EIC") or k.startswith("C（") or k.startswith("ID（") or k.startswith("Resource /"): continue
    if " / " in k and k.startswith(("ACL", "NAT", "DNS", "Amazon Linux", "443番")):
        continue
    if k == "ssm（小文字）": k = "ssm"
    rules[k] = v
rules.update({
 "ネットワークACL": "ネットワークエーシーエル", "ACL": "エーシーエル", "NATゲートウェイ": "ナットゲートウェイ", "NAT": "ナット",
 "プライベートDNS": "プライベートディーエヌエス", "DNS": "ディーエヌエス",
 "Amazon Linux 2023": "アマゾンリナックス、にせんにじゅうさん", "Amazon Linux 2": "アマゾンリナックスツー",
 "443番": "よんひゃくよんじゅうさんばん", "22番": "にじゅうにばん", "3389番": "サンサンハチキュウバン", "0件": "ゼロ件",
 "EC2 Instance Connect": "イーシーツー、インスタンスコネクト",
 "AWS Systems Manager": "エーダブリューエス、システムズマネージャー", "ID": "アイディー", "Resource": "リソース", "Condition": "コンディション", "Amazon": "アマゾン",
})
rules.pop("A / B / C / D", None)
ordered = sorted(rules.items(), key=lambda kv: -len(kv[0]))
def to_voice(t):
    # 選択肢の A〜D
    def ch(m):
        return {"A": "エー", "B": "ビー", "C": "シイ", "D": "ディー"}[m.group(1)]
    out = t
    for k, v in ordered:
        out = out.replace(k, v)
    out = out.replace("ブイピーシー", "ブイピイシイ")  # 「シー」が「スィー」になるのを避ける（既存 s14-05 と同じ）
    out = re.sub(r"(?<![A-Za-z])([ABCD])(?=[はのでをがも、。])", ch, out)
    return out

# ---- 行データ整理
def est_line(v): return round(0.1138 * len(v) + 0.453, 1)
ALL_NEW = []   # (id, display, voice)
for sc in SCENES:
    for (i, d, vo) in sc["lines"]:
        if vo == "REUSE":
            v = al[i]
        elif vo is None:
            v = to_voice(d)
        else:
            v = vo
        ALL_NEW.append((i, d, v, vo == "REUSE"))
leftover = [(i, re.findall(r"[A-Za-z][A-Za-z0-9:/\-\.]*", v)) for i, d, v, r in ALL_NEW if re.search(r"[A-Za-z]", v)]
if leftover:
    print("VOICE LEFTOVER ASCII:")
    for x in leftover: print("  ", x)

# ---- 流用シーン（Q3）
reuse_real = [  # (ids, 実測秒, 見出し)
 ("S03・S04", 39.733 + 5.0, "問題文＋5秒カウントダウン"),
 ("S05", 38.933, "正解 D"),
 ("S06〜S08", 70.4, "陥りやすいポイント C/A/B"),
 ("S09", 36.767, "深掘り1 TLS"),
 ("S10〜S11", 65.5, "深掘り2 Traffic Mirroring"),
 ("S12", 21.033, "深掘り2c 残すならセッションログ"),
 ("S13〜S15", 101.633, "深掘り3 原則・Web構成・RDS"),
]
Q3_TOTAL = sum(r[1] for r in reuse_real)  # 379.0

# ---- 尺計算・タイムライン
rows = []  # (scene, start, dur)
t = 0.0
def scene_dur(sc):
    if "fixed" in sc: return sc["fixed"]
    ls = []
    for (i, d, vo) in sc["lines"]:
        if vo == "REUSE":
            ls.append(tb["lines"][i]["dur"])
        else:
            v = to_voice(d) if vo is None else vo
            ls.append(0.1138 * len(v) + 0.453)
    return sc["lead"] + sc["tail"] + sum(ls) + 0.4 * (len(ls) - 1) + sc.get("extra", 0)
order = []
for sc in SCENES:
    order.append(sc)
    if sc["id"] == "q3h":
        order.append({"id": "Q3REUSE"})
order.append({"id": "s17"})
q3_start = None
for sc in order:
    if sc["id"] == "Q3REUSE":
        q3_start = t
        rows.append(("Q3REUSE", t, Q3_TOTAL)); t += Q3_TOTAL
    elif sc["id"] == "s17":
        rows.append(("s17", t, 6.0)); t += 6.0
    else:
        d = scene_dur(sc); rows.append((sc["id"], t, d)); t += d
TOTAL = t
start_of = {r[0]: r[1] for r in rows}
dur_of = {r[0]: r[2] for r in rows}

def mmss(x):
    x = int(round(x)); return f"{x//60}:{x%60:02d}"

# ---- チャプター
chap = []
for sc in SCENES:
    if sc.get("chapter"): chap.append([start_of[sc["id"]], sc["chapter"], sc["id"]])
# Q3 のチャプターは既存の built chapters から（s03 起点の差分）
base = 37.833
q3c = []
for c in tb["chapters"]:
    st = c.get("start") if isinstance(c, dict) else None
q3_titles = [
 ("Q3 問題（5秒カウントダウン）", 37.833, "S03-S04"),
 ("Q3 正解：D セッションログ", 82.567, "S05"),
 ("Q3 陥りやすいポイント C：CloudTrail データイベント", 121.5, "S06"),
 ("Q3 陥りやすいポイント A：VPC フローログ", 150.6, "S07"),
 ("Q3 陥りやすいポイント B：Traffic Mirroring", 166.6, "S08"),
 ("Q3 深掘り1：TLS とは", 191.9, "S09"),
 ("Q3 深掘り2：Traffic Mirroring は送り先ではない", 228.667, "S10"),
 ("Q3 深掘り2：平文は EC2 の中だけ", 262.1, "S11"),
 ("Q3 深掘り2：残すならセッションログ", 294.167, "S12"),
 ("Q3 深掘り3：原則は「TLSの終端で取る」", 315.2, "S13"),
 ("Q3 深掘り3：よくある Web 構成（ALB で終端）", 348.9, "S14"),
 ("Q3 深掘り3：RDS と全体像", 390.9, "S15"),
]
for title, st, sid in q3_titles:
    chap.append([q3_start + (st - base), title, sid])
chap = [c for c in chap if c[2] != "l01"]
chap.sort(key=lambda x: x[0])
# タイトル chapter は l01 に統合（ttl は短い）
chap[0][0] = 0.0
chap[0][1] = "タイトル／事前学習：踏み台構成の3つの課題"; assert chap[0][2]=="ttl"
# 10 秒未満のチャプターを前に統合（YouTube 条件）
ends = [c[0] for c in chap[1:]] + [TOTAL]
merged = []
for c, e in zip(chap, ends):
    c.append(e - c[0])
for c in chap:
    if merged and c[3] < 10:
        merged[-1][3] += c[3]; merged[-1].append("merge:" + c[2]); continue
    merged.append(c)
chap_final = merged

# ============================================================ script.md 生成
L = []
P = L.append
P("# 台本 v5：AWS解説動画 第1弾（セット27 全5問＋事前学習）")
P("")
P("- タイトル（承認済み）: **踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限**")
P("- 段階: 台本（Stage 2。音声合成・レンダリングはしない）。前版は `script_v1.md`（Q3 のみの9分57秒版）に退避。構成は `plan.md`（v4・承認済み）に準拠")
P(f"- 想定尺: **約{int(TOTAL//60)}分{int(round(TOTAL%60))}秒（{TOTAL:.0f}秒）**。Q3 は既存音声・タイミングの流用（実測 {Q3_TOTAL:.1f}秒）。それ以外は文字数からの推定（§6 に根拠。誤差 ±10％程度）")
P("- 画面: 1920×1080、背景 `#F5F7FA`。構成図には **必ず VPC 枠 → サブネット枠 → EC2 ＋ ENI** を描く（ゲートウェイ型エンドポイントは ENI なし・ルートテーブルへの関連付けとして描き、インターフェイス型だけ ENI を描く。概念カードは除外）")
P("- 語り: 第三者（一人称にしない）。です・ます調（「〜のだ」にしない）。VOICEVOX ずんだもん（ノーマル）、クレジット `VOICEVOX:ずんだもん`")
P("- 問題文: 勉強Bot セット27 Q1〜Q5 の原文を画面にそのまま出す（`voice/set27_questions.json` に DB から取り出した原文を保存）。ナレーションは話し言葉で、原文の読み上げではない")
P("- 事前学習: 勉強Bot の `lessons.id=24`「5分レッスン：踏み台なしでインスタンスに入る」に忠実（比喩なしのレッスン。DB の metaphor は「比喩なし」）")
P("- 図bot 資産: `/workspace/diagrams/` から、audit-logging（Q3 既存・後述）、tls-where-content-is-visible（Q3 既存）、iam-identity-center-access-portal（事前学習⑥・Q4 深掘り）、iam-policy-evaluation-scp-identity-resource（Q4 陥りやすいポイント D）、s3-gateway-endpoint-l3-l4-vs-policy（Q5 深掘り）を補助に使う。図は編集せず、トリミング・ズームだけ。ネットワーク構成図ではない図（Identity Center・ポリシー評価）は単独の全画面にしない")
P("")
P("制作時は、画面表示・テロップは英字のままにする。VOICEVOX に渡すのは「VOICEVOX用」列だけ。")
P("")
P("---")
P("")
P("## 1. 読み方表")
P("")
P("ナレーション用テキストを作るときの置換規則。表にない英字略語は、この表の方針（アルファベットをカタカナで1字ずつ、通称があるものは通称）に合わせる。**「要確認」は、ずんだもんの読みを耳で確かめてほしい語**（§8 に一覧）。")
P("")
P("### 1-1. 既存（v1 から継続）")
P("")
P("| 画面・台本での表記 | VOICEVOX用の読み |")
P("|---|---|")
for k, v in read_old: P(f"| {k} | {v} |")
P("")
P("### 1-2. 追加（v5 の新語）")
P("")
P("| 画面・台本での表記 | VOICEVOX用の読み | 備考 |")
P("|---|---|---|")
for k, v, n in read_new: P(f"| {k} | {v} | {n} |")
P("")
P("---")
P("")
P("## 2. シーン表")
P("")
P("共通レイアウトは v1 と同じ（上端バー 72px `#232F3E`、下端テロップ帯 120px、本文の左右マージン 80px、入場は 0.3秒フェード＋上方向 8px）。章チップ（左上）に「事前学習」「Q1」〜「Q5」を出す。色: 緑 `#2E8B57` = 正解・許可・外向きの通信、赤 `#C0392B` = 不正解・受信ルールが必要・遮断、オレンジ `#E8772E` = TLS 暗号化（Q3 の既存シーンの意味のまま）、カード枠 `#D0D5DD`。")
P("")
P("構成図の部品（新規シーン共通）: VPC 枠（角丸の大枠、左上に「VPC」）／サブネット枠（VPC の内側、「プライベートサブネット」「パブリックサブネット」）／EC2（アイコン）／**ENI（EC2 の縁に付く小さな四角、ラベル「ENI」）**／インターフェイス型エンドポイント（自分の ENI を持つ）／ゲートウェイ型エンドポイント（ENI なし。VPC の縁に置き、ルートテーブルのカードとつなぐ）／矢印（緑 = 外向きの許可、赤 = 受信ルールが必要）。")
P("")
P("| ID | 推定秒 | 開始（推定） | 種別 | 内容 | 図bot資産・図の扱い |")
P("|---|---:|---:|---|---|---|")
for sc in order:
    sid = sc["id"]
    if sid == "Q3REUSE":
        P(f"| S03〜S15 | {Q3_TOTAL:.0f}（実測） | {mmss(start_of[sid])} | **流用** | Q3 問題文〜深掘り。音声・タイミングそのまま（§3 Q3）。 | 既存の audit-logging・tls 図bot 図は S08 末尾・S13〜S15 でそのまま。S05・S07〜S11・S13〜S15 の自前図だけ規約どおり描き直し（§3 Q3 の「図の修正」） |")
    elif sid == "s17":
        P(f"| S17 | 6 | {mmss(start_of[sid])} | 流用 | クレジット（`VOICEVOX:ずんだもん` ＋ BGM 表記） | — |")
    else:
        kind = {"new": "新規", "mixed": "新規＋流用3行"}[sc["kind"]]
        P(f"| {sid.upper()} | {dur_of[sid]:.0f} | {mmss(start_of[sid])} | {kind} | {sc['title']} | {sc['asset']} |")
P("")
P(f"合計 **{TOTAL:.0f}秒（{int(TOTAL//60)}分{int(round(TOTAL%60))}秒）**。")
P("")
P("---")
P("")
P("## 3. ナレーション全文と画面")
P("")
P("各行は `audio_request` の `lines[]` に対応する。`id` がその行の ID。「秒目安」は推定（`0.1138秒×文字数＋0.45秒`。§6）。カウントダウン（Q1〜Q5 の `*T` シーン）と S17 はナレーションなし。")
P("")
P("ID の規則: `ttl` タイトル、`l01`〜`l07` 事前学習、`brg` 橋渡し、`q1a`〜`q5d` 各問（a=問題文、b=正解、c=陥りやすいポイント、d=深掘り）、`q3h` Q3 の章カード、`sum` まとめの新規行。Q3 本体は既存の `s03`〜`s15`、まとめの3行は既存の `s16-07〜09` をそのまま使う（先頭3文字で VOICEVOX の置換辞書を引くため、新規 ID はすべて先頭3文字が一意）。")
P("")
def sec_table(sc):
    P("| id | 秒目安 | 表示用 | VOICEVOX用 |")
    P("|---|---:|---|---|")
    for (i, d, vo) in sc["lines"]:
        if vo == "REUSE":
            v = al[i]; sec = f"{tb['lines'][i]['dur']:.1f}（実測）"; mark = "（流用）"
        else:
            v = to_voice(d) if vo is None else vo; sec = f"{est_line(v):.1f}"; mark = ""
        P(f"| {i} | {sec} | {d}{mark} | {v} |")
    P("")
for sc in order:
    sid = sc["id"]
    if sid == "Q3REUSE":
        P("### Q3 本体（S03〜S15、流用）")
        P("")
        P(f"**ナレーションも音声も、v1 のものを一字も変えずに流用する**（実測 {Q3_TOTAL:.1f}秒）。以下は v1 の §3 から転記。表の「秒目安」は v1 当時の見積もりで、実際の長さは §2・§6 の実測値が正。")
        P("")
        P("図の修正（v4 の方針どおり、音声・尺は変えない）:")
        P("")
        P("| シーン | 図の修正 |")
        P("|---|---|")
        for a, b in [("S03・S04", "なし（構成図なし）。章カード q3h のあとにそのまま続く"),
                     ("S05", "描き直し: **VPC → プライベートサブネット → EC2 ＋ ENI**。セッションログは ENI ではなくエージェント／シェル側から S3・CloudWatch Logs へ"),
                     ("S06", "なし（比較表）"),
                     ("S07 下段", "フローログは ENI に付く、と描き直し（VPC・サブネット枠を足す）"),
                     ("S08 下段", "Traffic Mirroring のコピーは ENI から横に分岐、と描き直し。末尾の図bot図（audit-logging）はそのまま"),
                     ("S09 下段", "エージェントはサブネット内の EC2 の中、TLS は ENI の外向きで始まる、と描き直し。上段のカードはそのまま"),
                     ("S10・S11", "既存の ENI に、VPC とサブネットの枠を足す"),
                     ("S12", "原則そのまま（任意で小さな VPC 図）"),
                     ("S13〜S15", "自前の比較図に枠と ENI を足すだけ。図bot の TLS 図はそのまま")]:
            P(f"| {a} | {b} |")
        P("")
        # v1 S03..S15 区間をそのまま転記
        s = next(i for i, l in enumerate(v1) if l.startswith("### S03 "))
        e = next(i for i, l in enumerate(v1) if l.startswith("### S16 "))
        seg = v1[s:e]
        seg = [re.sub(r"（(\d+)秒）$", "", l) if l.startswith("### ") else l for l in seg]
        for l in seg: P(l)
        continue
    if sid == "s17":
        P("### S17 クレジット（6秒、流用）")
        P("")
        P("ナレーションなし。画面に `VOICEVOX:ずんだもん`、その下に小さく「BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks）」。上バー・テロップ帯なし。フェードイン 0.4秒、2秒静止、フェードアウト。")
        P("")
        continue
    head = f"### {sid.upper()} {sc['title']}（推定 {dur_of[sid]:.0f}秒" + ("、新規）" if sc["kind"] == "new" else "、新規＋流用）")
    P(head)
    P("")
    P(f"- 図の資産: {sc['asset']}")
    P("- 画面:")
    for s_ in sc["screen"]:
        P(f"  - {s_}")
    P("")
    if sc["lines"]:
        sec_table(sc)
    else:
        P("ナレーションなし。")
        P("")
P("---")
P("")
P("## 4. VOICEVOX用テキスト（読み置換済み・通し）")
P("")
P("`id: テキスト` の形式。新規行は上の表と同じ。Q3（`s03`〜`s15`）と `s16-07〜09` は既存の音声をそのまま使うので参考として載せる（再合成しない）。")
P("")
P("```")
for sc in order:
    if sc["id"] == "Q3REUSE":
        P("# --- Q3 本体（既存・流用） ---")
        for i, t_ in al.items():
            if "s03" <= i[:3] <= "s15": P(f"{i}: {t_}")
        P("# --- 以降は新規 ---")
        continue
    if sc["id"] == "s17": continue
    for (i, d, vo) in sc["lines"]:
        v = al[i] if vo == "REUSE" else (to_voice(d) if vo is None else vo)
        P(f"{i}: {v}" + ("   # 流用" if vo == "REUSE" else ""))
P("```")
P("")
# ---- 事実確認
fc = v1_section(r"^## 5\.", r"^## 6\.")
P("---")
P("")
P("## 5. 事実確認メモ")
P("")
P("台本中の技術的主張と、裏取りに使った公式ドキュメント（新規分は 2026-12-06 に取得して照合）。")
P("")
P("### 5-1. 新規（事前学習・Q1・Q2・Q4・Q5）")
P("")
P("| 台本上の主張 | 出典・照合結果 |")
P("|---|---|")
FC = [
 ("SSMエージェントが ssm / ssmmessages / ec2messages へ、インスタンスから外向きに HTTPS（443）でつなぐ。ファイアウォールで受信を開ける必要はない（「SSM Agent がすべての接続を開始する」）",
  "[Create VPC endpoints](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html)：「managed instances must allow HTTPS (port 443) outbound traffic to ssm / ssmmessages / ec2messages」「SSM Agent initiates all connections… you don't need to configure your firewall to allow inbound traffic」。**一致**"),
 ("受信ルール0件で入れる／SSH鍵・踏み台を管理しなくてよい",
  "[Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)：「without the need to open inbound ports, maintain bastion hosts, or manage SSH keys」。**一致**"),
 ("Amazon Linux 2 / 2023 には SSM Agent が最初から入っている",
  "[Find AMIs with the SSM Agent preinstalled](https://docs.aws.amazon.com/systems-manager/latest/userguide/ami-preinstalled-agent.html)：AWS 提供 AMI の一覧に Amazon Linux 2、AL2023 など。同ページは「you'll likely find that the SSM Agent is already installed」。台本は「最初から入っています」とし、AWS 提供の標準 AMI を前提にした言い方（カスタム AMI は別）。**ほぼ一致**（言い回しのみ注意）"),
 ("AmazonSSMManagedInstanceCore を付けたインスタンスプロファイルが必要",
  "[Verify or add instance permissions for Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-instance-profile.html)：「an instance profile that contains the AWS managed policy AmazonSSMManagedInstanceCore… the required permissions for Session Manager are already provided」。**一致**"),
 ("NATのないサブネットには ssm / ssmmessages / ec2messages の3つのインターフェイス型エンドポイントを作る",
  "[Create VPC endpoints](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html)：com.amazonaws.region.ssm、.ec2messages、.ssmmessages を作成する手順。**一致**。補足: SSM Agent 3.3.40.0 以降は「ssmmessages を使えるときは ec2messages の代わりに使う」と明記されているが、公式の手順はいまも3つとも作る。台本 q2d-05 でこの補足を話す（勉強Bot の本文にはない補足）"),
 ("インターフェイス型エンドポイントは、指定したサブネットごとに ENI が作られる（AZ ごとに1つ）。時間課金とデータ処理課金がかかる",
  "[Access an AWS service using an interface VPC endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)：「For each subnet that you specify… we create an endpoint network interface」「You can select one subnet per Availability Zone」「You are billed for hourly usage and data processing charges」。**一致**"),
 ("プライベートDNSを有効にすると、公開エンドポイントと同じ名前のままインターフェイス型エンドポイントへ届く",
  "[Access AWS services through AWS PrivateLink](https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html)：「With private DNS, you can continue to make requests to a service using the DNS name for its public endpoint, while leveraging private connectivity through the interface VPC endpoint」。**一致**"),
 ("エンドポイントのセキュリティグループでは、インスタンスからの443を許可する",
  "[Create VPC endpoints](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html)：「The security group attached to the VPC endpoint must allow incoming connections on port 443 from the private subnet of the managed instance」。**一致**。注: 公式は許可元を「インスタンスのプライベートサブネット」と書き、勉強Bot は「インスタンスから」と書く。どちらも動く（許可元は SG 参照でも CIDR でもよい）。台本は勉強Bot の言い方"),
 ("ログをS3に出すなら S3 ゲートウェイ型エンドポイントも置く／ログ用に CloudWatch Logs のエンドポイントも",
  "[Create VPC endpoints](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html)：「If you don't allow your instances to access the internet, create a VPC endpoint for CloudWatch Logs」「Your VPC endpoint policy must allow access to at least the Amazon S3 buckets listed in SSM Agent communications with AWS managed S3 buckets」。S3 へのログ書き込みの権限は、[Logging session data using Amazon S3](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging-s3.html) に「the IAM instance profile attached to your instances」とあり、書き込む主体がインスタンス側である点と整合。**一致**"),
 ("ssm:StartSession で誰が入れるかを決める。Condition の ssm:resourceTag/<キー> でタグごとに絞れる。Resource は arn:aws:ec2:…:instance/*",
  "[Quickstart end user policies for Session Manager（Example 3: Restrict access based on tags）](https://docs.aws.amazon.com/systems-manager/latest/userguide/getting-started-restrict-access-examples.html)：Action ssm:StartSession、Resource `arn:aws:ec2:region:account:instance/*`、Condition `ssm:resourceTag/Finance`。**一致**（Q4 B は同じ形で Env=dev）。補足: 公式の例は同じ Allow の別 Statement で `ssm:StartSession` の Resource に `document/SSM-SessionManagerRunShell` も許可している。実務の完成形には必要だが、設問は条件の書き方が論点なので、台本では触れない"),
 ("SCP はアカウントや OU 単位でかかり、同じアカウントの運用チームまで止める。チームの区別は許可セット／IAM ポリシーで行う",
  "[Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)：組織内の IAM ユーザー・ロールに対する最大許可範囲を中央で管理する。管理アカウントには効かず、メンバーアカウントにだけ効く。組織・OU・アカウントのどこにアタッチするかでかかる範囲が決まる。**一致**"),
 ("EC2 Instance Connect エンドポイントは、パブリックIPなし・鍵の配布なしで SSH / RDP できるが、インスタンスの SG にエンドポイントからの 22（RDP は 3389）の受信ルールが必要",
  "[EC2 Instance Connect Endpoint の概要](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-with-ec2-instance-connect-endpoint.html)：「connect to your instances without requiring the instances to have a public IPv4 or IPv6 address」、エンドポイント用の ENI がサブネットに作られる。[Security groups for EC2 Instance Connect Endpoint](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/eice-security-groups.html)：「The security group rules for target instances must allow inbound traffic from the EC2 Instance Connect Endpoint… the endpoint security group or an IPv4 or IPv6 address range as the source」。鍵は [EC2 Instance Connect](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Connect-using-EC2-Instance-Connect.html) の仕組みで、一時的な公開鍵を60秒だけインスタンスメタデータに渡すので、社員に鍵を配らなくてよい。**一致**。補足: 許可元は「エンドポイントの SG」でも「IP 範囲」でもよい（IP を保持する設定かどうかで IP の見え方が変わる）"),
 ("ゲートウェイ型エンドポイントは S3 と DynamoDB 向けで、ルートテーブルにプレフィックスリスト宛てのルートが入り、追加料金がない。ENI は持たない",
  "[Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)：「provide reliable connectivity to Amazon S3 and DynamoDB without requiring an internet gateway or a NAT device」「Each subnet route table must have a route that sends traffic destined for the service to the gateway endpoint using the prefix list」「There is no additional charge for using gateway endpoints」「do not use AWS PrivateLink」。ENI の言及はなく、ENI を作るのはインターフェイス型（上記）。**一致**。補足: 「追加料金なし」はエンドポイント自体の話で、S3 のリクエスト料金などは別。台本は「ゲートウェイ型の利用には、追加の料金がかからない」と言い、勉強Bot の「データ処理のエンドポイント料金もなし」を言い換えた（公式に忠実な表現）"),
 ("NATゲートウェイは時間課金とデータ処理課金。パブリック NAT はパブリックサブネットとインターネットゲートウェイが必要",
  "[Pricing for NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)：「you are charged for each hour that your NAT gateway is available and each gigabyte of data that it processes」。インターネットゲートウェイの要件は NAT ゲートウェイの基本（パブリック NAT）の仕様で、勉強Bot の解説どおり。**一致**"),
 ("Session Manager の開始・終了は CloudTrail に StartSession / TerminateSession として残る。入出力は SSM-SessionManagerRunShell で S3 / CloudWatch Logs に保存",
  "[Logging session activity](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-auditing.html)（StartSession / ResumeSession / TerminateSession）、[Enabling and disabling session logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)。Q3 の既存根拠（§5-2）と同じ。**一致**"),
 ("Elastic IP ＋ 22 番では、CloudTrail にコマンドは残らない",
  "CloudTrail は API の記録で、セッション内の操作は CloudTrail や EventBridge では検知されない（[Logging session activity](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-auditing.html)：「Actions that take place within a session… that don't make an API call aren't detected by EventBridge」）。SSH の中のコマンドも同様に API ではない。**一致**"),
]
for a, b in FC: P(f"| {a} | {b} |")
P("")
P("### 5-2. 既存（Q3・まとめ。v1 から継続）")
P("")
for l in fc:
    if l.startswith("補足"): P("")
    if l.startswith("|") or l.startswith("补") or l.startswith("補足") or l.startswith("- "):
        P(l)
P("")
P("### 5-3. 勉強Bot の本文との差（修正・補足）")
P("")
P("勉強Bot の本文に **誤りは見つからなかった**。次の3点は、誤りではなく言い回し・補足の差で、台本は公式に合わせてある。")
P("")
P("1. **ec2messages**: 勉強Bot は「ssm / ssmmessages / ec2messages の3つが必要」。公式の手順もいまは3つ作る。ただし SSM Agent 3.3.40.0 以降は ssmmessages を優先して使う旨が公式にある。台本は「3つ作る」を維持し、q2d-05 で「新しいエージェントは ssmmessages を優先するが、公式の手順では3つとも作る」と補足。（不要なら q2d-05 だけ削除可。ほかの行は変わらない）")
P("2. **ゲートウェイ型の課金**: 勉強Bot は「時間課金もデータ処理のエンドポイント料金もなし」。公式は「ゲートウェイ型の利用に追加料金なし」。台本は公式の言い方（q5b-05・q5d-02）。")
P("3. **Amazon Linux 2 / 2023 に SSM Agent が入っている**: 公式は「入っていることが多い（likely）」。台本は勉強Bot どおり「最初から入っています」と言い切るが、AWS 提供の標準 AMI が前提。")
P("")
P("---")
P("")
P("## 6. 尺の内訳")
P("")
P("### 6-1. 推定方法")
P("")
P("- 既存の音声73行（Q3 区間）の実測から、1行の長さ ≒ **0.1138秒 × 文字数 ＋ 0.45秒**（speedScale 1.32、前後の無音込み）と回帰。シーン長 ＝ 先頭の間（lead）＋ 末尾の間（tail）＋ 各行の合計 ＋ 行間 0.4秒 × (行数−1) ＋ 問題文シーンの選択肢の追加ポーズ 2.5秒。")
P("- Q3 は実測。まとめの流用3行も実測。")
P("- **plan v4 は「事前学習 300〜390秒、全体26〜28分」と見積もっていたが、それは1分あたり320字の速度での計算。実際の音声は 1.32倍速で約500字／分なので、同じ内容でも短くなる**（下表）。全体は約24分、事前学習は約4分15秒。判断は §7 に書いた。")
P("")
P("### 6-2. シーン別")
P("")
P("| ブロック | シーン | 推定秒 | 開始（推定） |")
P("|---|---|---:|---:|")
def blk(name, ids):
    tot = sum(dur_of[i] for i in ids)
    st = start_of[ids[0]]
    P(f"| {name} | {'、'.join(x.upper() for x in ids)} | {tot:.0f} | {mmss(st)} |")
    return tot
blocks = [
 ("タイトル", ["ttl"]),
 ("事前学習", ["l01","l02","l03","l04","l05","l06","l07"]),
 ("橋渡し", ["brg"]),
 ("Q1", ["q1a","q1t","q1b","q1c","q1d"]),
 ("Q2", ["q2a","q2t","q2b","q2c","q2d"]),
 ("Q3 章カード", ["q3h"]),
 ("Q3 本体（流用・実測）", ["Q3REUSE"]),
 ("Q4", ["q4a","q4t","q4b","q4c","q4d"]),
 ("Q5", ["q5a","q5t","q5b","q5c","q5d"]),
 ("まとめ", ["s16"]),
 ("クレジット", ["s17"]),
]
sums = {}
for n, ids in blocks: sums[n] = blk(n, ids)
P(f"| **合計** | | **{TOTAL:.0f}（{int(TOTAL//60)}分{int(round(TOTAL%60))}秒）** | |")
P("")
P("### 6-3. 事前学習の内訳")
P("")
P("| シーン | 推定秒 |")
P("|---|---:|")
for i in ["l01","l02","l03","l04","l05","l06","l07"]:
    P(f"| {i.upper()} | {dur_of[i]:.0f} |")
P(f"| **事前学習 計** | **{sums['事前学習']:.0f}** |")
P("")
P("### 6-4. 各問の内訳")
P("")
P("| 問 | 問題文 | カウントダウン | 正解 | 陥りやすいポイント | 深掘り | 計 |")
P("|---|---:|---:|---:|---:|---:|---:|")
for q in ["q1","q2","q4","q5"]:
    a,t_,b,c,d = [dur_of[q+x] for x in "atbcd"]
    P(f"| {q.upper()} | {a:.0f} | {t_:.0f} | {b:.0f} | {c:.0f} | {d:.0f} | {a+t_+b+c+d:.0f} |")
P(f"| Q3（流用） | 44.7（S03〜S04） | （含む） | 38.9 | 70.4 | 224.9 | {Q3_TOTAL:.0f} |")
P("")
P("---")
P("")
P("## 7. 決定事項・判断が要るところ")
P("")
P("- 声: VOICEVOX ずんだもん（ノーマル）、speedScale 1.32、BGM は OpenTracks 鷹尾まさき（既存どおり）。")
P("- Q3 は音声・尺とも流用（S03〜S15 の379秒ぶんの再録なし）。変えるのは図の修正だけ（§3 Q3）。")
P("- まとめの `s16-07〜09` も音声流用。`s16-01〜06` と S01・S02 は使わない（S01 は新タイトル、S02 の概要は事前学習に吸収）。")
P(f"- 事前学習は推定{sums['事前学習']:.0f}秒（約4分{int(sums['事前学習']%60)}秒）で、plan v4 の300〜390秒より少し短い。レッスン原文（5節＋会社の例＋3行まとめ）に忠実にしたため。長くするなら勉強Bot の素材だけで足せる案が2つ: (a) KB `ssm-session-manager.md` の「セッションログの設定（s3BucketName / cloudWatchLogGroupName / kmsKeyId）」を節4に足す、(b) 図の見せ時間（ナレーションの間）を広げる。足すか、このままにするかは判断してほしい。")
P("- 各問に「問題文 → 5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り」を置いた。補強問題は**追加していない**（どの問も深掘りが主役になれた）。")
P("- Q2 の q2d-05（ssmmessages 優先の補足）は勉強Bot にない補足。公式に基づくが、「3つ必要」という学習メッセージを弱めたくなければ削除してよい。")
P("")
P("---")
P("")
P("## 8. 読みで耳の確認が要る語")
P("")
P("VOICEVOX の読みは合成してみないと分からないので、台本では「この読みで渡す」と決めただけ。合成後に、次の語を聞いてほしい（Stage 3 で最初の試聴にまとめる）。")
P("")
P("| 語 | 渡す読み | 気になる点 |")
P("|---|---|---|")
NOTE8 = {"ssmmessages":"語尾「ージズ」のアクセント","ec2messages":"同上","EC2 Instance Connect":"「イーシーツー、インスタンスコネクト」の区切りと間","ssm:StartSession":"コロンの前後の間","ssm:resourceTag/Env":"「スラッシュ」の前後の間、「エンブ」","Env":"「エンブ」か「エンヴ」か","dev":"「デブ」（略称として自然か）","prod":"「プロッド」（「プロド」の方が自然か）","dev-developer":"ハイフンの間","prod-operator":"ハイフンの間","AmazonSSMManagedInstanceCore":"区切りの間（長い）","Okta":"「オクタ」のアクセント","ゲートウェイ型":"「型」が「がた」と読まれるか（「かた」になっていないか）","インターフェイス型":"同上","443番 / 22番 / 3389番":"数字が棒読みにならないか（特に3389）"}
for k, v, n in read_new:
    if "要確認" in n: P(f"| {k} | {v} | {NOTE8.get(k,'—')} |")
P("")
open(f"{ROOT}/script.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

# ---- 付随データ
json.dump([[i, v] for (i, d, v, r) in ALL_NEW if not r], open(f"{ROOT}/voice/new_lines_v5.json", "w"), ensure_ascii=False, indent=0)
order_ids = []
for sc in order:
    if sc["id"] == "Q3REUSE":
        order_ids += [("reuse", i) for i in al if "s03" <= i[:3] <= "s15"]
    elif sc["id"] != "s17":
        order_ids += [("reuse" if vo == "REUSE" else "new", i) for (i, d, vo) in sc["lines"]]
json.dump(order_ids, open(f"{ROOT}/voice/lines_order_v5.json", "w"), ensure_ascii=False)

# ---- youtube.md 用データ
json.dump({"total": TOTAL, "chapters": [[c[0], c[1], c[2], c[3]] for c in chap_final],
           "rows": rows}, open("/tmp/v5_timeline.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", TOTAL, mmss(TOTAL))
for n, v in sums.items(): print(f"{n}: {v:.0f}")
print("chapters", len(chap_final))
for c in chap_final: print(mmss(c[0]), c[1], f"{c[3]:.0f}s", c[4:] )
print("chars new:", sum(len(v) for i,d,v,r in ALL_NEW if not r), "lines", len([1 for x in ALL_NEW if not x[3]]))
