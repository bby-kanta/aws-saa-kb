---
slug: nat-gateway
title: NAT ゲートウェイ
domain: ネットワークセキュリティ
---

# NAT ゲートウェイ

## 仕組みの要点

- AWS::EC2::NatGateway / aws_nat_gateway（NAT ゲートウェイ）はパブリックサブネットに置き、プライベートサブネットのルートテーブルで 0.0.0.0/0 の宛先にします。
- 外向きの通信だけを可能にし、インターネット側からの接続は受け付けません。AZ ごとに置くと AZ 障害に強くなります。
- IPv6 の場合は NAT ゲートウェイではなく [送信専用インターネットゲートウェイ](egress-only-igw.md) を使います。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

本番は AZ ごとに NAT ゲートウェイを置き、dev はコストを抑えるため 1 つだけにします。S3 や DynamoDB への通信は VPC エンドポイントに逃がして、NAT のデータ処理料金を減らします。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-25 | [Set 20 Q1](../sets/2026-11-25-set20.md) | NAT ゲートウェイの配置とルート | ⭕ |
| 2026-11-29 | [Set 22 Q4](../sets/2026-11-29-set22.md) | NAT ゲートウェイの配置とルート | ⭕ |
<!-- AUTO:history:end -->

## 図


video04「VPC ネットワーク基礎」解説動画用の図（D17）。aws_nat_gateway はパブリックサブネットに ENI と Elastic IP（aws_eip）を持つ。プライベートサブネットのルートテーブルは同じ AZ の NAT へ向ける。NAT が 1 つだけだと、その AZ の障害で別の AZ のプライベートサブネットも外に出られない。

![NAT ゲートウェイは AZ ごとに置く：1 つだけだと、その AZ の障害で全部止まる](../diagrams/video04-nat-per-az.drawio.svg)

## 解説動画

Q8 の深掘り（NAT ゲートウェイはパブリックサブネットに AZ ごと、ルートテーブルも AZ ごと）で扱っています。

- [CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問](../videos/video04-vpc-network-basics/README.md)（[YouTube](https://youtu.be/-AvFs24zhHA)、公開、46:52。旧版: [youtu.be/xxKSO-Z9ggE](https://youtu.be/xxKSO-Z9ggE)）

## 関連トピック

- [送信専用インターネットゲートウェイ（IPv6）](egress-only-igw.md)：IPv4 は NAT ゲートウェイ、IPv6 は送信専用 IGW
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：S3 / DynamoDB 宛てをエンドポイントに逃がして NAT の料金を減らす
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：NAT のない VPC では SSM 用のインターフェイス型エンドポイントで代える
- [AWS Client VPN（在宅の社員の PC から VPC に接続する）](client-vpn.md)：スプリットトンネルを使わないと、在宅の PC のインターネット通信も NAT ゲートウェイを通る
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](vpc-basics.md)：CIDR の読み方、サブネット、ENI、ルートテーブル、CIDR の重複の基礎
