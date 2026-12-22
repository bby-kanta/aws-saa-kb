# AWS SAA 学習ナレッジベース（勘太さん）

AI はまず [AGENTS.md](AGENTS.md) を読みます。出題ルールは [rules/question-style.md](rules/question-style.md)、苦手判定は [rules/weak-topic-detection.md](rules/weak-topic-detection.md)、図の一覧は [diagrams/index.md](diagrams/index.md)、解説動画は [videos/README.md](videos/README.md)、日ごとの記録は [log/](log/) です。

## 現状サマリー

<!-- AUTO:summary:start -->
_自動生成: 2026-12-23 00:50 JST（`export_kb.py`）_

- 全体の正答率: **67.4%**（97/144 問）
- 問題数 149、レッスン 31 回、セット 34 個
- 未回答のセット: [Set 34](sets/2026-12-22-set34.md)

### 分野ごとの正答率

| 分野 | 重み | 自信度 | 正答率 | 回答数 | 直近の誤答 | 卒業 |
|---|---|---|---|---|---|---|
| IAM・アクセス管理 | 13.5 | 2 | 66.7% | 21 | 2026-12-07 | 2026-11-15 |
| ネットワークセキュリティ | 10.0 | 1 | 61.2% | 85 | 2026-12-22 | - |
| データ保護・暗号化 | 8.0 | 1 | 100.0% | 1 | - | - |
| 疎結合・サーバーレス | 13.0 | 2 | 100.0% | 9 | - | 2026-11-17 |
| 高可用性・災害対策 | 13.0 | 2 | 76.0% | 25 | 2026-12-08 | 2026-11-24 |
| ストレージ | 7.0 | 1 | 50.0% | 2 | 2026-11-21 | - |
| コンピューティング | 5.0 | 1 | - | 0 | - | - |
| データベース・キャッシュ | 7.0 | 1 | - | 0 | - | - |
| 配信・データ取り込み | 5.0 | 1 | - | 0 | - | - |
| コンピューティングのコスト | 8.0 | 1 | 100.0% | 1 | - | - |
| ストレージ・DBのコスト | 6.0 | 1 | - | 0 | - | - |
| ネットワークのコストと管理ツール | 6.0 | 1 | - | 0 | - | - |
<!-- AUTO:summary:end -->

## 苦手トピック

<!-- AUTO:weak:start -->
_判定ルール: [rules/weak-topic-detection.md](rules/weak-topic-detection.md)。優先度の高い順。_

