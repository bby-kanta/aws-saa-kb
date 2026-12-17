---
slug: gateway-load-balancer
title: Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）
domain: ネットワークセキュリティ
---

# Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）

## 仕組みの要点

- AWS::ElasticLoadBalancingV2::LoadBalancer / aws_lb（load_balancer_type = "gateway"、Gateway Load Balancer）は、ファイアウォールや IDS / IPS などの仮想アプライアンスを複数台並べて通信を振り分けます。リスナーのポート指定はなく、すべての IP パケットを GENEVE（UDP 6081 番）でカプセル化してアプライアンスに渡します。送信元・宛先 IP は書き換えません。aws_lb_target_group は protocol = "GENEVE"、port = 6081。
- ルートの送信先にするのは AWS::EC2::VPCEndpoint / aws_vpc_endpoint（vpc_endpoint_type = "GatewayLoadBalancer"、GWLB エンドポイント）です（aws_route の vpc_endpoint_id）。GWLB 自体や NLB、インターフェイス型エンドポイントはルートの送信先にできません。
- 公開は AWS::EC2::VPCEndpointService / aws_vpc_endpoint_service の gateway_load_balancer_arns と allowed_principals。PrivateLink の仕組みなので、別アカウントの VPC から TGW やピアリングなしで使えます。
- インターネットからの受信を検査するときは、aws_route_table を aws_internet_gateway に関連付け（aws_route_table_association の gateway_id、ゲートウェイルートテーブル）、「公開サブネットの CIDR → GWLB エンドポイント」と書きます。公開サブネットの 0.0.0.0/0 は GWLB エンドポイント、GWLB エンドポイントのサブネットの 0.0.0.0/0 はインターネットゲートウェイへ向け、行きと戻りをそろえます。
- Transit Gateway で検査用 VPC に集める場合、検査用 VPC の aws_ec2_transit_gateway_vpc_attachment で appliance_mode_support = "enable"（アプライアンスモード）にして、1 つの通信の行きと戻りを同じ AZ のアプライアンスに通します。
- 使い分け：既存のベンダー製ファイアウォールを使い続けたいなら GWLB ＋ アプライアンス、サーバーの運用を減らしたいなら AWS Network Firewall。
- GWLB 自体は、パケットを GENEVE（UDP 6081）でカプセル化して振り分けるだけで、検査や遮断はしません。実際に検査して、問題なければ返し、怪しければ捨てる（DROP）のは、後ろの EC2 アプライアンス（Palo Alto、Fortinet などの仮想ファイアウォール製品や Suricata）です。EC2 の運用やライセンス管理を省きたいときは AWS Network Firewall を選びます。
- Transit Gateway で検査用 VPC に集める構成では、dev や本番の各アプリ VPC 側に GWLB エンドポイントは不要になります。ただし、検査用 VPC の中には（TGW アタッチメントのサブネットから GWLB へ流すため）GWLB エンドポイントが必要です。TGW を使わない場合は、各アプリ VPC ごとに GWLB エンドポイントを置き、エンドポイントサービスで検査用 VPC の GWLB につなぎます。
- 遅延：インライン検査では、経由するホップ・アプライアンスでの検査処理・AZ をまたぐ通信の分だけレイテンシが増えます。同じ VPC 内のアプリ ↔ DB は直接つなぎ、インターネットとの出入りや境界をまたぐ通信だけを検査に通す、S3 / DynamoDB はゲートウェイ型エンドポイントへ逃がして検査に通さない、各 AZ にエンドポイントとアプライアンスを置く、などで抑えます。止めずに分析だけなら、本来の通信に検査待ちが乗らない Traffic Mirroring が選択肢です。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-18 Set 32 Q1（C で正解だが「他がダメな理由が全く分からない」）：AWS::ElasticLoadBalancingV2::LoadBalancer / aws_lb（NLB）や ALB は、仕様上 aws_route_table（ルートテーブル）の送信先に指定できません。NLB はポート単位のリスナー、ALB は HTTP / HTTPS を終端して張り直すため、すべての IP パケットを元の送信元・宛先 IP のまま透過的に渡すこともできません。AWS Network Firewall に置き換える案は「既存ベンダー製ファイアウォールをそのまま使う」要件に反します。
- 2026-12-18 Set 32 Q2（未回答、正解 A）：「戻りもアプライアンスに通す必要あるの？ 行きだけ検査すれば良い」と考えました。ステートフルなアプライアンス（ファイアウォール・IDS / IPS）は TCP の行きと戻りをペアで状態管理するため、戻りが別経路（非対称ルーティング）になると、戻りが来ない、または行きの記録がない通信として破棄（DROP）されます。戻り通信の中身も検査できません。aws_internet_gateway に関連付けたゲートウェイルートテーブル（行き）と ALB サブネットのルートテーブル（戻り）の両方を GWLB エンドポイントに向けます。aws_network_acl や aws_security_group は許可・拒否をするだけで、経路は曲げられません。
- 2026-12-18 Set 32 Q3（C → D）：GWLB のクロスゾーン負荷分散と台数増（C）を選びました。クロスゾーン負荷分散は GWLB の後ろのアプライアンスへの振り分けの設定で、入口の Transit Gateway が「行きは 1a、戻りは 1c の別々の GWLB エンドポイント」へ送ってしまう原因は直りません。台数を増やしても同じです。検査用 VPC の aws_ec2_transit_gateway_vpc_attachment で appliance_mode_support = "enable" にします。dns_support はプライベート DNS 名の解決、default_route_table_propagation は TGW の既定ルートテーブルへの経路の自動登録で、AZ をそろえる機能はありません。
- 2026-12-18 の質問「監査のやつでトランジットゲートウェイ使うならインターフェース型 VPC エンドポイントが不要になる？」：TGW の集約型構成で不要になるのは、各アプリ VPC 側の GWLB 型エンドポイントです（インターフェイス型ではありません）。検査用 VPC の中には GWLB エンドポイントが必要です。

