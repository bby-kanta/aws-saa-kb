---
slug: network-firewall
title: AWS Network Firewall
domain: ネットワークセキュリティ
---

# AWS Network Firewall

## 仕組みの要点

- AWS::NetworkFirewall::Firewall / aws_networkfirewall_firewall は、VPC の通信経路に置くマネージドのファイアウォールです。
- ドメイン名での許可・拒否（allowlist）や、Suricata 形式の IPS ルールで VPC を出入りする通信を検査します。ルートテーブルで通信をファイアウォールのエンドポイントに通します。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

検査用 VPC に Network Firewall を置き、Transit Gateway 経由で全 VPC の外向き通信を通して、許可したドメイン以外への通信を止めます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-26 | [Set 21 Q3](../sets/2026-11-26-set21.md) | Network Firewall のドメイン制御 | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：Network Firewall を経由するルーティングの図

## 関連トピック

- [Transit Gateway](transit-gateway.md)：検査用 VPC に TGW 経由で通信を集める
- [AWS WAF](waf.md)：HTTP の検査（WAF）と VPC の経路上の検査（Network Firewall）
- [VPC Traffic Mirroring](traffic-mirroring.md)：IDS / IPS での検査の使い分け
