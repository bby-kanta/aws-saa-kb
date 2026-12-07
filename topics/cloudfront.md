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
| 2026-12-06 | [Set 28 Q1](../sets/2026-12-06-set28.md) | CloudFront で使う ACM 証明書のリージョン（us-east-1） | 未回答 |
<!-- AUTO:history:end -->

## 図

![CloudFront 用の ACM 証明書は us-east-1 で作る](../diagrams/lesson-acm-us-east-1.drawio.svg)

CloudFront に付けられる証明書は us-east-1 の ACM だけです。東京の証明書は付けられません。

![CloudFront のエッジで TLS を終端する](../diagrams/lesson-tls-cloudfront.drawio.svg)

エッジで復号するので、WAF やキャッシュが使えます。終端パターン全体は [TLS と終端する場所](tls-termination.md) の図を参照してください。

![Terraform で us-east-1 の ACM 証明書を作る](../diagrams/lesson-acm-terraform-alias.drawio.svg)

provider の alias で us-east-1 を指定し、aws_acm_certificate をそちらで作ります。

- 作るなら：CloudFront ＋ WAF（us-east-1）＋ 東京のオリジンの構成図

## 関連トピック

- [Route 53 のルーティングポリシー](route53-routing.md)：CloudFront のオリジンフェイルオーバーとの使い分け
- [AWS WAF](waf.md)：CloudFront 用 WAF は CLOUDFRONT スコープで us-east-1
- [AWS Shield](shield.md)：エッジでの DDoS 対策
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：エッジで TLS を終端し、証明書は us-east-1 の ACM。ALB・NLB との終端の違いを比較した図がある
