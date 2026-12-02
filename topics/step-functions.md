---
slug: step-functions
title: Step Functions
domain: 疎結合・サーバーレス
---

# Step Functions

## 仕組みの要点

- AWS::StepFunctions::StateMachine / aws_sfn_state_machine（Step Functions のステートマシン）は、状態遷移で処理の順番、分岐、再試行、失敗時の経路を定義するオーケストレーションのサービスです。定義は Amazon States Language（ASL）で書きます。
- ワークフローの種類は Standard と Express で、作成後に変更できません。
  - Standard は最長 1 年、実行の意味は exactly-once（同じ実行が二重に進まない）、実行履歴を API とコンソールで最大 90 日間たどれます。料金は状態遷移の回数です。監査や支払いのように、同じ処理が二重に走っては困る作業に向きます。
  - Express は最長 5 分、高頻度の短い処理向きです。料金は実行回数・実行時間・メモリです。実行履歴はステートマシンに残らず、CloudWatch Logs へ出す設定が必要です。非同期 Express は at-least-once（同じ実行が複数回起きる可能性）、同期 Express（states:StartSyncExecution）は at-most-once です。
- サービス連携には 2 種類あります。
  - 最適化された連携（optimized integration）：`arn:aws:states:::dynamodb:getItem` のように、よく使うサービス向けの専用 ARN です。一部は `.sync`（ジョブの完了待ち）や `.waitForTaskToken`（コールバック待ち）も使えます。Express が使えるのはリクエスト/レスポンスだけです。DynamoDB の最適化は GetItem / PutItem / UpdateItem / DeleteItem です。
  - AWS SDK 連携：`arn:aws:states:::aws-sdk:サービス名:API` で、対応しているほぼすべての AWS API を呼びます。Amazon SES に最適化された連携はないため、送信は `arn:aws:states:::aws-sdk:sesv2:sendEmail` を使います。
- データの変形は JSONata（QueryLanguage を JSONata にする）や、従来の JSONPath で行えます。HTTP Task（`arn:aws:states:::http:invoke`）は、EventBridge の接続（認証情報）を使って HTTPS API を直接呼びます。公開の第三者 API や、VPC 内の HTTPS API が対象です。mTLS はサポートしていません。

## Lambda がまだ必要なとき

- DynamoDB の読み取りや SES の送信のように、AWS の API を順に呼ぶだけなら、Step Functions のサービス連携と JSONata で完結できます。間の Lambda は不要です。
- 次のような場合は、まだ Lambda を使います。
  - JSONata や Choice では書ききれない複雑な変換や計算
  - 特定の言語のライブラリや、大きなバイナリ処理が必要
  - HTTP Task では届かない相手（mTLS が必要、HTTPS ではないプロトコル、カスタムの接続方法）
  - 長時間の計算や、最適化も SDK 連携もない操作
- HTTP Task と JSONata が加わったあとも、上記は Lambda の役割として残ります。試験で「運用負荷を小さくする」と書かれているときは、まずサービス連携だけで足りるかを見ます。

## 実務で使った確認メールの構成

[EventBridge Pipes](eventbridge-pipes.md) のページにある確認メールの流れでは、次のように使っています。

- 種類は Express、タイムアウト 30 秒、QueryLanguage は JSONata です。Pipes の `REQUEST_RESPONSE` と組み合わせ、失敗を SQS の再試行へ戻します。長い履歴保持や 5 分を超える実行はこの処理には不要です。
- 状態の例は、ParseMessage（Pass で入力を JSON に戻す）→ ValidateMessage（Choice）→ FetchEmail（dynamodb:getItem、強い整合性、email 属性だけを投影）→ CheckEmailExists（Choice）→ SendEmail（sesv2:sendEmail）です。検証失敗、DynamoDB の失敗、宛先なし、送信失敗は、それぞれ固定のエラー名の Fail へ送ります。
- DynamoDB のスロットリングやタイムアウト、SES のスロットリングや一時障害だけを短く Retry し、それ以外は Catch で Fail へ送ります。Catch の Output は空にし、例外本文にメールアドレスが残る可能性を下げます。実行データのログ（include_execution_data）も出しません。
- 実行ロールは、対象テーブルの dynamodb:GetItem（読める属性を user_id と email に制限）、dynamodb:Scan の明示的な Deny、DynamoDB 経由に限った kms:Decrypt、送信元アドレスを条件にした ses:SendEmail、ログ配信、に絞ります。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-02：実務の質問として整理しました。クイズの誤答ではありません。
- Express なら必ず同期、ではありません。非同期（StartExecution）と同期（StartSyncExecution）があります。EventBridge Pipes で成否を待ちたいときは、Express かつ `REQUEST_RESPONSE` にします。
- DynamoDB の GetItem は最適化された連携、SES の sendEmail は AWS SDK 連携です。ARN の形が違います。最適化の例外名の接頭辞は `DynamoDB`（DB が大文字）、SDK 連携では `DynamoDb` になる点にも注意します。
- Standard の exactly-once と、Express の同期（at-most-once）・非同期（at-least-once）を混同しないでください。二重実行が許されない処理は Standard を検討します。

## 実際の会社だと

確認メールのように「入力を検証し、DynamoDB を 1 件読んで、SES で送る」だけの流れは Express ワークフローに載せ、Lambda を置かないようにできます。社員が失敗を調べるときは、Okta → 入口ロール → スイッチロールで通知アカウントに入り、CloudWatch Logs とデッドレターキューを見ます。実行データは残していないため、エラーの種別とメッセージ ID など、個人情報を含まないメタデータを残す設計があると、切り分けが速くなります。

## 出題履歴

<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

![SQS から EventBridge Pipes と Step Functions を経て SES で送る流れ（Lambda を置いていた変更前との対比）](../diagrams/sqs-pipes-step-functions-ses.drawio.svg)

変更後の 3〜5 が、Express ワークフローの同期起動、DynamoDB の GetItem、SES の sendEmail です。

## 関連トピック

- [EventBridge Pipes](eventbridge-pipes.md)：SQS からステートマシンを同期起動する経路。Standard では同期起動できない
- [Amazon SQS](sqs.md)：失敗を可視性タイムアウトとデッドレターキューで再試行する
- [Amazon SES](ses.md)：AWS SDK 連携で呼ぶ送信 API、ドメイン認証とレピュテーション
- [Amazon SNS とファンアウト](sns-fanout.md)：メッセージの配信先を増やすときは SNS のファンアウトも候補になる
