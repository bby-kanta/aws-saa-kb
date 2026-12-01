---
slug: directory-service
title: AWS Directory Service
domain: IAM・アクセス管理
---

# AWS Directory Service

## 仕組みの要点

- AWS Managed Microsoft AD（aws_directory_service_directory、type = MicrosoftAD）は、AWS 上に本物の Active Directory を作ります。オンプレ AD との信頼関係も結べます。
- AD Connector（type = ADConnector）は、認証をオンプレの AD に中継するだけで、AWS 側にディレクトリデータを持ちません。
- Simple AD（type = SimpleAD）は小規模・低コスト向けの互換ディレクトリです。
- IAM Identity Center の ID ソースに AD を指定できます。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-14 は「AD が分からない」として未回答でした。

## 実際の会社だと

オンプレに AD がある会社では、AWS 上の Windows サーバーのログインに AD Connector か Managed AD を使い、社員は今までと同じ ID でログインします。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-13 | [Set 6 Q1](../sets/2026-11-13-set6.md) | AWS Managed Microsoft AD | ❌（?→B） |
| 2026-11-13 | [Set 6 Q2](../sets/2026-11-13-set6.md) | AD Connector（オンプレ AD への中継） | 期限切れ |
| 2026-11-13 | [Set 6 Q3](../sets/2026-11-13-set6.md) | Simple AD（小規模・低コスト） | 期限切れ |
| 2026-11-13 | [Set 6 Q4](../sets/2026-11-13-set6.md) | Identity Center の ID ソースに AD を使う | 期限切れ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [フェデレーションと IAM Identity Center](identity-federation.md)：Identity Center の ID ソースに AD を使う
