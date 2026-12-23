- 動画ファイル: renders/video05_dns_firewall_full.mp4
- サムネイル: thumbnail.png
- 公開設定: **非公開**でアップ。子ども向けではない。再生リストなし。確認後に YouTube Studio で公開へ切り替える
- YouTube: https://youtu.be/oNgEsyuAFnI（非公開、2026-12-23 アップ）
- YouTube Studio: https://studio.youtube.com/video/oNgEsyuAFnI/edit

## タイトル

外向きのDNSはDNS Firewallで守る｜Route 53 Resolver DNS Firewallの許可リスト・すり抜け対策・一元管理の5問

## 説明文

Route 53 Resolver DNS Firewall は、VPC から外へ向かう DNS の名前解決をドメイン名単位で制御する仕組みです。
AWS SAA レベルの5問を解きながら、許可リストの作り方、外部 DNS への直接問い合わせによるすり抜け、障害時のフェイルオープン、Organizations 全体への適用を整理します。

この動画で分かること
- Route 53 Resolver（Amazon Provided DNS）と DNS Firewall の関係。VPC の +2 と 169.254.169.253
- ドメインリスト、ルール、ルールグループ。ALLOW / ALERT / BLOCK と NODATA / NXDOMAIN / OVERRIDE
- 許可リスト方式は承認済みドメインの ALLOW を先、* の BLOCK を後に置く。どのルールにも一致しなければ既定では許可
- WAF、Network Firewall、GuardDuty との使い分け
- 外部 DNS への直接問い合わせは Resolver を通らないため、VPC 外への UDP / TCP 53 番を SG と NACL で抑える
- サブネットの予約 IP、TCP と UDP、DHCP と /etc/resolv.conf、DNS over HTTPS の補足
- フェイルクローズが既定。可用性を優先する VPC ではフェイルオープン
- RAM は共有だけ、Firewall Manager は Organizations 全体への自動適用と逸脱の検出

実務の構成図は VPC → サブネット → ENI まで描いています。

▼ チャプター
0:00 タイトル
0:14 事前学習：Route 53 Resolver DNS Firewallの仕組み・許可リスト・適用範囲・使い分け
5:01 Q1：既知の悪意あるドメインへの名前解決をブロックする
6:23 Q1 正解：B
7:25 Q1 深掘り：WAFとの担当の違い、マネージドドメインリスト、実務の構成
9:36 Q2：承認済みドメイン以外の名前解決をすべて拒否する
10:50 Q2 正解：D
11:47 Q2 深掘り：優先度の順番、既定は許可、DNSトンネリング対策
13:26 Q3：外部DNSへの直接問い合わせによるすり抜けを防ぐ
14:50 Q3 正解：A
16:03 Q3 深掘り：すり抜けの経路、DNSの基礎、対策、実務の構成
24:08 Q4：DNS Firewallの障害時も名前解決を続ける
25:14 Q4 正解：C
26:06 Q4 深掘り：フェイルクローズとフェイルオープン、使い分け
27:04 Q5：Organizations全体にDNS Firewallを自動適用する
28:29 Q5 正解：B
29:32 Q5 深掘り：RAMとFirewall Managerの違い、実務での一元適用
30:45 まとめ

▼ 参考にした AWS 公式ドキュメント
Route 53 Resolver DNS Firewall
https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall.html

DNS Firewall の動作
https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-overview.html

DNS Firewall VPC configuration
https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-vpc-configuration.html

Amazon VPC の DNS
https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html

DHCP オプションセット
https://docs.aws.amazon.com/vpc/latest/userguide/VPC_DHCP_Options.html

DNS の制約と動作
https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/DNSBehavior.html

Firewall Manager の DNS Firewall ポリシー
https://docs.aws.amazon.com/waf/latest/developerguide/dns-firewall-policies.html

▼ クレジット
音声：VOICEVOX:ずんだもん
BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355
BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
BGM：稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
BGM：ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
BGM：鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
BGM：いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
BGM：ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
BGM：Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
BGM：鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
BGM：Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
BGM：シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
