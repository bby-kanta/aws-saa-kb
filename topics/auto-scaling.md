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

## ターゲットグループのヘルスチェックと ASG の health_check_type

- ヘルスチェックをする主体は 2 つあり、別々に動きます。
  - AWS::ElasticLoadBalancingV2::TargetGroup / aws_lb_target_group（ターゲットグループ）の `health_check { path = "/health" }` は、ASG の health_check_type に関係なく、常に各 EC2 へ GET /health を送ります。結果は「ALB がそのインスタンスにリクエストを転送するかどうか」に使われます。
  - AWS::AutoScaling::AutoScalingGroup / aws_autoscaling_group（Auto Scaling グループ）の HealthCheckType / health_check_type は、「どの結果を見てインスタンスを入れ替えるか」の設定です。
- `health_check_type = "EC2"`（既定）：EC2 のステータスチェック（システム／インスタンス。ハードウェアや OS が動いているか）だけを見ます。アプリが固まって /health に応答しなくても、OS が動いていれば正常と判断します。ターゲットグループは unhealthy と判定して ALB の転送を止めますが、ASG はその結果を見ないので入れ替えず、リクエストを処理できる台数が減ったままになります。
- `health_check_type = "ELB"`：EC2 のステータスチェックに加えて、ターゲットグループのヘルスチェックの結果も見ます。unhealthy になったインスタンスを終了し、aws_launch_template（起動テンプレート）から新しいインスタンスを起動します。
- ヘルスチェックのリクエスト自体は "EC2" でも飛んでいて、ALB が転送を止めるのに役立っています。変わらないのは ASG が入れ替えに使うかどうかだけです。
- HealthCheckGracePeriod / health_check_grace_period = 300（起動直後の猶予時間）：新しく起動したインスタンスは、起動してから 300 秒は、ターゲットグループが unhealthy と判定しても ASG は入れ替えません（アプリの起動待ち）。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-19 に、応答しないインスタンスへの対策として「台数を1台増やす」を選びました。台数を増やしても壊れたインスタンスは残るので、ELB ヘルスチェックで入れ替えます。
- 2026-12-08 に「HealthCheckType を ec2 にするともしかしてヘルスチェックのエンドポイントにリクエストしない？やっても意味ないよね？」と質問がありました。リクエストは飛んでいて、ALB は転送を止めるのに使います。ASG が入れ替えの判断にその結果を使わないだけです。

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
| 2026-12-07 | [Set 29 Q7](../sets/2026-12-07-set29.md) | Auto Scaling グループのヘルスチェック種類 | ⭕ |
<!-- AUTO:history:end -->

## 図

![health_check_type = "EC2"（既定）](../diagrams/asg-health-check-type-ec2.drawio.svg)

ターゲットグループは両方の EC2 に GET /health を送り、アプリが固まった EC2 を unhealthy と判定して ALB は転送を止めます。ASG は EC2 のステータスチェック（正常）だけを見るので入れ替えません。下の ✕ 付きの点線が「ASG はこの結果を見ない」です。

![health_check_type = "ELB"](../diagrams/asg-health-check-type-elb.drawio.svg)

ASG はターゲットグループの unhealthy も見て、固まったインスタンスを終了し、aws_launch_template（起動テンプレート）から新しいインスタンスを起動します。health_check_grace_period = 300（起動直後の猶予時間）の注意も書いています。

## 関連トピック

- [Amazon SQS](sqs.md)：キューの滞留数でワーカーをスケール
- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：ASG のヘルスチェックで壊れた台を入れ替え
- [EC2 の自動復旧](ec2-auto-recovery.md)：ASG で入れ替えるか、同じインスタンスのまま復旧するか
