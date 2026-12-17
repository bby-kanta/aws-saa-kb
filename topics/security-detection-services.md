---
slug: security-detection-services
title: セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）
domain: ネットワークセキュリティ
---

# セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）

## 仕組みの要点

| サービス | IaC 名 | 材料・対象 | 何をするか |
|---|---|---|---|
| GuardDuty | AWS::GuardDuty::Detector / aws_guardduty_detector（GuardDuty の検出器） | CloudTrail の管理イベント、VPC フローログ、DNS クエリログ（AWS 側で直接読む。自分で証跡やフローログを作らなくてよい）。オプションで S3 データイベント、EKS、RDS ログイン、EBS のマルウェアスキャン | いま起きている不審な動き（普段使わないリージョンでの大量起動、マイニング用ドメインとの通信、漏れたアクセスキーの使用）を検出 |
| Inspector | aws_inspector2_enabler（Inspector の有効化） | EC2 の OS パッケージ（SSM エージェントまたはエージェントレス）、ECR のコンテナイメージ、Lambda 関数 | 既知の脆弱性（CVE）とネットワーク到達性を継続スキャン。新しい CVE で自動再評価 |
| Macie | AWS::Macie::Session / aws_macie2_account（Macie の有効化）、aws_macie2_classification_job（検出ジョブ） | S3 のオブジェクトの中身だけ | 氏名、カード番号、マイナンバーなどの機密データを検出。バケットの公開・暗号化も評価 |
| Security Hub | AWS::SecurityHub::Hub / aws_securityhub_account（Security Hub の有効化） | GuardDuty・Inspector・Macie などの検出結果、Config ルール | 検出結果を共通形式（ASFF）で集約。aws_securityhub_standards_subscription（セキュリティ標準）で設定をチェック。aws_securityhub_finding_aggregator でリージョン集約 |
| Detective | AWS::Detective::Graph / aws_detective_graph（動作グラフ） | CloudTrail、フローログ、GuardDuty の検出結果 | 検出結果の原因を、IP・ロール・リソースのつながりでたどって調査（検出はしない） |
| Firewall Manager | aws_fms_admin_account（管理者）、AWS::FMS::Policy / aws_fms_policy（ポリシー） | Organizations の全アカウントの ALB・CloudFront・VPC など | WAF、Shield Advanced、セキュリティグループ、Network Firewall、DNS Firewall のルールを配り、remediation_enabled（自動修復）で新しいリソースにも自動適用。Organizations と Config が前提 |

- どのサービスも Organizations の委任管理者（セキュリティ用アカウント）から全アカウントをまとめて有効にできます。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-08 の Set 30 で初めて出題しました。
- 見分け方：「いま起きている不審な動き」→ GuardDuty、「ソフトの脆弱性（CVE）」→ Inspector、「S3 の中の個人情報」→ Macie、「まとめて見る・ベストプラクティスのチェック」→ Security Hub、「原因をたどる」→ Detective、「組織全体にルールを配って守らせる」→ Firewall Manager。
- 設定がルールに合っているかの評価は Config ルール。通信のメタデータの記録はフローログ、API の記録は CloudTrail で、どれも自分で分析しないと検知にはなりません。

## 実際の会社だと

