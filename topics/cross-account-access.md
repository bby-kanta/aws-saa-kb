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

## 外部 ID（sts:ExternalId）と混乱した代理問題

SaaS 事業者は、多数の顧客のロールを引き受けます。顧客のロールの信頼ポリシー（assume_role_policy）が「SaaS のアカウントか」だけを確認していると、SaaS がどの顧客の依頼で動いているかを区別できません。これが混乱した代理問題（confused deputy problem）です。

**起きること（ExternalId なし）：** 悪意のある顧客 B が、SaaS の設定画面に顧客 A のロール ARN を、自分のものとして登録します。SaaS の aws_lambda_function は顧客 B の依頼として sts:AssumeRole を呼びます。顧客 A の信頼ポリシーは SaaS のアカウントを許可しているので、引き受けに成功し、顧客 A の S3 を読めてしまいます。

![外部 ID なし：混乱した代理問題](../diagrams/externalid-without.drawio.svg)

**対策（ExternalId あり）：** SaaS が顧客ごとに一意の ExternalId を発行し、顧客はそれを信頼ポリシーの Condition に書きます。SaaS は sts:AssumeRole に、顧客 A のロール ARN と顧客 A の ExternalId を付けて呼びます。顧客 B は顧客 A の ExternalId を知らないので、顧客 A のロールは引き受けられません。

```json
{
  "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::<SaaS のアカウント ID>:root" },
  "Action": "sts:AssumeRole",
  "Condition": {
    "StringEquals": { "sts:ExternalId": "<SaaS が顧客 A 用に発行した ExternalId>" }
  }
}
```

![外部 ID あり：正しいパターン](../diagrams/externalid-with.drawio.svg)

- ExternalId を発行するのは SaaS 事業者です。顧客が自分で値を選べると、顧客 B が顧客 A の値を名乗れてしまい、意味がなくなります。
- ExternalId は、顧客どうしを区別するための値です。パスワードのような秘密情報ではありません。
- 信頼ポリシーの Principal は SaaS のアカウントのままです。外部 ID は、Principal を置き換えるのではなく、Condition で足す確認です。
- 図の VPC 側：SaaS の Lambda は VPC 接続なので ENI を持ちます。STS へはインターフェイス型 aws_vpc_endpoint（ENI あり）を通り、S3 へはゲートウェイ型 aws_vpc_endpoint（ENI なし。ルートテーブルのターゲット）を通ります。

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

![外部 ID なし：混乱した代理問題](../diagrams/externalid-without.drawio.svg)

SaaS の Lambda が顧客 A のロールを引き受けるとき、信頼ポリシーに ExternalId の Condition が無いと、顧客 B が顧客 A のロール ARN を登録しただけで顧客 A の S3 を読めます。

![外部 ID あり：正しいパターン](../diagrams/externalid-with.drawio.svg)

SaaS が顧客 A 用に発行した ExternalId を信頼ポリシーの Condition で必須にすると、その ID を付けたときだけ顧客 A のロールを引き受けられます。

## 解説動画

Q4。sts:ExternalId を必須にして混乱した代理問題を防ぐ話を、外部 ID なし／ありの図で扱っています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [IAM ロールとインスタンスプロファイル](iam-roles.md)：AssumeRole で別アカウントのロールを使う
- [権限境界（Permissions Boundary）](permissions-boundary.md)：外部 ID の代わりにはならない（誤答で混同）
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：別アカウントからの S3 アクセスは両側の許可が必要
- [フェデレーションと IAM Identity Center](identity-federation.md)：入口アカウントの AWSReservedSSO_* ロールからスイッチロールで dev / 本番へ移る
- [Amazon SQS](sqs.md)：別アカウントのキューへ送るときも、アイデンティティとキューポリシーの両方の Allow が必要
- [EventBridge Pipes](eventbridge-pipes.md)：アプリアカウントから通知アカウントの SQS へ送り、Pipes で処理する例
