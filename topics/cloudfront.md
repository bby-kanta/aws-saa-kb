---
slug: cloudfront
title: Amazon CloudFront
domain: 高可用性・災害対策
---

# Amazon CloudFront

## 仕組みの要点

- AWS::CloudFront::Distribution / aws_cloudfront_distribution（ディストリビューション）は、エッジでコンテンツをキャッシュして配信します。
- origin_group（オリジングループ）を作ると、プライマリのオリジンがエラーを返したときにセカンダリへ自動で切り替えます。
- CloudFront に付ける AWS WAF の Web ACL は、Scope（適用範囲）を CLOUDFRONT にして、us-east-1（バージニア北部）で作ります。

## エッジロケーションとは

- エッジロケーションは、AWS が世界中に置いている拠点です。数百あります。aws_cloudfront_distribution（ディストリビューション）へのリクエストは、利用者から見て一番近いエッジロケーションへ届きます。
- エッジロケーションはキャッシュを持ち、TLS をここで復号します。キャッシュにあればオリジンへは行きません。キャッシュに無いときだけ、オリジン（例：東京リージョンの S3 や ALB）へ取りに行きます。TLS をどこで終端するかは、[TLS と終端する場所](tls-termination.md) を参照してください。
- リージョンは、自分で EC2 や ACM などのリソースを作る場所です。エッジロケーションには、自分でリソースを置くことはできません。CloudFront、Route 53、WAF、Lambda@Edge が自動で使います。

## オリジンとは

オリジンは、aws_cloudfront_distribution（ディストリビューション）が、キャッシュに無いコンテンツを取りに行く元の場所です。利用者のリクエストはまずエッジロケーションへ届きます。キャッシュにあれば（キャッシュヒット）、エッジからそのまま返します。キャッシュに無いとき（キャッシュミス）だけ、エッジがオリジンへ取りに行きます。

1 つのディストリビューションに、オリジンを複数置けます。どのパスをどのオリジンへ送るかは、ordered_cache_behavior（キャッシュ動作）の path_pattern で決めます。図の例では、`/static/*` は aws_s3_bucket（静的ファイル、OAC 付き）、`/api/*` は VPC のパブリックサブネットにある aws_lb（ALB）です。ALB の先は、プライベートサブネットの aws_instance（EC2）で API を処理します。

Terraform では、aws_cloudfront_distribution の `origin` ブロックに `domain_name`（オリジンのドメイン名）と `origin_id`（ディストリビューション内でオリジンを区別する名前）を書きます。キャッシュ動作の `target_origin_id` に、この `origin_id` を指定します。AWS 以外のサーバー（カスタムオリジン）も、同じ `origin` ブロックで指定できます。

## ALB の前段に CloudFront を置く理由

CloudFront を置かない場合、日本の利用者も海外の利用者も、東京リージョンの aws_lb（ALB）へ直接つながります。CloudFront を ALB の前段に置くと、利用者は近くのエッジロケーションへ接続します。

![CloudFront なし：ALB に直接アクセス](../diagrams/alb-only.drawio.svg)

日本の利用者も海外の利用者も、東京リージョンの VPC のパブリックサブネットにある aws_lb（ALB）へ直接アクセスします。海外からは長い往復になり、TLS は東京の ALB で終端します。静的ファイルを含むすべてのリクエストが ALB とプライベートサブネットの aws_instance（EC2）に届きます。aws_wafv2_web_acl（WAF）は ALB に付いているので、攻撃のリクエストは東京リージョンまで届いてからブロックされます。

![CloudFront あり：ALB の前段に CloudFront](../diagrams/cloudfront-in-front-of-alb.drawio.svg)

利用者は近くのエッジロケーション（aws_cloudfront_distribution）へ接続し、TLS はエッジで終端します。エッジから東京までは AWS のネットワークを通ります。キャッシュヒットはエッジから返すので、ALB には届きません。WAF（scope = CLOUDFRONT）、AWS Shield、geo_restriction（地理的制限）はエッジで働きます。パスで振り分け、`/static/*` は aws_s3_bucket（OAC 付き）、`/api/*` は aws_lb（ALB）へ送ります。

### 4 つの利点

1. **キャッシュ：** 静的ファイルなどはエッジのキャッシュから返すので、キャッシュヒットしたリクエストは ALB と EC2 に届きません。
2. **世界中での遅延の短縮と、エッジでの TLS 終端：** 利用者は近くのエッジロケーションへ接続し、TLS もエッジで終端します。エッジからオリジン（東京）までは AWS のネットワークを通るので、海外の利用者でも往復が短くなります。
3. **エッジでの WAF・Shield・地理的制限：** aws_wafv2_web_acl（scope = CLOUDFRONT）、AWS Shield、geo_restriction がエッジで働くので、攻撃や許可していない国からのリクエストを、東京リージョンに届く前に止められます。
4. **1 つのドメインでパスによる振り分け：** 1 つの aws_cloudfront_distribution に複数のオリジンを置き、ordered_cache_behavior の path_pattern で、`/static/*` は S3、`/api/*` は ALB のように振り分けます。

