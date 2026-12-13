---
slug: traffic-mirroring
title: VPC Traffic Mirroring
domain: ネットワークセキュリティ
---

# VPC Traffic Mirroring

## 仕組みの要点

- AWS::EC2::TrafficMirrorSession / aws_ec2_traffic_mirror_session（トラフィックミラーセッション）は、ミラー元の ENI を出入りするパケットを複製し、ペイロードまで分析できるようにします。アプリの変更は不要です。
- 部品は3つです。aws_ec2_traffic_mirror_filter（フィルター：どのポート・方向を複製するか）、aws_ec2_traffic_mirror_target（ターゲット：送り先）、aws_ec2_traffic_mirror_session（ミラー元 ENI とフィルター・ターゲットを結びつける）。
- 送り先（ターゲット）は ENI か NLB（aws_lb）、または Gateway Load Balancer エンドポイントです。S3 には直接出せません。S3 に残したい場合は、受け取った EC2 の分析ソフト（Suricata、Zeek、tcpdump など）が pcap やログを自分で S3 に保存します。
- 複製されたパケットは、ミラー元の ENI 自身から VXLAN（UDP 4789 番）でカプセル化されてターゲットに送られます。外側の送信元 IP はミラー元 ENI、宛先はターゲットです。
- 本来の通信には手を加えません。複製はミラー元のインスタンスの帯域を使い、帯域が足りないと複製のほうが捨てられます。ターゲット側のセキュリティグループで UDP 4789 を許可する必要があります。
- 中身までコピーできても、TLS で暗号化された通信は読めません。Session Manager のセッションは TLS のため、ミラーしてもインスタンスの中で打ったコマンドは分かりません。コマンドの全文は [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md) のセッションログで保存します。一方、ALB で終端したあとの VPC 内が平文 HTTP なら、ミラーで中身が読めます。対比は [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。


## Q&A：EC2 から Traffic Mirroring に送ればいいのでは？

Traffic Mirroring は、アプリや OS がログを「送り先」として指定するサービスではありません。ミラー元の ENI を通るパケットを、AWS 側でコピーする仕組みです。OS からは見えず、アプリの変更も不要です。

- ミラー元（ソース）は ENI です。コピーは aws_ec2_traffic_mirror_filter（ミラーフィルター）でポートや方向を絞り、VXLAN（UDP 4789 番）でカプセル化してターゲットへ送ります。ターゲットは ENI、NLB（aws_lb）、または Gateway Load Balancer エンドポイントです。
- SSM Agent は、OS の中で先に TLS で暗号化してから ENI へ出します。ENI を通る時点ですでに暗号文なので、ミラーしてもコマンドの平文は読めません。平文のコマンドがあるのは、EC2 の中（SSM Agent とシェルのあいだ）だけです。
- EC2 からコマンドの平文を残したいときは、Session Manager のセッションログ（SSM-SessionManagerRunShell）か、CloudWatch エージェントでシェル履歴や auditd を送る方法を使います。詳しくは [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md) と [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。
- Traffic Mirroring（や Gateway Load Balancer）が向いているのは、IDS でのパケット検査、フォレンジック、平文の通信のトラブルシュートです。

試験では、次のように使い分けると迷いにくいです。

- 「パケットの中身を IDS で検査」→ Traffic Mirroring または Gateway Load Balancer
- 「コマンドの記録」→ Session Manager のセッションログ

## よく混同する点・勘太さんの誤答傾向

- 2026-11-30 に、ペイロード分析の要件で「フローログを ALL にする」を選びました（フローログはペイロードを残しません）。
- 2026-11-30 に、Traffic Mirroring の送り先を S3 だと思い込み、メタデータの長期保管問題で選びました。送り先は ENI か NLB だけです。
- 通信の流れ（どの ENI から複製が飛ぶか）が分かりにくいと感じています。複製はミラー元 ENI から VXLAN で出ます。
- 2026-12-06：「EC2 から Traffic Mirroring に送ればいいのでは？」という質問がありました。送り先にデータを投げるサービスではなく、ENI を通るパケットをコピーする仕組みです。Session Manager では OS の中で TLS 化したあとで ENI に出るため、ミラーでは平文のコマンドは取れません。上の Q&A を参照してください。

## 実際の会社だと

決済系など監査やインシデント調査が必要なシステムの ENI だけをミラー元にし、Transit Gateway の先にあるセキュリティアカウントの NLB をターゲットにします。NLB の背後で IDS の Auto Scaling グループが動き、アラートだけを SIEM（ログ分析基盤）に送り、必要な期間の pcap だけを S3 に保管します。通常の監視はフローログ、中身が必要なときだけミラー、という使い分けです。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-29 | [Set 22 Q2](../sets/2026-11-29-set22.md) | Traffic Mirroring によるパケット検査 | ❌（B→A） |
| 2026-11-30 | [Set 23 Q2](../sets/2026-11-30-set23.md) | Traffic Mirroring によるパケット検査（セッション・フィルター・ターゲット） | ⭕ |
| 2026-11-30 | [Set 23 Q4](../sets/2026-11-30-set23.md) | VPC フローログの TrafficType と出力先（ALL と S3） | ❌（B→C） |
| 2026-12-10 | [Set 31 Q8](../sets/2026-12-10-set31.md) | Traffic Mirroring によるパケット検査 | ❌（D→A） |
| 2026-12-13 | [Set 32 Q8](../sets/2026-12-13-set32.md) | VPC フローログの TrafficType と出力先（ALL と S3） | 未回答 |
<!-- AUTO:history:end -->

## 図

![監査ログ：それぞれ何が記録されるか（CloudTrail・フローログ・Traffic Mirroring・セッションログ）](../diagrams/audit-logging-what-each-records.drawio.svg)

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

本来の通信と VXLAN（UDP 4789）の複製を分けた図は、まだありません。

![Traffic Mirroring：パケットをコピーして IDS に届け、ペイロードまで分析する](../diagrams/explain-traffic-mirroring-to-ids.drawio.svg)

Set 31 Q8 の深掘りの図（解説用）。本番 Web サーバの ENI（Nitro、ミラーのソース）を出入りするパケットを、aws_ec2_traffic_mirror_session（ミラーセッション）と aws_ec2_traffic_mirror_filter（ミラーフィルター：ポート・プロトコル・CIDR で絞る）に従ってコピーし、VXLAN（UDP 4789）でカプセル化して aws_ec2_traffic_mirror_target（ミラーターゲット）＝ NLB（aws_lb、type = network）へ送ります。NLB の後ろの IDS（Suricata / Zeek on EC2）がペイロードを分析します。ミラーターゲットになれるのは ENI・NLB・Gateway Load Balancer のエンドポイントで、S3 は不可です。対比として、aws_flow_log（フローログ）は IP・ポート・バイト数・許可/拒否だけで中身がなく S3 や CloudWatch Logs に保存し、GuardDuty（aws_guardduty_detector）はフローログ・CloudTrail・DNS ログを読んで脅威を検出します（中身は見ません）。

## 解説動画

Q3。ミラーは ENI のパケットコピーであり、TLS 化されていれば中身は読めません。

- [踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/P4zVW7v3yrU)、公開前、23:52）

## 関連トピック

- [Transit Gateway](transit-gateway.md)：別アカウントのミラーターゲットへ TGW 経由で複製を送る
- [VPC フローログ](vpc-flow-logs.md)：メタデータだけ（フローログ）か、ペイロードまで（ミラー）かの対比
- [ELB の運用設定（NLB とターゲットグループ）](elb-nlb.md)：ミラーターゲットに NLB を使う
- [AWS Network Firewall](network-firewall.md)：IDS / IPS での検査の使い分け
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：パケットはコピーできるが、Session Manager の通信は TLS のためコマンドは読めない
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：TLS 区間では暗号化されたコピーしか取れない。VPC 内が平文なら中身が読める
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：API の操作履歴であり、パケットの中身は見ない
