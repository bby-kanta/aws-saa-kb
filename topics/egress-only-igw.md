---
slug: egress-only-igw
title: 送信専用インターネットゲートウェイ（IPv6）
domain: ネットワークセキュリティ
---

# 送信専用インターネットゲートウェイ（IPv6）

## 仕組みの要点

- AWS::EC2::EgressOnlyInternetGateway / aws_egress_only_internet_gateway（送信専用インターネットゲートウェイ）は、IPv6 で VPC からインターネットへの送信だけを許可し、外から開始される接続を受け付けません。
- ルートテーブルで ::/0 の宛先に指定します。IPv4 の NAT ゲートウェイに相当する役割です。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-26 に「不明」と回答しました。IPv6 にはプライベート IP の考え方がなく NAT を使わないため、専用のゲートウェイがある点を押さえます。

## 実際の会社だと

IPv6 対応を進めている会社では、プライベートサブネットのサーバーのパッチ取得用に送信専用インターネットゲートウェイを置きます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-25 | [Set 20 Q5](../sets/2026-11-25-set20.md) | 送信専用インターネットゲートウェイ（IPv6） | ❌（不明→C） |
| 2026-12-10 | [Set 31 Q6](../sets/2026-12-10-set31.md) | 送信専用インターネットゲートウェイ（IPv6） | ❌（A→C） |
<!-- AUTO:history:end -->

## 図


video04「VPC ネットワーク基礎」解説動画用の図（D18）。プライベートサブネットの EC2（IPv6、ENI）から ::/0 → aws_egress_only_internet_gateway。外から始まる通信は拒否される。IPv4 の aws_nat_gateway と対にして示す。

![送信専用インターネットゲートウェイ：IPv6 で、中から外への通信だけを通す](../diagrams/video04-egress-only-igw-ipv6.drawio.svg)

## 解説動画

Q9 の深掘り（IPv6 は公開が基本、外向きだけにするのが送信専用 IGW）で扱っています。

- [CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問](../videos/video04-vpc-network-basics/README.md)（[YouTube](https://youtu.be/-AvFs24zhHA)、公開、46:52。旧版: [youtu.be/xxKSO-Z9ggE](https://youtu.be/xxKSO-Z9ggE)）

## 関連トピック

- [NAT ゲートウェイ](nat-gateway.md)：IPv4 は NAT ゲートウェイ、IPv6 は送信専用 IGW
