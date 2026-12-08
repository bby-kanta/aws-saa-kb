---
slug: aws-config
title: AWS Config（設定履歴）
domain: ネットワークセキュリティ
---

# AWS Config（設定履歴）

## 仕組みの要点

- AWS::Config::ConfigurationRecorder / aws_config_configuration_recorder（設定レコーダー）は、リソースの設定が「いつ、どのように変わったか」の履歴を記録します。
- aws_config_config_rule（Config ルール）で、設定がルールに合っているかを継続的に評価できます。

## よく混同する点・勘太さんの誤答傾向

- 調査の順番では、Reachability Analyzer で止めている設定を特定した後に、その設定がいつ変わったかを Config で確認します。

## 実際の会社だと

本番の通信が急に拒否されたら、Config のタイムラインでセキュリティグループがいつ変わったかを確認し、その時刻を CloudTrail で調べます。Config は Organizations 全体で有効にし、ログ集約アカウントに集めます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-30 | [Set 23 Q1](../sets/2026-11-30-set23.md) | Config と CloudTrail・フローログ・詳細モニタリングの違い（設定変更の履歴） | ⭕ |
| 2026-11-30 | [Set 23 Q5](../sets/2026-11-30-set23.md) | 疎通できないときの調査の順番（フローログ REJECT → Reachability Analyzer → Config → CloudTrail） | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [VPC フローログ](vpc-flow-logs.md)：フローログは通信、Config は設定の変更履歴
- [VPC Reachability Analyzer](reachability-analyzer.md)：止めている設定を特定した後、いつ変わったかを Config で見る
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：いつ変わったか（Config）の後に、誰が変えたか（CloudTrail）
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：Security Hub のセキュリティ標準と Firewall Manager は、Config の有効化が前提
