---
slug: site-to-site-vpn
title: Site-to-Site VPN
domain: ネットワークセキュリティ
---

# Site-to-Site VPN

## 仕組みの要点

- AWS::EC2::VPNConnection / aws_vpn_connection（Site-to-Site VPN）は、インターネット経由で IPsec（暗号化通信）のトンネルを張り、本社と VPC をつなぎます。トンネルは冗長化のため常に2本できます。数分〜数時間で使い始められます。
- AWS 側の入口は AWS::EC2::VPNGateway / aws_vpn_gateway（仮想プライベートゲートウェイ）か aws_ec2_transit_gateway（Transit Gateway）、本社側のルーターは AWS::EC2::CustomerGateway / aws_customer_gateway（カスタマーゲートウェイ）として登録します。
- VPN が UP でも、VPC 側の aws_route_table に本社宛てのルートがないと通信は届きません。aws_vpn_gateway_route_propagation（ルート伝播）を有効にするか、静的ルートを追加します。
- 1トンネルあたりの帯域は約 1.25 Gbps が上限です。Transit Gateway に接続して ECMP を使うと合計帯域を増やせます。

## よく混同する点・勘太さんの誤答傾向

- 勘太さんは「オンプレとの接続は苦手」と自己申告しています（2026-12-01）。
- 2026-12-01 に、VPN の帯域を増やす方法を「不明」と回答しました（Transit Gateway ＋ ECMP）。
- 2026-12-05 に、接続後の名前解決（Route 53 Resolver）を「苦手部門」と自己申告しました（set 26 Q2、未選択）。Site-to-Site VPN で IP の疎通ができていても、VPC 内から社内ドメインを引くにはアウトバウンドの aws_route53_resolver_endpoint と転送ルールの関連付けが必要です。詳細は [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)。

## 実際の会社だと

まず Site-to-Site VPN で本社と dev アカウントの VPC をつないで検証し、要件が固まったら Direct Connect を導入して、VPN はバックアップ回線として残します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-30 | [Set 24 Q1](../sets/2026-11-30-set24.md) | Site-to-Site VPN の位置づけ | ⭕ |
| 2026-11-30 | [Set 24 Q4](../sets/2026-11-30-set24.md) | VPN の経路伝播 | ⭕ |
| 2026-11-30 | [Set 24 Q5](../sets/2026-11-30-set24.md) | Transit Gateway と VPN の ECMP | ❌（不明→C） |
| 2026-12-03 | [Set 26 Q2](../sets/2026-12-03-set26.md) | VPC から社内ドメインを引く（アウトバウンドエンドポイントと転送ルール） | ❌（未回答→A） |
| 2026-12-18 | [Set 33 Q7](../sets/2026-12-18-set33.md) | Transit Gateway と VPN の ECMP | ❌（A→C） |
| 2026-12-22 | [Set 34 Q7](../sets/2026-12-22-set34.md) | VPC から社内ドメインを引く（アウトバウンドエンドポイントと転送ルール） | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：本社ルーター（カスタマーゲートウェイ）→ IPsec トンネル2本 → 仮想プライベートゲートウェイ / Transit Gateway → VPC ルートテーブル（伝播）の図

## 関連トピック

- [Transit Gateway](transit-gateway.md)：VPN を TGW に接続し ECMP で帯域を増やす
- [AWS Direct Connect](direct-connect.md)：インターネット経由の IPsec と専用線の使い分け、DX の上に VPN を重ねる暗号化
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：VPN が UP でも届かないときの確認先
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：VPN で疎通できても、名前解決の転送先は別途用意する
- [AWS Client VPN（在宅の社員の PC から VPC に接続する）](client-vpn.md)：拠点同士は Site-to-Site VPN、在宅の社員の PC 1 台ずつは Client VPN
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](vpc-basics.md)：CIDR の読み方、サブネット、ENI、ルートテーブル、CIDR の重複の基礎
