# video05 根拠（sources.md）：Route 53 Resolver DNS Firewall 全5問

- 作成: 2026-12-23（Asia/Tokyo）
- 対象: `script.md`（台本 v1）。主張ごとの対応は script.md §5 にも書いた。
- 読み取りのみ。KB は origin/main（0bb2f3f）。勉強DB は `/home/box/study/aws-saa.db` を読み取り専用で開いた。

## A. 勉強DB（問題文・選択肢・正解・解説）

| 動画の問 | 問題ID | 正解 | 使うところ |
|---|---|---|---|
| Q1 | 140 | B | 問題文・選択肢（原文のまま）、解説（A・C・D が違う理由、マネージドドメインリスト） |
| Q2 | 141 | D | 問題文・選択肢（原文のまま）、解説（優先度、既定は許可、C に既定アクションの変更はない、DNS トンネリング） |
| Q3 | 142 | A | 問題文・選択肢（原文のまま）、解説（Resolver 経由だけが対象、B・C・D が違う理由） |
| Q4 | 143 | C | 問題文・選択肢（原文のまま）、解説（フェイルオープン、A・B・D が違う理由、使い分け） |
| Q5 | 144 | B | 問題文・選択肢（原文のまま）、解説（Firewall Manager、A・C・D が違う理由） |

- 原文との照合: script.md を書いたあと、5問の問題文と選択肢 A〜D（計 25 個）が、DB の文字列と完全に一致することを機械的に確かめた。

## B. レッスンと KB のトピック

- DNS Firewall のレッスン（2026-12-18、4 節と要点）: 事前学習 p01〜p06 の並びと内容。写しは `src/lesson_set33.md`。
- KB `topics/route53-dns-firewall.md`:
  - 「仕組みの要点」「実際の会社だと」: 事前学習、Q2 の実務の使い方、Q5 の一元適用
  - 「Set 33 Q3」: すり抜けの経路、NACL は deny・SG は許可ルールに含めない、VPC +2 宛ては NACL / SG の対象外、誤答 B・C・D、実務（NACL とクエリログ）
  - 「ポート番号と、TCP と UDP の違い」: Q3 深掘り③
  - 「サブネットの予約 IP と、DHCP・/etc/resolv.conf」: Q3 深掘り②・④・⑤、DNS over HTTPS の補足
  - 「Set 33 Q1」: WAF の関連付け先、通信の向きによる担当分け、実務の構成
- KB `topics/security-detection-services.md`: Firewall Manager は Organizations 全体へ DNS Firewall を自動適用する。
- 図: KB `diagrams/set33-q1-waf-vs-dns-firewall.drawio.svg`、`diagrams/set33-q3-dns-firewall-bypass.drawio.svg`（どちらも .drawio.svg。図の中の文字を読んで、台本の実務パートの説明と合うことを確かめた。画像としては見ていない）。

## C. AWS 公式ドキュメント（2026-12-23 に開いて確認）

| ページ | 確かめたこと |
|---|---|
| Route 53: Using DNS Firewall to filter outbound DNS traffic（resolver-dns-firewall） | 外向き DNS の制御、DNS exfiltration 対策、Firewall Manager が対象の VPC に関連付けを自動で追加 |
| Route 53: How Resolver DNS Firewall works（resolver-dns-firewall-overview） | Resolver に届いた問い合わせだけを検査する。どのルールにも一致しなければ通常どおり応答する。ルールグループは1つ以上関連付けた VPC で効く |
| Route 53: Rule settings in DNS Firewall | 優先度は数値が小さいほど先。独自リストとマネージドリスト |
| Route 53: Rule actions in DNS Firewall | ALLOW / ALERT / BLOCK、NODATA / NXDOMAIN / OVERRIDE |
| Route 53: Getting started（walled garden example） | 許可リスト方式は ALLOW を先、`*` の BLOCK を後に置く。サブドメインには `*.example.com` を加える |
| Route 53: DNS Firewall VPC configuration | 既定はフェイルクローズ（SERVFAIL）。フェイルオープンは可用性を優先 |
| Route 53: Managed domain lists | マネージドリストは継続して更新される。誤検知は、許可ルールを先に評価させて対処 |
| Route 53: Sharing rule groups between accounts | RAM で共有。共有された側が自分の VPC に関連付ける |
| CloudFormation AWS::Route53Resolver::FirewallRuleGroupAssociation / Terraform aws_route53_resolver_firewall_rule_group_association | mutation_protection を有効にすると関連付けの変更・削除ができなくなる |
| Firewall Manager: Using Route 53 Resolver DNS Firewall policies | 対象のアカウントと VPC ごとに関連付けを作る。アカウント側が関連付けを変えると非準拠になり、修復を提案する |
| VPC: Understanding Amazon DNS（AmazonDNS-concepts） | Resolver のアドレス（+2、169.254.169.253）。NACL や SG で Amazon DNS サーバーとの通信はフィルタリングできない。enableDnsSupport |
| VPC: Network ACLs | NACL は許可と拒否のルールを持つ。Resolver への DNS は NACL でブロックできない |
| VPC: Security group rules | SG は許可ルールだけを書け、拒否ルールは書けない |
| VPC: Subnet CIDR blocks（subnet-sizing） | 予約される5つ。DNS は VPC の先頭 +2、各サブネットの +2 も予約 |
| VPC: DHCP option sets | DHCP で IP アドレスや DNS サーバーなどを受け取る |
| AWS WAF: Resources that you can protect | Web ACL の関連付け先 |
| GuardDuty: data sources | Route 53 Resolver DNS query logs を分析する |


### C-2. v1.1 で追加して確かめた公式ページ（2026-12-23、「AWSのドキュメントは読んで」を受けて）

