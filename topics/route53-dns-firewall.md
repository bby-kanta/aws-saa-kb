---
slug: route53-dns-firewall
title: Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）
domain: ネットワークセキュリティ
---

# Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）

## 仕組みの要点

- VPC 内から外部への DNS 名前解決（Route 53 Resolver / Amazon Provided DNS 経由）をドメイン名単位でフィルタリングするマネージド機能です。
- 主なリソース：
  - `AWS::Route53Resolver::FirewallDomainList` / `aws_route53_resolver_firewall_domain_list`（ドメインリスト）：許可・拒否するドメイン一覧。独自リストのほか、マルウェア・ボットネット等をまとめた AWS マネージドドメインリストも利用できます。
  - `AWS::Route53Resolver::FirewallRuleGroup` / `aws_route53_resolver_firewall_rule_group`（ルールグループ）と `AWS::Route53Resolver::FirewallRule` / `aws_route53_resolver_firewall_rule`（ルール）：優先度（数値が小さいほど先に評価）とアクション（`ALLOW` / `ALERT` / `BLOCK`）を設定します。`BLOCK` 時の応答（`block_response`）は `NODATA` / `NXDOMAIN` / `OVERRIDE`（任意の IP を返す）から選べます。
  - `AWS::Route53Resolver::FirewallRuleGroupAssociation` / `aws_route53_resolver_firewall_rule_group_association`（VPC への関連付け）：ルールグループを VPC に適用します。`mutation_protection`（変更保護）を `ENABLED` にすると誤解除を防げます。
- どのルールにも一致しないドメインは既定で許可されます。許可リスト方式（ウォールガーデン）にする場合は、許可ドメインを優先度の高い（数値が小さい）`ALLOW`、ワイルドカード `*` を優先度の低い（数値が大きい）`BLOCK` にします。
- フェイルオープン／フェイルクローズ：`AWS::Route53Resolver::FirewallConfig` / `aws_route53_resolver_firewall_config` の `FailOpen` / `firewall_fail_open` は既定 `DISABLED`（フェイルクローズ＝障害時は止める）。可用性を優先したい本番 VPC では `ENABLED`（フェイルオープン＝障害時も名前解決を継続）にします。
- 適用範囲の注意点：Route 53 Resolver（VPC CIDR +2 番や `169.254.169.253`）を経由する問い合わせだけが対象です。EC2 が `8.8.8.8` などの外部 DNS へ直接 UDP / TCP 53 で問い合わせるとすり抜けるため、`aws_security_group`（セキュリティグループ）や `aws_network_acl`（ネットワーク ACL）で外部への 53 番ポートを塞ぎます。
- 複数アカウントへの展開：`AWS::RAM::ResourceShare` / `aws_ram_resource_share`（リソース共有）はルールグループの共有のみ。AWS Organizations 全体の既存・新規 VPC へ自動で関連付けて強制するには `AWS::FMS::Policy` / `aws_fms_policy`（Firewall Manager ポリシー）を使います。

## よく混同する点・勘太さんの誤答傾向

（回答が記録されたら追記します）

## 実際の会社だと

- Okta → IAM Identity Center 経由で管理する dev / staging / 本番の複数アカウントに対し、セキュリティアカウントから `aws_fms_policy`（Firewall Manager ポリシー）で共通の DNS ファイアウォールルールグループ（AWS マネージドドメインリストを BLOCK）を全 VPC に自動適用します。
- 決済・個人情報を扱う本番 VPC では、許可リスト方式（業務 API ドメインのみ ALLOW、`*` を BLOCK）と外部宛て 53 番ポートの遮断を組み合わせて DNS トンネリングによるデータ持ち出しを防ぎます。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-18 | [Set 33 Q1](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall（AWS マネージドドメインリストによる悪意あるドメインの遮断） | 未回答 |
| 2026-12-18 | [Set 33 Q2](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall（許可リスト方式と優先度の設定） | 未回答 |
| 2026-12-18 | [Set 33 Q3](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall の適用範囲と外部 DNS への直接問い合わせ対策 | 未回答 |
| 2026-12-18 | [Set 33 Q4](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall のフェイルオープン／フェイルクローズ設定 | 未回答 |
| 2026-12-18 | [Set 33 Q5](../sets/2026-12-18-set33.md) | AWS Organizations 全体での DNS ファイアウォールの一元適用（Firewall Manager） | 未回答 |
<!-- AUTO:history:end -->

## 図

作るなら：VPC 内の EC2 → Route 53 Resolver（DNS Firewall ルールグループ：優先度 100 ALLOW / 優先度 200 `*` BLOCK）の流れと、8.8.8.8 への直接 UDP/TCP 53 番を SG / NACL で塞ぐ対比図。

## 解説動画

（該当なし）

## 関連トピック

- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：VPC の既定 DNS（Amazon Provided DNS）上で動く点と、転送ルールとの役割分担
- [AWS Network Firewall](network-firewall.md)：DNS 名前解決のフィルタリング（DNS Firewall）と、経路上のパケット・SNI・L7 検査（Network Firewall）の使い分け
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：GuardDuty は DNS ログからの検知のみ、Firewall Manager は Organizations 全体への DNS Firewall 自動適用
- [AWS WAF](waf.md)：内向き HTTP/HTTPS リクエストの防御（WAF）と、VPC からの外向き DNS 名前解決の制御（DNS Firewall）の違い
