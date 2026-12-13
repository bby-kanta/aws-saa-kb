---
slug: vpc-flow-logs
title: VPC フローログ
domain: ネットワークセキュリティ
---

# VPC フローログ

## 仕組みの要点

- AWS::EC2::FlowLog / aws_flow_log（VPC フローログ）は、ENI を通る通信のメタデータ（送信元・宛先 IP、ポート、プロトコル、ACCEPT / REJECT）を記録します。ペイロード（通信の中身）は記録しません。
- vpc_id（VPC 単位）で作れば VPC 内のすべての ENI（後から作られたものも含む）が対象になります。subnet_id（サブネット単位）や eni_id（ENI 単位）でも作れ、範囲や設定を変えたいときに使います。重なっても別々に記録されます。
- TrafficType / traffic_type は ACCEPT・REJECT・ALL から選びます。拒否された通信も見たいなら ALL か REJECT です。
- 出力先は CloudWatch Logs（aws_cloudwatch_log_group）・S3（aws_s3_bucket）・Kinesis Data Firehose です。長期保管と SQL 検索なら S3 ＋ Athena（aws_athena_workgroup）です。
- Amazon DNS への問い合わせ、インスタンスメタデータ（169.254.169.254）、Amazon Time Sync などの通信は記録されません。
- Session Manager でインスタンスに入ったときのコマンドも残りません。残るのは ENI を通る通信のメタデータだけです。コマンドの全文は [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md) のセッションログで保存します。VPC 内が平文の HTTP でも、フローログが記録するのは IP / ポートなどのメタデータだけです。中身を取りたい場所の対比は [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-30 に、メタデータを長期保管して検索する要件で「Traffic Mirroring で S3 に保存」を選びました。フローログ（メタデータ・S3 に出せる）と Traffic Mirroring（ペイロード・送り先は ENI か NLB）の役割が混ざっています（混同2回で苦手確定）。
- 2026-11-30 の時点で、最初に考えた C（ALL で S3）が正解でした。「S3 に出す」とあれば、試験では Athena で検索できることまで含むことが多いです。

## 実際の会社だと

本番アカウントでは VPC 単位で ALL（または REJECT）をログ集約アカウントの S3 に出し、Athena で検索します。DB のあるプライベートサブネットだけは CloudWatch Logs にも出して、メトリクスフィルタでアラートを出します。dev は料金を抑えるため VPC 単位の REJECT だけにすることもあります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-29 | [Set 22 Q1](../sets/2026-11-29-set22.md) | VPC フローログの用途と出力先 | ⭕ |
| 2026-11-29 | [Set 22 Q5](../sets/2026-11-29-set22.md) | VPC フローログで記録されない通信 | ⭕ |
| 2026-11-30 | [Set 23 Q4](../sets/2026-11-30-set23.md) | VPC フローログの TrafficType と出力先（ALL と S3） | ❌（B→C） |
| 2026-11-30 | [Set 23 Q5](../sets/2026-11-30-set23.md) | 疎通できないときの調査の順番（フローログ REJECT → Reachability Analyzer → Config → CloudTrail） | ⭕ |
| 2026-12-13 | [Set 32 Q8](../sets/2026-12-13-set32.md) | VPC フローログの TrafficType と出力先（ALL と S3） | 未回答 |
<!-- AUTO:history:end -->

## 図

![監査ログ：それぞれ何が記録されるか（CloudTrail・フローログ・Traffic Mirroring・セッションログ）](../diagrams/audit-logging-what-each-records.drawio.svg)

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

VPC 単位・サブネット単位・ENI 単位の範囲と、S3 → Athena の流れ図は、まだありません。

## 解説動画

Q3。フローログに残るのはメタデータだけで、コマンドの中身は残りません。

- [踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/P4zVW7v3yrU)、公開前、23:52）

## 関連トピック

- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：SG / NACL で拒否された通信は REJECT として記録される
- [VPC Traffic Mirroring](traffic-mirroring.md)：メタデータだけ（フローログ）か、ペイロードまで（ミラー）かの対比
- [VPC Reachability Analyzer](reachability-analyzer.md)：REJECT を見た後、パケットを流さずに原因の設定を特定
- [AWS Config（設定履歴）](aws-config.md)：フローログは通信、Config は設定の変更履歴
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：フローログは通信、CloudTrail は API の操作履歴
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：フローログはメタデータだけ。セッション中のコマンドはセッションログに残す
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：フローログは平文でもメタデータだけ。中身は終端する場所で取る
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：フローログを自分で作らなくても、GuardDuty は AWS 側でフローログを分析して不審な通信を検出する
