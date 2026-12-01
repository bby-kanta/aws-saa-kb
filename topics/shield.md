---
slug: shield
title: AWS Shield
domain: ネットワークセキュリティ
---

# AWS Shield

## 仕組みの要点

- AWS Shield Standard は全利用者に無料で自動適用され、L3 / L4 の一般的な DDoS 攻撃を防ぎます。
- Shield Advanced（aws_shield_protection）は有料で、高度な DDoS 対策、24 時間の専門チーム（SRT）の支援、攻撃時のスケーリング費用の補償があります。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

決済やチケット販売のように止められないサービスでは、CloudFront と Route 53 に Shield Advanced を付け、WAF と組み合わせます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-26 | [Set 21 Q4](../sets/2026-11-26-set21.md) | Shield Advanced の位置づけ | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [Amazon CloudFront](cloudfront.md)：エッジでの DDoS 対策
- [AWS WAF](waf.md)：L7 の防御（WAF）と DDoS 対策（Shield）
