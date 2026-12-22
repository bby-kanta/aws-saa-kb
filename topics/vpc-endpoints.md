---
slug: vpc-endpoints
title: VPC エンドポイント（ゲートウェイ型・インターフェイス型）
domain: ネットワークセキュリティ
---

# VPC エンドポイント（ゲートウェイ型・インターフェイス型）

## 仕組みの要点

- AWS::EC2::VPCEndpoint / aws_vpc_endpoint（VPC エンドポイント）は、プライベートサブネットからインターネットに出ずに AWS サービスへ接続する仕組みです。
- ゲートウェイ型は S3 と DynamoDB だけが対象で、aws_route_table（ルートテーブル）にプレフィックスリストへのルートが追加されます。無料で、セキュリティグループは使えません。オンプレミスから VPN / Direct Connect 経由では使えません。
- インターフェイス型はサブネットに ENI（aws_network_interface）とプライベート IP を作ります。aws_security_group（セキュリティグループ）で 443 を許可し、private_dns_enabled（プライベート DNS）を true にすると通常のサービス名で接続できます。オンプレミスからも使えます。
- PolicyDocument / policy（エンドポイントポリシー）で、そのエンドポイントを通る呼び出しの Principal・Action・Resource を制限できます（例：自社バケットだけ）。
- バケット側では aws_s3_bucket_policy（バケットポリシー）の aws:SourceVpce / aws:SourceVpc で経路を限定します（→ [S3 バケットポリシー](s3-bucket-policy.md)）。
- バケット名は HTTPS の中身（仮想ホスト形式の Host ヘッダ、またはパス形式のパス）にあり、TLS で暗号化されています。aws_security_group（セキュリティグループ）と aws_network_acl（ネットワーク ACL）が見られるのは送信先 IP とポートだけです。aws_route_table（ルートテーブル）のプレフィックスリストも、そのリージョンの S3 全体の IP であり、特定バケットだけのルートはありません。バケット単位の許可・拒否は、エンドポイントポリシーや aws_s3_bucket_policy（バケットポリシー）など、S3 API を受け取る側（L7）で行います。
- セキュリティグループやネットワーク ACL で拒否された場合は応答が返らずタイムアウトになります。エンドポイントポリシーやバケットポリシー、IAM で拒否された場合は 403 AccessDenied が返ります。

## よく混同する点・勘太さんの誤答傾向

- ゲートウェイ型とインターフェイス型の違い（ルートか ENI か、オンプレから使えるか）を問われる問題が多いです。
- 2026-12-03 の Set 25 Q1 は正解（B：エンドポイントポリシーで Resource を絞る）でしたが、「C（aws_security_group（セキュリティグループ）で制御）でもいけそう」と迷いました。ゲートウェイ型にはセキュリティグループを付けられず、セキュリティグループも aws_network_acl（ネットワーク ACL）も、IP とポートでしか判定できないため、バケット名では区別できません。
- 2026-12-03 の Set 25 Q3 で、インターフェイス型エンドポイントにも aws_route_table（ルートテーブル）へのルート追加が必要だと考えて B を選びました（正解は A）。インターフェイス型はサブネット内の ENI（aws_network_interface）なので、VPC の local ルートで届き、個別のルートは不要です。必要なのは、エンドポイントの aws_security_group（セキュリティグループ）で 443 を許可することと、private_dns_enabled（プライベート DNS）を有効にすることです。C と D（インターネットゲートウェイや Elastic IP）はパブリック公開の話だと除外できていました。
- 2026-12-03 の Set 25 Q4 で、AccessDenied の原因を aws_network_acl（ネットワーク ACL）による拒否（D）と考えました（正解は C）。ゲートウェイ型エンドポイント経由では送信元がプライベート IP になるため、グローバル IP を指定した aws:SourceIp（送信元 IP の条件キー）には一致しません。ネットワーク ACL で拒否された場合はタイムアウトになり、AccessDenied は返りません。
- 2026-12-05 の Set 26 Q5 は、Set 25 Q4 の復習です。今回は「分からない（未選択）」として 2 回連続の誤答になりました。前回選んだ D との見分けは、AccessDenied が S3 まで届いたあとのポリシー拒否であること、ネットワーク ACL の拒否はタイムアウトになることです。VPC 経由を許可するには aws:SourceVpc（VPC ID）や aws:SourceVpce（エンドポイント ID）を使います。

## 実際の会社だと