### エッジで止める良さ

- 攻撃のリクエストが ALB や EC2 に届かないので、ALB に負荷がかからず、Auto Scaling による費用も増えません。
- DDoS の通信は多数のエッジに分散されます。Shield Standard は、SYN フラッドなどの L3/L4 の攻撃をエッジで止めます。
- オリジン（ALB など）を利用者から隠せます。

### CloudFront を置かなくてもよい場合

- 利用者が東京リージョンの近く（国内）だけで、海外からのアクセスがない場合。
- キャッシュできる静的ファイルが少なく、ほとんどが動的な処理の場合。
- 社内向けの管理画面など、インターネットに公開しない場合。

### 注意：ALB への直接アクセスを止める

CloudFront を置いても、ALB の DNS 名を知っていれば、CloudFront を通らずに ALB へ直接アクセスできます。その場合、CloudFront に付けた WAF や geo_restriction は効きません。次の 2 つで、CloudFront 経由だけにします。

- ALB の aws_security_group（セキュリティグループ）の受信ルールの送信元を、AWS マネージドプレフィックスリスト `com.amazonaws.global.cloudfront.origin-facing` にする。
- origin の custom_header（カスタムヘッダー）に秘密の値を付け、aws_lb_listener_rule（リスナールール）でその値がないリクエストを 403 にする。

### WAF は CloudFront と ALB の両方に置ける（WCU の分散）

- CloudFront には CLOUDFRONT スコープの Web ACL（us-east-1 で作成）を、ALB には REGIONAL スコープの Web ACL を紐づけます。1 つのリソースに紐づけられる Web ACL は 1 つまでです。
- WCU（WAF のルールの容量）の上限 1500 は Web ACL ごとです。CloudFront と ALB に分ければ、合計 3000 まで使えます。申請すれば最大 5000 まで上げられますが、1500 を超えた分は追加料金です。
- 分け方の例：CloudFront 側に地域制限・レートベースのルール・マネージドの共通ルール・Bot Control を置き、ALB 側にアプリ固有のパスやヘッダーのルールを置きます。
- 注意点：
  - ALB から見ると、送信元 IP は CloudFront の IP になります。ALB 側の IP ルールやレートベースのルールでは、forwarded IP（X-Forwarded-For）の設定が必要です。
  - キャッシュヒットしたリクエストは、ALB 側の WAF を通りません。
  - 両方の WAF を通るリクエストは、WAF のリクエスト料金が 2 回かかります。

#### 2 回通さない・パスで出し分ける工夫

WAF の Web ACL はリソース（ALB）に紐づきます。そのため、CloudFront のオリジンの設定だけでは、ALB に紐づけた Web ACL を避けられません。ALB に届いたリクエストは、すべてその Web ACL を通ります。2 回通さないようにする方法は 3 つあります。

1. **ルールにスコープダウン条件を付ける：** ALB 側のルールに、対象のパスだけを見る条件を付けます。ただし、WAF のリクエスト料金は、ルールの対象かどうかに関係なく、Web ACL を通ったリクエストの件数でかかります。
2. **パスでオリジンを分ける：** ordered_cache_behavior（キャッシュ動作）で `/static/*` を aws_s3_bucket などに振り分ければ、そのリクエストは ALB に届かないので、ALB の WAF を通りません。WAF を付けない ALB を別に立てる方法もありますが、コストと管理が増えます。
3. **ALB の Web ACL をやめる：** ALB の Web ACL を外し、セキュリティグループのプレフィックスリスト（com.amazonaws.global.cloudfront.origin-facing）とカスタムヘッダーで ALB への直接アクセスを塞ぎます。WAF は CloudFront の Web ACL 1 つにまとめ、ルールの中でパスごとに絞ります。WAF の課金は 1 回です。

リクエスト料金の目安は、100 万件あたり約 0.6 ドルです。

実際の会社だと：まず CloudFront 側の Web ACL 1 つで始め、WCU が足りなくなったら ALB 側にも分けます。

### CloudFront の費用感

- AWS のオリジン（S3、ALB など）から CloudFront への転送は無料です。
- インターネットへのデータ転送（送信）の料金は、ALB や EC2 から直接送る場合と同じくらいか、それより安いです。
- 常時無料枠は、月 1TB の転送と 1000 万リクエストです。
- キャッシュヒットが増えると、ALB の LCU と EC2 の使用量が減ります。
- キャッシュヒット率が低い場合、WAF のルールが多い場合、Shield Advanced を使う場合は高くなります。
- 正確な金額は AWS Pricing Calculator で確認します。

### 実際の会社だと

