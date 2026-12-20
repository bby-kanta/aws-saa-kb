---
slug: aurora-ha
title: Aurora の高可用性と RDS Proxy
domain: 高可用性・災害対策
---

# Aurora の高可用性と RDS Proxy

## 仕組みの要点

- AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）は、別 AZ の Aurora レプリカに自動フェイルオーバーします。
- クラスターエンドポイントは書き込み、リーダーエンドポイントは読み取りをレプリカに分散します。
- promotion_tier（昇格の優先順位）で、どのレプリカを先に昇格させるかを決めます。
- AWS::RDS::DBProxy / aws_db_proxy（RDS Proxy）は接続をプールし、フェイルオーバー時の切り替え時間を短くします。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

Lambda から Aurora に接続するシステムでは RDS Proxy を挟み、接続数の上限超えを防ぎます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-18 | [Set 13 Q1](../sets/2026-11-18-set13.md) | Aurora の自動フェイルオーバー（別 AZ の Aurora レプリカ） | 期限切れ |
| 2026-11-18 | [Set 13 Q2](../sets/2026-11-18-set13.md) | Aurora のリーダーエンドポイント | 期限切れ |
| 2026-11-18 | [Set 13 Q3](../sets/2026-11-18-set13.md) | Aurora のフェイルオーバー優先順位（昇格ティア） | 期限切れ |
| 2026-11-18 | [Set 13 Q4](../sets/2026-11-18-set13.md) | RDS Proxy（接続プールとフェイルオーバー時間の短縮） | 期限切れ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [RDS Multi-AZ とリードレプリカ](rds-multi-az-read-replica.md)：Aurora のレプリカは読み取りとフェイルオーバーの両方に使える
- [リージョン間の複製](cross-region-replication.md)：Aurora グローバルデータベース
- [AWS Secrets Manager](secrets-manager.md)：DB のパスワードを自動ローテーション
- [RDB の使い分け（Aurora MySQL / Aurora DSQL）](rdb-aurora-dsql.md)：特別版。エンジンの互換性、複数リージョンでの書き込み、料金の内訳による選び方
