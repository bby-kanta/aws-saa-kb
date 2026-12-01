---
slug: global-accelerator
title: AWS Global Accelerator
domain: 高可用性・災害対策
---

# AWS Global Accelerator

## 仕組みの要点

- AWS::GlobalAccelerator::Accelerator / aws_globalaccelerator_accelerator は、2つの固定エニーキャスト IP を提供し、AWS のネットワーク経由で最寄りの正常なリージョンに接続します。
- DNS のキャッシュに左右されず、数十秒でリージョンを切り替えられます。TCP / UDP の通信に使えます。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

オンラインゲームや IoT のように UDP を使い、IP を固定したいサービスで、東京と大阪のエンドポイントを Global Accelerator で切り替えます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 18 Q1](../sets/2026-11-21-set18.md) | Global Accelerator（固定 IP とリージョン間の高速切り替え） | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [Route 53 のルーティングポリシー](route53-routing.md)：DNS の切り替えと固定 IP での切り替えの違い
- [ELB の運用設定（NLB とターゲットグループ）](elb-nlb.md)：固定 IP が必要な場面での使い分け
