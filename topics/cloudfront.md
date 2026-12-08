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

## 関連トピック

- [Route 53 のルーティングポリシー](route53-routing.md)：CloudFront のオリジンフェイルオーバーとの使い分け
- [AWS WAF](waf.md)：CloudFront 用 WAF は CLOUDFRONT スコープで us-east-1
- [AWS Shield](shield.md)：エッジでの DDoS 対策
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：エッジで TLS を終端し、証明書は us-east-1 の ACM。ALB・NLB との終端の違いを比較した図がある
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](cloudfront-origin-protection.md)：オリジンへの直接アクセスを止める方法と、利用者を絞る方法
