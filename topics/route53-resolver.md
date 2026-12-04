---
slug: route53-resolver
title: Route 53 Resolver（ハイブリッド DNS）
domain: ネットワークセキュリティ
---

# Route 53 Resolver（ハイブリッド DNS）

## 仕組みの要点

- VPC の既定の DNS は Amazon Provided DNS（Route 53 Resolver とも呼ばれます）です。アドレスは、その VPC のプライマリ IPv4 CIDR の +2 番（例：`10.0.0.0/16` なら `10.0.0.2`）と、リンクローカルの `169.254.169.253`（IPv6 は `fd00:ec2::253`）です。ここに問い合わせると、その VPC に関連付けた AWS::Route53::HostedZone / aws_route53_zone（プライベートホストゾーン）の名前、Amazon が付与するプライベート DNS 名、公開の名前を解決できます。プライベートホストゾーンやインターフェイス型エンドポイントのプライベート DNS を使うには、VPC の `EnableDnsHostnames` / `enable_dns_hostnames` と `EnableDnsSupport` / `enable_dns_support` の両方を true にします。
- IP の疎通（AWS::EC2::VPNConnection / aws_vpn_connection や AWS::DirectConnect::Connection / aws_dx_connection）ができていても、本社からプライベートホストゾーンは自動では引けません。プライベートホストゾーンは、VPN や Direct Connect の先へは自動では伝わりません。逆に、VPC 内からも本社 DNS が管理する社内ドメインは、追加設定がなければ引けません。
- オンプレミスの DNS から +2 番へ直接転送することは非対応で、結果が不安定になります。本社から VPC 側の名前を引くときは、AWS::Route53Resolver::ResolverEndpoint / aws_route53_resolver_endpoint（Resolver エンドポイント）の direction が INBOUND のものを使います。
- インバウンド／アウトバウンドのエンドポイントには、冗長性のため IP を 2 つ以上指定します。異なるアベイラビリティゾーンに置くことが推奨されます。指定した IP ごとに ENI（aws_network_interface）が作られます。インバウンド側の aws_security_group（セキュリティグループ）では、本社 CIDR から UDP/TCP 53 番（DoH を使う場合は 443 番も）を許可します。アウトバウンド側では、本社 DNS へ向かう UDP/TCP 53 番を許可します。
- アウトバウンドエンドポイントと、AWS::Route53Resolver::ResolverRule / aws_route53_resolver_rule（転送ルール）で、指定ドメイン（例：corp.example.com）だけを本社 DNS の IP へ送ります。複数のルールに合うときは、より具体的なドメインのルールが使われます。AWS::Route53Resolver::ResolverRuleAssociation / aws_route53_resolver_rule_association（転送ルールの関連付け）を、使う VPC ごとに付ける必要があります。関連付け先の VPC は、アウトバウンドエンドポイントがある VPC と同じでなくても構いません。
- 複数アカウントで同じ転送ルールを使うときは、AWS::RAM::ResourceShare / aws_ram_resource_share（RAM のリソース共有）でルールを共有し、先方の VPC にも関連付けます。ルールを共有すると、そのルールが指すアウトバウンドエンドポイントも間接的に共有されます。
- AWS::EC2::DHCPOptions / aws_vpc_dhcp_options（DHCP オプションセット）の domain-name-servers の既定は AmazonProvidedDNS です。これを本社 DNS の IP に変えると、VPC 内の問い合わせはすべて本社へ行き、Amazon Provided DNS を名前サーバーとして使わなくなります。本社 DNS がプライベートホストゾーンや Amazon 付与の名前をインバウンドエンドポイントへ転送していないと、それらが引けなくなります。社内ドメインだけ本社へ送りたい場合は、アウトバウンドエンドポイントと転送ルールの方が要件に合います。
- Resolver はリージョン単位のサービスです。エンドポイントを使う VPC は、そのアカウントが所有している必要があります。

## DNS の問い合わせはどこへ飛ぶか

DHCP オプションセットが既定（AmazonProvidedDNS）のとき、VPC 内の EC2 は Amazon Provided DNS（+2 または `169.254.169.253`）へ問い合わせます。Resolver は次のように振り分けます。

1. その VPC に関連付けたプライベートホストゾーンの名前 → ゾーンのレコードを応答する
2. 転送ルールに一致する名前 → 指定したアウトバウンドエンドポイント経由で、本社 DNS などへ転送する
3. それ以外 → 公開の DNS を再帰的に引く（AWS の公開サービス名など）

本社側から VPC 側の名前を引く流れは別です。本社の利用者が app.internal を問い合わせると、本社 DNS が条件付き転送でインバウンドエンドポイントの IP へ送り、エンドポイントが同じ VPC の Resolver に渡します。オンプレミスから +2 番へ直接送る方法は使いません。

## IP の疎通と名前解決は別

Direct Connect や Site-to-Site VPN、セキュリティグループ、ルートで「IP が届く」ことと、「名前が引ける」ことは別です。専用線が UP でも、本社のサーバーは `app.internal` を自動では解決できません。名前で通信するには、上の転送（本社の条件付き転送とインバウンドエンドポイント、または VPC 側の転送ルール）が別に必要です。

## インバウンドとアウトバウンドの見分け方

向きは「DNS の問い合わせが、VPC に対してどちらへ進むか」で見分けます。

- **インバウンド**：問い合わせが本社から VPC に入ってくる。本社がプライベートホストゾーンや VPC 内の名前を引きたいときに使う。本社 DNS に、対象ドメインの条件付き転送先としてインバウンドエンドポイントの IP を書く必要がある。エンドポイントを作るだけでは、本社からは引けない。
- **アウトバウンド**：問い合わせが VPC から本社へ出ていく。VPC 内が corp.example.com など本社ドメインだけを引きたいときに使う。転送ルールを作り、使う VPC に関連付ける。

