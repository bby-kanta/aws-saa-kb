---
slug: client-vpn
title: AWS Client VPN（在宅の社員の PC から VPC に接続する）
domain: ネットワークセキュリティ
---

# AWS Client VPN（在宅の社員の PC から VPC に接続する）

## 仕組みの要点
- AWS::EC2::ClientVpnEndpoint / aws_ec2_client_vpn_endpoint（クライアント VPN エンドポイント）は、社員の PC が 1 台ずつ、OpenVPN ベースの AWS VPN Client で VPC に接続するマネージド VPN です。拠点のネットワークと VPC をつなぐ Site-to-Site VPN（aws_vpn_connection）とは対象が違います。
- server_certificate_arn（ACM のサーバー証明書）は必須です。authentication_options（認証方式）は certificate-authentication（相互証明書認証）、directory-service-authentication（AD）、federated-authentication（SAML。aws_iam_saml_provider に Okta などを登録）から選びます。
- client_cidr_block（クライアント CIDR）は /12〜/22 の大きさで、VPC の CIDR とも、手で追加するルートの宛先とも重ならない範囲にします。
- AWS::EC2::ClientVpnTargetNetworkAssociation / aws_ec2_client_vpn_network_association（ターゲットネットワークの関連付け）で入口の ENI を置くサブネットを指定します。AZ ごとに 1 つまでで、可用性のために 2 つ以上の AZ に関連付けます。関連付けると VPC の CIDR へのルートが自動で入ります。
- AWS::EC2::ClientVpnAuthorizationRule / aws_ec2_client_vpn_authorization_rule（承認ルール）で、宛先 CIDR ごとに authorize_all_groups（全員）か access_group_id（IdP のグループ）を許可します。認証に成功しても、承認ルールがなければどこにも届きません。
- AWS::EC2::ClientVpnRoute / aws_ec2_client_vpn_route（ルート）は、本社・ピアリング先・0.0.0.0/0 など VPC 以外の宛先に使います。追加するときは承認ルールもセットで入れます。
- PC からの通信は、関連付けたサブネットの ENI の IP アドレスに送信元 NAT されます。VPC 側に client_cidr_block 宛ての戻りのルートは不要で、接続先の aws_security_group ではエンドポイントのセキュリティグループからの通信を許可します。
- split_tunnel（スプリットトンネル）が false（初期値）だとすべての通信がトンネルに入り、true だとルートにある宛先だけがトンネルに入ります。connection_log_options（接続ログ）で接続・切断を CloudWatch Logs に記録できます。

## よく混同する点・勘太さんの誤答傾向
- 2026-12-10 の set 31 で初めて出題しました。まだ誤答の記録はありません。
- 混同しやすい点：Site-to-Site VPN（拠点のルーター）と Client VPN（1 台ずつの PC）、認証（Okta でのログイン）と承認ルール（どの CIDR に入れるか）。

## 実際の会社だと
dev アカウントの VPC に Terraform で aws_ec2_client_vpn_endpoint を作り、Okta の SAML アプリと連携します。承認ルールは Okta のグループごとに分け、開発者は管理画面のサブネットだけ、DB 管理者は RDS のサブネットも許可します。split_tunnel = true で社内宛ての通信だけを VPN に通し、関連付けは ap-northeast-1a と 1c の 2 つにします。AWS コンソールへのログインは Okta → Identity Center、VPC 内への接続は Client VPN、と役割を分けます。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-10 | [Set 31 Q1](../sets/2026-12-10-set31.md) | 在宅の社員の PC から VPC に入る（Client VPN と Okta の SAML 連携） | ⭕ |
| 2026-12-10 | [Set 31 Q2](../sets/2026-12-10-set31.md) | Client VPN で接続済みなのに届かない（承認ルール） | ❌（不明→D） |
| 2026-12-10 | [Set 31 Q3](../sets/2026-12-10-set31.md) | VPN を通す通信を VPC 宛てだけにする（split_tunnel） | ⭕ |
| 2026-12-10 | [Set 31 Q4](../sets/2026-12-10-set31.md) | Client VPN のクライアント CIDR の決め方（大きさと重複） | ❌（不明→C） |
| 2026-12-10 | [Set 31 Q5](../sets/2026-12-10-set31.md) | Client VPN の可用性（複数 AZ のサブネットの関連付け） | ❌（C→D） |
<!-- AUTO:history:end -->

## 図

事前学習の図（Set 31、答えを示さない、仕組みだけの図）です。

![在宅の PC から VPC に入るまでの流れ（事前学習）](../diagrams/set31-pre-client-vpn-flow.drawio.svg)

PC が Okta で SAML 認証を受けたあと、aws_ec2_client_vpn_endpoint（クライアント VPN エンドポイント）へ VPN トンネルでつなぎます。通信は ap-northeast-1a と 1c の関連付けサブネットにできる ENI から、ENI の IP アドレスに送信元 NAT されて、管理画面の aws_instance（EC2）と aws_db_instance（RDS）に届きます。接続先の aws_security_group は、エンドポイントのセキュリティグループからの通信を許可します。

![split_tunnel = false（事前学習）](../diagrams/set31-pre-split-tunnel-false.drawio.svg)

split_tunnel = false のときは、VPC 宛ても、インターネット宛て（Web サイト）も、PC のすべての通信がトンネルに入ります。インターネット宛ては VPC の aws_nat_gateway（NAT ゲートウェイ）と aws_internet_gateway から出ていきます。

