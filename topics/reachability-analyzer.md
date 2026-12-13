---
slug: reachability-analyzer
title: VPC Reachability Analyzer
domain: ネットワークセキュリティ
---

# VPC Reachability Analyzer

## 仕組みの要点

- AWS::EC2::NetworkInsightsPath / aws_ec2_network_insights_path（分析パス）に送信元と宛先を指定し、分析（aws_ec2_network_insights_analysis）を実行すると、設定情報だけから到達できるかを調べます。試験用のパケットは流しません。
- 到達できない場合は、止めている aws_security_group・aws_network_acl・aws_route_table などの部品が示されます。
- 本番環境で通信を流さずに原因の設定を特定したいときに使います。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-30 に2回、Trusted Advisor を選びました（Set 22 と Set 23）。Trusted Advisor は広く開いたポートなどの一般的なチェックで、2つのリソース間の経路は分析できません（混同2回で苦手確定）。
- 「試験用のパケットを流さずに、設定のどこで止まるかを特定する」と出てきたら Reachability Analyzer です。

## 実際の会社だと

Okta からスイッチロールして本番を確認し、「Transit Gateway 経由で共通基盤に届かない」となったら、まず Reachability Analyzer で分析します。ルート漏れかセキュリティグループの不足かを、数分で切り分けられます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-29 | [Set 22 Q3](../sets/2026-11-29-set22.md) | Reachability Analyzer による経路の検証 | ❌（C→D） |
| 2026-11-30 | [Set 23 Q3](../sets/2026-11-30-set23.md) | Reachability Analyzer による経路の検証（パケットを流さない分析） | ❌（D→A） |
| 2026-11-30 | [Set 23 Q5](../sets/2026-11-30-set23.md) | 疎通できないときの調査の順番（フローログ REJECT → Reachability Analyzer → Config → CloudTrail） | ⭕ |
| 2026-12-13 | [Set 32 Q6](../sets/2026-12-13-set32.md) | Reachability Analyzer による経路の検証 | 未回答 |
| 2026-12-13 | [Set 32 Q7](../sets/2026-12-13-set32.md) | Reachability Analyzer による経路の検証（パケットを流さない分析） | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：送信元 ENI → SG → NACL → ルートテーブル → TGW → 宛先の各ホップで、どこで止まるかを示す分析結果のイメージ図

## 関連トピック

- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：分析で止めている SG / NACL を特定する
- [Transit Gateway](transit-gateway.md)：TGW 経由の経路も分析できる
- [VPC フローログ](vpc-flow-logs.md)：REJECT を見た後、パケットを流さずに原因の設定を特定
- [AWS Config（設定履歴）](aws-config.md)：止めている設定を特定した後、いつ変わったかを Config で見る