| 優先度 | トピック | 正答率 | 直近の誤答 | 理由 | 自己申告 |
|---|---|---|---|---|---|
| 17 | [Route 53 Resolver（ハイブリッド DNS）](topics/route53-resolver.md) | 0.0%（0/6） | 2026-12-22 | 正答率 0.0%；直近の回答が誤答；「不明」で回答 | ハイブリッド DNS（Route 53 Resolver） |
| 10 | [Site-to-Site VPN](topics/site-to-site-vpn.md) | 40.0%（2/5） | 2026-12-22 | 正答率 40.0%；直近の回答が誤答；「不明」で回答 | オンプレとの接続 |
| 9 | [AWS Direct Connect](topics/direct-connect.md) | 40.0%（2/5） | 2026-12-07 | 正答率 40.0% | オンプレとの接続 |
| 8 | [Transit Gateway](topics/transit-gateway.md) | 25.0%（1/4） | 2026-12-22 | 正答率 25.0%；直近の回答が誤答；「不明」で回答 | オンプレとの接続 |
| 8 | [VPC Traffic Mirroring](topics/traffic-mirroring.md) | 40.0%（2/5） | 2026-12-13 | 正答率 40.0%；混同2回以上で確定: Traffic Mirroring とフローログ（ペイロードか／送り先は S3 ではなく ENI・NLB） | ログ・調査系 |
| 8 | [S3 バケットポリシーと経路の制限](topics/s3-bucket-policy.md) | 42.9%（3/7） | 2026-12-10 | 正答率 42.9%；直近の回答が誤答；「不明」で回答 | - |
| 7 | [AWS Client VPN（在宅の社員の PC から VPC に接続する）](topics/client-vpn.md) | 40.0%（2/5） | 2026-12-13 | 正答率 40.0%；直近の回答が誤答；「不明」で回答 | - |
| 7 | [VPC Reachability Analyzer](topics/reachability-analyzer.md) | 60.0%（3/5） | 2026-11-30 | 正答率 60.0%；混同2回以上で確定: Reachability Analyzer と Trusted Advisor（2026-11-30 に2回） | ログ・調査系 |
| 7 | [ポリシーの評価と条件キー](topics/iam-policy-evaluation.md) | 60.0%（3/5） | 2026-11-15 | 正答率 60.0%；混同2回以上で確定: リソースベースポリシーの Principal と Action（2026-11-12・11-15） | - |
| 6 | [Amazon CloudFront](topics/cloudfront.md) | 50.0%（2/4） | 2026-12-13 | 正答率 50.0%；直近の回答が誤答；「不明」で回答 | - |
| 6 | [AWS WAF](topics/waf.md) | 60.0%（3/5） | 2026-12-13 | 正答率 60.0%；直近の回答が誤答；「不明」で回答 | - |
| 6 | [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](topics/security-detection-services.md) | 66.7%（4/6） | 2026-12-10 | 正答率 66.7% | - |
| 6 | [VPC フローログ](topics/vpc-flow-logs.md) | 80.0%（4/5） | 2026-11-30 | 混同2回以上で確定: フローログと Traffic Mirroring（メタデータを S3 に出せるのはフローログ） | ログ・調査系 |
| 5 | [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](topics/gateway-load-balancer.md) | 60.0%（3/5） | 2026-12-18 | 正答率 60.0% | - |
| 5 | [セキュリティグループとネットワーク ACL](topics/security-groups-nacl.md) | 62.5%（5/8） | 2026-12-08 | 正答率 62.5%；直近の回答が誤答；「不明」で回答 | - |
| 4 | [送信専用インターネットゲートウェイ（IPv6）](topics/egress-only-igw.md) | 0.0%（0/2） | 2026-12-13 | 正答率 0.0%；直近の回答が誤答；「不明」で回答 | - |
| 3 | [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](topics/cloudfront-origin-protection.md) | 40.0%（2/5） | 2026-12-08 | 正答率 40.0%；直近の回答が誤答 | - |
| 3 | [AWS CloudTrail（API の操作履歴）](topics/cloudtrail.md) | 66.7%（2/3） | 2026-12-06 | 正答率 66.7%；直近の回答が誤答 | ログ・調査系 |
| 3 | [AWS Directory Service](topics/directory-service.md) | 0.0%（0/1） | 2026-11-14 | 正答率 0.0%；直近の回答が誤答；「不明」で回答 | - |
| 3 | [Organizations と SCP](topics/organizations-scp.md) | 50.0%（1/2） | 2026-11-12 | 正答率 50.0% | - |
| 2 | [AWS Backup](topics/aws-backup.md) | 0.0%（0/2） | 2026-12-08 | 正答率 0.0%；直近の回答が誤答 | - |
| 2 | [iam:PassRole（サービスにロールを渡す権限）](topics/iam-passrole.md) | 33.3%（1/3） | 2026-12-07 | 正答率 33.3%；直近の回答が誤答 | - |
| 2 | [AWS PrivateLink（エンドポイントサービス）](topics/privatelink.md) | 66.7%（4/6） | 2026-12-03 | 正答率 66.7% | - |
| 1 | [Route 53 のルーティングポリシー](topics/route53-routing.md) | 66.7%（2/3） | 2026-11-24 | 正答率 66.7% | - |
| 1 | [Amazon EFS](topics/efs.md) | 50.0%（1/2） | 2026-11-21 | 正答率 50.0% | - |
| 1 | [RDS Multi-AZ とリードレプリカ](topics/rds-multi-az-read-replica.md) | 66.7%（2/3） | 2026-11-19 | 正答率 66.7% | - |

自己申告の苦手: ログ・調査系（2026-11-30）、オンプレとの接続（2026-12-01）、ハイブリッド DNS（Route 53 Resolver）（2026-12-05）、踏み台なしのインスタンス接続（Session Manager）（2026-12-06）
<!-- AUTO:weak:end -->

## 次の復習予定

<!-- AUTO:due:start -->
_期日順。全件は [data/due.json](data/due.json)。_