同じ VPC に両方を置く構成が一般的です。

## DHCP オプションセットと転送ルールの違い

- DHCP オプションセットの domain-name-servers は、その VPC 全体の名前サーバーを決めます。本社 DNS の IP に変えると、プライベートホストゾーンも AWS の名前も、まず本社へ行きます。Amazon Provided DNS を使い続けないため、本社がそれらのドメインをインバウンドエンドポイントへ戻さない限り、プライベートホストゾーンや Amazon 付与のプライベート DNS 名、インターフェイス型エンドポイントのプライベート DNS 名は引けません。公開の AWS サービス名は、本社 DNS がインターネットの名前解決ができる場合は引けることがあります。
- 転送ルールは、指定したドメインだけを本社へ送ります。それ以外（プライベートホストゾーンや公開の名前）は、これまでどおり +2 の Resolver が処理します。社内ドメインだけ本社へ送りたいときは、こちらを使います。

VPC に関連付けられる DHCP オプションセットは、同時に 1 つです。作成後は変更できないため、内容を変えるときは新しいセットを作って関連付けし直します。

## Set 26 の各問との対応

- **Q1（正解 D）**：本社からプライベートホストゾーンを引くには、本社 DNS の条件付き転送先をインバウンドエンドポイントの IP にする。
- **Q2（正解 A）**：VPC から本社ドメインだけを引くには、アウトバウンドエンドポイントと転送ルールを VPC に関連付ける。
- **Q3（正解 B）**：DHCP オプションセットを本社 DNS に変えると Amazon Provided DNS（+2）を使わなくなり、プライベートホストゾーンや Amazon 側の名前が引けなくなる。
- **Q4（正解 C）**：転送ルールは VPC ごとに aws_route53_resolver_rule_association（転送ルールの関連付け）が必要。別アカウントの VPC で使うときは RAM で共有してから関連付ける。
- **Q5（正解 C、Set 25 Q4 の復習）**：名前解決とは別の論点。ゲートウェイ型エンドポイント経由の S3 アクセスでは送信元がプライベート IP になるため、バケットポリシーの aws:SourceIp は一致しません。詳しくは [VPC エンドポイント](vpc-endpoints.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-03：Set 26 Q1〜Q4 を「全部わからない、苦手部門です」と自己申告（未回答）。インバウンドとアウトバウンドの向き、DHCP オプションセットと転送ルールの違い、IP の疎通と名前解決の区別が、まだ整理できていない段階です。
- 混同しやすい点：VPN / Direct Connect の疎通と名前解決は別であること、プライベートホストゾーンを関連付けられるのは VPC だけであること、オンプレミスから +2 番へ直接転送できないこと、転送ルールは作成だけでなく VPC への関連付けが必要なこと、DHCP オプションセットで DNS を本社に切り替えると Amazon Provided DNS を使わなくなること。

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。本社の Active Directory が corp.example.com を管理し、本番 VPC には app.internal のプライベートホストゾーンがあります。Direct Connect で本社と本番 VPC をつないだうえで、インバウンドエンドポイントの IP を本社 DNS の条件付き転送先にし、アウトバウンドの転送ルールで corp.example.com を本社 DNS へ送ります。本社の運用サーバーから app.internal の名前で接続でき、VPC 内の EC2 は社内のディレクトリ名を解決できます。DHCP オプションセットを本社 DNS に切り替えてしまうと、app.internal やインターフェイス型エンドポイントの名前が引けなくなるため、社内ドメインだけを送りたい場合は転送ルールを使います。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-03 | [Set 26 Q1](../sets/2026-12-03-set26.md) | 本社からプライベートホストゾーンを引く（インバウンド Resolver エンドポイント） | ❌（未回答→D） |
| 2026-12-03 | [Set 26 Q2](../sets/2026-12-03-set26.md) | VPC から社内ドメインを引く（アウトバウンドエンドポイントと転送ルール） | ❌（未回答→A） |
| 2026-12-03 | [Set 26 Q3](../sets/2026-12-03-set26.md) | DHCP オプションセットを本社 DNS に変えたときの影響 | ❌（未回答→B） |
| 2026-12-03 | [Set 26 Q4](../sets/2026-12-03-set26.md) | 転送ルールの VPC への関連付け | ❌（未回答→C） |
<!-- AUTO:history:end -->

## 図

![ハイブリッド DNS（Route 53 Resolver）の問い合わせの流れ](../diagrams/route53-resolver-hybrid-dns.drawio.svg)

本社から app.internal を引く流れ（青、1〜4）と、VPC から corp.example.com を引く流れ（橙、5〜7）、DHCP オプションセットを本社 DNS にしたときの失敗の比較を、1 枚にまとめています。

## 関連トピック

- [Route 53 のルーティングポリシー](route53-routing.md)：公開側のルーティングと、ハイブリッド環境の名前解決は別の機能
- [AWS Direct Connect](direct-connect.md)：専用線で疎通できても、本社からプライベートホストゾーンを引くにはインバウンドエンドポイントへの転送が必要
- [Site-to-Site VPN](site-to-site-vpn.md)：VPN で疎通できても、名前解決の転送先は別途用意する
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：インターフェイス型の private_dns_enabled はサービス名の上書きで、本社との双方向の名前解決とは別。ゲートウェイ型経由では aws:SourceIp が一致しない点は Set 26 Q5（Set 25 Q4 の復習）
- [Transit Gateway](transit-gateway.md)：複数 VPC を TGW でつないでも、転送ルールは使う VPC ごとに関連付けが必要
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：インバウンドエンドポイントの SG で本社 CIDR からの UDP/TCP 53 を許可する
