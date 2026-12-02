---
slug: sns-fanout
title: Amazon SNS とファンアウト
domain: 疎結合・サーバーレス
---

# Amazon SNS とファンアウト

## 仕組みの要点

- AWS::SNS::Topic / aws_sns_topic（SNS トピック）に1回送ると、購読している複数の SQS キューや Lambda に同時に配信されます（ファンアウト）。
- SNS から SQS に配信するには、aws_sqs_queue_policy（キューポリシー）で sqs:SendMessage を許可し、aws:SourceArn でトピックを限定します。
- aws_sns_topic_subscription の filter_policy（フィルターポリシー）で、購読者ごとに受け取るメッセージを絞れます。
- 順序が必要なら SNS FIFO トピック＋SQS FIFO キューを組み合わせます。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

注文確定イベントを SNS に送り、配送・ポイント付与・分析の各チームの SQS キューにファンアウトします。チームが増えても送信側の変更は不要です。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-17 | [Set 10 Q1](../sets/2026-11-17-set10.md) | SNS→SQS ファンアウト | ⭕ |
| 2026-11-17 | [Set 10 Q2](../sets/2026-11-17-set10.md) | SNS→SQS のキューポリシー（sqs:SendMessage と aws:SourceArn） | ⭕ |
| 2026-11-17 | [Set 10 Q3](../sets/2026-11-17-set10.md) | SNS サブスクリプションフィルターポリシー | ⭕ |
| 2026-11-17 | [Set 10 Q4](../sets/2026-11-17-set10.md) | SNS FIFO トピック＋SQS FIFO キュー（MessageGroupId） | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：SNS → 複数 SQS のファンアウトとフィルターポリシーの図

## 関連トピック

- [Amazon SQS](sqs.md)：SNS → SQS のファンアウト
- [Step Functions](step-functions.md)：1 本の処理の順番を組むオーケストレーション。ファンアウトとは役割が違う
