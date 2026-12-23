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

VPC に関連付けられる DHCP オプションセットは、同時に 1 つです。作成後は変更できないため、内容を変えるときは新しいセットを作って関連付けし直します。DHCP そのもの、指定できる項目、変更がインスタンスに届くタイミング（再起動は必須ではなく、リース更新で数時間以内に反映。急ぎのときは OS からリースを更新）は、[DHCP オプションセット](vpc-dhcp-options.md) にまとめています。

## Set 26 の各問との対応

- **Q1（正解 D）**：本社からプライベートホストゾーンを引くには、本社 DNS の条件付き転送先をインバウンドエンドポイントの IP にする。
- **Q2（正解 A）**：VPC から本社ドメインだけを引くには、アウトバウンドエンドポイントと転送ルールを VPC に関連付ける。
- **Q3（正解 B）**：DHCP オプションセットを本社 DNS に変えると Amazon Provided DNS（+2）を使わなくなり、プライベートホストゾーンや Amazon 側の名前が引けなくなる。
- **Q4（正解 C）**：転送ルールは VPC ごとに aws_route53_resolver_rule_association（転送ルールの関連付け）が必要。別アカウントの VPC で使うときは RAM で共有してから関連付ける。
- **Q5（正解 C、Set 25 Q4 の復習）**：名前解決とは別の論点。ゲートウェイ型エンドポイント経由の S3 アクセスでは送信元がプライベート IP になるため、バケットポリシーの aws:SourceIp は一致しません。詳しくは [VPC エンドポイント](vpc-endpoints.md) を参照してください。

## DNS の基礎 Q&A（2026-12-05）

Set 26 の解説のあと、勘太さんから出た質問を整理しています。

### Active Directory とは何か

Active Directory（AD）は、Microsoft が作った、社内の利用者とパソコンをまとめて管理する仕組みです。社員のアカウントとパスワード、所属グループ、どの PC やサーバーに入れるかを、一か所で管理します。

AD は社内用の DNS サーバーもセットで持ちます。`corp.example.com` のような社内ドメインの名前（社内のファイルサーバーや PC の名前）は、この AD の DNS が答えます。ハイブリッド DNS の図で「本社 DNS」と書いたものが、これに当たります。

ログインの管理を Okta などの IdP（ID 管理サービス）が担当している会社でも、昔ながらの会社ではその役目を AD が担い、Windows PC へのログインも AD のアカウントで行います。Okta と AD をつないで両方使っている会社も多いです。

AWS には AWS Directory Service（AWS 上で AD を扱うサービス）があります。SAA では「オンプレミスの AD のユーザーで AWS にログインさせたい」という形で、AWS::DirectoryService::MicrosoftAD / aws_directory_service_directory（type = MicrosoftAD、AWS Managed Microsoft AD）と、認証だけをオンプレミスの AD に中継する AD Connector（type = ADConnector）のどちらを使うか、という対比で出ます。詳しくは [AWS Directory Service](directory-service.md) を参照してください。

### Amazon Provided DNS の呼び方が複数ある理由

Amazon Provided DNS、Route 53 Resolver、+2 の DNS、`169.254.169.253` は、どれも同じ VPC の既定の DNS サーバーのことです。名前が違うのは、どこから見ているかが違うからです。

- **Amazon Provided DNS** は、AWS::EC2::DHCPOptions / aws_vpc_dhcp_options（DHCP オプションセット）の画面での呼び方です。設定値には `AmazonProvidedDNS` と書きます。古くからある名前です。
- **Route 53 Resolver** は、2018 年にインバウンド・アウトバウンドのエンドポイントや転送ルールが出たときに付いた、サービスとしての名前です。今の公式ドキュメントでは、だいたいこちらの名前です。
- **+2 の DNS** と `169.254.169.253` は、名前ではなく IP アドレスでの呼び方です。VPC のプライマリ IPv4 CIDR の先頭アドレスに 2 を足した IP（例：`10.0.0.0/16` なら `10.0.0.2`）と、どの VPC からでも使えるリンクローカルの `169.254.169.253` です。

