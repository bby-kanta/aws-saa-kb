---
slug: transit-gateway
title: Transit Gateway
domain: ネットワークセキュリティ
---

# Transit Gateway

## 仕組みの要点

- AWS::EC2::TransitGateway / aws_ec2_transit_gateway（Transit Gateway）は、多数の VPC や VPN・Direct Connect をハブ＆スポーク型でつなぎます。VPC ピアリングのような網の目の接続が不要になります。
- aws_ec2_transit_gateway_route_table（TGW ルートテーブル）で、どの接続同士を通信させるかを分けられます。
- Site-to-Site VPN を Transit Gateway に接続すると、ECMP（等コストの複数経路への分散）で複数トンネルに分散し、1トンネル約 1.25 Gbps の上限を超える帯域を得られます。仮想プライベートゲートウェイ終端では ECMP は使えません。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-01 に、VPN の帯域を増やす方法を「不明」と回答しました。帯域を増やすのは Transit Gateway ＋ ECMP です。

## 実際の会社だと

共通基盤アカウントに Transit Gateway を置き、RAM（リソース共有）で dev / 本番アカウントの VPC を接続します。本社との VPN / Direct Connect も Transit Gateway に集約します。

## 勘太さんの質問と回答

### VPN の ECMP で帯域を増やす（Set 33 Q7）（2026-12-22）

![Transit Gateway 終端の Site-to-Site VPN と ECMP](../diagrams/set33-q7-tgw-vpn-ecmp.drawio.svg)

- aws_ec2_transit_gateway（Transit Gateway）に aws_vpn_connection（VPN 接続）を接続し、vpn_ecmp_support（VPN の ECMP サポート）を `enable` にして BGP の動的ルーティングを使うと、複数のトンネルに通信を分けて流せます。VPN 接続2本でトンネルは4本、理論上は約 5 Gbps です。1フローは約 1.25 Gbps が上限のままです。
- aws_vpn_gateway（仮想プライベートゲートウェイ）に接続した VPN では ECMP は使えません。詳しい比較は [Site-to-Site VPN](site-to-site-vpn.md) の「Set 33 Q7：VPN の帯域を 1.25 Gbps より増やすには（Transit Gateway と ECMP）（2026-12-22）」を参照してください。
- Transit Gateway と VPC は aws_ec2_transit_gateway_vpc_attachment（TGW の VPC アタッチメント）でつなぎます。アタッチメントを作ると、指定したサブネット（アベイラビリティーゾーンごとに1つ）に ENI が作られ、VPC と Transit Gateway のあいだの通信はこの ENI を通ります。
- 実際の会社だと：共通基盤アカウントの Transit Gateway に本社との VPN 接続を2本つなぎ、dev と本番の VPC をそれぞれ aws_ec2_transit_gateway_vpc_attachment（TGW の VPC アタッチメント）で接続して、本社からの通信を複数のトンネルに分けて流します。
- 根拠：https://docs.aws.amazon.com/vpn/latest/s2svpn/scaling-vpn-bandwidth.html 、https://docs.aws.amazon.com/vpc/latest/tgw/tgw-vpc-attachments.html

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-25 | [Set 20 Q4](../sets/2026-11-25-set20.md) | Transit Gateway によるハブ＆スポーク | ⭕ |
| 2026-11-30 | [Set 24 Q5](../sets/2026-11-30-set24.md) | Transit Gateway と VPN の ECMP | ❌（不明→C） |
| 2026-12-13 | [Set 32 Q3](../sets/2026-12-13-set32.md) | 検査用 VPC と Transit Gateway の行きと戻りの AZ（アプライアンスモード） | ❌（C→D） |
| 2026-12-18 | [Set 33 Q7](../sets/2026-12-18-set33.md) | Transit Gateway と VPN の ECMP | ❌（A→C） |
<!-- AUTO:history:end -->

## 図

- 検査用 VPC と TGW（事前学習の図）：
  - ![アプライアンスモードなし（事前学習）](../diagrams/set32-pre-tgw-inspection-no-appliance-mode.drawio.svg)
  - ![アプライアンスモードあり（事前学習）](../diagrams/set32-pre-tgw-inspection-appliance-mode.drawio.svg)
  - 解説は [Gateway Load Balancer と検査用 VPC](gateway-load-balancer.md) の「図」を参照
- ![Transit Gateway 終端の Site-to-Site VPN と ECMP：2本の VPN 接続、合計4本のトンネルへ分散する構成](../diagrams/set33-q7-tgw-vpn-ecmp.drawio.svg)
  - 解説は「勘太さんの質問と回答」の「VPN の ECMP で帯域を増やす（Set 33 Q7）」を参照

## 関連トピック

- [AWS PrivateLink（エンドポイントサービス）](privatelink.md)：サービス単位の公開か、VPC 同士の接続か
- [Site-to-Site VPN](site-to-site-vpn.md)：VPN を TGW に接続し ECMP で帯域を増やす
- [AWS Direct Connect](direct-connect.md)：Transit VIF で DX を TGW につなぐ
- [VPC Traffic Mirroring](traffic-mirroring.md)：別アカウントのミラーターゲットへ TGW 経由で複製を送る
- [VPC Reachability Analyzer](reachability-analyzer.md)：TGW 経由の経路も分析できる
- [AWS Network Firewall](network-firewall.md)：検査用 VPC に TGW 経由で通信を集める
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：複数 VPC を TGW でつないでも、転送ルールは使う VPC ごとに関連付けが必要
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](vpc-basics.md)：CIDR の読み方、サブネット、ENI、ルートテーブル、CIDR の重複の基礎
- [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](gateway-load-balancer.md)：検査用 VPC のアタッチメントでアプライアンスモードを有効にする
