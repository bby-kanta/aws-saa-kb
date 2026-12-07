---
slug: tls-termination
title: TLS と終端する場所（中身を取れる場所）
domain: ネットワークセキュリティ
---

# TLS と終端する場所（中身を取れる場所）

原則は次の一文です。**中身を見たいなら、暗号を解く端点（終端する場所）で取る。**

## 仕組みの要点

- TLS（Transport Layer Security）は、通信を暗号化し、相手が本物かを証明書で確認し、途中で改ざんされていないかを検出する仕組みです。ブラウザで見る `https://` は、HTTP を TLS の上に乗せたものです。証明書は AWS::CertificateManager::Certificate / aws_acm_certificate（ACM 証明書）で発行・管理できます。
- 経路の途中（暗号化されている区間）では、中身は読めません。中身が見えるのは、暗号を解いた端点（クライアント、終端するサーバーやロードバランサー、復号したあとのホストの中）だけです。
- AWS の API 呼び出しと Session Manager のセッションは、途中に終端する場所がなく、端から端まで TLS です。インターフェイス型エンドポイントは通過するだけで、復号しません。
- よくある Web 構成では、ブラウザから AWS::ElasticLoadBalancingV2::LoadBalancer / aws_lb（ALB、load_balancer_type = "application"）までが TLS で、ALB が ACM 証明書を使って終端します。終端したあとは、WAF（aws_wafv2_web_acl）と ALB のアクセスログが URL やヘッダ（L7）を見られます。VPC 内のターゲット（EC2 / ECS）へは、平文の HTTP で届ける形が一般的です。規制が厳しい場合は、ALB からターゲットへ再暗号化します。
- アプリから RDS への通信の TLS は任意です。PostgreSQL では、パラメータグループの `rds.force_ssl=1` で必須にできます（MySQL では `require_secure_transport=ON` です）。
- Nitro ベースのインスタンス同士の通信は、物理層に近いところで自動的に暗号化されます。アプリケーションの TLS とは別の層で、設定は不要です。透過的なので、Traffic Mirroring が見るパケットは、インスタンスの ENI から出たあとの（TLS または平文 HTTP の）中身です。「Nitro があるから TLS の中身が読める」わけではありません。
- セキュリティグループ、ネットワーク ACL、VPC フローログが見られるのは IP とポート（L3/L4）だけです。バケット名や URL、コマンドは L7 にあり、TLS で暗号化されていればなおさら見えません。詳しくは [セキュリティグループとネットワーク ACL](security-groups-nacl.md) の L7 の図も参照してください。

### どこで中身が取れるか

| 経路 | 暗号を解く場所 | 中身を記録できる場所 | 記録できない場所 |
|---|---|---|---|
| Session Manager（端から端まで TLS） | 操作者の PC、Session Manager サービス、EC2 上の SSM Agent | ✓ セッションログ（S3 / CloudWatch Logs）、✓ OS の記録（シェル履歴 / auditd） | ✗ フローログ、✗ Traffic Mirroring（暗号化されたコピー）、✗ SG / NACL、✗ CloudTrail（StartSession などの API だけ） |
| よくある Web 構成（ALB で終端） | ALB（ACM 証明書）。規制が厳しければターゲットへ再暗号化。RDS は `rds.force_ssl=1` で必須にできる | ✓ WAF と ALB のアクセスログ（URL / ヘッダ）。VPC 内が平文なら Traffic Mirroring でも読める | ✗ フローログは平文でもメタデータだけ。✗ NLB の TLS パススルーや、TLS 検査なしの Network Firewall では IP / ポート / SNI まで |

### ACM 証明書の置き場所と更新（2026-12-06 レッスン）

- ACM はリージョンごとのサービスです。aws_lb（ALB / NLB）に付ける証明書はロードバランサーと同じリージョンで発行します。aws_cloudfront_distribution の viewer_certificate に指定できるのは us-east-1 で発行した証明書だけです（Terraform では provider の alias で us-east-1 を指定）。
- 入口ごとの終端：ALB の HTTPS リスナー（ALB で復号、再暗号化も可）、NLB の TLS リスナー（NLB で復号）、NLB の TCP リスナーで 443 を転送（ロードバランサーは復号せず、インスタンスで終端）、CloudFront（エッジで終端）。
- 1つの HTTPS リスナーで複数ドメインを扱うときは aws_lb_listener_certificate（追加の証明書）を足し、SNI で選び分けます。port 80 は default_action の type = "redirect" で HTTPS へ転送します。
- validation_method = "DNS" で発行し、検証用 CNAME（aws_route53_record）を残すと自動更新されます。メール検証は更新ごとに承認が必要で、インポートした証明書は自動更新されません。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-06：Set 27 Q3 のセッションログの深掘りのあと、「どこで取れば中身が取れるのか、どこで取ろうとすれば取れないのか」と質問がありました。Traffic Mirroring はパケットをコピーできますが、Session Manager の通信は TLS のため読めません。フローログは、VPC 内が平文の HTTP でも中身は記録せず、メタデータ（IP / ポートなど）だけです。
- 「データイベント」や「ミラー」という名前から中身まで取れると感じやすい点は、[踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md) の比較と同じです。見えるかどうかは、その仕組みが暗号を解く端点にいるかどうかで決まります。
- 2026-12-06：「EC2 から Traffic Mirroring に送ればいいのでは？」という質問もありました。Traffic Mirroring は送り先ではなく、ENI を通るパケットのコピーです。SSM Agent は OS の中で TLS 化してから ENI へ出すので、ミラーされるのは暗号文だけです。詳しくは [VPC Traffic Mirroring](traffic-mirroring.md) の Q&A を参照してください。

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。公開する Web は、aws_lb（ALB）に aws_acm_certificate（ACM 証明書）を付けて TLS を終端し、aws_wafv2_web_acl（Web ACL）とアクセスログで URL やヘッダを見ます。VPC 内の EC2 / ECS へは平文の HTTP で届けることが多く、個人情報などを扱うシステムでは ALB からターゲットへ再暗号化します。本番の PostgreSQL では、パラメータグループで `rds.force_ssl=1` にして、アプリからの接続も TLS 必須にします。

