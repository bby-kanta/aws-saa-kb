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

## 勘太さんの質問と回答

### Set 33 Q3：DNS Firewall をすり抜ける外部 DNS への直接問い合わせを防ぐ（2026-12-22）

![Route 53 Resolver DNS Firewall と外部 DNS へのすり抜け](../diagrams/set33-q3-dns-firewall-bypass.drawio.svg)

- 問題：[Set 33 Q3](../sets/2026-12-18-set33.md)。正解は **A**（aws_security_group（セキュリティグループ）や aws_network_acl（ネットワーク ACL）のアウトバウンドで、VPC 外への UDP / TCP 53 番ポートの通信を拒否する）です。勘太さんは D を選びました。
- aws_route53_resolver_firewall_rule_group（DNS ファイアウォールルールグループ）が検査できるのは、Route 53 Resolver（Amazon Provided DNS。VPC の CIDR の先頭 +2 のアドレス、または `169.254.169.253`）を経由した問い合わせだけです。
- aws_instance（EC2 インスタンス）が `8.8.8.8` などの外部 DNS サーバーへ直接問い合わせると、そのパケットは Resolver を通らずに VPC の外へ出ます。そのため DNS Firewall では見えず、ブロックをすり抜けます。
- 対策は、VPC の外へ向かう UDP / TCP 53 番の通信を止めることです。
  - aws_network_acl（ネットワーク ACL）は拒否ルールを書けるので、アウトバウンドで VPC 外への UDP 53 と TCP 53 を deny にします。
  - aws_security_group（セキュリティグループ）は許可ルールしか書けず、拒否はできません。そのため、許可ルールに外向きの 53 番を含めないことで、外への 53 番を通さないようにします。
- VPC +2 の Resolver 宛ての通信は、aws_network_acl（ネットワーク ACL）や aws_security_group（セキュリティグループ）の判定の対象外です。そのため、VPC 外への 53 番を塞いでも、VPC +2 を経由する VPC 内の名前解決はそのまま使えます。
- 誤答 D：aws_vpc（VPC）の enable_dns_support（DNS 解決）を false にすると、Route 53 Resolver 自体が止まります。VPC 内の名前解決ができなくなり、外部 DNS への直接問い合わせは止まりません。
- 誤答 B：aws_vpc_dhcp_options（DHCP オプションセット）の domain_name_servers を 8.8.8.8 にすると、問い合わせが外部 DNS へ直接向かい、すり抜けを増やすことになります。
- 誤答 C：aws_route53_resolver_endpoint（アウトバウンド Resolver エンドポイント）と転送ルールは、指定したドメインの問い合わせをオンプレミスなどの DNS へ転送するためのものです。外部 DNS 宛ての通信を強制的に検査するものではありません。

Terraform の例（カスタムのネットワーク ACL に、VPC 外への 53 番の拒否ルールを UDP と TCP で1つずつ追加します）：

```hcl
resource "aws_network_acl_rule" "deny_outbound_dns_udp" {
  network_acl_id = aws_network_acl.private.id
  rule_number    = 90
  egress         = true
  protocol       = "udp"
  rule_action    = "deny"
  cidr_block     = "0.0.0.0/0"
  from_port      = 53
  to_port        = 53
}

resource "aws_network_acl_rule" "deny_outbound_dns_tcp" {
  network_acl_id = aws_network_acl.private.id
  rule_number    = 91
  egress         = true
  protocol       = "tcp"
  rule_action    = "deny"
  cidr_block     = "0.0.0.0/0"
  from_port      = 53
  to_port        = 53
}
```

- 実際の会社だと：共通のネットワーク ACL モジュールに、VPC 外への UDP / TCP 53 番の拒否ルールを入れておき、プライベートサブネットにまとめて適用します。あわせて aws_route53_resolver_query_log_config（Resolver クエリログの設定）で DNS の問い合わせを記録し、外部 DNS へ直接問い合わせようとした通信がないかを確認します。
- 根拠：https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html 、https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall.html

### ポート番号と、TCP と UDP の違い（2026-12-22）

- 通信の宛先は「IP アドレス」と「ポート番号」の組み合わせです。IP アドレスがどのサーバーかを決め、ポート番号（0〜65535）がそのサーバーのどのサービス宛てかを決めます。
- よく使われるポート番号（ウェルノウンポート）：
  - 53：DNS（名前解決）
  - 80：HTTP
  - 443：HTTPS
  - 22：SSH
- TCP と UDP は、データを運ぶ方式の違いです。
  - TCP：送る前に、送信側と受信側のあいだで3回のやり取り（3ウェイハンドシェイク）をして接続を作ります。送ったデータが届いたことを相手が確認（受信確認）し、届かなかったデータは送り直します。順番もそろえます。
  - UDP：接続を作らず、届いたかどうかの確認もしないまま送ります。そのぶん手順が少なく、やり取りが短く済みます。