## 実際の会社だと

セキュリティアカウントに検査用 VPC を作り、Terraform で aws_lb（gateway）と Palo Alto や Fortinet などの仮想アプライアンスの Auto Scaling グループを置きます。dev / 本番アカウントは共通基盤の Transit Gateway 経由か、自分の VPC の GWLB エンドポイント経由で通信を送ります。本番の公開 Web は、インターネットゲートウェイ → GWLB エンドポイント → ALB → ECS の順に流れるようルートを組みます。担当者は Okta → Identity Center → 踏み台ロール → セキュリティアカウントへスイッチロールしてログやルールを確認します。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-13 | [Set 32 Q1](../sets/2026-12-13-set32.md) | ベンダー製アプライアンスを冗長化して全通信を検査する（Gateway Load Balancer と GWLB エンドポイント） | ⭕ |
| 2026-12-13 | [Set 32 Q2](../sets/2026-12-13-set32.md) | インターネットからの受信をアプライアンスに通す（ゲートウェイルートテーブルと戻りの経路） | ❌（不明→A） |
| 2026-12-13 | [Set 32 Q3](../sets/2026-12-13-set32.md) | 検査用 VPC と Transit Gateway の行きと戻りの AZ（アプライアンスモード） | ❌（C→D） |
| 2026-12-13 | [Set 32 Q4](../sets/2026-12-13-set32.md) | 運用を増やさずに外向きの通信をドメインと攻撃パターンで制限する（Network Firewall と GWLB の使い分け） | ⭕ |
| 2026-12-13 | [Set 32 Q5](../sets/2026-12-13-set32.md) | 別アカウントの VPC から検査用アプライアンスを使う（GWLB のエンドポイントサービスと allowed_principals） | ⭕ |
<!-- AUTO:history:end -->

## 図

事前学習用の図です（正解を示す図ではなく、仕組みの説明です）。

### インターネットからの受信：IGW → GWLB エンドポイント → ALB → ECS と 3 つのルートテーブル