公開サイトは CloudFront ＋ WAF ＋ ALB の構成にします。社内向けの管理画面は、CloudFront を置かず ALB だけにします。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-29 に、CloudFront 用の WAF のリージョン設定を「不明」と回答しました。CloudFront はグローバルなサービスなので、WAF も us-east-1 で作ります。

## 実際の会社だと

Terraform では us-east-1 用の provider（alias = "virginia"）を別に定義し、WAF の Web ACL と ACM 証明書だけをそちらで作ります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 18 Q2](../sets/2026-11-21-set18.md) | CloudFront オリジングループ（オリジンフェイルオーバー） | ⭕ |
| 2026-11-26 | [Set 21 Q5](../sets/2026-11-26-set21.md) | CloudFront と WAF のスコープ | ❌（不明→A） |
| 2026-12-06 | [Set 28 Q1](../sets/2026-12-06-set28.md) | CloudFront で使う ACM 証明書のリージョン（us-east-1） | ⭕ |
| 2026-12-10 | [Set 31 Q7](../sets/2026-12-10-set31.md) | CloudFront と WAF のスコープ | ❌（不明→A） |
<!-- AUTO:history:end -->

## 図

![エッジロケーションとは](../diagrams/edge-location-basics.drawio.svg)

東京と大阪の利用者は、それぞれ一番近いエッジロケーションへ接続します。キャッシュがあればそこで返し、TLS もここで復号します。キャッシュに無いときだけ、東京リージョン（ap-northeast-1）のオリジン（S3 または ALB）へ取りに行きます。

![CloudFront 用の ACM 証明書は us-east-1 で作る](../diagrams/lesson-acm-us-east-1.drawio.svg)

CloudFront に付けられる証明書は us-east-1 の ACM だけです。東京の証明書は付けられません。

![CloudFront のエッジで TLS を終端する](../diagrams/lesson-tls-cloudfront.drawio.svg)

エッジで復号するので、WAF やキャッシュが使えます。終端パターン全体は [TLS と終端する場所](tls-termination.md) の図を参照してください。

![Terraform で us-east-1 の ACM 証明書を作る](../diagrams/lesson-acm-terraform-alias.drawio.svg)

provider の alias で us-east-1 を指定し、aws_acm_certificate をそちらで作ります。

- 作るなら：CloudFront ＋ WAF（us-east-1）＋ 東京のオリジンの構成図

![オリジンとは](../diagrams/cloudfront-origin-basics.drawio.svg)

利用者のリクエストはエッジロケーション（aws_cloudfront_distribution）へ届きます。キャッシュヒットならエッジから返し、キャッシュミスのときだけオリジンへ取りに行きます。1 つのディストリビューションで、`/static/*` は aws_s3_bucket（OAC 付き）、`/api/*` は VPC のパブリックサブネットにある aws_lb（ALB）→ プライベートサブネットの aws_instance（EC2）へ振り分けます。AWS 以外のサーバーもカスタムオリジンとして指定できます。

![CloudFront なし：ALB に直接アクセス](../diagrams/alb-only.drawio.svg)

日本と海外の利用者が東京リージョンの aws_lb（ALB）へ直接アクセスする構成。海外からは長い往復、TLS は東京で終端、静的ファイルも毎回 ALB と EC2 に届く。WAF は ALB に付いているので、攻撃は東京リージョンまで届いてからブロックされる。

![CloudFront あり：ALB の前段に CloudFront](../diagrams/cloudfront-in-front-of-alb.drawio.svg)

利用者が近くのエッジロケーションへ接続し、TLS はエッジで終端。エッジから東京までは AWS のネットワーク。キャッシュヒットはエッジから返し、WAF（CLOUDFRONT スコープ）・Shield・geo_restriction はエッジで働く。`/static/*` は S3（OAC）、`/api/*` は ALB。ALB への直接アクセスは、セキュリティグループのプレフィックスリストとカスタムヘッダーで止める。


## 解説動画

事前学習の冒頭の「エッジロケーションとは」「オリジンとは」と、Q2 の深掘り（ALB の前段に CloudFront を置く理由、エッジで止める良さ、費用感、WAF の WCU の分散）で扱っています。

- [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](../videos/video03-cloudfront/README.md)（[YouTube](https://youtu.be/NfkFAN2YpBQ)、公開、32:22）

## 関連トピック

- [Route 53 のルーティングポリシー](route53-routing.md)：CloudFront のオリジンフェイルオーバーとの使い分け
- [AWS WAF](waf.md)：CloudFront 用 WAF は CLOUDFRONT スコープで us-east-1
- [AWS Shield](shield.md)：エッジでの DDoS 対策
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：エッジで TLS を終端し、証明書は us-east-1 の ACM。ALB・NLB との終端の違いを比較した図がある
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](cloudfront-origin-protection.md)：オリジンへの直接アクセスを止める方法と、利用者を絞る方法
