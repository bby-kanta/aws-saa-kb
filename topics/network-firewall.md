---
slug: network-firewall
title: AWS Network Firewall
domain: ネットワークセキュリティ
---

# AWS Network Firewall

## 仕組みの要点

- AWS::NetworkFirewall::Firewall / aws_networkfirewall_firewall は、VPC の通信経路に置くマネージドのファイアウォールです。
- ドメイン名での許可・拒否（allowlist）や、Suricata 形式の IPS ルールで VPC を出入りする通信を検査します。ルートテーブルで通信をファイアウォールのエンドポイントに通します。
- ステートフルなドメインリストでは、HTTPS の場合は TLS の SNI（クライアントが提示するホスト名）、HTTP の場合は Host ヘッダを見てドメインを判定します（[公式ドキュメント](https://docs.aws.amazon.com/network-firewall/latest/developerguide/stateful-rule-groups-domain-names.html)）。仮想ホスト形式の S3 では `bucket.s3.region.amazonaws.com` が SNI に出るため、ホスト名単位の許可・拒否はできます。パス形式の SNI は `s3.region.amazonaws.com` になり、バケット名は出ません。
- ゲートウェイ型の aws_vpc_endpoint（VPC エンドポイント）は、aws_route_table（ルートテーブル）でプレフィックスリストをエンドポイントに向けます。同じ VPC でインターネット向けに Network Firewall を通す構成でも、通常この S3 通信はファイアウォールを経由しません。公式のコスト最適化でも、S3 / DynamoDB はゲートウェイ型エンドポイントを使い、Network Firewall に流さないことが推奨されています。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

検査用 VPC に Network Firewall を置き、Transit Gateway 経由で全 VPC の外向き通信を通して、許可したドメイン以外への通信を止めます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-26 | [Set 21 Q3](../sets/2026-11-26-set21.md) | Network Firewall のドメイン制御 | ⭕ |
| 2026-12-13 | [Set 32 Q4](../sets/2026-12-13-set32.md) | 運用を増やさずに外向きの通信をドメインと攻撃パターンで制限する（Network Firewall と GWLB の使い分け） | 未回答 |
<!-- AUTO:history:end -->

## 図

ゲートウェイ型エンドポイント経由の S3 通信と、ドメインリスト（SNI）の関係は次の図の補足を参照してください。

![S3 ゲートウェイ型エンドポイントと L3/L4・L7 の判定](../diagrams/s3-gateway-endpoint-l3-l4-vs-policy.drawio.svg)

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

- 作るなら（追加）：Network Firewall を経由するルーティングの図

## 関連トピック

- [Transit Gateway](transit-gateway.md)：検査用 VPC に TGW 経由で通信を集める
- [AWS WAF](waf.md)：HTTP の検査（WAF）と VPC の経路上の検査（Network Firewall）
- [VPC Traffic Mirroring](traffic-mirroring.md)：IDS / IPS での検査の使い分け
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：ゲートウェイ型への経路は通常 Network Firewall を通らない。バケット単位の制限はエンドポイントポリシーで行う
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：セキュリティグループとネットワーク ACL は IP とポートだけを見る。ドメインリストは SNI を見られる
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：TLS 検査なしでは SNI まで。中身を見るには検査（終端に近い処理）が必要
- [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](gateway-load-balancer.md)：ベンダー製アプライアンスを使うなら GWLB、運用を減らすなら Network Firewall