| 期日 | 状態 | トピック | 論点 | 出題元 |
|---|---|---|---|---|
| 2026-12-23 | 予定 | [Transit Gateway](topics/transit-gateway.md)、[Site-to-Site VPN](topics/site-to-site-vpn.md) | Transit Gateway と VPN の ECMP | [Set 33 Q7](sets/2026-12-18-set33.md) |
| 2026-12-23 | 予定 | [Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）](topics/route53-dns-firewall.md)、[Route 53 Resolver（ハイブリッド DNS）](topics/route53-resolver.md) | Route 53 Resolver DNS Firewall の適用範囲と外部 DNS への直接問い合わせ対策 | [Set 33 Q3](sets/2026-12-18-set33.md) |
| 2026-12-24 | 予定 | [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](topics/security-detection-services.md) | 既知の脆弱性（CVE）の継続スキャン（Inspector） | [Set 30 Q2](sets/2026-12-08-set30.md) |
| 2026-12-24 | 予定 | [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](topics/security-detection-services.md) | 検出結果と設定チェックの一元管理（Security Hub） | [Set 30 Q4](sets/2026-12-08-set30.md) |
| 2026-12-24 | 予定 | [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](topics/security-detection-services.md)、[AWS WAF](topics/waf.md) | 組織全体への WAF ルールの強制（Firewall Manager） | [Set 30 Q5](sets/2026-12-08-set30.md) |
| 2026-12-25 | 予定 | [AWS Direct Connect](topics/direct-connect.md) | Direct Connect gateway | [Set 33 Q6](sets/2026-12-18-set33.md) |
| 2026-12-25 | 予定 | [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](topics/vpc-endpoints.md)、[AWS PrivateLink（エンドポイントサービス）](topics/privatelink.md) | インターフェイス型エンドポイントのセキュリティグループとプライベート DNS | [Set 33 Q8](sets/2026-12-18-set33.md) |
| 2026-12-27 | 予定 | [AWS Client VPN（在宅の社員の PC から VPC に接続する）](topics/client-vpn.md) | 在宅の社員の PC から VPC に入る（Client VPN と Okta の SAML 連携） | [Set 31 Q1](sets/2026-12-10-set31.md) |
| 2026-12-27 | 予定 | [AWS Client VPN（在宅の社員の PC から VPC に接続する）](topics/client-vpn.md) | VPN を通す通信を VPC 宛てだけにする（split_tunnel） | [Set 31 Q3](sets/2026-12-10-set31.md) |
| 2027-01-01 | 予定 | [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](topics/gateway-load-balancer.md) | ベンダー製アプライアンスを冗長化して全通信を検査する（Gateway Load Balancer と GWLB エンドポイント） | [Set 32 Q1](sets/2026-12-13-set32.md) |
| 2027-01-01 | 予定 | [AWS Network Firewall](topics/network-firewall.md)、[Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](topics/gateway-load-balancer.md) | 運用を増やさずに外向きの通信をドメインと攻撃パターンで制限する（Network Firewall と GWLB の使い分け） | [Set 32 Q4](sets/2026-12-13-set32.md) |
| 2027-01-01 | 予定 | [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](topics/gateway-load-balancer.md)、[AWS PrivateLink（エンドポイントサービス）](topics/privatelink.md) | 別アカウントの VPC から検査用アプライアンスを使う（GWLB のエンドポイントサービスと allowed_principals） | [Set 32 Q5](sets/2026-12-13-set32.md) |

期日を過ぎた復習: 102 問（古い順の内訳は data/due.json）
<!-- AUTO:due:end -->

## 分野ごとのトピック一覧

<!-- AUTO:topics:start -->
### IAM・アクセス管理

- [Amazon Cognito](topics/cognito.md) — 回答なし
- [クロスアカウントアクセスと外部 ID](topics/cross-account-access.md) — 75.0%（3/4）
- [AWS Directory Service](topics/directory-service.md) — 0.0%（0/1） ⚠️苦手
- [IAM の監査ツール](topics/iam-audit-tools.md) — 回答なし
- [iam:PassRole（サービスにロールを渡す権限）](topics/iam-passrole.md) — 33.3%（1/3） ⚠️苦手
- [ポリシーの評価と条件キー](topics/iam-policy-evaluation.md) — 60.0%（3/5） ⚠️苦手
- [IAM ロールとインスタンスプロファイル](topics/iam-roles.md) — 100.0%（2/2）
- [IAM ユーザーとグループ](topics/iam-users-groups.md) — 回答なし
- [フェデレーションと IAM Identity Center](topics/identity-federation.md) — 100.0%（2/2）
- [Organizations と SCP](topics/organizations-scp.md) — 50.0%（1/2） ⚠️苦手
- [権限境界（Permissions Boundary）](topics/permissions-boundary.md) — 100.0%（2/2）
- [ルートユーザーの保護と MFA](topics/root-user-mfa.md) — 100.0%（1/1）

### ネットワークセキュリティ

