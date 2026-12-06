---
slug: multi-az-alb-asg
title: マルチ AZ 構成（ALB ＋ Auto Scaling グループ）
domain: 高可用性・災害対策
---

# マルチ AZ 構成（ALB ＋ Auto Scaling グループ）

## 仕組みの要点

- AWS::ElasticLoadBalancingV2::LoadBalancer / aws_lb（ALB）と AWS::AutoScaling::AutoScalingGroup / aws_autoscaling_group（Auto Scaling グループ）を複数 AZ にまたがって配置し、1つの AZ が止まっても処理を続けます。
- AZ 障害を見込むなら、1つの AZ が落ちても残りの AZ だけで必要台数を満たすように台数を設計します。
- aws_lb（ALB）の IP は台数の増減に応じて変わります。接続先は IP ではなく、ALB の DNS 名で指定します。
- よくある形では、ブラウザから ALB までを TLS で保護し、ALB が aws_acm_certificate（ACM 証明書）で終端します。VPC 内のターゲットへは平文の HTTP で届けることが多く、規制が厳しい場合は再暗号化します。詳しくは [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

本番は 3 AZ に Web サーバーを分散し、1 AZ が落ちても残り 2 AZ で通常負荷をさばける台数にしています。dev は 1 AZ でコストを抑えます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-17 | [Set 11 Q1](../sets/2026-11-17-set11.md) | マルチAZ（ALB + Auto Scaling グループ） | 期限切れ |
| 2026-11-17 | [Set 11 Q5](../sets/2026-11-17-set11.md) | AZ 障害を見込んだ台数設計 | 期限切れ |
| 2026-11-19 | [Set 14 Q1](../sets/2026-11-19-set14.md) | マルチAZ（ALB + Auto Scaling グループ） | ⭕ |
| 2026-11-19 | [Set 14 Q5](../sets/2026-11-19-set14.md) | AZ 障害を見込んだ台数設計 | ⭕ |
<!-- AUTO:history:end -->

## 図

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

ALB ＋ ASG のマルチ AZ 構成図は、まだありません。

## 関連トピック

- [Auto Scaling のヘルスチェックとスケーリング](auto-scaling.md)：ASG のヘルスチェックで壊れた台を入れ替え
- [RDS Multi-AZ とリードレプリカ](rds-multi-az-read-replica.md)：Web 層と DB 層のマルチ AZ
- [ELB の運用設定（NLB とターゲットグループ）](elb-nlb.md)：ロードバランサーの運用設定
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：よくある Web 構成では ALB で TLS を終端する。WAF とアクセスログはここで L7 を見る
- [Amazon EFS](efs.md)：複数 AZ の Web サーバーでファイルを共有
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：ALB の IP は増減するため、接続先は名前で指定する（DNS の基礎 Q&A）
