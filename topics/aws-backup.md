---
slug: aws-backup
title: AWS Backup
domain: 高可用性・災害対策
---

# AWS Backup

## 仕組みの要点

- aws_backup_plan（バックアッププラン）でスケジュールと保持期間を決め、copy_action（コピールール）で別リージョンにもコピーします。
- aws_backup_selection（リソースの割り当て）でタグを指定すると、EBS・RDS・EFS などをまとめて対象にできます。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-21 に「各サービスの自動バックアップを個別に設定」を選びました。保持期間やコピー先を1か所で管理する要件は AWS Backup です。

## 実際の会社だと

backup=daily のタグを付けたリソースを自動で対象にし、大阪リージョンにもコピーします。監査対応のため、保持期間は Backup Vault Lock で消せないようにします。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-18 | [Set 12 Q1](../sets/2026-11-18-set12.md) | DR 戦略：バックアップと復元（AWS Backup のリージョン間コピー） | 期限切れ |
| 2026-11-19 | [Set 15 Q5](../sets/2026-11-19-set15.md) | AWS Backup | ❌（D→C） |
| 2026-12-07 | [Set 29 Q8](../sets/2026-12-07-set29.md) | AWS Backup | ❌（B→C） |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [DR 戦略と RTO・RPO](dr-strategies.md)：バックアップと復元の戦略
