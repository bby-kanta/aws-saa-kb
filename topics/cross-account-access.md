---
slug: cross-account-access
title: クロスアカウントアクセスと外部 ID
domain: IAM・アクセス管理
---

# クロスアカウントアクセスと外部 ID

## 仕組みの要点

- 別アカウントのロールを使うには、ロールの信頼ポリシーで相手アカウントを許可し、相手側は sts:AssumeRole（ロールを引き受ける API）を呼びます。
- 別アカウントの S3 を直接読む場合は、呼び出し側の IAM ポリシーと、バケットポリシーの両方で許可が必要です。
- 別アカウントの SQS へ SendMessage する場合も同じで、送り側のアイデンティティベースのポリシーと、受け側のキューポリシーの両方で Allow します。
- 外部の SaaS 事業者にロールを引き受けさせるときは、信頼ポリシーの Condition に sts:ExternalId（外部 ID）を付け、混乱した代理問題を防ぎます。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-16 に、外部 ID の代わりに権限境界を選びました。権限境界は「できることの上限」で、「誰の依頼として引き受けたか」の確認にはなりません。

## 実際の会社だと

監視 SaaS（Datadog など）を導入するとき、事業者が発行した外部 ID を条件に付けたロールを本番アカウントに作ります。社員の dev / 本番への移動は、Okta → 入口ロール → スイッチロールで同じ AssumeRole の仕組みを使います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 2 Q4](../sets/2026-11-12-set2.md) | クロスアカウントのAssumeRole（信頼ポリシー） | ⭕ |
| 2026-11-12 | [Set 3 Q4](../sets/2026-11-12-set3.md) | クロスアカウントのリソースアクセス（IAMポリシー＋バケットポリシー） | 期限切れ |
| 2026-11-14 | [Set 7 Q4](../sets/2026-11-14-set7.md) | クロスアカウントのリソースアクセス（IAMポリシー＋バケットポリシー） | ⭕ |
| 2026-11-16 | [Set 8 Q4](../sets/2026-11-16-set8.md) | 外部ID（sts:ExternalId）と混乱した代理問題 | ❌（D→A） |
| 2026-11-17 | [Set 10 Q6](../sets/2026-11-17-set10.md) | 外部ID（sts:ExternalId）と混乱した代理問題 | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：SaaS 事業者 → 顧客アカウントのロール（外部 ID 付き）の AssumeRole の流れ図

## 関連トピック

- [IAM ロールとインスタンスプロファイル](iam-roles.md)：AssumeRole で別アカウントのロールを使う
- [権限境界（Permissions Boundary）](permissions-boundary.md)：外部 ID の代わりにはならない（誤答で混同）
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：別アカウントからの S3 アクセスは両側の許可が必要
- [フェデレーションと IAM Identity Center](identity-federation.md)：入口アカウントの AWSReservedSSO_* ロールからスイッチロールで dev / 本番へ移る
- [Amazon SQS](sqs.md)：別アカウントのキューへ送るときも、アイデンティティとキューポリシーの両方の Allow が必要
- [EventBridge Pipes](eventbridge-pipes.md)：アプリアカウントから通知アカウントの SQS へ送り、Pipes で処理する例
