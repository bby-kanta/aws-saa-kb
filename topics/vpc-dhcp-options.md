---
slug: vpc-dhcp-options
title: DHCP オプションセット
domain: ネットワークセキュリティ
---

# DHCP オプションセット

## 仕組みの要点

- DHCP（Dynamic Host Configuration Protocol）は、機器が起動したときなどに、IP アドレスや DNS サーバーのアドレスなどのネットワーク設定を、サーバーから自動で受け取る仕組みです。以前は機器ごとに IP を手で割り当てていました。VPC 内の EC2 は、Amazon の DHCP サーバーに問い合わせて、IP アドレスのリース（貸し出し期間つきの割り当て）や、DNS サーバーのアドレスなどを取得します。どの値を渡すかを決めるのが、AWS::EC2::DHCPOptions / aws_vpc_dhcp_options（DHCP オプションセット）です。
- 各リージョンには既定の DHCP オプションセットがあります。VPC を作ると、特に指定しなければこの既定セットが関連付けられます。既定の domain-name-servers は常に `AmazonProvidedDNS` です。
- VPC に関連付けられるセットは、同時に 1 つだけです。1 つのセットを複数の VPC に付けることはできます。関連付けは AWS::EC2::VPCDHCPOptionsAssociation / aws_vpc_dhcp_options_association（DHCP オプションセットの関連付け）で行います。
- 作成後は内容を変更できません。変えるときは新しいセットを作って関連付けを付け替えます。
- セットを外して「関連付けなし」にすると、その VPC ではドメイン名の解決が無効になります。Nitro 世代の EC2 では、名前サーバーとして `169.254.169.253` が設定されます。Xen 世代では名前サーバーが設定されず、インターネット上の名前も引けなくなります。

### 指定できる項目

- **domain-name-servers**：DNS サーバーです。既定は `AmazonProvidedDNS` です。カスタムの IP を書くか `AmazonProvidedDNS` を使うか、どちらかにします。両方を混ぜると予期しない動作になることがあります。IPv4 は最大 4 つ（または IPv4 を最大 3 つと `AmazonProvidedDNS`）、加えて IPv6 を最大 4 つまで指定できます。OS によっては上限がより小さいことがあります。インターネットゲートウェイがある VPC では、自前の DNS か `AmazonProvidedDNS` を指定しないと、名前が引けずインターネットにも届きにくくなります。
- **domain-name**：短いホスト名を引くときの検索サフィックスです（Linux では `/etc/resolv.conf` の search）。既定は、`us-east-1` なら `ec2.internal`、それ以外のリージョンなら `リージョン名.compute.internal` です。自分が管理できるドメインだけを書いてください。一部の Linux は空白区切りの複数ドメインを受け付けますが、Windows や他の Linux は値全体を 1 つのドメインとして扱うため、複数の OS がある VPC では 1 つだけにしてください。
- **ntp-servers**：NTP（時刻同期）サーバーです。IPv4 を最大 4 つ、IPv6 を最大 4 つ（合計最大 8）まで指定できます。指定しなくても、EC2 は既定で Amazon Time Sync Service（`169.254.169.123`、IPv6 は Nitro 世代のみ `fd00:ec2::123`）を使います。
- **netbios-name-servers** / **netbios-node-type**：Windows が NetBIOS 名を引くための設定です。名前サーバーは最大 4 つです。ノードタイプは 1・2・4・8 で、AWS では 2（P-node、ポイントツーポイント）が推奨です。ブロードキャストとマルチキャストは現在サポートされていません。既定セットではこれらの項目は使いません。
- **ipv6-address-preferred-lease-time**（IPv6 Preferred Lease Time）：IPv6 を持つインスタンスが DHCPv6 のリースを更新する間隔です。既定は 140 秒で、通常は半分（70 秒）が過ぎたときに更新します。指定できる範囲は 140 秒から 2147483647 秒（約 68 年）です。長期で同じ IPv6 アドレスを使いたいときに、更新の頻度を下げるために延ばせます。

### 変更がインスタンスに届くタイミング

新しいセットを VPC に関連付けても、既存のインスタンスを再起動する必要はありません。インスタンスは DHCP リースの更新のタイミングで新しい設定を取り込みます。公式ドキュメントでは、更新の頻度によって数時間以内に反映されると説明されています。すぐに変えたいときは、インスタンスの OS からリースを明示的に更新します。再起動は必須ではありませんが、再起動すればリースの取り直しになります。

### 本社 DNS に向けたときの影響（Set 26 Q3）

domain-name-servers を本社 DNS の IP にすると、VPC 内の問い合わせはすべて本社へ行きます。Amazon Provided DNS（Route 53 Resolver、VPC の既定の DNS）を名前サーバーとして使わなくなるため、本社 DNS がプライベートホストゾーンや Amazon 付与の名前をインバウンドエンドポイントへ転送していないと、それらが引けなくなります。社内ドメイン（例：`corp.example.com`）だけを本社へ送りたい場合は、DHCP オプションセットは既定の `AmazonProvidedDNS` のままにして、アウトバウンドエンドポイントと転送ルールを使います。詳しくは [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md) を参照してください。

### Terraform の例

内容を変えるときは、既存のセットを更新するのではなく、新しいセットを作って関連付けを付け替えます。反映は、上に書いたリース更新を待ちます。

```hcl
resource "aws_vpc_dhcp_options" "prod" {
  domain_name         = "app.internal"
  domain_name_servers = ["AmazonProvidedDNS"]

  tags = {
    Name = "prod-dhcp-options"
  }
}

resource "aws_vpc_dhcp_options_association" "prod" {
  vpc_id          = aws_vpc.prod.id
  dhcp_options_id = aws_vpc_dhcp_options.prod.id
}
```

## よく混同する点・勘太さんの誤答傾向

- 2026-12-05：Set 26 の深掘りのあと、aws_vpc_dhcp_options（DHCP オプションセット）を「よく分かっていない」と自己申告しました。DHCP そのものと、項目・関連付け・変更の反映タイミングを、このページに整理しています。
- 2026-12-03：Set 26 Q3 は未回答でした。DHCP オプションセットを本社 DNS に変えると Amazon Provided DNS を使わなくなり、プライベートホストゾーンや Amazon 付与の名前が引けなくなる、という論点です。社内ドメインだけ本社へ送りたいときは、転送ルールを使います。

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。本番 VPC の DHCP オプションセットは、domain-name-servers を `AmazonProvidedDNS` のままにし、domain-name に検索用のサフィックス（例：`app.internal`）を付ける程度にします。本社の Active Directory が管理する `corp.example.com` は、アウトバウンドの転送ルールで本社 DNS へ送ります。domain-name-servers を本社 DNS の IP に切り替えてしまうと、`app.internal` やインターフェイス型エンドポイントの名前、RDS のエンドポイント名が引けなくなるため、社内ドメインだけを送りたい場合は転送ルールを使います。

## 出題履歴
<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

- まだありません。DHCP オプションセットを本社 DNS にしたときの失敗の比較は、[Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md) の図にあります。

## 関連トピック

- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：domain-name-servers を本社 DNS にするとすべての問い合わせが本社へ行く。社内ドメインだけ送りたいときは転送ルールを使う（Set 26 Q3）
- [AWS Directory Service](directory-service.md)：本社 DNS は Active Directory の DNS であることが多い
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：インターフェイス型のプライベート DNS 名を引くには、インスタンスが AmazonProvidedDNS を使う必要がある
