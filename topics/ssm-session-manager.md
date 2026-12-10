---
slug: ssm-session-manager
title: 踏み台なしのインスタンス接続（Session Manager）
domain: ネットワークセキュリティ
---

# 踏み台なしのインスタンス接続（Session Manager）

## 仕組みの要点
- Session Manager（AWS Systems Manager の機能）は、インスタンス上の SSM Agent が ssm / ssmmessages / ec2messages のエンドポイントへ **外向き** の HTTPS（443）でつなぎ、その接続の上でシェルを中継します。インスタンスの aws_security_group（セキュリティグループ）に受信ルールは不要で、SSH の鍵も使いません。
- インスタンス側に必要なもの：SSM Agent（Amazon Linux 2 / 2023 などには入っています）と、AmazonSSMManagedInstanceCore を付けた aws_iam_instance_profile（インスタンスプロファイル）。
- NAT のないプライベートサブネットでは、com.amazonaws.<リージョン>.ssm / ssmmessages / ec2messages のインターフェイス型エンドポイント（aws_vpc_endpoint、vpc_endpoint_type = Interface、private_dns_enabled = true）が必要です。エンドポイントの SG でインスタンスからの 443 を許可します。ログを S3 に出すなら S3 のゲートウェイ型エンドポイントも置きます。
- 誰が入れるかは IAM の ssm:StartSession（セッションを開始する権限）で決めます。Condition の ssm:resourceTag/<キー> でインスタンスのタグごとに絞れます。
- 記録：開始・終了の API は AWS::CloudTrail::Trail / aws_cloudtrail（証跡）の StartSession / TerminateSession。セッション中の入力と出力は、AWS::SSM::Document / aws_ssm_document（SSM ドキュメント）の SSM-SessionManagerRunShell（document_type = Session）で s3BucketName / cloudWatchLogGroupName / kmsKeyId を指定して保存します。詳しくは下の比較を見てください。Session Manager の経路は途中で終端せず端から端まで TLS なので、フローログや Traffic Mirroring ではコマンドは読めません。中身の見える場所の対比は [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。
- 似た選択肢：aws_ec2_instance_connect_endpoint（EC2 Instance Connect エンドポイント）は、パブリック IP なし・鍵の配布なしで SSH / RDP できますが、インスタンスの SG にエンドポイントからの 22 番（または 3389 番）の受信ルールが必要です。踏み台の aws_instance（EC2）は 22 番の受信ルール・鍵の管理・パッチ当てが残ります。

## セッションログと、ほかの記録との違い

「インスタンスの中で打ったコマンドを残したい」ときは、記録の種類を取り違えないことがポイントです。4つの仕組みは、残せるものが違います。

| 仕組み | IaC | 記録できるもの | コマンドは残る？ |
|---|---|---|---|
| CloudTrail の管理イベント | aws_cloudtrail（証跡） | StartSession / TerminateSession など、AWS の API 呼び出し（誰が、いつ、どの API を呼んだか） | 残らない。「セッションを始めた」までしか分からない |
| CloudTrail のデータイベント | aws_cloudtrail の event_selector / advanced_event_selector（イベントセレクタ） | S3 の GetObject / PutObject、Lambda の Invoke、DynamoDB の項目操作など。これも AWS の API | 残らない。OS の中の操作は API ではない |
| VPC フローログ | AWS::EC2::FlowLog / aws_flow_log（VPC フローログ） | ENI を通る通信のメタデータ（送信元・宛先 IP、ポート、プロトコル、バイト数、ACCEPT / REJECT） | 残らない。パケットの中身は記録しない |
| Traffic Mirroring | AWS::EC2::TrafficMirrorSession / aws_ec2_traffic_mirror_session（トラフィックミラーセッション） | ENI を通るパケットそのもののコピー（中身まで取れる）。送り先は ENI か NLB | 残らない。Session Manager の通信は TLS で暗号化されているので読めない |
| Session Manager のセッションログ | aws_ssm_document（SSM ドキュメント）の SSM-SessionManagerRunShell | セッション中の入力と出力の全文。S3 と CloudWatch Logs に保存できる | 残る |

コマンドが残るのはセッションログだけです。理由は次の2点です。

- `ls` や `cat` など、インスタンスの OS 上で動くコマンドは AWS の API ではありません。aws_cloudtrail（証跡）は管理イベントでもデータイベントでも、API の記録です。「データイベント」という名前から中身まで取れると感じやすいですが、対象は S3 の GetObject のような API です。
- Session Manager の通信は TLS で暗号化されています。aws_flow_log（VPC フローログ）はメタデータしか見ません。aws_ec2_traffic_mirror_session（トラフィックミラーセッション）はパケットをコピーできますが、暗号化されているのでコマンドは読めません。全文を残せるのは、Session Manager 自身が書き出すセッションログです。Traffic Mirroring は「EC2 から送り先へログを投げる」サービスではなく、ENI を通るパケットのコピーです。SSM Agent は OS の中で先に TLS 化するため、ミラーされるのは暗号文だけです。平文のコマンドを残すならセッションログ（または CloudWatch エージェントでシェル履歴 / auditd）を使います。詳しくは [VPC Traffic Mirroring](traffic-mirroring.md) の Q&A を参照してください。

### セッションログの設定（SSM-SessionManagerRunShell）

アカウントとリージョンごとに、名前が `SSM-SessionManagerRunShell` の aws_ssm_document（SSM ドキュメント、document_type = Session）を置きます。名前はこの固定値です。よく使う入力は次のとおりです。

- `s3BucketName`：入力と出力の全文を保存する S3 バケット
- `cloudWatchLogGroupName`：同じ全文を送る CloudWatch Logs のロググループ
- `kmsKeyId`：セッションの通信と、S3 / CloudWatch Logs 上のログを暗号化する KMS キー

任意で `s3KeyPrefix`、`s3EncryptionEnabled`、`cloudWatchEncryptionEnabled`、`cloudWatchStreamingEnabled` も指定できます。

```hcl
resource "aws_ssm_document" "session_manager_prefs" {
  name            = "SSM-SessionManagerRunShell"
  document_type   = "Session"
  document_format = "JSON"

  content = jsonencode({
    schemaVersion = "1.0"
    description   = "Session Manager のログ設定"
    sessionType   = "Standard_Stream"
    inputs = {
      s3BucketName                = aws_s3_bucket.session_logs.bucket
      s3KeyPrefix                 = "session-logs"
      s3EncryptionEnabled         = true
      cloudWatchLogGroupName      = aws_cloudwatch_log_group.session_logs.name
      cloudWatchEncryptionEnabled = true
      cloudWatchStreamingEnabled  = true
      kmsKeyId                    = aws_kms_key.session_logs.arn
    }
  })
}
```

## よく混同する点・勘太さんの誤答傾向
- 2026-12-06 の Set 27 Q3 で、セッション中のコマンドの保存先として C（aws_cloudtrail（CloudTrail の証跡）のデータイベント）を選びました（正解は D）。引っかかりやすいのは、「データイベント」という名前から「中のデータまで取れる」と感じる点です。データイベントでも記録するのは AWS の API（S3 の GetObject など）で、インスタンスの中で打ったコマンドは含まれません。コマンドの入出力は、aws_ssm_document（SSM ドキュメント）の SSM-SessionManagerRunShell で s3BucketName / cloudWatchLogGroupName を指定して保存します。
- 先回りの注意：通信はエージェントからの外向きなので、「SG で 443 の受信を開ける」は不要です。22 番も使いません。
- 2026-12-06 に Session Manager 一式を「苦手部門」と自己申告しています（Set 27 は 4/5、誤答は Q3 のみ）。
- 2026-12-06：「EC2 から Traffic Mirroring に送ればいいのでは？」という質問がありました。ミラーは ENI を通るパケットのコピーで、OS の中の平文コマンドは取れません。

## 実際の会社だと
社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。本番アカウントの運用用の許可セットでは、`aws ssm start-session --target i-xxxx` やコンソールの「接続」でインスタンスに入ります。踏み台サーバーを廃止して 22 番の穴と鍵の配布をなくします。

セッションログは、ログ集約アカウントの S3 に送ります。バケットポリシーで s3:PutObject（書き込み）は許可し、s3:DeleteObject / s3:DeleteObjectVersion / s3:DeleteBucket（削除）は拒否して、あとから消されないようにします。同じログを CloudWatch Logs にも送り、aws_cloudwatch_log_metric_filter（メトリクスフィルタ）で `sudo` や口座情報を扱うコマンドなど、監査したい文字列を拾って aws_cloudwatch_metric_alarm（アラーム）で通知します。StartSession 自体の「誰が始めたか」は、組織の aws_cloudtrail（証跡）で別途確認します。

開発者の許可セットには Env=dev の条件付き ssm:StartSession だけを入れ、本番への接続は運用担当のグループに限ります。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-05 | [Set 27 Q1](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
| 2026-12-05 | [Set 27 Q2](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
| 2026-12-05 | [Set 27 Q3](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ❌（C→D） |
| 2026-12-05 | [Set 27 Q4](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
<!-- AUTO:history:end -->

## 図

![監査ログ：それぞれ何が記録されるか（CloudTrail・フローログ・Traffic Mirroring・セッションログ）](../diagrams/audit-logging-what-each-records.drawio.svg)

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

## 解説動画

セット27の本編。つなぎ方、セッションログ、権限まで通して扱っています。

- [踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/P4zVW7v3yrU)、公開前、23:52）

## 関連トピック
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：NAT なしのサブネットでは ssm / ssmmessages / ec2messages のインターフェイス型エンドポイントが必要
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：Session Manager はインスタンスの受信ルールが不要。エンドポイント側の SG で 443 を許可
- [IAM ロールとインスタンスプロファイル](iam-roles.md)：AmazonSSMManagedInstanceCore を付けたインスタンスプロファイルが必要
- [NAT ゲートウェイ](nat-gateway.md)：NAT 経由でも SSM に届くが、閉じた VPC ではエンドポイントで代える
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：StartSession は記録されるが、セッション中のコマンドは記録されない。データイベントでも残るのは API だけ
- [VPC フローログ](vpc-flow-logs.md)：ENI の通信メタデータは残るが、コマンドの中身は残らない
- [VPC Traffic Mirroring](traffic-mirroring.md)：送り先ではなく ENI のパケットをコピーする。Session Manager では OS 内で TLS 化したあとなので、ミラーではコマンドは読めない（Q&A あり）
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：端から端まで TLS。中身は復号する端点（セッションログ / OS の記録）で取る
- [フェデレーションと IAM Identity Center](identity-federation.md)：許可セットごとに ssm:StartSession の範囲を分ける
- [AWS Client VPN（在宅の社員の PC から VPC に接続する）](client-vpn.md)：シェル操作だけなら Session Manager、DB クライアントや社内 Web 画面まで使うなら Client VPN
