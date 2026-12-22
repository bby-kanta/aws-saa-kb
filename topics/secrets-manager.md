---
slug: secrets-manager
title: AWS Secrets Manager
domain: データ保護・暗号化
---

# AWS Secrets Manager

## 仕組みの要点

- AWS::SecretsManager::Secret / aws_secretsmanager_secret（シークレット）に DB のパスワードなどを保存し、aws_secretsmanager_secret_rotation（自動ローテーション）で定期的に変更できます。RDS とはローテーションの仕組みが用意されています。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

アプリは起動時に Secrets Manager からパスワードを取得し、ソースコードや環境変数に平文で置きません。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 17 Q4](../sets/2026-11-21-set17.md) | Secrets Manager による RDS パスワードの自動ローテーション | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [Aurora の高可用性と RDS Proxy](aurora-ha.md)：DB のパスワードを自動ローテーション
- [AWS KMS（キー・キーポリシー・エンベロープ暗号化）](kms.md)：シークレットの暗号化に使うキー