- [AWS Config（設定履歴）](topics/aws-config.md) — 100.0%（2/2）
- [AWS Client VPN（在宅の社員の PC から VPC に接続する）](topics/client-vpn.md) — 40.0%（2/5） ⚠️苦手
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](topics/cloudfront-origin-protection.md) — 40.0%（2/5） ⚠️苦手
- [AWS CloudTrail（API の操作履歴）](topics/cloudtrail.md) — 66.7%（2/3） ⚠️苦手
- [AWS Direct Connect](topics/direct-connect.md) — 40.0%（2/5） ⚠️苦手
- [送信専用インターネットゲートウェイ（IPv6）](topics/egress-only-igw.md) — 0.0%（0/2） ⚠️苦手
- [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](topics/gateway-load-balancer.md) — 60.0%（3/5） ⚠️苦手
- [NAT ゲートウェイ](topics/nat-gateway.md) — 100.0%（2/2）
- [AWS Network Firewall](topics/network-firewall.md) — 100.0%（2/2）
- [AWS PrivateLink（エンドポイントサービス）](topics/privatelink.md) — 66.7%（4/6） ⚠️苦手
- [VPC Reachability Analyzer](topics/reachability-analyzer.md) — 60.0%（3/5） ⚠️苦手
- [Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）](topics/route53-dns-firewall.md) — 80.0%（4/5）
- [Route 53 Resolver（ハイブリッド DNS）](topics/route53-resolver.md) — 0.0%（0/6） ⚠️苦手
- [S3 バケットポリシーと経路の制限](topics/s3-bucket-policy.md) — 42.9%（3/7） ⚠️苦手
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](topics/security-detection-services.md) — 66.7%（4/6） ⚠️苦手
- [セキュリティグループとネットワーク ACL](topics/security-groups-nacl.md) — 62.5%（5/8） ⚠️苦手
- [AWS Shield](topics/shield.md) — 100.0%（1/1）
- [Site-to-Site VPN](topics/site-to-site-vpn.md) — 40.0%（2/5） ⚠️苦手
- [踏み台なしのインスタンス接続（Session Manager）](topics/ssm-session-manager.md) — 75.0%（3/4）
- [TLS と終端する場所（中身を取れる場所）](topics/tls-termination.md) — 100.0%（3/3）
- [VPC Traffic Mirroring](topics/traffic-mirroring.md) — 40.0%（2/5） ⚠️苦手
- [Transit Gateway](topics/transit-gateway.md) — 25.0%（1/4） ⚠️苦手
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](topics/vpc-basics.md) — 回答なし
- [DHCP オプションセット](topics/vpc-dhcp-options.md) — 回答なし
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](topics/vpc-endpoints.md) — 72.7%（8/11）
- [VPC フローログ](topics/vpc-flow-logs.md) — 80.0%（4/5） ⚠️苦手
- [AWS WAF](topics/waf.md) — 60.0%（3/5） ⚠️苦手

### データ保護・暗号化

- [AWS KMS（キー・キーポリシー・エンベロープ暗号化）](topics/kms.md) — 回答なし
- [S3 の暗号化（SSE-S3 と SSE-KMS）](topics/s3-encryption.md) — 回答なし
- [AWS Secrets Manager](topics/secrets-manager.md) — 100.0%（1/1）

### 疎結合・サーバーレス

- [EventBridge Pipes](topics/eventbridge-pipes.md) — 回答なし
- [Amazon SNS とファンアウト](topics/sns-fanout.md) — 100.0%（4/4）
- [Amazon SQS](topics/sqs.md) — 100.0%（6/6）
- [Step Functions](topics/step-functions.md) — 回答なし

### 高可用性・災害対策

- [Aurora の高可用性と RDS Proxy](topics/aurora-ha.md) — 回答なし
- [Auto Scaling のヘルスチェックとスケーリング](topics/auto-scaling.md) — 75.0%（3/4）
- [AWS Backup](topics/aws-backup.md) — 0.0%（0/2） ⚠️苦手
- [Amazon CloudFront](topics/cloudfront.md) — 50.0%（2/4） ⚠️苦手
- [リージョン間の複製](topics/cross-region-replication.md) — 80.0%（4/5）
- [DR 戦略と RTO・RPO](topics/dr-strategies.md) — 回答なし
- [EC2 の自動復旧](topics/ec2-auto-recovery.md) — 100.0%（1/1）
- [ELB の運用設定（NLB とターゲットグループ）](topics/elb-nlb.md) — 100.0%（4/4）
- [AWS Global Accelerator](topics/global-accelerator.md) — 100.0%（1/1）
- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](topics/multi-az-alb-asg.md) — 100.0%（2/2）
- [RDB の使い分け（Aurora MySQL / Aurora DSQL）](topics/rdb-aurora-dsql.md) — 回答なし
- [RDS Multi-AZ とリードレプリカ](topics/rds-multi-az-read-replica.md) — 66.7%（2/3） ⚠️苦手
- [Route 53 のルーティングポリシー](topics/route53-routing.md) — 66.7%（2/3） ⚠️苦手

### ストレージ

- [Amazon EFS](topics/efs.md) — 50.0%（1/2） ⚠️苦手

### コンピューティング

- [ECS と EKS（Kubernetes）の違い](topics/ecs-vs-eks.md) — 回答なし

### 配信・データ取り込み

- [Amazon SES](topics/ses.md) — 回答なし

### コンピューティングのコスト

- [スポットインスタンス](topics/spot-instances.md) — 100.0%（1/1）
<!-- AUTO:topics:end -->
