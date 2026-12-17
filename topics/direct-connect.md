---
slug: direct-connect
title: AWS Direct Connect
domain: ネットワークセキュリティ
---

# AWS Direct Connect

## 仕組みの要点

- AWS::DirectConnect::Connection / aws_dx_connection（Direct Connect）は、本社やデータセンターと AWS を専用線でつなぎます。帯域が安定し遅延も小さいですが、開通まで数週間〜数か月かかります。
- 既定では暗号化されません。暗号化するには Direct Connect の上に Site-to-Site VPN を重ねるか、MACsec（レイヤー2の暗号化）を使います。
- aws_dx_private_virtual_interface（Private 仮想インターフェイス）は VPC へ、aws_dx_public_virtual_interface（パブリック仮想インターフェイス）は AWS の公開エンドポイントへ、Transit 仮想インターフェイスは Transit Gateway へ接続します。
- aws_dx_gateway（Direct Connect ゲートウェイ）を使うと、1本の接続から複数リージョン・複数アカウントの VPC に接続できます。

## よく混同する点・勘太さんの誤答傾向

- 勘太さんは「オンプレとの接続は苦手」と自己申告しています（2026-12-01）。
- 2026-12-01 に、1本の DX で複数リージョンの VPC につなぐ方法を「不明」と回答しました。答えは Direct Connect ゲートウェイです。
- 2026-12-05 に、接続後の名前解決（Route 53 Resolver）を「苦手部門」と自己申告しました（set 26 Q1、未選択）。Direct Connect で IP の疎通ができていても、本社からプライベートホストゾーンを引くにはインバウンドの aws_route53_resolver_endpoint への転送が必要です。詳細は [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)。

## 実際の会社だと

本社と、東京・大阪にある dev / 本番アカウントの VPC を、Direct Connect ゲートウェイでまとめて接続します。金融系など暗号化が必要な場合は、その上に VPN を重ねます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-30 | [Set 24 Q2](../sets/2026-11-30-set24.md) | Direct Connect の暗号化 | ⭕ |
| 2026-11-30 | [Set 24 Q3](../sets/2026-11-30-set24.md) | Direct Connect gateway | ❌（不明→D） |
| 2026-12-03 | [Set 26 Q1](../sets/2026-12-03-set26.md) | 本社からプライベートホストゾーンを引く（インバウンド Resolver エンドポイント） | ❌（未回答→D） |
| 2026-12-06 | [Set 28 Q4](../sets/2026-12-06-set28.md) | 本社からプライベートホストゾーンを引く（インバウンド Resolver エンドポイント） | ❌（B→D） |
| 2026-12-18 | [Set 33 Q6](../sets/2026-12-18-set33.md) | Direct Connect gateway | 未回答 |
<!-- AUTO:history:end -->

## 図

![Q4：オンプレから app.internal を引く（インバウンドエンドポイント）](../diagrams/q4-resolver-inbound.drawio.svg)

専用線は DNS の問い合わせ（UDP/TCP 53）も運ぶ通り道です。疎通できても、プライベートホストゾーンを引くにはインバウンドエンドポイントへの転送が必要です（[Route 53 Resolver](route53-resolver.md)）。

- 作るなら：本社 → DX ロケーション → Direct Connect ゲートウェイ → 東京・大阪の複数 VPC（Private VIF）と、Transit VIF → TGW の比較図

## 関連トピック

- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：オンプレから S3 へはインターフェイス型を使う
- [Transit Gateway](transit-gateway.md)：Transit VIF で DX を TGW につなぐ
- [Site-to-Site VPN](site-to-site-vpn.md)：インターネット経由の IPsec と専用線の使い分け、DX の上に VPN を重ねる暗号化
- [リージョン間の複製](cross-region-replication.md)：DX ゲートウェイで複数リージョンにつなぐ
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：専用線で疎通できても、本社からプライベートホストゾーンを引くにはインバウンドエンドポイントへの転送が必要
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](vpc-basics.md)：CIDR の読み方、サブネット、ENI、ルートテーブル、CIDR の重複の基礎
