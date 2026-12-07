---
slug: auto-scaling
title: Auto Scaling のヘルスチェックとスケーリング
domain: 高可用性・災害対策
---

# Auto Scaling のヘルスチェックとスケーリング

## 仕組みの要点

- HealthCheckType / health_check_type を ELB にすると、ターゲットグループで unhealthy になったインスタンスを Auto Scaling グループが自動で入れ替えます。既定の EC2 では、OS が動いていれば入れ替えません。
- HealthCheckGracePeriod / health_check_grace_period（猶予期間）は、起動直後にヘルスチェックで落とされないための待ち時間です。
- SQS の滞留数（1台あたりのメッセージ数）をメトリクスにしたターゲット追跡スケーリングで、ワーカー台数を調整できます。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-19 に、応答しないインスタンスへの対策として「台数を1台増やす」を選びました。台数を増やしても壊れたインスタンスは残るので、ELB ヘルスチェックで入れ替えます。

## 実際の会社だと

API サーバーの ASG は health_check_type を ELB にし、アプリが固まったインスタンスは自動で作り直します。バッチのワーカーは SQS の滞留数でスケールします。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-17 | [Set 11 Q4](../sets/2026-11-17-set11.md) | Auto Scaling グループのヘルスチェック種類 | 期限切れ |
| 2026-11-19 | [Set 14 Q4](../sets/2026-11-19-set14.md) | Auto Scaling グループのヘルスチェック種類 | ❌（A→C） |
| 2026-11-21 | [Set 16 Q3](../sets/2026-11-21-set16.md) | キュー滞留数に応じた Auto Scaling | ⭕ |
| 2026-11-21 | [Set 16 Q4](../sets/2026-11-21-set16.md) | ASG のヘルスチェック猶予期間 | ⭕ |
| 2026-12-07 | [Set 29 Q7](../sets/2026-12-07-set29.md) | Auto Scaling グループのヘルスチェック種類 | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [Amazon SQS](sqs.md)：キューの滞留数でワーカーをスケール
- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：ASG のヘルスチェックで壊れた台を入れ替え
- [EC2 の自動復旧](ec2-auto-recovery.md)：ASG で入れ替えるか、同じインスタンスのまま復旧するか
