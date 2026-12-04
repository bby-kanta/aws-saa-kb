---
slug: route53-resolver
title: Route 53 Resolver（ハイブリッド DNS）
domain: ネットワークセキュリティ
---

# Route 53 Resolver（ハイブリッド DNS）

## 仕組みの要点

- VPC の既定の DNS は Amazon Provided DNS（VPC CIDR の +2 番）です。ここに問い合わせると、その VPC に関連付けた AWS::Route53::HostedZone / aws_route53_zone（プライベートホストゾーン）の名前と、AWS サービス名を解決できます。
- IP の疎通（AWS::EC2::VPNConnection / aws_vpn_connection や AWS::DirectConnect::Connection / aws_dx_connection）ができていても、本社からプライベートホストゾーンは自動では引けません。逆に、VPC 内からも本社 DNS が管理する社内ドメインは、追加設定がなければ引けません。
- AWS::Route53Resolver::ResolverEndpoint / aws_route53_resolver_endpoint（Resolver エンドポイント）で双方向の名前解決を行います。
  - direction が INBOUND のエンドポイントは、VPC のサブネットに ENI（aws_network_interface）とプライベート IP を置きます。本社 DNS が特定ドメインの問い合わせをその IP へ転送すると、プライベートホストゾーンや VPC 内の名前を引けます。エンドポイントの aws_security_group（セキュリティグループ）では、本社 CIDR から UDP/TCP 53 番を許可します。
  - direction が OUTBOUND のエンドポイントと、AWS::Route53Resolver::ResolverRule / aws_route53_resolver_rule（転送ルール）で、指定ドメイン（例：corp.example.com）だけを本社 DNS の IP へ送ります。AWS::Route53Resolver::ResolverRuleAssociation / aws_route53_resolver_rule_association（転送ルールの関連付け）を、使う VPC ごとに付ける必要があります。
- 複数アカウントで同じ転送ルールを使うときは、AWS::RAM::ResourceShare / aws_ram_resource_share（RAM のリソース共有）でルールを共有し、先方の VPC にも関連付けます。
- AWS::EC2::DHCPOptions / aws_vpc_dhcp_options（DHCP オプションセット）の domain-name-servers を本社 DNS の IP に変えると、VPC 内の問い合わせはすべて本社へ行き、Amazon Provided DNS を使わなくなります。本社 DNS がプライベートホストゾーンや AWS サービス名を転送していないと、それらが引けなくなります。社内ドメインだけ本社へ送りたい場合は、アウトバウンドエンドポイントと転送ルールの方が要件に合います。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-05 に、set 26 のレッスン（ハイブリッド DNS / Route 53 Resolver）について「全部わからない、苦手部門です」と自己申告しました。Q1〜Q4 は未選択の不正解です（復習日 2026-12-06）。
- 解き方の軸は、まず「問い合わせの向き（本社→AWS か、AWS→本社か）」を確認し、次に「どの DNS が答えるか」を分けることです。本社から aws_route53_zone（プライベートホストゾーン）を引くのはインバウンドの aws_route53_resolver_endpoint（Resolver エンドポイント）、VPC 内から社内ドメインだけを本社へ送るのはアウトバウンドエンドポイントと aws_route53_resolver_rule（転送ルール）と aws_route53_resolver_rule_association（転送ルールの関連付け）です。
- 混同しやすい点：VPN / Direct Connect の疎通と名前解決は別であること、プライベートホストゾーンを関連付けられるのは VPC だけであること、転送ルールは作成だけでなく VPC への関連付けが必要なこと、aws_vpc_dhcp_options（DHCP オプションセット）で DNS を本社に切り替えると Amazon Provided DNS を使わなくなること。

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。本社の Active Directory が corp.example.com を管理し、本番 VPC には app.internal のプライベートホストゾーンがあります。Direct Connect で本社と本番 VPC をつないだうえで、インバウンドエンドポイントの IP を本社 DNS の条件付き転送先にし、アウトバウンドの転送ルールで corp.example.com を本社 DNS へ送ります。本社の運用サーバーから app.internal の名前で接続でき、VPC 内の EC2 は社内のディレクトリ名を解決できます。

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

- まだありません。
- 作るなら：本社 DNS ⇄ インバウンド／アウトバウンドの Resolver エンドポイント ⇄ Amazon Provided DNS ⇄ プライベートホストゾーン、および転送ルールの VPC 関連付けの図

## 関連トピック

- [Route 53 のルーティングポリシー](route53-routing.md)：公開側のルーティングと、ハイブリッド環境の名前解決は別の機能
- [AWS Direct Connect](direct-connect.md)：専用線で疎通できても、本社からプライベートホストゾーンを引くにはインバウンドエンドポイントへの転送が必要
- [Site-to-Site VPN](site-to-site-vpn.md)：VPN で疎通できても、名前解決の転送先は別途用意する
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：インターフェイス型の private_dns_enabled はサービス名の上書きで、本社との双方向の名前解決とは別
- [Transit Gateway](transit-gateway.md)：複数 VPC を TGW でつないでも、転送ルールは使う VPC ごとに関連付けが必要
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：インバウンドエンドポイントの SG で本社 CIDR からの UDP/TCP 53 を許可する
