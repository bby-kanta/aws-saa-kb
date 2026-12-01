---
slug: iam-audit-tools
title: IAM の監査ツール
domain: IAM・アクセス管理
---

# IAM の監査ツール

## 仕組みの要点

- IAM 認証情報レポート（credential report）は、全ユーザーのパスワード・アクセスキー・MFA の状態を CSV で出します。
- AWS::AccessAnalyzer::Analyzer / aws_accessanalyzer_analyzer（IAM Access Analyzer）は、外部アカウントや公開に開かれているリソースを検出します。
- 最終アクセス情報（last accessed）で使われていないサービスの権限を見つけ、最小権限に絞ります。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

四半期ごとの棚卸しで、認証情報レポートから 90 日使われていないアクセスキーを無効化します。Access Analyzer の検出結果は Security Hub に集約し、外部公開されたバケットがあればすぐに対応します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 4 Q2](../sets/2026-11-12-set4.md) | IAM 認証情報レポート | 期限切れ |
| 2026-11-12 | [Set 4 Q3](../sets/2026-11-12-set4.md) | IAM Access Analyzer（外部アクセスの検出） | 期限切れ |
| 2026-11-12 | [Set 4 Q5](../sets/2026-11-12-set4.md) | 最終アクセス情報で最小権限に絞る | 期限切れ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [IAM ユーザーとグループ](iam-users-groups.md)：認証情報レポートでユーザーとキーを棚卸し
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：Access Analyzer で外部公開されたバケットを検出