![split_tunnel = true（事前学習）](../diagrams/set31-pre-split-tunnel-true.drawio.svg)

split_tunnel = true のときは、10.0.0.0/16 宛てだけがトンネルを通り、それ以外のインターネット宛ては自宅の回線から直接出ていきます。

解説用の図（答えが分かる図）です。

![認証は通っても承認ルールがないと届かない](../diagrams/set31-explain-no-authz-rule.drawio.svg)

Okta の認証が通って「接続済み」になっても、aws_ec2_client_vpn_authorization_rule（承認ルール）が 1 つもないと、VPC の中の EC2 と RDS には届きません。認証（誰か）と承認（どの宛先 CIDR に入ってよいか）は別のしくみです。

![Okta のグループごとの承認ルール](../diagrams/set31-explain-authz-rule-by-group.drawio.svg)

access_group_id に Okta のグループ、target_network_cidr に宛先を指定します。開発者（developers）は 10.0.10.0/24、DB 管理者（db-admins）は 10.0.10.0/24 と 10.0.20.0/24 に入れます。

![クライアント CIDR と VPC・本社のアドレス配置](../diagrams/set31-explain-client-cidr.drawio.svg)

VPC 10.0.0.0/16、本社 192.168.0.0/16、クライアント CIDR 172.16.0.0/22 は 1 か所も重ならないようにします。client_cidr_block は /12〜/22 の範囲で、作成したあとは変更できません。

![Client VPN から Transit Gateway 経由で本社へ](../diagrams/explain-client-vpn-to-tgw-via-subnet.drawio.svg)

Set 31 Q5 の深掘りの図（解説用）。aws_ec2_client_vpn_endpoint（クライアント VPN エンドポイント）の関連付け方には「サブネット関連付け型（VPC ベース）」と「Transit Gateway 関連付け型」の 2 種類があります（公式ドキュメントで 2026-12-13 に確認）。この図はサブネット関連付け型の場合で、つなげる先は aws_ec2_client_vpn_network_association（サブネットの関連付け）のサブネットです。在宅の PC → エンドポイント → ap-northeast-1a と 1c の関連付けサブネットの ENI → そのサブネットの aws_route_table（192.168.0.0/16 → TGW）→ aws_ec2_transit_gateway（aws_ec2_transit_gateway_vpc_attachment で VPC と接続）→ Site-to-Site VPN または Direct Connect → 本社 192.168.0.0/16、の順に届きます。aws_ec2_client_vpn_route（192.168.0.0/16 → 関連付けサブネット）と aws_ec2_client_vpn_authorization_rule（192.168.0.0/16 を許可）も必要です。2 つの AZ に関連付けておけば、片方の AZ が落ちても入口が残ります。

video04「VPC ネットワーク基礎」解説動画用の図（D15）。client_cidr_block の OK（172.16.0.0/22）と NG（VPC と同じ 10.0.0.0/16 の範囲、/24 は小さすぎる）を比べる。/22 は 3 つ目の数字が 0〜3 の 4 つ分であることを拡大カードで示す。aws_ec2_client_vpn_endpoint は VPC の外（リージョンのサービス）。

![Client VPN のクライアント CIDR：VPC とも本社とも重ならない範囲を、/22 以上の大きさで](../diagrams/video04-client-cidr-ng-cases.drawio.svg)

video04「VPC ネットワーク基礎」解説動画用の図（D16）。aws_ec2_client_vpn_endpoint（VPC の外）を ap-northeast-1a と 1c のサブネットに aws_ec2_client_vpn_network_association で関連付け、各サブネットに ENI ができる。1a だけだと 1a の障害で入れなくなるが、2 AZ なら 1c から入れる。

![Client VPN の可用性：2 つの AZ のサブネットを関連付けると、入口の ENI が 2 つになる](../diagrams/video04-client-vpn-two-az.drawio.svg)


## 関連付けサブネットの条件（公式ドキュメントで 2026-12-13 に確認）
- サブネットの CIDR は /27 以上で、空き IP アドレスが常に 20 個以上必要です。
- サブネットの CIDR は、クライアント CIDR（client_cidr_block）と重なってはいけません。
- 複数のサブネットを関連付けるときは、それぞれ別の AZ にします（1 つの AZ に 1 つ）。
- 出典：[AWS Client VPN target networks](https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-working-target.html)

## 解説動画

Q6（クライアント CIDR）と Q7（複数 AZ の関連付け）の深掘りで扱っています。

- [CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問](../videos/video04-vpc-network-basics/README.md)（[YouTube](https://youtu.be/-AvFs24zhHA)、公開、46:52。旧版: [youtu.be/xxKSO-Z9ggE](https://youtu.be/xxKSO-Z9ggE)）

## 関連トピック
- [Site-to-Site VPN](site-to-site-vpn.md)：拠点のネットワークと VPC をつなぐのが Site-to-Site VPN、1 台ずつの PC をつなぐのが Client VPN
- [フェデレーション（Okta と IAM Identity Center）](identity-federation.md)：同じ Okta を、コンソールへのログインは Identity Center、VPC への接続は Client VPN の SAML 認証に使う
- [NAT ゲートウェイ](nat-gateway.md)：スプリットトンネルを使わないと、在宅の PC のインターネット通信も NAT ゲートウェイを通って料金が増える
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：シェル操作だけなら Session Manager、DB クライアントや社内 Web 画面まで使うなら Client VPN
- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](vpc-basics.md)：CIDR の読み方、サブネット、ENI、ルートテーブル、CIDR の重複の基礎