試験では、どの呼び方で出てきても「VPC に最初からある DNS のこと」と読み替えれば大丈夫です。「Route 53」だけで出てきたら、公開ホストゾーンやルーティングポリシー（加重、フェイルオーバーなど）の話です。こちらは公開ドメインの DNS サービスなので、Resolver とは分けて考えてください。詳しくは [Route 53 のルーティングポリシー](route53-routing.md) を参照してください。

答えられる名前は 3 種類です。VPC に関連付けた AWS::Route53::HostedZone / aws_route53_zone（プライベートホストゾーン）の名前（`app.internal` など）、AWS が付ける名前（EC2 のプライベート DNS 名や、インターフェイス型エンドポイントのプライベート DNS 名など）、インターネット上の一般の名前です。答えられないのは、本社の `corp.example.com` のように AWS が中身を知らない名前です。これを引けるようにするのが、アウトバウンドエンドポイントと転送ルールです。

### DNS とルートテーブルの違い

DNS と AWS::EC2::RouteTable / aws_route_table（ルートテーブル）は、通信の別々の段階を担当します。

- **DNS** は「名前から IP を調べる」ところです。`app.internal` は `10.0.1.25` だ、と教えるだけで、パケットは運びません。
- **ルートテーブル**は「その IP 宛てのパケットをどこへ送るか」を決めます。`10.0.0.0/16` なら VPC の中へ、`0.0.0.0/0` ならインターネットゲートウェイへ、本社の CIDR なら Direct Connect や VPN へ、という具合です。名前は一切見ません。

EC2 が `app.internal` に接続するときは、次の順に進みます。

1. Amazon Provided DNS に問い合わせて、IP を受け取る（DNS の担当）
2. その IP 宛てにパケットを出し、ルートテーブルで行き先を決める（ルートテーブルの担当）
3. aws_security_group（セキュリティグループ）と aws_network_acl（ネットワーク ACL）が通すかどうかを判定する

ルートテーブルと Direct Connect が正しくても、名前が引けなければ 1 で失敗します。逆に名前が引けても、ルートがなければ 2 で失敗します。

失敗したときの見え方も違います。名前解決で失敗すると、「名前が見つからない」（NXDOMAIN）や解決できない（SERVFAIL）というエラーがすぐ返ります。ルートがないときは届かずにタイムアウトになります。

### 社内でも IP ではなく名前を使う理由

Terraform や設定ファイルでマジックナンバー（意味の分かりにくい直書きの値）を避けることも理由の一つですが、いちばん大きいのは IP が変わるからです。名前を使っておけば、IP が変わっても DNS の向き先を直すだけで済み、使う側の設定を変えずに済みます。

- **IP が勝手に変わる**ものが多いです。AWS::RDS::DBInstance / aws_db_instance（RDS）はフェイルオーバーすると、裏の IP が別のインスタンスのものに変わります。エンドポイント名（`xxx.rds.amazonaws.com`）を使っていれば、アプリはそのまま新しい方につながります。AWS::ElasticLoadBalancingV2::LoadBalancer / aws_lb（Application Load Balancer）は IP 自体が増えたり減ったりするので、IP では指定できません。
- **入れ替えや移行のとき**も、EC2 を作り直したりサーバーを移したりしても、`app.internal` のレコードを書き換えるだけで、アプリや設定ファイルを直す必要がありません。
- **TLS（HTTPS）の証明書**は名前に対して発行されます。そのため IP で接続すると、証明書の検証が通りません。
- **人が読める**のも利点です。設定に `10.0.1.25` と書くより `db.app.internal` の方が、何につないでいるのか分かります。

実務の Terraform でも、`aws_db_instance.main.address` のように名前を参照して渡すのが普通で、IP を直書きすることはほとんどありません。

## プライベートホストゾーンとは

