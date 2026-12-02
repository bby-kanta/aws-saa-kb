---
slug: eventbridge-pipes
title: EventBridge Pipes
domain: 疎結合・サーバーレス
---

# EventBridge Pipes

## 仕組みの要点

- AWS::Pipes::Pipe / aws_pipes_pipe（EventBridge Pipes）は、ソースとターゲットを直接つなぐサービスです。ソース、フィルター（任意）、エンリッチメント（任意）、ターゲット、の順で処理します。
- ソースの例は AWS::SQS::Queue / aws_sqs_queue（SQS キュー）、DynamoDB ストリーム、Kinesis などです。ターゲットの例は AWS::StepFunctions::StateMachine / aws_sfn_state_machine（Step Functions のステートマシン）、SQS、AWS::Lambda::Function / aws_lambda_function（Lambda 関数）などです。
- フィルターはイベントパターンで、条件に合わないイベントを落とします。エンリッチメントは Lambda、API Gateway、API Destinations、Step Functions などで、ターゲットへ渡す前にデータを足したり形を変えたりします。使わなければ、ソースの内容がそのままターゲットへ渡ります。
- SQS をソースにするときは source_parameters の batch_size（バッチサイズ）で、一度に取り出す件数を決めます。
- ターゲットが Step Functions のとき、invocation_type（起動の種類）を選べます。`REQUEST_RESPONSE` は states:StartSyncExecution（同期実行）で、Pipes は実行の成否を待ちます。`FIRE_AND_FORGET` は states:StartExecution（非同期実行）で、起動したあとは待ちません。
- `REQUEST_RESPONSE` は Express ワークフローだけが使えます。Standard ワークフローは `FIRE_AND_FORGET` にする必要があります。Pipes の実行ロールには、選んだ起動方法に応じて StartSyncExecution か StartExecution だけを付けます。
- ソースが標準の SQS キューのように順序を強制しない場合は、同期でも非同期でも選べます。順序付きのソースでは、次のイベントへ進む前に応答が必要なため、同期起動が既定です。

## Lambda を置かない理由

- 処理が DynamoDB の GetItem（項目の取得）や Amazon SES の送信など、AWS の API を順に呼ぶだけなら、Pipes と Step Functions のサービス連携だけで完結できます。間に Lambda を置く必要はありません。
- Lambda を外すと、ランタイムのサポート期限への追従、関数コードのパッケージとデプロイ、言語や依存関係の維持が不要になります。試験でも「運用負荷を最も小さくする」という条件で、管理するコンピュートを減らす構成が問われます。
- 複雑な変換、外部ライブラリ、AWS 以外の手順が必要なときは、まだ Lambda を使います。判断の詳細は [Step Functions](step-functions.md) を見てください。

## 実務で使った確認メールの構成

クイズではなく、実務の実装から残した記録です。公開リポジトリのため、アカウント名やテーブル名は一般化しています。

1. アプリアカウントのサービス（Amazon ECS 上の API）が、通知アカウントの SQS へ `{user_id, campaign_id, landing_url}` だけを送ります。メールアドレスは個人情報なのでキューに載せません。
2. クロスアカウントの sqs:SendMessage なので、送り側のタスクロール（アイデンティティベースのポリシー）と、受け側のキューポリシー（リソースベースのポリシー）の両方で Allow します。どちらか一方では足りません。
3. EventBridge Pipes が batch_size=1 で 1 件ずつ取り出し、`REQUEST_RESPONSE` で Express ワークフローを同期起動します。この構成ではフィルターもエンリッチメントも使いません。
4. Step Functions が入力を検証し、`arn:aws:states:::dynamodb:getItem`（最適化された連携）でテーブル `user_id_to_email` を強い整合性（ConsistentRead）で読み、メールアドレスを取得します。
5. `arn:aws:states:::aws-sdk:sesv2:sendEmail`（AWS SDK 連携）で、text/plain と text/html の確認メールを送ります。送信元は環境ごとの `info@<送信ドメイン>` です。
6. ワークフローのタイムアウトは 30 秒、キューの VisibilityTimeout / visibility_timeout_seconds（可視性タイムアウト）は 180 秒（タイムアウトの 6 倍）です。内側の短い再試行を含めても、処理中にメッセージが再配信されにくくします。max_receive_count は 5 回で、それを超えるとデッドレターキューへ移ります。本キューの保持は 4 日、デッドレターキューは 14 日、暗号化は SSE-SQS です。
7. 失敗を SQS の再試行に戻すため、Pipes は同期起動にしています。非同期にすると、ステートマシンの失敗を Pipes が待てず、キュー側の再試行に結びつけにくくなります。
8. Pipes の実行ロールは pipes.amazonaws.com を信頼し、対象キューの ReceiveMessage / DeleteMessage / GetQueueAttributes、対象ステートマシンの states:StartSyncExecution、ログ配信だけを許可します。StartExecution は付けません。
9. 監視は SQS（デッドレターキューの件数、最古メッセージの滞留）、Step Functions の ExecutionsFailed、SES のバウンス率と苦情率を CloudWatch アラームで見て、SNS トピックへ通知します。Pipes 自体のエラーやスロットリングを直接見るアラームはないため、StartSyncExecution の前に失敗すると ExecutionsFailed には出ず、キューの滞留とデッドレターキューで検知します。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-02：実務の質問として整理しました。クイズの誤答ではありません。
- EventBridge のイベントバス（ルールで複数ターゲットへ配る）と Pipes（1 つのソースを 1 つのターゲットへつなぐ）は別の機能です。Pipes はバスを経由しません。
- `REQUEST_RESPONSE` を Standard ワークフローに使うことはできません。同期実行したいなら Express にします。
- メールアドレスをキューに載せる必要はありません。実行時に DynamoDB から引くと、キューやログへ個人情報を残しにくくできます。

## 実際の会社だと

登録完了後の確認メールを送る処理で、アプリアカウントの API はキューへ識別子を積むだけにします。通知アカウント側は Pipes と Express ワークフローが DynamoDB を読んで SES で送ります。Lambda のランタイム更新や関数デプロイの作業は発生しません。社員がこの仕組みを調査するときは、これまでどおり Okta → 入口ロール → スイッチロールで通知アカウントに入り、キュー、Pipes、ステートマシン、アラームを確認します。

## 出題履歴

<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

![SQS から EventBridge Pipes と Step Functions を経て SES で送る流れ（Lambda を置いていた変更前との対比）](../diagrams/sqs-pipes-step-functions-ses.drawio.svg)

上段が Lambda を挟んでいた変更前、下段が Pipes と Express ワークフローに置き換えた変更後です。番号は変更後の流れです。

## 関連トピック

- [Step Functions](step-functions.md)：Express と Standard の違い、最適化された連携と AWS SDK 連携、Lambda を残す場合
- [Amazon SQS](sqs.md)：可視性タイムアウト、デッドレターキュー、クロスアカウントの SendMessage
- [Amazon SES](ses.md)：ドメイン認証、設定セット、サンドボックス、送信レピュテーション
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：別アカウントの SQS へ送るときは、アイデンティティとリソースの両方の Allow が必要
- [ポリシーの評価と条件キー](iam-policy-evaluation.md)：アカウントをまたぐアクセスでは、両方のポリシーが Allow であること
