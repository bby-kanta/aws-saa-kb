---
slug: cross-region-replication
title: リージョン間の複製
domain: 高可用性・災害対策
---

# リージョン間の複製

## 仕組みの要点

- RDS のクロスリージョンリードレプリカ（replicate_source_db に別リージョンの ARN）は、障害時に単独の DB へ昇格できます。
- Aurora グローバルデータベース（aws_rds_global_cluster）は、通常 1 秒未満の遅延でリージョン間を複製します。
- DynamoDB グローバルテーブル（aws_dynamodb_table の replica）は、複数リージョンで読み書きできます。
- S3 のレプリケーション（aws_s3_bucket_replication_configuration）は新しいオブジェクトだけが対象です。既存のオブジェクトは S3 バッチレプリケーションで複製します。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-21 に「Multi-AZ のスタンバイを大阪の AZ に置く」を選びました。Multi-AZ は同じリージョン内の AZ だけが対象で、リージョンをまたぐにはクロスリージョンリードレプリカなどを使います。

## 実際の会社だと

東京の RDS に大阪のクロスリージョンリードレプリカを付けておき、東京リージョン障害時に大阪側を昇格させる手順を Runbook にしています。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-19 | [Set 15 Q1](../sets/2026-11-19-set15.md) | クロスリージョンリードレプリカ | ❌（A→C） |
| 2026-11-19 | [Set 15 Q2](../sets/2026-11-19-set15.md) | S3 バッチレプリケーション | ⭕ |
| 2026-11-19 | [Set 15 Q3](../sets/2026-11-19-set15.md) | Aurora Global Database | ⭕ |
| 2026-11-19 | [Set 15 Q4](../sets/2026-11-19-set15.md) | DynamoDB グローバルテーブル | ⭕ |
| 2026-11-21 | [Set 17 Q3](../sets/2026-11-21-set17.md) | クロスリージョンリードレプリカ | ⭕ |
| 2026-12-22 | [Set 34 Q5](../sets/2026-12-22-set34.md) | マルチリージョンキー | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：Multi-AZ（同一リージョン）とクロスリージョンレプリカの範囲の違いの図

## 関連トピック

- [RDS Multi-AZ とリードレプリカ](rds-multi-az-read-replica.md)：Multi-AZ は同一リージョン、リージョンをまたぐのはクロスリージョンレプリカ
- [DR 戦略と RTO・RPO](dr-strategies.md)：パイロットライト・マルチサイトの DB 複製
- [Aurora の高可用性と RDS Proxy](aurora-ha.md)：Aurora グローバルデータベース
- [AWS Direct Connect](direct-connect.md)：DX ゲートウェイで複数リージョンにつなぐ
- [AWS KMS（キー・キーポリシー・エンベロープ暗号化）](kms.md)：リージョンをまたぐ暗号化データの復号（マルチリージョンキー）
