# YouTube 公開準備 — video04

- 動画ファイル: renders/video04_full.mp4
- サムネイル: thumbnail.png
- 公開設定: **非公開**でアップ。子ども向けではない。再生リストなし（公開切替は YouTube Studio）
- YouTube: https://youtu.be/-AvFs24zhHA（非公開、2026-12-15 アップ（draw.io 修正版）。説明欄は youtube_description_upload.txt の版）
- 前回の再構築版: https://youtu.be/HuEUIFI-ukQ（非公開、2026-12-15 アップ）
- 旧版: https://youtu.be/xxKSO-Z9ggE（公開、2026-12-14 アップ（新ルールの v2））

## タイトル

CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問

## 説明文

「10.0.0.0/16 から 10.0.10.0/24 を切り出す」「CIDR が重なると NG」と言われても、数字の何がかぶっているのか分からない。
そんな VPC ネットワークの基礎を、オリジナル問題と過去問の全 11 問で整理する特別回です。CIDR の例は /8・/16・/24 だけに絞り、数値を並べて OK と NG を比べます。

この動画で分かること
・CIDR の読み方（IP は 0〜255 の数字4つ、/ の数字は前から何個を固定するか）。/24 で使えるのは 256 − 予約5個 ＝ 251 個
・VPC の範囲をサブネットに切り分ける意味（AZ ごと・パブリックとプライベート）。VPC 自体は IP を持たず、IP を持つのは ENI
・ENI を持つサービス（EC2、RDS、ALB／NLB、インターフェイス型エンドポイント、NAT ゲートウェイ、Client VPN、Lambda の VPC 接続）と、持たないもの（ゲートウェイ型エンドポイントなど）
・ルートテーブル（サブネットごとに1つ、共有できる、紐づけがなければメインルートテーブル、ローカルルートといちばん細かい行が優先）
・CIDR の重複：サブネット同士、VPC 同士（ピアリング・Transit Gateway）、VPC と本社、Client VPN のクライアント CIDR の OK と NG
・Client VPN のクライアント CIDR と複数 AZ、AZ ごとの NAT ゲートウェイ、送信専用インターネットゲートウェイ（IPv6）
・ゲートウェイ型（S3）とインターフェイス型（SSM）の VPC エンドポイントの違い

構成図は VPC → サブネット → ENI まで描いています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。

▼ チャプター
0:00 タイトル
0:11 事前学習：IPの読み方、サブネット、ENI、ルートテーブル、重なり
5:41 Q1：/24 のサブネットに EC2 は何台入る？
6:30 Q1 正解：C
7:13 Q1 深掘り：サイダーの3つの大きさと、予約の5つ
8:38 Q2：サブネットはどう切る？
9:58 Q2 正解：B
10:43 Q2 深掘り：VPCの範囲を、重ならないように、AZごとに切る
12:12 Q3：ENIを作らないのはどれ？
12:58 Q3 正解：C
13:47 Q3 深掘り：ENIを持つもの、持たないもの
15:12 Q4：新しいサブネットのルートテーブルは？
16:29 Q4 正解：B
17:10 Q4 深掘り：ルートテーブルは、サブネットごとに作らなくてよい
18:33 Q5：つなぐVPC同士のCIDRが同じだったら？
19:43 Q5 正解：C
20:34 Q5 深掘り：何と何ならOK、何がNGか。数値で比べる
25:25 Q6：Client VPNのクライアントCIDRはどれ？
26:35 Q6 正解：C
27:05 Q6 深掘り：クライアントの範囲は、VPCとも本社とも、重ねない
28:47 Q7：Client VPNを、AZ障害でも使い続けるには？
29:47 Q7 正解：D
30:29 Q7 深掘り：入口はサブネットのENI、AZごとに1つ
32:12 Q8：NATゲートウェイは、AZごとに置く？
33:09 Q8 正解：B
33:48 Q8 深掘り：NATはパブリックに置き、ルートテーブルはAZごと
35:11 Q9：IPv6の外向きだけを許可するには？
36:11 Q9 正解：C
36:58 Q9 深掘り：IPv6は公開が基本。外向きだけにするのが送信専用IGW
38:47 Q10：S3へは、どの経路で行く？
39:50 Q10 正解：A
40:30 Q10 深掘り：ゲートウェイ型はENIなし。ルートテーブルの行を足す
41:49 Q11：インターフェイス型エンドポイントがつながらない
42:50 Q11 正解：A
43:36 Q11 深掘り：ENIにセキュリティグループ、名前はプライベートDNS
45:22 まとめ

▼ クレジット
VOICEVOX:ずんだもん
BGM：ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
BGM：鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
BGM：シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
BGM：稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
BGM：Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
BGM：Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
BGM：いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
BGM：鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
BGM：ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355

▼ 参考（AWS 公式ドキュメント）
・VPC の CIDR ブロック: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html
・サブネットのサイズ（予約される5つの IP）: https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html
・サブネットのルートテーブル: https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html
・ルートの優先順位: https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html
・VPC ピアリング: https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html
・Transit Gateway の VPC アタッチメント: https://docs.aws.amazon.com/vpc/latest/tgw/tgw-vpc-attachments.html
・NAT ゲートウェイ: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html
・プライベート NAT ゲートウェイ（重なるネットワーク）: https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/private-nat-gateway.html
・Client VPN: https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/what-is.html
・Client VPN と Transit Gateway: https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-tgw.html
・ゲートウェイ型エンドポイント: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
・PrivateLink の概念: https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html
・Lambda の VPC 接続: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html

#AWS #SAA #VPC #CIDR #サブネット #AWS認定
