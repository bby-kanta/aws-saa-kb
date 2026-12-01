---
slug: waf
title: AWS WAF
domain: ネットワークセキュリティ
---

# AWS WAF

## 仕組みの要点

- AWS::WAFv2::WebACL / aws_wafv2_web_acl（Web ACL）は、CloudFront・ALB・API Gateway などに付けて、HTTP リクエストを L7（アプリケーション層）で検査します。SQL インジェクションや XSS を防ぎます。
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
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [Amazon CloudFront](cloudfront.md)：CloudFront 用 WAF は CLOUDFRONT スコープで us-east-1
- [AWS Shield](shield.md)：L7 の防御（WAF）と DDoS 対策（Shield）
- [AWS Network Firewall](network-firewall.md)：HTTP の検査（WAF）と VPC の経路上の検査（Network Firewall）
