# -*- coding: utf-8 -*-
# video04 台本ジェネレータ共通部。S() でシーンを登録する。行は (id, 表示用=字幕, VOICEVOX用の上書き or None)。
SCENES = []
def S(**kw):
    kw["lines"] = [l for l in kw.get("lines", []) if l[1].strip()]   # 字幕が空の行は削除済み
    if not kw["lines"] and "fixed" not in kw: return                  # 行が全部なくなったシーンは作らない
    kw.setdefault("lead", 0.8); kw.setdefault("tail", 0.8); kw.setdefault("extra", 0)
    kw.setdefault("chrome", True); kw.setdefault("answer_reveal", False); kw.setdefault("chapter", None)
    kw.setdefault("q", None)
    SCENES.append(kw)

# 図の一覧（plan.md の「図の一覧」と同じ番号）。状態: 作成中=虫眼鏡が作成中（パス待ち）／新規=虫眼鏡に依頼予定／既存=そのまま／カード=HyperFrames の表・概念カード（図の依頼なし）
D = {
 1: "D1 vpc-network-map.png（完成・VPC 10.0.0.0/16、AZ 1a・1c、サブネット、ENI）",
 2: "D2 cidr-fixed-digits.png（完成 /workspace/diagrams/・IP は数字4つ、/ の数字＝前から何個固定か。/8・/16・/24）",
 3: "D3 subnet-reserved-5.png（完成・10.0.10.0/24 の予約5個と ENI）",
 4: "D4 subnet-rules-q2.png（完成・Q2 の A〜D を VPC に当てはめる）",
 5: "D5 eni-owners.png（完成・ENI を持つもの、ゲートウェイ型は ENI なし）",
 6: "D6 gateway-vs-interface-endpoint.png（完成・ゲートウェイ型とインターフェイス型の比較）",
 7: "D7 route-tables-per-subnet.png（完成・サブネットとルートテーブルの紐づけ、メイン）",
 8: "D8 main-route-table-trap.png（完成・メインルートテーブルの落とし穴）",
 9: "D9 cidr-inside-is-ok.png（完成 /workspace/diagrams/・VPC の中にサブネットが入るのは正しい）",
 10: "D10 cidr-overlap-ok.png（完成 /workspace/diagrams/・かぶらない例：VPC と本社、VPC 同士）",
 11: "D11 cidr-overlap-ng.png（完成 /workspace/diagrams/・かぶる例：VPC 同士、本社 /8。赤がかぶり）",
 21: "D21 cidr-overlap-ng-subnets.png（完成・サブネット同士のかぶり：10.0.10.○ 同士、10.0.○.○ と 10.0.10.○）",
 12: "D12 overlap-vpc-peering.png（完成・VPC 同士の OK と NG）",
 13: "D13 overlap-vpc-onprem.png（完成・VPC と本社の OK と NG）",
 14: "D14 overlap-summary（カード・4つの関係×OK例・NG例の表。図の依頼なし）",
 15: "D15 client-cidr-ng-cases.png（完成・クライアント CIDR の OK と NG）",
 16: "D16 client-vpn-two-az.png（完成・入口の ENI を 1a と 1c の2つに）",
 17: "D17 nat-per-az.png（完成・AZ ごとの NAT）",
 18: "D18 egress-only-igw-ipv6.png（完成・送信専用 IGW。NAT との比較）",
 19: "D19 s3-gateway-endpoint-routes.png（完成・S3 ゲートウェイ型）",
 20: "D20 interface-endpoint-ssm.png（完成・インターフェイス型エンドポイントと SG）",
}
def dz(*ns): return "使う図: " + " → ".join(D[n] for n in ns)
NOFIG = "使う図: なし（カード）"

def Q(n, topic, ans, a_lines, b_lines, c_lines, deeps, b_asset, c_asset, dchap, b_screen=None, c_screen=None, a_extra=2.5):
    p = "q%02d" % n
    S(id=p+"a", title="Q%d 問題文" % n, chapter="Q%d：%s" % (n, topic), q=n, extra=a_extra, asset=NOFIG + "（問題文カード）",
      screen=["章チップ「Q%d」。設問文（原文全文）＋ 選択肢カード A〜D 2×2、原文のまま。続けて5秒カウントダウン（%st）。" % (n, p)], lines=a_lines)
    S(id=p+"t", title="Q%d カウントダウン" % n, chapter=None, fixed=5.0, lines=[], asset=NOFIG + "（画面下端の5秒カウントダウン）",
      screen=["問題文を画面に残したまま、下端に5秒カウントダウン（5→1）。ナレーションなし。"])
    S(id=p+"b", title="Q%d 正解 %s" % (n, ans), chapter="Q%d 正解：%s" % (n, ans), answer_reveal=True, asset=b_asset,
      screen=b_screen or ["%s カードが中央へ、緑の「正解 %s」バッジ。ほかの3つは縮小して左に並び、赤い×。右に図。" % (ans, ans)], lines=b_lines)
    S(id=p+"c", title="Q%d 陥りやすいポイント" % n, chapter=None, asset=c_asset,
      screen=c_screen or ["つまずきやすい選択肢を再点灯して黄色い枠。一言注記。"], lines=c_lines)
    for i, (suf, title, asset, screen, lines) in enumerate(deeps):
        S(id=p+"d"+suf, title="Q%d 深掘り%s：%s" % (n, "①②③④⑤⑥⑦⑧"[i], title), chapter=("Q%d 深掘り：%s" % (n, dchap)) if i == 0 else None, asset=asset, screen=screen, lines=lines)