- DNS の問い合わせは、ふだんは UDP 53 番を使います。回答が大きい場合（レコードが多い場合や DNSSEC を使う場合など）は、回答が途中で切れたことを示す印を受けて、TCP 53 番で問い合わせ直します。
- そのため、外部 DNS への直接問い合わせを止めるには、UDP 53 と TCP 53 の両方を拒否する必要があります。UDP だけを拒否すると、TCP 53 番で問い合わせが通ってしまいます。
- 実際の会社だと：aws_network_acl（ネットワーク ACL）で 53 番を拒否するときは、UDP 用と TCP 用の aws_network_acl_rule（ネットワーク ACL ルール）を2つ作ります。片方だけになっていないかを、Terraform のレビューで確認します。
- 根拠：https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html

### サブネットの予約 IP と、DHCP・/etc/resolv.conf（2026-12-22）

- 質問：サブネットの2番目の IP は DNS 用に開けておくのか。サブネットはプライベート DNS を向いているのに、外の DNS はどうやって向けるのか。/etc/resolv.conf と DHCP とは何か。

**サブネットで予約されている IP**

- AWS は、どのサブネットでも先頭の4つと最後の1つ、合計5つの IP アドレスを予約していて、インスタンスには割り当てられません。たとえば `10.0.1.0/24` では次のとおりです。
  - `10.0.1.0`：ネットワークアドレス
  - `10.0.1.1`：VPC ルーター
  - `10.0.1.2`：DNS（Route 53 Resolver）用の予約
  - `10.0.1.3`：将来のための予約
  - `10.0.1.255`：ブロードキャスト
- Route 53 Resolver の本体のアドレスは、VPC の CIDR の先頭 +2 です（`10.0.0.0/16` なら `10.0.0.2`）。各サブネットの +2 も予約されていて、`169.254.169.253` でも同じ Resolver に届きます。

**DHCP とは**

- DHCP は、コンピュータがネットワークにつながったときに、通信に必要な設定を自動で受け取る仕組みです。受け取るのは主に次の4つです。
  - 自分の IP アドレス（例：`10.0.1.25`）
  - サブネットマスク（例：`/24`）
  - 外へ出るときの送り先（デフォルトゲートウェイ。VPC では +1 の VPC ルーター）
  - 問い合わせに使う DNS サーバーのアドレス
- AWS では、aws_instance（EC2 インスタンス）が起動すると VPC が DHCP で設定を配ります。DNS サーバーとして何を配るかは aws_vpc_dhcp_options（DHCP オプションセット）で決まり、既定は `domain_name_servers = ["AmazonProvidedDNS"]`、つまり VPC +2 の Route 53 Resolver です。

**/etc/resolv.conf とは**

- Linux の設定ファイルで、「DNS はこのサーバーに問い合わせる」と書いておく場所です。中身の例は次のとおりです。

```
nameserver 10.0.0.2
search ap-northeast-1.compute.internal
```

- `nameserver` の行が、問い合わせ先の DNS サーバーです。アプリがドメイン名の IP アドレスを調べるとき、OS はこのファイルを見て、書かれたサーバーに問い合わせます。

**2つの関係と、外の DNS を向ける方法**

1. 起動すると、DHCP で「DNS サーバーは `10.0.0.2`」と教わります。
2. OS がそれを /etc/resolv.conf に書きます。
3. アプリは /etc/resolv.conf に書かれたサーバーに問い合わせます。

- この仕組みは、ふだん使う DNS サーバーを既定として教えているだけです。必ずそのサーバーを使うように強制しているわけではありません。
- そのため、次のような方法で Route 53 Resolver を通さずに、外部 DNS へ直接問い合わせられます。
  - /etc/resolv.conf を書き換えて `nameserver 8.8.8.8` にする
  - `dig @8.8.8.8 example.com` のように、コマンドで問い合わせ先を直接指定する
  - アプリやマルウェアのコードに `8.8.8.8` を直接書いておく
- DNS の問い合わせは、`8.8.8.8` の 53 番ポートへ送るパケットです。aws_nat_gateway（NAT ゲートウェイ）経由で外に出られるサブネットなら、そのまま外へ届きます。この経路は Route 53 Resolver を通らないので、DNS Firewall では見えません。これが Set 33 Q3 の答えが「NACL / SG で外への 53 番を塞ぐ」になる理由です。
- DNS over HTTPS（HTTPS と同じ 443 番ポートで DNS をやり取りする方式）は、53 番を塞いでも通ってしまいます。ここまで防ぎたい場合は、AWS Network Firewall で外向き通信のドメインを絞ります。SAA ではここまでは問われにくい内容です。
- 実際の会社だと：/etc/resolv.conf を手で書き換えることはしません。社内 DNS を使いたいときは、Terraform で aws_vpc_dhcp_options（DHCP オプションセット）の domain_name_servers を社内 DNS サーバーの IP アドレスに変えて、VPC 全体に配ります。
- 根拠：https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html 、https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html 、https://docs.aws.amazon.com/vpc/latest/userguide/VPC_DHCP_Options.html

