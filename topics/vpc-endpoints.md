---
slug: vpc-endpoints
title: VPC エンドポイント（ゲートウェイ型・インターフェイス型）
domain: ネットワークセキュリティ
---

# VPC エンドポイント（ゲートウェイ型・インターフェイス型）

## 仕組みの要点

- AWS::EC2::VPCEndpoint / aws_vpc_endpoint（VPC エンドポイント）は、プライベートサブネットからインターネットに出ずに AWS サービスへ接続する仕組みです。
- ゲートウェイ型は S3 と DynamoDB だけが対象で、aws_route_table（ルートテーブル）にプレフィックスリストへのルートが追加されます。無料で、セキュリティグループは使えません。オンプレミスから VPN / Direct Connect 経由では使えません。
- インターフェイス型はサブネットに ENI（aws_network_interface）とプライベート IP を作ります。aws_security_group（セキュリティグループ）で 443 を許可し、private_dns_enabled（プライベート DNS）を true にすると通常のサービス名で接続できます。オンプレミスからも使えます。
- PolicyDocument / policy（エンドポイントポリシー）で、そのエンドポイントを通る呼び出しの Principal・Action・Resource を制限できます（例：自社バケットだけ）。
- バケット側では aws_s3_bucket_policy（バケットポリシー）の aws:SourceVpce / aws:SourceVpc で経路を限定します（→ [S3 バケットポリシー](s3-bucket-policy.md)）。

## よく混同する点・勘太さんの誤答傾向

- ゲートウェイ型とインターフェイス型の違い（ルートか ENI か、オンプレから使えるか）を問われる問題が多いです。Set 25 は未回答です。

## 実際の会社だと

本番 VPC には S3 のゲートウェイ型エンドポイントを標準で作り、エンドポイントポリシーで自社バケットだけに絞ります。踏み台の代わりに SSM Session Manager を使うため、ssm・ssmmessages・ec2messages のインターフェイス型エンドポイントを置きます。本社から Direct Connect 経由で S3 を使うときは、インターフェイス型の S3 エンドポイントを使います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 17 Q1](../sets/2026-11-21-set17.md) | S3 向けゲートウェイ型 VPC エンドポイント | ⭕ |
| 2026-11-25 | [Set 20 Q2](../sets/2026-11-25-set20.md) | ゲートウェイ型 VPC エンドポイント（DynamoDB） | ⭕ |
| 2026-12-01 | [Set 25 Q1](../sets/2026-12-01-set25.md) | VPC エンドポイントポリシーによるアクセス先の制限 | 未回答 |
| 2026-12-01 | [Set 25 Q2](../sets/2026-12-01-set25.md) | S3 バケットポリシーの aws:SourceVpce 条件 | 未回答 |
| 2026-12-01 | [Set 25 Q3](../sets/2026-12-01-set25.md) | インターフェイス型エンドポイントのセキュリティグループとプライベート DNS | 未回答 |
| 2026-12-01 | [Set 25 Q4](../sets/2026-12-01-set25.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | 未回答 |
| 2026-12-01 | [Set 25 Q5](../sets/2026-12-01-set25.md) | オンプレミスからの S3 プライベート接続（インターフェイス型エンドポイント） | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：ゲートウェイ型（ルートテーブル経由）とインターフェイス型（ENI 経由・オンプレから利用可）の比較図

## 関連トピック

- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：インターフェイス型エンドポイントの SG で 443 を許可
- [NAT ゲートウェイ](nat-gateway.md)：S3 / DynamoDB 宛てをエンドポイントに逃がして NAT の料金を減らす
- [AWS PrivateLink（エンドポイントサービス）](privatelink.md)：インターフェイス型エンドポイントは PrivateLink の仕組み
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：aws:SourceVpce でバケット側から経路を限定
- [AWS Direct Connect](direct-connect.md)：オンプレから S3 へはインターフェイス型を使う
