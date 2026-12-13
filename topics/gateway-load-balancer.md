---
slug: gateway-load-balancer
title: Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）
domain: ネットワークセキュリティ
---

# Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）

## 仕組みの要点

- AWS::ElasticLoadBalancingV2::LoadBalancer / aws_lb（load_balancer_type = "gateway"、Gateway Load Balancer）は、ファイアウォールや IDS / IPS などの仮想アプライアンスを複数台並べて通信を振り分けます。リスナーのポート指定はなく、すべての IP パケットを GENEVE（UDP 6081 番）でカプセル化してアプライアンスに渡します。送信元・宛先 IP は書き換えません。aws_lb_target_group は protocol = "GENEVE"、port = 6081。
- ルートの送信先にするのは AWS::EC2::VPCEndpoint / aws_vpc_endpoint（vpc_endpoint_type = "GatewayLoadBalancer"、GWLB エンドポイント）です（aws_route の vpc_endpoint_id）。GWLB 自体や NLB、インターフェイス型エンドポイントはルートの送信先にできません。
- 公開は AWS::EC2::VPCEndpointService / aws_vpc_endpoint_service の gateway_load_balancer_arns と allowed_principals。PrivateLink の仕組みなので、別アカウントの VPC から TGW やピアリングなしで使えます。
- インターネットからの受信を検査するときは、aws_route_table を aws_internet_gateway に関連付け（aws_route_table_association の gateway_id、ゲートウェイルートテーブル）、「公開サブネットの CIDR → GWLB エンドポイント」と書きます。公開サブネットの 0.0.0.0/0 は GWLB エンドポイント、GWLB エンドポイントのサブネットの 0.0.0.0/0 はインターネットゲートウェイへ向け、行きと戻りをそろえます。
- Transit Gateway で検査用 VPC に集める場合、検査用 VPC の aws_ec2_transit_gateway_vpc_attachment で appliance_mode_support = "enable"（アプライアンスモード）にして、1 つの通信の行きと戻りを同じ AZ のアプライアンスに通します。
- 使い分け：既存のベンダー製ファイアウォールを使い続けたいなら GWLB ＋ アプライアンス、サーバーの運用を減らしたいなら AWS Network Firewall。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。
- 混同しやすい点（予想）：NLB や GWLB 自体をルートの送信先にできると考える／サブネット側のルートだけ変えて受信が検査されない／アプライアンスモードと GWLB のクロスゾーン負荷分散の取り違え。

## 実際の会社だと

セキュリティアカウントに検査用 VPC を作り、Terraform で aws_lb（gateway）と Palo Alto や Fortinet などの仮想アプライアンスの Auto Scaling グループを置きます。dev / 本番アカウントは共通基盤の Transit Gateway 経由か、自分の VPC の GWLB エンドポイント経由で通信を送ります。本番の公開 Web は、インターネットゲートウェイ → GWLB エンドポイント → ALB → ECS の順に流れるようルートを組みます。担当者は Okta → Identity Center → 踏み台ロール → セキュリティアカウントへスイッチロールしてログやルールを確認します。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-13 | [Set 32 Q1](../sets/2026-12-13-set32.md) | ベンダー製アプライアンスを冗長化して全通信を検査する（Gateway Load Balancer と GWLB エンドポイント） | 未回答 |
| 2026-12-13 | [Set 32 Q2](../sets/2026-12-13-set32.md) | インターネットからの受信をアプライアンスに通す（ゲートウェイルートテーブルと戻りの経路） | 未回答 |
| 2026-12-13 | [Set 32 Q3](../sets/2026-12-13-set32.md) | 検査用 VPC と Transit Gateway の行きと戻りの AZ（アプライアンスモード） | 未回答 |
| 2026-12-13 | [Set 32 Q4](../sets/2026-12-13-set32.md) | 運用を増やさずに外向きの通信をドメインと攻撃パターンで制限する（Network Firewall と GWLB の使い分け） | 未回答 |
| 2026-12-13 | [Set 32 Q5](../sets/2026-12-13-set32.md) | 別アカウントの VPC から検査用アプライアンスを使う（GWLB のエンドポイントサービスと allowed_principals） | 未回答 |
<!-- AUTO:history:end -->

## 図

- 作るなら：インターネットゲートウェイ → GWLB エンドポイント → ALB の受信経路と、3 つのルートテーブル（IGW 用・GWLB エンドポイントのサブネット用・ALB のサブネット用）の中身を書いた図
- 作るなら：Transit Gateway と 2 AZ の検査用 VPC で、アプライアンスモードなし（行きと戻りが別 AZ）とありの比較（別々の画像に分ける）

## 関連トピック

- [AWS Network Firewall](network-firewall.md)：マネージドの検査か、ベンダー製アプライアンスを GWLB で並べるかの使い分け
- [Transit Gateway](transit-gateway.md)：検査用 VPC に TGW で集めるときはアプライアンスモードが必要
- [AWS PrivateLink（エンドポイントサービス）](privatelink.md)：GWLB もエンドポイントサービスで別アカウントに公開する