### Set 33 Q1：WAF と DNS Firewall の担当の違い（2026-12-22）

![AWS WAF と Route 53 Resolver DNS Firewall の担当の違い](../diagrams/set33-q1-waf-vs-dns-firewall.drawio.svg)

- 問題：[Set 33 Q1](../sets/2026-12-18-set33.md)。正解は **B**（aws_route53_resolver_firewall_rule_group（DNS ファイアウォールルールグループ）で AWS マネージドドメインリストを BLOCK に設定し、VPC に関連付ける）です。
- AWS WAF は、AWS::WAFv2::WebACL / aws_wafv2_web_acl（Web ACL）を次のリソースに関連付けて、内向きの HTTP/HTTPS リクエストを検査します。
  - Amazon CloudFront
  - Application Load Balancer（ALB）
  - API Gateway の REST API のステージ
  - AWS AppSync
  - Amazon Cognito のユーザープール
  - AWS App Runner
  - AWS Verified Access
- 誤答 A：AWS WAF はサブネットやルートテーブルには関連付けられません。また、WAF は内向きの HTTP/HTTPS を検査するもので、VPC からの外向きの名前解決は検査しません。
- 誤答 C：GuardDuty は DNS ログなどから不審な通信を検知するサービスで、名前解決そのものをブロックはしません。
- 誤答 D：aws_network_acl（ネットワーク ACL）のルールは IP アドレスとポート番号で指定します。ドメイン名（ホスト名）は登録できません。
- 通信の向きで担当を分けて考えます。
  - 内向きの HTTP/HTTPS：AWS WAF
  - 外向きの DNS：Route 53 Resolver DNS Firewall
  - それ以外の外向き通信全般：AWS Network Firewall、または aws_network_acl（ネットワーク ACL）・aws_security_group（セキュリティグループ）
- 実際の会社だと：お客様向けの Web サイトでは、前段の CloudFront に aws_wafv2_web_acl（Web ACL）を関連付けて内向きの攻撃を防ぎます。同じアカウントの VPC では、aws_route53_resolver_firewall_rule_group（DNS ファイアウォールルールグループ）で AWS マネージドドメインリストを BLOCK にして、EC2 から悪意あるドメインへの名前解決を防ぎます。
- 根拠：https://docs.aws.amazon.com/waf/latest/developerguide/how-aws-waf-works-resources.html 、https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall.html

- 2026-12-23：「外のDNSサーバーに名前解決する時プライベートサブネットのec2でもENI通してアクセスできるの？ natゲートウェイは必須？」への回答は、[Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md) の「勘太さんの質問と回答」にある「プライベートサブネットの EC2 から外の名前を引くとき、NAT ゲートウェイは必要か（2026-12-23）」を参照してください。VPC の DNS（+2）への問い合わせは NAT ゲートウェイを通らず、8.8.8.8 への直接の問い合わせは NAT ゲートウェイを通ります。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-18 | [Set 33 Q1](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall（AWS マネージドドメインリストによる悪意あるドメインの遮断） | ⭕ |
| 2026-12-18 | [Set 33 Q2](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall（許可リスト方式と優先度の設定） | ⭕ |
| 2026-12-18 | [Set 33 Q3](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall の適用範囲と外部 DNS への直接問い合わせ対策 | ❌（D→A） |
| 2026-12-18 | [Set 33 Q4](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall のフェイルオープン／フェイルクローズ設定 | ⭕ |
| 2026-12-18 | [Set 33 Q5](../sets/2026-12-18-set33.md) | AWS Organizations 全体での DNS ファイアウォールの一元適用（Firewall Manager） | ⭕ |
<!-- AUTO:history:end -->

## 図

- ![Route 53 Resolver DNS Firewall と外部 DNS へのすり抜け：正規の経路は VPC +2 の Resolver 経由、8.8.8.8 への直接 UDP/TCP 53 は NACL で拒否](../diagrams/set33-q3-dns-firewall-bypass.drawio.svg)
- ![AWS WAF と Route 53 Resolver DNS Firewall の担当の違い：内向き HTTP/HTTPS は WAF、外向き DNS は DNS Firewall が検査する](../diagrams/set33-q1-waf-vs-dns-firewall.drawio.svg)
- 解説は「勘太さんの質問と回答」の Set 33 Q3・Q1 を参照

## 解説動画

（該当なし）

## 関連トピック

- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：VPC の既定 DNS（Amazon Provided DNS）上で動く点と、転送ルールとの役割分担
- [AWS Network Firewall](network-firewall.md)：DNS 名前解決のフィルタリング（DNS Firewall）と、経路上のパケット・SNI・L7 検査（Network Firewall）の使い分け
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：GuardDuty は DNS ログからの検知のみ、Firewall Manager は Organizations 全体への DNS Firewall 自動適用
- [AWS WAF](waf.md)：内向き HTTP/HTTPS リクエストの防御（WAF）と、VPC からの外向き DNS 名前解決の制御（DNS Firewall）の違い
