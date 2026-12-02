---
slug: sqs
title: Amazon SQS
domain: 疎結合・サーバーレス
---

# Amazon SQS

## 仕組みの要点

- AWS::SQS::Queue / aws_sqs_queue（SQS キュー）で送信側と処理側を切り離し、処理側が止まってもメッセージを貯めておけます。
- VisibilityTimeout / visibility_timeout_seconds（可視性タイムアウト）は、受信したメッセージを他の処理者から隠す時間です。処理時間より短いと二重処理になります。
- RedrivePolicy / redrive_policy（デッドレターキュー）で、何度も失敗したメッセージを別キューに退避します。
- FIFO キューは順序と重複排除を保証し、MessageGroupId ごとに順番どおり処理します。
- ReceiveMessageWaitTimeSeconds / receive_wait_time_seconds（ロングポーリング）で空振りの受信を減らします。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

注文受付 API は SQS に積むだけにして、在庫引当や帳票作成は裏のワーカーが処理します。確認メールのように DynamoDB の読み取りと SES 送信だけで済む処理は、ワーカーを Lambda にせず、EventBridge Pipes と Step Functions に渡せます。DLQ に溜まったメッセージは CloudWatch アラームで通知します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-16 | [Set 9 Q1](../sets/2026-11-16-set9.md) | SQS による疎結合（同期処理の切り離し） | ⭕ |
| 2026-11-16 | [Set 9 Q2](../sets/2026-11-16-set9.md) | 可視性タイムアウト（二重処理） | ⭕ |
| 2026-11-16 | [Set 9 Q3](../sets/2026-11-16-set9.md) | デッドレターキュー（RedrivePolicy） | ⭕ |
| 2026-11-16 | [Set 9 Q4](../sets/2026-11-16-set9.md) | FIFO キューと MessageGroupId | ⭕ |
| 2026-11-16 | [Set 9 Q5](../sets/2026-11-16-set9.md) | ロングポーリング（受信待機時間） | ⭕ |
| 2026-11-17 | [Set 10 Q4](../sets/2026-11-17-set10.md) | SNS FIFO トピック＋SQS FIFO キュー（MessageGroupId） | ⭕ |
<!-- AUTO:history:end -->

## 図

![SQS から EventBridge Pipes と Step Functions を経て SES で送る流れ（Lambda を置いていた変更前との対比）](../diagrams/sqs-pipes-step-functions-ses.drawio.svg)

アプリケーションが識別子だけをキューへ送り、Pipes と Express ワークフローが処理する流れです。可視性タイムアウトとデッドレターキューで失敗を扱います。

## 関連トピック

- [Amazon SNS とファンアウト](sns-fanout.md)：SNS → SQS のファンアウト
- [EventBridge Pipes](eventbridge-pipes.md)：SQS をソースに、Lambda を置かず Step Functions へ渡す
- [Step Functions](step-functions.md)：キューの失敗再試行と Express ワークフローの同期起動を組み合わせる
- [Amazon SES](ses.md)：キューから確認メール送信へ進むときの送り先
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：別アカウントのキューへ送るときは、タスクロールとキューポリシーの両方が必要
- [Auto Scaling のヘルスチェックとスケーリング](auto-scaling.md)：キューの滞留数でワーカーをスケール
- [スポットインスタンス](spot-instances.md)：中断されても再実行できるキュー処理
