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

## よく混同する点・勘太さんの誤答傾向

- 2026-11-30 に、ペイロード分析の要件で「フローログを ALL にする」を選びました（フローログはペイロードを残しません）。
- 2026-11-30 に、Traffic Mirroring の送り先を S3 だと思い込み、メタデータの長期保管問題で選びました。送り先は ENI か NLB だけです。
- 通信の流れ（どの ENI から複製が飛ぶか）が分かりにくいと感じています。複製はミラー元 ENI から VXLAN で出ます。

## 実際の会社だと

決済系など監査やインシデント調査が必要なシステムの ENI だけをミラー元にし、Transit Gateway の先にあるセキュリティアカウントの NLB をターゲットにします。NLB の背後で IDS の Auto Scaling グループが動き、アラートだけを SIEM（ログ分析基盤）に送り、必要な期間の pcap だけを S3 に保管します。通常の監視はフローログ、中身が必要なときだけミラー、という使い分けです。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-29 | [Set 22 Q2](../sets/2026-11-29-set22.md) | Traffic Mirroring によるパケット検査 | ❌（B→A） |
| 2026-11-30 | [Set 23 Q2](../sets/2026-11-30-set23.md) | Traffic Mirroring によるパケット検査（セッション・フィルター・ターゲット） | ⭕ |
| 2026-11-30 | [Set 23 Q4](../sets/2026-11-30-set23.md) | VPC フローログの TrafficType と出力先（ALL と S3） | ❌（B→C） |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：IGW → ALB → Web 用 EC2（eni-A、ミラー元）の本来の通信（実線）と、eni-A → NLB → IDS 用 EC2（eni-B）への VXLAN UDP 4789 の複製（点線）を分けた図。別アカウントの場合は Transit Gateway 経由も描く

## 関連トピック

- [Transit Gateway](transit-gateway.md)：別アカウントのミラーターゲットへ TGW 経由で複製を送る
- [VPC フローログ](vpc-flow-logs.md)：メタデータだけ（フローログ）か、ペイロードまで（ミラー）かの対比
- [ELB の運用設定（NLB とターゲットグループ）](elb-nlb.md)：ミラーターゲットに NLB を使う
- [AWS Network Firewall](network-firewall.md)：IDS / IPS での検査の使い分け
