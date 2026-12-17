---
slug: waf
title: AWS WAF
domain: ネットワークセキュリティ
---

# AWS WAF

## 仕組みの要点

- AWS::WAFv2::WebACL / aws_wafv2_web_acl（Web ACL）は、CloudFront・ALB・API Gateway などに付けて、HTTP リクエストを L7（アプリケーション層）で検査します。SQL インジェクションや XSS を防ぎます。ALB の手前にある通信は TLS ですが、ALB が aws_acm_certificate（ACM 証明書）で終端して復号するため、WAF は URL やヘッダを見られます。対比は [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。
- レートベースルール（rate_based_statement）で、同じ IP から一定時間に多すぎるリクエストを遮断します。
- CloudFront に付ける Web ACL は Scope（適用範囲）を CLOUDFRONT にして us-east-1（バージニア北部）で作ります。ALB などリージョンのリソースには Scope = REGIONAL で、そのリージョンに作ります。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-29 に、CloudFront 用 WAF のスコープとリージョンを「不明」と回答しました（CLOUDFRONT と us-east-1）。

## 実際の会社だと

EC サイトの CloudFront に AWS マネージドルールとレートベースルールを付けた Web ACL を us-east-1 で作り、ログは S3 に出して Athena で分析します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-26 | [Set 21 Q1](../sets/2026-11-26-set21.md) | WAF の保護対象と L7 攻撃 | ⭕ |
| 2026-11-26 | [Set 21 Q2](../sets/2026-11-26-set21.md) | WAF レートベースルール | ⭕ |
| 2026-11-26 | [Set 21 Q5](../sets/2026-11-26-set21.md) | CloudFront と WAF のスコープ | ❌（不明→A） |
| 2026-12-08 | [Set 30 Q5](../sets/2026-12-08-set30.md) | 組織全体への WAF ルールの強制（Firewall Manager） | ⭕ |
| 2026-12-10 | [Set 31 Q7](../sets/2026-12-10-set31.md) | CloudFront と WAF のスコープ | ❌（不明→A） |
<!-- AUTO:history:end -->

## 図

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)


## 解説動画

Q2 の深掘り。WAF は CloudFront と ALB の両方に置ける（WCU は Web ACL ごと）こと、キャッシュヒットは ALB 側の WAF を通らないこと、WAF を2回通さない・パスで出し分ける工夫を扱っています。

- [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](../videos/video03-cloudfront/README.md)（[YouTube](https://youtu.be/NfkFAN2YpBQ)、公開、32:22）

## 関連トピック

- [Amazon CloudFront](cloudfront.md)：CloudFront 用 WAF は CLOUDFRONT スコープで us-east-1
- [AWS Shield](shield.md)：L7 の防御（WAF）と DDoS 対策（Shield）
- [AWS Network Firewall](network-firewall.md)：HTTP の検査（WAF）と VPC の経路上の検査（Network Firewall）
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：ALB が復号したあとの L7 を WAF が見る。途中の TLS 区間では中身は見えない
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](cloudfront-origin-protection.md)：オリジンへの直接アクセスは WAF を通らないので、オリジン側でも止める
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：Firewall Manager で共通の Web ACL を組織全体に自動適用する
- [Route 53 Resolver DNS Firewall（外向き DNS 名前解決のフィルタリング）](route53-dns-firewall.md)：内向き HTTP/HTTPS を守る WAF と、VPC からの外向き DNS 名前解決を制御する DNS Firewall の違い