Organizations の中にセキュリティ用のアカウントを 1 つ作り、GuardDuty・Inspector・Macie・Security Hub・Firewall Manager の委任管理者をそこに集めます。新しい dev アカウントは各サービスの自動有効化で対象になり、セキュリティ部門は Okta → Identity Center の専用の許可セットでセキュリティアカウントに入り、Security Hub の画面で検出結果を確認します。重要度の高い検出結果は EventBridge → SNS で Slack に通知し、設定は Terraform で管理します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-08 | [Set 30 Q1](../sets/2026-12-08-set30.md) | 不審な動きの自動検知（GuardDuty と Organizations の委任管理者） | ❌（未回答→C） |
| 2026-12-08 | [Set 30 Q2](../sets/2026-12-08-set30.md) | 既知の脆弱性（CVE）の継続スキャン（Inspector） | ⭕ |
| 2026-12-08 | [Set 30 Q3](../sets/2026-12-08-set30.md) | S3 の中の個人情報の洗い出し（Macie） | ❌（未回答→D） |
| 2026-12-08 | [Set 30 Q4](../sets/2026-12-08-set30.md) | 検出結果と設定チェックの一元管理（Security Hub） | ⭕ |
| 2026-12-08 | [Set 30 Q5](../sets/2026-12-08-set30.md) | 組織全体への WAF ルールの強制（Firewall Manager） | ⭕ |
| 2026-12-18 | [Set 33 Q5](../sets/2026-12-18-set33.md) | AWS Organizations 全体での DNS ファイアウォールの一元適用（Firewall Manager） | 未回答 |
<!-- AUTO:history:end -->

## 図

Set 30 の事前学習用の図です（答えを示さない、仕組みだけの図）。

![検出サービスの材料と Security Hub への集約（事前学習）](../diagrams/set30-pre-detection-to-securityhub.drawio.svg)

材料と検出サービスの対応です。aws_cloudtrail（CloudTrail）、VPC フローログ、DNS ログは aws_guardduty_detector（GuardDuty、脅威の検出）の材料です。aws_instance（EC2）、aws_ecr_repository（ECR のイメージ）、aws_lambda_function（Lambda 関数）は aws_inspector2_enabler（Inspector、脆弱性のスキャン）の対象です。aws_s3_bucket（S3 バケット）は aws_macie2_account（Macie、機密データの検出）の対象です。それぞれの検出結果は aws_securityhub_account（Security Hub、検出結果をまとめて見る）に集まります。GuardDuty はログを直接読みます。VPC フローログや CloudTrail の証跡を自分で有効にしなくても、GuardDuty は AWS 側のログを分析します。

![Detective は検出結果を調査するためのグラフ（事前学習）](../diagrams/set30-pre-detective.drawio.svg)

GuardDuty の検出結果を調査するときは aws_detective_graph（動作グラフ）を使います。どの IP アドレス（例：203.0.113.10）が、どの IAM ロール（aws_iam_role）で、どのリソース（aws_s3_bucket）に触れたかを、つながりのグラフと時間の並び（10:00 → 10:05 → 10:20）でたどれます。Detective は検出をしない（調査用）です。検出するのは GuardDuty などで、Detective はその原因をたどるために使います。

![Firewall Manager が組織全体に共通の WAF を配る仕組み（事前学習）](../diagrams/set30-pre-firewall-manager.drawio.svg)

AWS Organizations（aws_organizations_organization）の中に Firewall Manager の管理者アカウント（aws_fms_admin_account）があります。そこの aws_fms_policy（remediation_enabled = true）が、メンバーアカウントの VPC のパブリックサブネットにある aws_lb（ALB）と、aws_cloudfront_distribution に、共通の aws_wafv2_web_acl（WAF）を適用します。新しく追加したアカウントのリソースにも自動で適用されます。Firewall Manager を使うには AWS Organizations が必要です。

## 関連トピック

- [VPC フローログ](vpc-flow-logs.md)：フローログを自分で作らなくても、GuardDuty は AWS 側でフローログを分析して不審な通信を検出する
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：GuardDuty は CloudTrail の管理イベントを AWS 側で分析し、漏れたアクセスキーの不正使用などを検出する
- [AWS Config（設定履歴）](aws-config.md)：Security Hub のセキュリティ標準と Firewall Manager は、Config の有効化が前提
- [AWS WAF](waf.md)：Firewall Manager で共通の Web ACL を組織全体に自動適用する
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：バケットポリシーは誰が読めるか、Macie は中に何が入っているか
- [Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）](route53-dns-firewall.md)：GuardDuty は DNS ログから不審な名前解決を検知するだけ、Firewall Manager で DNS Firewall を組織全体へ自動適用できる