- aws_route53_zone（プライベートホストゾーン）は、VPC の中だけで使う DNS ゾーンです。関連付けた VPC の Amazon Provided DNS（+2 の Resolver）だけが、このゾーンの名前に答えます。
- 公開ホストゾーン（aws_route53_zone。インターネット向けのゾーン）の example.com は、インターネット上の誰でも引けます。プライベートホストゾーンとは、見える範囲が違います。公開側のルーティングポリシーは [Route 53 のルーティングポリシー](route53-routing.md) を参照してください。
- よくある使い方は、内部の名前を CNAME で付けることです。たとえば app.internal に `db.app.internal` を置き、RDS（aws_db_instance）のエンドポイントへ向けます。内部の ALB（aws_lb）にも同じように名前を付けられます。アプリは `db.app.internal` で接続するので、RDS や ALB を作り直しても、レコードの向き先を変えるだけで済みます。
- 関連付けていない VPC から同じ名前を引くと、答えは返りません（NXDOMAIN）。インターネットやオンプレからも、このゾーンは見えません。オンプレから引きたいときは、インバウンドエンドポイントが必要です。VPC 限定の範囲と、本社から引く流れは、下の「どの DNS の仕組みが VPC 限定か」と Q4 の図を参照してください。

## どの DNS の仕組みが VPC 限定か（2026-12-07）

