---
slug: route53-routing
title: Route 53 のルーティングポリシー
domain: 高可用性・災害対策
---

# Route 53 のルーティングポリシー

## 仕組みの要点

- aws_route53_record の failover_routing_policy（フェイルオーバー）は、ヘルスチェックが失敗したらセカンダリに切り替えます。
- latency_routing_policy（レイテンシー）は、利用者に一番速いリージョンへ接続します。
- geolocation_routing_policy（位置情報）は、利用者の国や大陸で接続先を決めます。どこにも当てはまらない利用者のためにデフォルトのレコードが必要です。
- weighted_routing_policy（加重）は、重みの割合で振り分け、段階的な切り替えに使います。
- 「Route 53」だけで出てきたら、公開ホストゾーンやこのページのルーティングポリシーの話です。VPC に最初からある DNS（Amazon Provided DNS / Route 53 Resolver）とは別の機能です。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-24 に、国ごとに接続先を固定する要件でレイテンシールーティングを選びました。「所在国で決める」は位置情報、「速い方」はレイテンシーです。

## 実際の会社だと

データの所在地の規制がある海外展開では位置情報ルーティングで国ごとに接続先を固定し、新バージョンのリリースでは加重ルーティングで 10% ずつ切り替えます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-18 | [Set 12 Q3](../sets/2026-11-18-set12.md) | Route 53 フェイルオーバールーティングとヘルスチェック | 期限切れ |
| 2026-11-18 | [Set 12 Q4](../sets/2026-11-18-set12.md) | DR 戦略：マルチサイト（DynamoDB グローバルテーブル＋レイテンシールーティング） | 期限切れ |
| 2026-11-21 | [Set 18 Q3](../sets/2026-11-21-set18.md) | Route 53 位置情報ルーティング | ❌（A→D） |
| 2026-11-21 | [Set 18 Q5](../sets/2026-11-21-set18.md) | Route 53 加重ルーティング（段階的な切り替え） | ⭕ |
| 2026-12-08 | [Set 30 Q7](../sets/2026-12-08-set30.md) | Route 53 位置情報ルーティング | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [DR 戦略と RTO・RPO](dr-strategies.md)：フェイルオーバールーティングで DR 側へ切り替え
- [AWS Global Accelerator](global-accelerator.md)：DNS の切り替えと固定 IP での切り替えの違い
- [Amazon CloudFront](cloudfront.md)：CloudFront のオリジンフェイルオーバーとの使い分け
- [Amazon SES](ses.md)：送信ドメインの Easy DKIM 用 CNAME をホストゾーンへ登録する
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：公開側のルーティングと、ハイブリッド環境の名前解決は別の機能。プライベートホストゾーン（関連付けた VPC の中からだけ引ける）の説明もある