![インターネットからの受信と 3 つのルートテーブル（事前学習）](../diagrams/set32-pre-gwlb-ingress-routing.drawio.svg)

- ルートテーブル①（IGW に関連付け）：ALB のサブネットの CIDR → GWLB エンドポイント。ルートテーブル②（GWLB エンドポイントのサブネット）：0.0.0.0/0 → IGW。ルートテーブル③（ALB のサブネット）：0.0.0.0/0 → GWLB エンドポイント。どれも VPC の CIDR は local。
- IGW に関連付けたルートテーブルは「ゲートウェイルートテーブル」で、送信先に使えるのは local、GWLB エンドポイント、ミドルボックス用の ENI です。GWLB エンドポイントとアプリのサーバーは別のサブネットに置きます（ALB のサブネットのルートで、次のホップを GWLB エンドポイントにするため）。
- GWLB エンドポイントは、サブネットに ENI（requester-managed）を作ります。GWLB とアプライアンスは別の VPC（サービス提供側）にあり、PrivateLink（aws_vpc_endpoint_service）でつながります。エンドポイントサービスは VPC の外（リージョンのサービス）です。
- 出典：[Gateway route tables](https://docs.aws.amazon.com/vpc/latest/userguide/gateway-route-tables.html)、[Routing to a Gateway Load Balancer endpoint](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)、[What is a Gateway Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html)

### GWLB の後ろのアプライアンス：GENEVE（UDP 6081）で渡し、元の IP は変えない

![GENEVE でアプライアンスに渡す仕組み（事前学習）](../diagrams/set32-pre-gwlb-geneve-appliances.drawio.svg)

- GWLB はレイヤー 3 で動き、すべての IP パケットを GENEVE（ポート 6081）でカプセル化してアプライアンスに渡します。ターゲットグループは protocol = "GENEVE"、port = 6081。内側の元のパケットの送信元・宛先 IP は変わりません（ALB のように接続を終端して張り直しません）。
- ヘルスチェックで正常なターゲットにだけ流します。フローの固定は 5 タプル（既定）、3 タプル、2 タプルから選べます。
- 出典：[Target groups for Gateway Load Balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/target-groups.html)

### Transit Gateway と検査用 VPC：アプライアンスモードなし／あり（別の図）

![アプライアンスモードなし（事前学習）](../diagrams/set32-pre-tgw-inspection-no-appliance-mode.drawio.svg)

![アプライアンスモードあり（事前学習）](../diagrams/set32-pre-tgw-inspection-appliance-mode.drawio.svg)

- アプライアンスモードなしでは、TGW は送信元と同じ AZ のアタッチメントの ENI に流すので、A（1a）→ B（1c）の行きは 1a のアプライアンス、B → A の戻りは 1c のアプライアンスに入ります。1c のアプライアンスは行きの通信を知らないため、ステートフルなアプライアンスは戻りを破棄します（公式ドキュメントの例：戻りの通信がアプライアンスに届いて破棄される）。
- アプライアンスモードあり（aws_ec2_transit_gateway_vpc_attachment の appliance_mode_support = "enable"、検査用 VPC のアタッチメントに設定）では、TGW がフローごとに 1 つのネットワークインターフェイスを選び、戻りにも同じものを使います。TGW は VPC の外（リージョンのサービス）で、VPC 内にはアタッチメントの ENI だけがあります。
- 出典：[Example: Appliance in a shared services VPC](https://docs.aws.amazon.com/vpc/latest/tgw/transit-gateway-appliance-scenario.html)

## 関連トピック

- [AWS Network Firewall](network-firewall.md)：マネージドの検査か、ベンダー製アプライアンスを GWLB で並べるかの使い分け
- [Transit Gateway](transit-gateway.md)：検査用 VPC に TGW で集めるときはアプライアンスモードが必要
- [AWS PrivateLink（エンドポイントサービス）](privatelink.md)：GWLB もエンドポイントサービスで別アカウントに公開する
