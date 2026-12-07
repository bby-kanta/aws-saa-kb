---
slug: elb-nlb
title: ELB の運用設定（NLB とターゲットグループ）
domain: 高可用性・災害対策
---

# ELB の運用設定（NLB とターゲットグループ）

## 仕組みの要点

- NLB（aws_lb、load_balancer_type = network）は AZ ごとに固定 IP（Elastic IP も可）を持てます。
- enable_cross_zone_load_balancing（クロスゾーン負荷分散）を有効にすると、AZ ごとの台数の偏りがあっても均等に分散します。NLB は既定で無効です。
- deregistration_delay（登録解除の遅延）は、外すインスタンスへの処理中のリクエストを終わらせるための待ち時間です。
- NLB で TLS をパススルー（解読せずにそのまま転送）すると、NLB 自身は中身を見ません。見えるのは IP とポートまでです。ALB で終端する場合との対比は [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

取引先のファイアウォールで IP を許可してもらう必要があるシステムでは、NLB に Elastic IP を付けて固定 IP を渡します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 16 Q1](../sets/2026-11-21-set16.md) | NLB のクロスゾーン負荷分散 | ⭕ |
| 2026-11-21 | [Set 16 Q2](../sets/2026-11-21-set16.md) | ターゲットグループの登録解除の遅延 | ⭕ |
| 2026-11-21 | [Set 16 Q5](../sets/2026-11-21-set16.md) | NLB の AZ ごとの固定 IP | ⭕ |
| 2026-12-06 | [Set 28 Q2](../sets/2026-12-06-set28.md) | ロードバランサーで復号しない構成（NLB の TCP リスナーで 443 を転送） | 未回答 |
<!-- AUTO:history:end -->

## 図

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

![NLB の TLS リスナーで TLS を終端する](../diagrams/lesson-tls-nlb-tls.drawio.svg)

aws_lb_listener（リスナー）protocol = TLS。NLB で復号し、証明書は東京の ACM です。L4 のままなので URL やヘッダは見えません。

![NLB の TCP 443 は復号せず、インスタンスで終端する](../diagrams/lesson-tls-nlb-tcp.drawio.svg)

aws_lb_listener（リスナー）protocol = TCP。NLB は中身を見ず、証明書と復号はインスタンス側です。送信元 IP はそのまま届きます。

![ALB の HTTPS リスナーで TLS を終端する](../diagrams/lesson-tls-alb-https.drawio.svg)

比較用：ALB の HTTPS リスナーは ALB で復号し、L7 が見えます。証明書は同じく東京の ACM です。

![ALB・NLB 用の ACM 証明書は東京で作る](../diagrams/lesson-acm-tokyo.drawio.svg)

ALB / NLB に付ける証明書は、ロードバランサーと同じリージョン（東京）で発行します。

## 関連トピック

- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：ロードバランサーの運用設定
- [AWS Global Accelerator](global-accelerator.md)：固定 IP が必要な場面での使い分け
- [AWS PrivateLink（エンドポイントサービス）](privatelink.md)：エンドポイントサービスの背後には NLB を置く
- [VPC Traffic Mirroring](traffic-mirroring.md)：ミラーターゲットに NLB を使う
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：NLB の TLS パススルーでは中身は見えず、IP / ポートまで。ALB で終端すると L7 が見える
