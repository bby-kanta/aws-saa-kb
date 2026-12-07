# 図の一覧

## ルール
- 形式は **`.drawio.svg`** にします。draw.io でそのまま開いて編集でき、GitHub や Markdown でも画像として表示されます。
- 背景は白にします（ソースの `mxGraphModel` に `background="#ffffff"`）。書き出しは `/home/box/tools/render-drawio.sh input.drawio output.drawio.svg` を使います。透明背景は GitHub（特にダークモード）で見づらいので使いません。
- ファイル名は **「サービス名-何の図か」**（英小文字とハイフン）にし、1枚1テーマにします。例：`traffic-mirroring-flow.drawio.svg`、`dx-gateway-multi-region.drawio.svg`
- 図は必ず関連する `topics/` ページの「図」の欄に埋め込みます：`![通信の流れ](../diagrams/traffic-mirroring-flow.drawio.svg)`
- 「AWSの質問窓口」bot が図を作ったら、(1) このフォルダに置く、(2) 関連トピックに埋め込む、(3) 下の表に1行追記する、の3つをセットで行います。
- 同じ図を直すときは上書きし、変更点は Git の履歴で追います。

## 一覧

| 図 | 関連トピック | 元になった質問 | 作成日 |
|---|---|---|---|
| [SCP・アイデンティティ・リソースベースの評価](iam-policy-evaluation-scp-identity-resource.drawio.svg) | [ポリシーの評価と条件キー](../topics/iam-policy-evaluation.md)、[Organizations と SCP](../topics/organizations-scp.md)、[S3 バケットポリシーと経路の制限](../topics/s3-bucket-policy.md) | SCP・アイデンティティポリシー・リソースベースポリシーの違い（同じアカウントと別アカウントの判定） | 2026-12-02 |
| [IAM Identity Center とアクセスポータル](iam-identity-center-access-portal.drawio.svg) | [フェデレーションと IAM Identity Center](../topics/identity-federation.md)、[IAM ロールとインスタンスプロファイル](../topics/iam-roles.md) | アクセスポータルと IAM Identity Center の違い（Okta ログイン後の画面と、入口アカウントからスイッチロールする流れ） | 2026-12-02 |
| [SQS → EventBridge Pipes → Step Functions → SES](sqs-pipes-step-functions-ses.drawio.svg) | [EventBridge Pipes](../topics/eventbridge-pipes.md)、[Step Functions](../topics/step-functions.md)、[Amazon SES](../topics/ses.md)、[Amazon SQS](../topics/sqs.md) | 実務で実装した確認メール送信（Lambda を外し、Pipes と Express ワークフローのサービス連携だけで完結させる） | 2026-12-02 |
| [S3 ゲートウェイ型エンドポイントと L3/L4・L7 の判定](s3-gateway-endpoint-l3-l4-vs-policy.drawio.svg) | [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](../topics/vpc-endpoints.md)、[セキュリティグループとネットワーク ACL](../topics/security-groups-nacl.md)、[S3 バケットポリシーと経路の制限](../topics/s3-bucket-policy.md)、[AWS Network Firewall](../topics/network-firewall.md) | Set 25 Q1・Q4。バケット名は HTTPS の中身（L7）にあり、セキュリティグループとネットワーク ACL では区別できない。AccessDenied はポリシー側の拒否で、ネットワーク ACL の拒否はタイムアウト | 2026-12-03 |
| [ハイブリッド DNS（Route 53 Resolver）](route53-resolver-hybrid-dns.drawio.svg) | [Route 53 Resolver（ハイブリッド DNS）](../topics/route53-resolver.md) | Set 26。本社からプライベートホストゾーンを引く流れ（インバウンド）と、VPC から社内ドメインを引く流れ（アウトバウンド）。DHCP オプションセットを本社 DNS にしたときの失敗の比較 | 2026-12-05 |
| [監査ログ：それぞれ何が記録されるか](audit-logging-what-each-records.drawio.svg) | [踏み台なしのインスタンス接続（Session Manager）](../topics/ssm-session-manager.md)、[AWS CloudTrail（API の操作履歴）](../topics/cloudtrail.md)、[VPC フローログ](../topics/vpc-flow-logs.md)、[VPC Traffic Mirroring](../topics/traffic-mirroring.md) | Set 27 Q3。セッション中のコマンドの保存先を CloudTrail のデータイベントと混同した。管理イベント・データイベント・フローログ・Traffic Mirroring・セッションログがそれぞれ残すものの比較 | 2026-12-06 |
| [TLS：どこで中身が取れるか](tls-where-content-is-visible.drawio.svg) | [TLS と終端する場所（中身を取れる場所）](../topics/tls-termination.md)、[踏み台なしのインスタンス接続（Session Manager）](../topics/ssm-session-manager.md)、[マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](../topics/multi-az-alb-asg.md)、[ELB の運用設定（NLB とターゲットグループ）](../topics/elb-nlb.md)、[AWS WAF](../topics/waf.md)、[VPC Traffic Mirroring](../topics/traffic-mirroring.md)、[VPC フローログ](../topics/vpc-flow-logs.md)、[RDS Multi-AZ とリードレプリカ](../topics/rds-multi-az-read-replica.md)、[セキュリティグループとネットワーク ACL](../topics/security-groups-nacl.md) | Set 27 Q3 の深掘り。「どこで取れば中身が取れるのか」。Session Manager は端から端まで TLS。よくある Web 構成は ALB で終端し、VPC 内は平文 HTTP が多い。原則は、暗号を解く端点で取る | 2026-12-06 |
| [TLS を終端する 4 つの構成の比較](lesson-tls-termination.drawio.svg) | [TLS と終端する場所（中身を取れる場所）](../topics/tls-termination.md)、[ELB の運用設定（NLB とターゲットグループ）](../topics/elb-nlb.md)、[Amazon CloudFront](../topics/cloudfront.md) | Set 28 Q1・Q2。ALB の HTTPS リスナー、NLB の TLS リスナー、NLB の TCP 443（インスタンスで復号）、CloudFront の 4 つで、どこで復号するか・証明書がどこにあるかの比較 | 2026-12-07 |
| [ACM の証明書はリージョンごと](lesson-acm-regions.drawio.svg) | [TLS と終端する場所（中身を取れる場所）](../topics/tls-termination.md)、[Amazon CloudFront](../topics/cloudfront.md)、[ELB の運用設定（NLB とターゲットグループ）](../topics/elb-nlb.md) | Set 28 Q1。CloudFront 用の ACM 証明書は us-east-1、ALB・NLB 用は東京。Terraform の provider alias で us-east-1 の証明書を作る書き方 | 2026-12-07 |
| [ACM 証明書の更新（DNS 検証・メール検証・インポート）](lesson-acm-dns-renewal.drawio.svg) | [TLS と終端する場所（中身を取れる場所）](../topics/tls-termination.md) | Set 28 Q3。DNS 検証は検証用 CNAME を残せば自動更新、メール検証は更新ごとに手動承認、インポートした証明書は手動で再インポート | 2026-12-07 |
| [Q4：オンプレから app.internal を引く（インバウンドエンドポイント）](q4-resolver-inbound.drawio.svg) | [Route 53 Resolver（ハイブリッド DNS）](../topics/route53-resolver.md)、[AWS Direct Connect](../topics/direct-connect.md) | Set 28 Q4（正解 D）。本社 DNS の条件付きフォワーダーから Direct Connect 経由でインバウンドエンドポイントへ転送し、VPC に関連付けたプライベートホストゾーンを引く流れ | 2026-12-07 |
| [Q5：EC2 にロールを渡して起動する（iam:PassRole）](q5-passrole.drawio.svg) | [iam:PassRole（サービスにロールを渡す権限）](../topics/iam-passrole.md)、[IAM ロールとインスタンスプロファイル](../topics/iam-roles.md) | Set 28 Q5（正解 B）。ec2:RunInstances と、AppRole に限定した iam:PassRole を持つ開発者がインスタンスを起動し、EC2 がインスタンスプロファイル経由で AppRole を使う流れ | 2026-12-07 |