本番 VPC には S3 のゲートウェイ型エンドポイントを標準で作り、エンドポイントポリシーで自社バケットだけに絞ります。踏み台の代わりに SSM Session Manager を使うため、ssm・ssmmessages・ec2messages のインターフェイス型エンドポイントを置きます。本社から Direct Connect 経由で S3 を使うときは、インターフェイス型の S3 エンドポイントを使います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 17 Q1](../sets/2026-11-21-set17.md) | S3 向けゲートウェイ型 VPC エンドポイント | ⭕ |
| 2026-11-25 | [Set 20 Q2](../sets/2026-11-25-set20.md) | ゲートウェイ型 VPC エンドポイント（DynamoDB） | ⭕ |
| 2026-12-01 | [Set 25 Q1](../sets/2026-12-01-set25.md) | VPC エンドポイントポリシーによるアクセス先の制限 | ⭕ |
| 2026-12-01 | [Set 25 Q2](../sets/2026-12-01-set25.md) | S3 バケットポリシーの aws:SourceVpce 条件 | ⭕ |
| 2026-12-01 | [Set 25 Q3](../sets/2026-12-01-set25.md) | インターフェイス型エンドポイントのセキュリティグループとプライベート DNS | ❌（B→A） |
| 2026-12-01 | [Set 25 Q4](../sets/2026-12-01-set25.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | ❌（D→C） |
| 2026-12-01 | [Set 25 Q5](../sets/2026-12-01-set25.md) | オンプレミスからの S3 プライベート接続（インターフェイス型エンドポイント） | ⭕ |
| 2026-12-03 | [Set 26 Q5](../sets/2026-12-03-set26.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | ❌（未回答→C） |
| 2026-12-05 | [Set 27 Q2](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
| 2026-12-05 | [Set 27 Q5](../sets/2026-12-05-set27.md) | S3 向けゲートウェイ型 VPC エンドポイント | ⭕ |
| 2026-12-18 | [Set 33 Q8](../sets/2026-12-18-set33.md) | インターフェイス型エンドポイントのセキュリティグループとプライベート DNS | ⭕ |
| 2026-12-22 | [Set 34 Q6](../sets/2026-12-22-set34.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | 未回答 |
<!-- AUTO:history:end -->

## 図

ある VPC から特定のバケットだけにアクセスさせたいとき、aws_security_group（セキュリティグループ）や aws_network_acl（ネットワーク ACL）、aws_route_table（ルートテーブル）ではバケットを区別できません。下図のとおり、バケット名・アクション・プリンシパルを見て判定できるのは、エンドポイントポリシーと aws_s3_bucket_policy（バケットポリシー）（および IAM）です。拒否されたときの結果も層によって違います（L3/L4 はタイムアウト、L7 は AccessDenied）。

![S3 ゲートウェイ型エンドポイントと L3/L4・L7 の判定](../diagrams/s3-gateway-endpoint-l3-l4-vs-policy.drawio.svg)

- 作るなら（追加）：ゲートウェイ型（ルートテーブル経由）とインターフェイス型（ENI 経由・オンプレから利用可）の比較図

video04「VPC ネットワーク基礎」解説動画用の図（D6）。どちらも aws_vpc_endpoint。左のゲートウェイ型（S3・DynamoDB）は ENI を作らず、aws_route_table に行を足す。右のインターフェイス型はサブネットに ENI を作り、ENI に aws_security_group、プライベート DNS で名前解決する。

![VPC エンドポイントは 2 種類：ゲートウェイ型（ENI なし）とインターフェイス型（ENI あり）](../diagrams/video04-gateway-vs-interface-endpoint.drawio.svg)

video04「VPC ネットワーク基礎」解説動画用の図（D19）。プライベートサブネットの EC2（ENI）→ aws_route_table（S3 のプレフィックスリスト → ゲートウェイ型）→ S3。aws_vpc_endpoint（vpc_endpoint_type = "Gateway"）は ENI を作らない。

![S3 のゲートウェイ型エンドポイント：ENI はなく、ルートテーブルに行が足される](../diagrams/video04-s3-gateway-endpoint-routes.drawio.svg)

video04「VPC ネットワーク基礎」解説動画用の図（D20）。プライベートサブネットに EC2（ENI）と aws_vpc_endpoint（vpc_endpoint_type = "Interface"）の ENI を置く。エンドポイントの aws_security_group で 443 を許可し、private_dns_enabled = true で ssm.ap-northeast-1.amazonaws.com がエンドポイント ENI の IP に解決される。

![インターフェイス型エンドポイント（SSM）：サブネットに ENI、ENI にセキュリティグループ](../diagrams/video04-interface-endpoint-ssm.drawio.svg)


## 解説動画

Q2 のインターフェイス型（ssm / ssmmessages / ec2messages）と、Q5 のゲートウェイ型を扱っています。

- [踏み台なしでEC2に入る｜Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/rrklHyVG0Fk)、非公開、23:52）

Q1・Q4 の構成図で、S3 のゲートウェイ型（ENI なし、ルートテーブル経由）と STS のインターフェイス型（ENI あり）を描いています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

Q10（S3 のゲートウェイ型）と Q11（SSM のインターフェイス型）の深掘りで扱っています。

- [CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問](../videos/video04-vpc-network-basics/README.md)（[YouTube](https://youtu.be/-AvFs24zhHA)、公開、46:52。旧版: [youtu.be/xxKSO-Z9ggE](https://youtu.be/xxKSO-Z9ggE)）

## 関連トピック

- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：インターフェイス型エンドポイントの SG で 443 を許可
- [NAT ゲートウェイ](nat-gateway.md)：S3 / DynamoDB 宛てをエンドポイントに逃がして NAT の料金を減らす
- [AWS PrivateLink（エンドポイントサービス）](privatelink.md)：インターフェイス型エンドポイントは PrivateLink の仕組み
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：aws:SourceVpce でバケット側から経路を限定
- [AWS Direct Connect](direct-connect.md)：オンプレから S3 へはインターフェイス型を使う
- [AWS Network Firewall](network-firewall.md)：ドメインリストは TLS の SNI を見られるが、ゲートウェイ型エンドポイント経由の S3 通信は通常ファイアウォールを通らない
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：インターフェイス型の private_dns_enabled はサービス名の上書きで、本社との双方向の名前解決とは別
- [DHCP オプションセット](vpc-dhcp-options.md)：インターフェイス型のプライベート DNS 名を引くには、インスタンスが AmazonProvidedDNS を使う必要がある
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：NAT なしで Session Manager を使うには ssm / ssmmessages / ec2messages のインターフェイス型エンドポイントが必要
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](vpc-basics.md)：CIDR の読み方、サブネット、ENI、ルートテーブル、CIDR の重複の基礎
