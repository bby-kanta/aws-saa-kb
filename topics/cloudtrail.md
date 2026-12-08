---
slug: cloudtrail
title: AWS CloudTrail（API の操作履歴）
domain: ネットワークセキュリティ
---

# AWS CloudTrail（API の操作履歴）

## 仕組みの要点

- AWS::CloudTrail::Trail / aws_cloudtrail（証跡）は、API 呼び出しを「誰が、いつ、何をしたか」記録します。
- 管理イベント（設定変更の API。例：StartSession / TerminateSession / RunInstances）と、データイベント（S3 の GetObject / PutObject、Lambda の Invoke など）があります。データイベントも AWS の API の記録で、インスタンスの OS 上で打ったコマンドは含まれません。ネットワークのパケットや通信の記録でもありません。

## よく混同する点・勘太さんの誤答傾向

- 調査の順番は、フローログの REJECT → Reachability Analyzer → Config → CloudTrail です。CloudTrail は最後に「誰が変更したか」を確認するために使います。
- 2026-12-06 の Set 27 Q3 で、セッション中のコマンドの保存先として CloudTrail のデータイベントを選びました（正解は aws_ssm_document（SSM ドキュメント）の SSM-SessionManagerRunShell）。「データイベント」は中身まで取れるという意味ではなく、S3 の GetObject のような API の記録です。対比は [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md) にあります。

## 実際の会社だと

Organizations の組織の証跡でログ集約アカウントの S3 に全アカウントの API 履歴を集め、SCP で証跡の停止を禁止します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-30 | [Set 23 Q1](../sets/2026-11-30-set23.md) | Config と CloudTrail・フローログ・詳細モニタリングの違い（設定変更の履歴） | ⭕ |
| 2026-11-30 | [Set 23 Q5](../sets/2026-11-30-set23.md) | 疎通できないときの調査の順番（フローログ REJECT → Reachability Analyzer → Config → CloudTrail） | ⭕ |
| 2026-12-05 | [Set 27 Q3](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ❌（C→D） |
<!-- AUTO:history:end -->

## 図

![監査ログ：それぞれ何が記録されるか（CloudTrail・フローログ・Traffic Mirroring・セッションログ）](../diagrams/audit-logging-what-each-records.drawio.svg)

## 解説動画

Q3。StartSession は記録されますが、セッション中のコマンドはデータイベントでも残りません。

- [踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/P4zVW7v3yrU)、公開前、23:52）

## 関連トピック

- [VPC フローログ](vpc-flow-logs.md)：フローログは通信、CloudTrail は API の操作履歴
- [AWS Config（設定履歴）](aws-config.md)：いつ変わったか（Config）の後に、誰が変えたか（CloudTrail）
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：StartSession は記録されるが、セッション中のコマンドはセッションログ（S3 / CloudWatch Logs）に残す。データイベントでもコマンドは残らない
- [VPC Traffic Mirroring](traffic-mirroring.md)：パケットのコピーは取れるが、Session Manager の通信は TLS のためコマンドは読めない。CloudTrail とは別の記録
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：GuardDuty は CloudTrail の管理イベントを AWS 側で分析し、漏れたアクセスキーの不正使用などを検出する
- [S3 の暗号化（SSE-S3 と SSE-KMS）](s3-encryption.md)：SSE-KMS の Decrypt は CloudTrail に記録される（SSE-S3 は残らない）
