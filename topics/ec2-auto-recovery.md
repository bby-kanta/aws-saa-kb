---
slug: ec2-auto-recovery
title: EC2 の自動復旧
domain: 高可用性・災害対策
---

# EC2 の自動復旧

## 仕組みの要点

- CloudWatch アラーム（aws_cloudwatch_metric_alarm）で StatusCheckFailed_System を監視し、recover アクションを付けると、ハードウェア障害時に同じインスタンス ID・IP のまま別のホストで再起動します。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

Auto Scaling にできない、IP を固定した古いライセンスサーバーなどで使います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 18 Q4](../sets/2026-11-21-set18.md) | EC2 の自動復旧（CloudWatch アラームの recover アクション） | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [Auto Scaling のヘルスチェックとスケーリング](auto-scaling.md)：ASG で入れ替えるか、同じインスタンスのまま復旧するか