| ページ | URL | 確かめたこと |
|---|---|---|
| Route 53: DNS constraints and behaviors | https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/DNSBehavior.html | UDP の DNS 応答は 512 バイトまで。超えると切り詰められ、リゾルバーは TCP で問い合わせ直す。EDNS0 を知らせれば UDP で 4096 バイトまで |
| Route 53: Values that you specify when you create or edit inbound endpoints | https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-forwarding-inbound-queries-values.html | セキュリティグループで TCP と UDP の 53 番を許可する。Do53（DNS over port 53）は UDP か TCP で送る。DoH は暗号化された HTTPS セッションで送られ、DoH を使うなら 443 番も許可する |
| Network Firewall: Stateful domain list rule groups | https://docs.aws.amazon.com/network-firewall/latest/developerguide/stateful-rule-groups-domain-names.html | ドメイン名の許可リスト・拒否リストを作れる。HTTP は Host ヘッダー、HTTPS は TLS の SNI でドメインを見る |
| VPC: DHCP option sets（What is DHCP?） | https://docs.aws.amazon.com/vpc/latest/userguide/VPC_DHCP_Options.html | DHCP で IP アドレスのリースや、Amazon DNS サーバー・VPC のルーターの IP アドレスなどの設定を受け取る。DHCP オプションセットで、配る DNS サーバーなどを決められる |
| VPC: DHCP option set concepts | https://docs.aws.amazon.com/vpc/latest/userguide/DHCPOptionSetConcepts.html | 既定の DHCP オプションセットの DNS サーバーは常に AmazonProvidedDNS |
| VPC: DNS attributes for your VPC | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html | VPC には Amazon の DNS サーバー（Route 53 Resolver）がある。自分の DNS サーバーを使うなら、DHCP オプションを新しく作る |
| VPC: Understanding Amazon DNS | https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html | Resolver は 169.254.169.253 と、VPC のプライマリ IPv4 CIDR の先頭 +2 にある |
| Firewall Manager: Using Route 53 Resolver DNS Firewall policies | https://docs.aws.amazon.com/waf/latest/developerguide/dns-firewall-policies.html | 対象のアカウントと VPC ごとに関連付けを作る（自動修復を有効にした場合）。アカウント側がポリシーの設定や関連付けを上書きすると、非準拠として扱い、修復のアクションを提案しようとする |
| Firewall Manager: Creating a policy for DNS Firewall | https://docs.aws.amazon.com/waf/latest/developerguide/create-policy.html | 各アカウントの管理者は、最初と最後の関連付けの間に関連付けを足せるが、Firewall Manager が定義した関連付けは変えられない |

## D. 根拠の弱さ・注意

- DNS over HTTPS: DoH が HTTPS で送られ 443 番を使うことは公式（Resolver エンドポイントの値のページ）で確かめた。「53 番を塞いでも通る」は、443 番を使うことからの推論。Network Firewall がドメイン名で HTTPS の通信を許可・拒否できることは公式で確かめたが、「DoH 対策に Network Firewall を使う」と直接書いた公式の記述は見つからなかった。台本は「ドメイン名で HTTPS の通信を許可・拒否するルールで、外向きの HTTPS の接続先ドメインを絞る方法があります」と、できることの説明にとどめた。「SAA では問われにくい」は KB トピックの判断。
- ポート、TCP/UDP: DNS が UDP と TCP の 53 番を使い、回答が大きいときは TCP で問い合わせ直すことは公式（DNS constraints and behaviors）で確かめた。ポート番号の役割（IP アドレスとポート番号の組み合わせ、0〜65535）、53/80/443/22 の割り当て、TCP は接続を作って届いたことを確かめ UDP は確かめずに送る、という一般的な違いは、AWS 公式ドキュメントでは確かめようがない一般論。KB トピック（12/22 の追加質問への回答）の説明のまま残した。
- DHCP と /etc/resolv.conf: DHCP オプションセットが EC2 の使う DNS サーバーを決め、既定が AmazonProvidedDNS であることは公式で確かめた。/etc/resolv.conf の役割、DHCP で受け取った DNS サーバーがインスタンスの中の /etc/resolv.conf に書かれること（q03d5-01「OSが、それを/etc/resolv.confに書きます」）、インスタンスの中で問い合わせ先を変えられることは、現在の docs.aws.amazon.com では確かめられなかった。検索で見つかった旧ホワイトペーパー「Hybrid Cloud DNS Options for Amazon VPC」の該当ページは、今は Route 53 Resolver のページへ転送される。AWS re:Post には「DHCP の応答の DNS サーバーを /etc/resolv.conf に書く」という説明があるが、docs.aws.amazon.com ではないので根拠にはしていない。Linux の一般的な仕組みとして、KB トピックの説明のまま残した。v1 の「既定を教えるだけで強制しない」は、公式に「強制しない」と書いた記述がないため、「インスタンスの中の設定までは縛りません」と言い換えた。
- VPC の +2、予約 IP、169.254.169.253: 公式 subnet-sizing と AmazonDNS-concepts で確認済み（v1 から変更なし）。
- Q5 の Firewall Manager: 公式 dns-firewall-policies は「非準拠として扱い、修復のアクションを提案しようとする（try to propose a remedial action）」と書いている。v1 の「自動修復を有効にしていれば、元の状態に戻します」はこれより強い言い方だったので、公式に合わせて直した。create-policy のページには「Firewall Manager が定義した関連付けは変えられない」ともあり、問題文の「勝手に外せない」とは矛盾しない。
- Q2・Q4・Q5 は解答時の理由のコメントがないため、つまずきは選択肢から推定した。