Set 28 Q4 で、勘太さんは「プライベートホストゾーンをオンプレの CIDR に関連付けられる」と考え、B を選びました（正解は D：インバウンドエンドポイント）。どれが VPC の範囲で効くかを、次のように整理します。本社から app.internal を引く流れは、下の [図](#図)（q4-resolver-inbound）を参照してください。

- **プライベートホストゾーン**（aws_route53_zone）：関連付けは VPC ごとにだけです。CIDR やオンプレのネットワークには関連付けられません。
- **+2 の Resolver**（Amazon Provided DNS）：VPC の中からの問い合わせにだけ答えます。オンプレからこの IP へ直接送ることは非対応です。
- **DHCP オプションセット**（aws_vpc_dhcp_options）：1 つの VPC に同時に 1 つです。その VPC 内のインスタンスが使う DNS を決めます。オンプレには効きません。
- **インバウンドエンドポイント**（aws_route53_resolver_endpoint、direction = INBOUND）：VPC の外（オンプレ）から、その VPC の Resolver へ入る入口です。本社 DNS の条件付き転送先に、このエンドポイントのプライベート IP を書きます。
- **アウトバウンドエンドポイントと転送ルール**（aws_route53_resolver_endpoint の OUTBOUND と aws_route53_resolver_rule）：VPC から外（本社 DNS）へ出す道です。転送ルールの関連付け（aws_route53_resolver_rule_association）は、使う VPC ごとに付けます。
- **ゲートウェイ型エンドポイント**は S3 と DynamoDB だけです。Route 53 用のゲートウェイ型エンドポイントはありません。詳しくは [VPC エンドポイント](vpc-endpoints.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-03：Set 26 Q1〜Q4 を「全部わからない、苦手部門です」と自己申告（未回答）。インバウンドとアウトバウンドの向き、DHCP オプションセットと転送ルールの違い、IP の疎通と名前解決の区別が、まだ整理できていない段階です。
- 2026-12-05：Set 26 の解説のあと、Active Directory とは何か、Amazon Provided DNS の呼び方が複数ある理由、DNS とルートテーブルの違い、社内でも IP ではなく名前を使う理由、を質問し、上の「DNS の基礎 Q&A」に整理しました。
- 混同しやすい点：VPN / Direct Connect の疎通と名前解決は別であること、プライベートホストゾーンを関連付けられるのは VPC だけであること、オンプレミスから +2 番へ直接転送できないこと、転送ルールは作成だけでなく VPC への関連付けが必要なこと、DHCP オプションセットで DNS を本社に切り替えると Amazon Provided DNS を使わなくなること。
- 2026-12-07：Set 28 Q4 で B を選んだ（正解は D：インバウンドエンドポイント）。プライベートホストゾーンをオンプレの CIDR に関連付けられると思った、とのことでした。関連付け先は VPC だけです。どの DNS の仕組みが VPC 限定かは、上の一覧を参照してください。
- 2026-12-07：「プライベートホストゾーンって何？」と質問がありました。公開ホストゾーンとの見える範囲の違い、内部名の CNAME の使い方は、上の「プライベートホストゾーンとは」を参照してください。

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。本社の Active Directory が corp.example.com を管理し、本番 VPC には app.internal のプライベートホストゾーンがあります。Direct Connect で本社と本番 VPC をつないだうえで、インバウンドエンドポイントの IP を本社 DNS の条件付き転送先にし、アウトバウンドの転送ルールで corp.example.com を本社 DNS へ送ります。本社の運用サーバーから app.internal の名前で接続でき、VPC 内の EC2 は社内のディレクトリ名を解決できます。DHCP オプションセットを本社 DNS に切り替えてしまうと、app.internal やインターフェイス型エンドポイントの名前が引けなくなるため、社内ドメインだけを送りたい場合は転送ルールを使います。Terraform やアプリの設定では、RDS や ALB の IP を直書きせず、`aws_db_instance.main.address` のようなエンドポイント名や、`db.app.internal` などのプライベートホストゾーンの名前を使います。フェイルオーバーやサーバーの入れ替えがあっても、使う側の設定を変えずに済みます。

## 勘太さんの質問と回答

### プライベートサブネットの EC2 から外の名前を引くとき、NAT ゲートウェイは必要か（2026-12-23）

質問：「外のDNSサーバーに名前解決する時プライベートサブネットのec2でもENI通してアクセスできるの？ natゲートウェイは必須？」

- **前提**：EC2 が送るパケットは、すべて自分の ENI（EC2 のネットワークカード、aws_network_interface）を通って出ていきます。ENI を通ったあと、どの経路を通るかは宛先によって変わります。
- **(1) ふつうの名前解決：NAT ゲートウェイは不要です。**
  - /etc/resolv.conf に書かれた VPC の DNS（VPC の CIDR の +2、例：10.0.0.2。Route 53 Resolver、Amazon Provided DNS）に、EC2 が自分の ENI から問い合わせます。
  - この問い合わせは VPC の中で Resolver に直接届きます。サブネットのルートテーブル（aws_route_table）で行き先が決まる通信ではないので、NAT ゲートウェイ（aws_nat_gateway）は通りません。
  - インターネット上のドメインを問い合わせた場合は、Resolver が AWS 側でインターネットの DNS サーバーに問い合わせて、結果を EC2 に返します。そのため、外に出る経路がないプライベートサブネットでも、インターネット上の名前を引けます。
- **(2) EC2 が 8.8.8.8 などの外部 DNS サーバーに直接問い合わせる場合：NAT ゲートウェイが必要です。**
  - 宛先がインターネット上の IP なので、サブネットのルートテーブルで行き先が決まります。プライベートサブネットでは、0.0.0.0/0 の行き先が aws_nat_gateway（NAT ゲートウェイ）になっているルートを通って外へ出ます。
  - NAT ゲートウェイがなければ、この問い合わせは外に出られず失敗します。
- **Set 33 Q3 との関係**：[Route 53 Resolver DNS Firewall](route53-dns-firewall.md) の Set 33 Q3 で止めたすり抜けは、(2) の経路で NAT ゲートウェイを通って外へ出る通信です。そのため、aws_network_acl（ネットワーク ACL）のアウトバウンドで 53 番ポートを拒否すると止められます。
  - (1) の Route 53 Resolver 宛ての通信は、aws_network_acl（ネットワーク ACL）や aws_security_group（セキュリティグループ）の判定の対象外です。そのため、外への 53 番を塞いでも、ふつうの名前解決はそのまま使えます。
  - (1) の問い合わせは Resolver を通るので、Route 53 Resolver DNS Firewall の検査は受けます。
- **実際の会社だと**：外に出る経路を持たないプライベートサブネットの EC2 でも、名前解決には Route 53 Resolver を使います。本社の DNS で管理している社内ドメインを引くときは、NAT ゲートウェイではなく、aws_route53_resolver_endpoint（アウトバウンド Resolver エンドポイント）と転送ルールを使い、VPN や Direct Connect 経由で本社 DNS へ送ります。
- 根拠：「You cannot filter traffic to or from the Amazon DNS server using network ACLs or security groups.」（https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html ）、「Network ACLs can't block DNS requests to or from the Route 53 Resolver」（https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html ）

### Route 53 Resolver は外（インターネット）の名前も解決できるか（2026-12-23）

質問：「53リボルバーは外にも名前解決できるのか」（53リボルバー＝Route 53 Resolver）

- **できます。** Route 53 Resolver（現在の公式ドキュメントでの名前は Route 53 VPC Resolver。VPC の CIDR の +2、例：10.0.0.2）は、VPC の中の名前だけでなく、インターネット上の公開の名前への問い合わせにも答えます。公式ドキュメントには「Route 53 VPC Resolver responds recursively to DNS queries from AWS resources for public records, Amazon VPC-specific DNS names, and Amazon Route 53 private hosted zones」とあります。
- Resolver は、問い合わせたドメイン名を、その VPC に関連付けられたルールと照らし合わせて振り分けます。対象になるのは次のものです。
  - **転送ルール**（AWS::Route53Resolver::ResolverRule / aws_route53_resolver_rule）：例 corp.example.com。一致すると、アウトバウンドエンドポイント経由で本社 DNS などへ転送します。
  - **プライベートホストゾーン**（aws_route53_zone、その VPC に関連付けたもの）：ゾーンのレコードで答えます。
  - **EC2 の VPC 内の名前**：例 ip-10-0-1-5.ap-northeast-1.compute.internal。EC2 のプライベート IP で答えます。
  - **それ以外**（例 google.com）：Resolver が、インターネット上の公開の DNS サーバーに再帰的に問い合わせて答えます。
- **優先順位は、公式ドキュメントでは「より具体的なドメイン名が優先」です。** 問い合わせのドメイン名に複数のルールやゾーンが一致するときは、ドメイン名がいちばん具体的なものが使われます。
  - プライベートホストゾーンと転送ルールに関連付けられた VPC では、Resolver はプライベートホストゾーンごとに自動でルール（autodefined system rule）を作ります。そのため、"." や "com" のような広く一致する転送ルールを作っても、プライベートホストゾーンや EC2 の名前は引き続き Resolver が答えます。
  - 同じドメイン名（例 example.com）のプライベートホストゾーンと転送ルールが両方ある場合は、転送ルールが優先されます。
  - どれにも一致しない問い合わせは、"." のルール（すべてのドメインに当てはまるルール）によって、公開の DNS への再帰的な問い合わせになります。
  - そのため、上の4つを「転送ルール → プライベートホストゾーン → EC2 の名前 → それ以外」という固定の順番で並べるのではなく、「一致したもののうち、いちばん具体的なドメイン名のものが使われ、同じドメイン名なら転送ルールがプライベートホストゾーンより優先され、どれにも一致しなければ公開の DNS を引く」と覚えるのが正確です。
- 公開の名前を引く再帰的な問い合わせは、Resolver が AWS 側で行います。EC2 のサブネットのルートテーブルや NAT ゲートウェイは通らないので、外に出る経路がないプライベートサブネットからでも、インターネット上の名前を引けます。この問い合わせは Resolver を通るので、Route 53 Resolver DNS Firewall でドメインごとに検査・ブロックできます。
- **実際の会社だと**：すべての EC2 は Route 53 Resolver に問い合わせます。社内の名前はプライベートホストゾーンや転送ルールで解決し、外部の名前は Resolver に任せます。危険なドメインは DNS Firewall でブロックします。
- 根拠：https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html 、https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-overview-forward-vpc-to-network-domain-name-matches.html 、https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-overview-forward-vpc-to-network-autodefined-rules.html 、https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html


## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-03 | [Set 26 Q1](../sets/2026-12-03-set26.md) | 本社からプライベートホストゾーンを引く（インバウンド Resolver エンドポイント） | ❌（未回答→D） |
| 2026-12-03 | [Set 26 Q2](../sets/2026-12-03-set26.md) | VPC から社内ドメインを引く（アウトバウンドエンドポイントと転送ルール） | ❌（未回答→A） |
| 2026-12-03 | [Set 26 Q3](../sets/2026-12-03-set26.md) | DHCP オプションセットを本社 DNS に変えたときの影響 | ❌（未回答→B） |
| 2026-12-03 | [Set 26 Q4](../sets/2026-12-03-set26.md) | 転送ルールの VPC への関連付け | ❌（未回答→C） |
| 2026-12-06 | [Set 28 Q4](../sets/2026-12-06-set28.md) | 本社からプライベートホストゾーンを引く（インバウンド Resolver エンドポイント） | ❌（B→D） |
| 2026-12-18 | [Set 33 Q3](../sets/2026-12-18-set33.md) | Route 53 Resolver DNS Firewall の適用範囲と外部 DNS への直接問い合わせ対策 | ❌（D→A） |
| 2026-12-22 | [Set 34 Q7](../sets/2026-12-22-set34.md) | VPC から社内ドメインを引く（アウトバウンドエンドポイントと転送ルール） | 未回答 |
| 2026-12-22 | [Set 34 Q8](../sets/2026-12-22-set34.md) | DHCP オプションセットを本社 DNS に変えたときの影響 | 未回答 |
<!-- AUTO:history:end -->

## 図

![プライベートホストゾーンとは](../diagrams/private-hosted-zone-basics.drawio.svg)

aws_route53_zone（プライベートホストゾーン）app.internal を VPC-A にだけ関連付けると、VPC-A 内の +2 の Resolver だけが `db.app.internal`（CNAME で RDS のエンドポイントへ向ける）に答えます。関連付けていない VPC-B では NXDOMAIN になり、インターネットやオンプレからは見えません。公開ホストゾーン（example.com）は、インターネット上の誰でも引けます。

![ハイブリッド DNS（Route 53 Resolver）の問い合わせの流れ](../diagrams/route53-resolver-hybrid-dns.drawio.svg)

本社から app.internal を引く流れ（青、1〜4）と、VPC から corp.example.com を引く流れ（橙、5〜7）、DHCP オプションセットを本社 DNS にしたときの失敗の比較を、1 枚にまとめています。

![Q4：オンプレから app.internal を引く（インバウンドエンドポイント）](../diagrams/q4-resolver-inbound.drawio.svg)

Set 28 Q4（正解 D）の流れだけを抜き出した図です。本社 DNS の条件付きフォワーダーが app.internal を Direct Connect 経由でインバウンドエンドポイントへ転送し、VPC に関連付けたプライベートホストゾーンで答えます。プライベートホストゾーンはオンプレの CIDR には関連付けられません。どの仕組みが VPC 限定かは、上の「どの DNS の仕組みが VPC 限定か」を参照してください。

## 関連トピック

- [DHCP オプションセット](vpc-dhcp-options.md)：VPC 全体の名前サーバーを決める設定。本社 DNS にするとすべての問い合わせが本社へ行くので、社内ドメインだけ送りたいときは転送ルールを使う
- [Route 53 のルーティングポリシー](route53-routing.md)：公開側のルーティングと、ハイブリッド環境の名前解決は別の機能
- [AWS Direct Connect](direct-connect.md)：専用線で疎通できても、本社からプライベートホストゾーンを引くにはインバウンドエンドポイントへの転送が必要
- [Site-to-Site VPN](site-to-site-vpn.md)：VPN で疎通できても、名前解決の転送先は別途用意する
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：インターフェイス型の private_dns_enabled はサービス名の上書きで、本社との双方向の名前解決とは別。ゲートウェイ型経由では aws:SourceIp が一致しない点は Set 26 Q5（Set 25 Q4 の復習）
- [Transit Gateway](transit-gateway.md)：複数 VPC を TGW でつないでも、転送ルールは使う VPC ごとに関連付けが必要
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：インバウンドエンドポイントの SG で本社 CIDR からの UDP/TCP 53 を許可する。接続の判定は、名前解決 → ルートテーブル → SG / NACL の順
- [AWS Directory Service](directory-service.md)：本社 DNS は Active Directory の DNS であることが多い。AD Connector と AWS Managed Microsoft AD の使い分け
- [フェデレーションと IAM Identity Center](identity-federation.md)：Okta などの IdP はログイン（認証）を担当し、社内ドメインの名前解決は本社の Active Directory の DNS が担当する、という役割の違い
- [RDS Multi-AZ とリードレプリカ](rds-multi-az-read-replica.md)：フェイルオーバー後もエンドポイント名は変わらず、IP だけが変わるため、接続先は名前で指定する
- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：ALB の IP は増減するため、接続先は名前で指定する
- [Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）](route53-dns-firewall.md)：VPC の既定 DNS（Amazon Provided DNS）上で外向き名前解決をドメイン単位でブロック・許可する
