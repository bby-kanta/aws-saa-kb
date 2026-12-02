---
slug: ses
title: Amazon SES
domain: 配信・データ取り込み
---

# Amazon SES

## 仕組みの要点

- Amazon SES（Simple Email Service）は、アプリケーションからメールを送る（必要なら受信する）サービスです。確認メールや通知のように、システムが送るメールに使います。
- 送信するには、送信元ドメインまたはメールアドレスを AWS::SESV2::EmailIdentity / aws_sesv2_email_identity（メールアイデンティティ）として認証します。ドメイン認証では Easy DKIM の CNAME レコードを、ドメインを管理しているアカウントの Route 53 ホストゾーンなどへ登録します。
- 新規アカウントはサンドボックスで始まります。サンドボックスでは、検証済みの宛先にしか送れません。本番の不特定多数へ送るには、本番アクセス（サンドボックス解除）の申請が必要です。
- AWS::SESV2::ConfigurationSet / aws_sesv2_configuration_set（設定セット）に送信を紐づけると、レピュテーションのメトリクスや、イベントの記録をまとめやすくなります。
- アカウントの抑制リストで BOUNCE（バウンス：届かない）と COMPLAINT（苦情：迷惑メールとして報告される）を有効にすると、一度問題になった宛先への再送を SES 側でも止められます。
- バウンス率と苦情率は CloudWatch のレピュテーションメトリクスで監視できます。悪化したまま送り続けると、送信品質や送信可否に影響します。
- Step Functions から送るときは、最適化された連携ではなく AWS SDK 連携 `arn:aws:states:::aws-sdk:sesv2:sendEmail` を使います。実行ロールは ses:SendEmail を、送信元アイデンティティや設定セット、ses:FromAddress 条件で絞れます。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-02：実務の質問として整理しました。クイズの誤答ではありません。
- SES は「メールサーバを自分で運用する代わりに送るサービス」であり、社員のメールボックスそのもの（WorkMail など）とは別です。
- ドメインの DNS を別アカウントで管理しているときは、SES のアイデンティティを作ったアカウントと、CNAME を登録するアカウントが分かれることがあります。
- サンドボックスのままでは、検証していない実ユーザーへは送れません。開発環境と本番で、検証済み宛先の制限と本番アクセスが違う点に注意します。

## 実際の会社だと

確認メールの送信元ドメインを通知アカウントの SES で認証し、DKIM の CNAME はドメインを管理するアカウントの Route 53 へ登録します。開発・検証環境はサンドボックスのまま、検証済みの宛先だけに送り、本番だけサンドボックスを解除します。送信の失敗やレピュテーションの悪化は CloudWatch アラームから SNS で受け取ります。社員が設定を確認するときは、Okta → 入口ロール → スイッチロールで対象アカウントに入ります。

## 出題履歴

<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

![SQS から EventBridge Pipes と Step Functions を経て SES で送る流れ（Lambda を置いていた変更前との対比）](../diagrams/sqs-pipes-step-functions-ses.drawio.svg)

変更後の 5 が SES の sendEmail、その先が利用者のメールボックスです。

## 関連トピック

- [EventBridge Pipes](eventbridge-pipes.md)：SQS から Step Functions を経て SES へ至る確認メールの経路
- [Step Functions](step-functions.md)：sesv2:sendEmail を AWS SDK 連携で呼ぶ
- [Amazon SQS](sqs.md)：送信に失敗したメッセージの再試行とデッドレターキュー
- [Route 53 のルーティングポリシー](route53-routing.md)：DKIM の CNAME をホストゾーンへ登録する