運用者がインスタンスに入る Session Manager は、途中で終端しないため、フローログや Traffic Mirroring ではコマンドは読めません。入力と出力は、セッションログとしてログ集約アカウントの S3 と CloudWatch Logs に残します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-06 | [Set 28 Q1](../sets/2026-12-06-set28.md) | CloudFront で使う ACM 証明書のリージョン（us-east-1） | 未回答 |
| 2026-12-06 | [Set 28 Q2](../sets/2026-12-06-set28.md) | ロードバランサーで復号しない構成（NLB の TCP リスナーで 443 を転送） | 未回答 |
| 2026-12-06 | [Set 28 Q3](../sets/2026-12-06-set28.md) | ACM 証明書の自動更新（DNS 検証と検証用 CNAME） | 未回答 |
<!-- AUTO:history:end -->

## 図

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

4 つの終端パターンと、ACM のリージョン・更新は、1 枚ずつに分けています（同じ図に複数パターンを載せると文字が小さくなります）。4 つを並べた比較は [lesson-tls-termination.drawio.svg](../diagrams/lesson-tls-termination.drawio.svg) にも残してあります。

![ALB の HTTPS リスナーで TLS を終端する](../diagrams/lesson-tls-alb-https.drawio.svg)

aws_lb_listener（リスナー）protocol = HTTPS。ALB で復号するので L7（URL・ヘッダ）が見え、WAF が使えます。証明書は東京（ap-northeast-1）の aws_acm_certificate（ACM 証明書）です。

![NLB の TLS リスナーで TLS を終端する](../diagrams/lesson-tls-nlb-tls.drawio.svg)

aws_lb_listener（リスナー）protocol = TLS。NLB で復号します。証明書は東京の ACM です。L4 のままなので、URL やヘッダは見えません。

![NLB の TCP 443 は復号せず、インスタンスで終端する](../diagrams/lesson-tls-nlb-tcp.drawio.svg)

aws_lb_listener（リスナー）protocol = TCP。NLB は中身を見ず、証明書と復号はインスタンス側です。送信元 IP はそのまま届きます。

![CloudFront のエッジで TLS を終端する](../diagrams/lesson-tls-cloudfront.drawio.svg)

aws_cloudfront_distribution（ディストリビューション）。エッジで復号し、証明書は us-east-1 の ACM だけが使えます。

![ALB・NLB 用の ACM 証明書は東京で作る](../diagrams/lesson-acm-tokyo.drawio.svg)

ALB / NLB に付ける証明書は、ロードバランサーと同じリージョン（東京）で発行します。

![CloudFront 用の ACM 証明書は us-east-1 で作る](../diagrams/lesson-acm-us-east-1.drawio.svg)

viewer_certificate に指定できるのは us-east-1 の証明書だけです。東京の証明書は付けられません。

![Terraform で us-east-1 の ACM 証明書を作る](../diagrams/lesson-acm-terraform-alias.drawio.svg)

provider の alias（us_east_1）を使い、aws_acm_certificate に provider = aws.us_east_1 を指定します。

![DNS 検証なら、ACM 証明書は自動で更新される](../diagrams/lesson-acm-renewal-dns.drawio.svg)

validation_method = "DNS"。検証用 CNAME（aws_route53_record）を残せば、ACM が自動で更新します。

![メール検証は、更新のたびに手動の承認が必要](../diagrams/lesson-acm-renewal-email.drawio.svg)

validation_method = "EMAIL"。更新のときも承認メールが届き、承認しないと期限切れになります。

![インポートした証明書は、ACM が自動更新しない](../diagrams/lesson-acm-renewal-imported.drawio.svg)

certificate_body / private_key で取り込んだ証明書は、自分で再インポートします。同じ ARN に上書きできます。

## 解説動画

Q3 深掘りの原則「中身を見たいなら、TLS の終端で取る」を、Session Manager とよくある Web 構成で比較しています。

- [踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/P4zVW7v3yrU)、公開前、23:52）

## 関連トピック

- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：端から端まで TLS。コマンドはセッションログと OS の記録で残す
- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：よくある Web 構成の ALB。ここで TLS を終端する
- [ELB の運用設定（NLB とターゲットグループ）](elb-nlb.md)：NLB の TLS パススルーでは中身は見えず、IP / ポートまで
- [AWS WAF](waf.md)：ALB が復号したあとの L7（URL / ヘッダ）を検査する
- [VPC Traffic Mirroring](traffic-mirroring.md)：送り先ではなく ENI のパケットをコピーする。TLS 区間では暗号文だけ。VPC 内が平文なら中身が読める（Q&A あり）
- [VPC フローログ](vpc-flow-logs.md)：平文でもメタデータ（IP / ポート）だけ。中身は記録しない
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：見えるのは IP とポート（L3/L4）だけ。URL やコマンドは見えない
- [RDS Multi-AZ とリードレプリカ](rds-multi-az-read-replica.md)：アプリからの接続は `rds.force_ssl=1`（PostgreSQL）で TLS を必須にできる
- [AWS Network Firewall](network-firewall.md)：TLS 検査なしでは SNI まで。中身を見るには検査（終端に近い処理）が必要
- [Amazon CloudFront](cloudfront.md)：エッジで TLS を終端する。viewer_certificate の ACM 証明書は us-east-1 だけ
