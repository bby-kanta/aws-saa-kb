---
slug: rds-multi-az-read-replica
title: RDS Multi-AZ とリードレプリカ
domain: 高可用性・災害対策
---

# RDS Multi-AZ とリードレプリカ

## 仕組みの要点

- MultiAZ / multi_az = true（Multi-AZ 配置）は、別 AZ に同期レプリケーションのスタンバイを置き、障害時に自動フェイルオーバーします。従来の Multi-AZ インスタンス配置のスタンバイは読み取りに使えません。
- SourceDBInstanceIdentifier / replicate_source_db（リードレプリカ）は非同期で複製し、読み取り専用の別エンドポイントを持ちます。重い集計の読み取りを逃がすのに使います。
- フェイルオーバーすると、接続先の IP はスタンバイ側に変わりますが、エンドポイント名（`aws_db_instance` の `address` / `endpoint`）は変わりません。アプリは IP ではなく、この名前で接続します。
- アプリからの接続を TLS 必須にするには、PostgreSQL ではパラメータグループの `rds.force_ssl=1` を使います（MySQL では `require_secure_transport=ON`）。よくある Web 構成では ALB までが TLS、VPC 内は平文、RDS へは必要に応じて TLS、という分け方になります。詳しくは [TLS と終端する場所（中身を取れる場所）](tls-termination.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-19 に「Multi-AZ のスタンバイに集計を読ませる」を選びました。スタンバイは可用性用で、読み取りの負荷分散はリードレプリカです。

## 実際の会社だと

本番の受注 DB は Multi-AZ で可用性を確保し、BI ツールの集計はリードレプリカに向けて、受注処理を遅くしないようにします。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-17 | [Set 11 Q2](../sets/2026-11-17-set11.md) | RDS Multi-AZ 配置 | 期限切れ |
| 2026-11-17 | [Set 11 Q3](../sets/2026-11-17-set11.md) | RDS リードレプリカと Multi-AZ の違い | 期限切れ |
| 2026-11-18 | [Set 12 Q5](../sets/2026-11-18-set12.md) | RDS Multi-AZ 配置 | 期限切れ |
| 2026-11-18 | [Set 13 Q5](../sets/2026-11-18-set13.md) | RDS Multi-AZ 配置 | 期限切れ |
| 2026-11-19 | [Set 14 Q2](../sets/2026-11-19-set14.md) | RDS Multi-AZ 配置 | ⭕ |
| 2026-11-19 | [Set 14 Q3](../sets/2026-11-19-set14.md) | RDS リードレプリカと Multi-AZ の違い | ❌（B→A） |
| 2026-12-07 | [Set 29 Q6](../sets/2026-12-07-set29.md) | RDS リードレプリカと Multi-AZ の違い | ⭕ |
<!-- AUTO:history:end -->

## 図

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

Multi-AZ スタンバイとリードレプリカの違いの図は、まだありません。

## 関連トピック

- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：Web 層と DB 層のマルチ AZ
- [リージョン間の複製](cross-region-replication.md)：Multi-AZ は同一リージョン、リージョンをまたぐのはクロスリージョンレプリカ
- [Aurora の高可用性と RDS Proxy](aurora-ha.md)：Aurora のレプリカは読み取りとフェイルオーバーの両方に使える
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：フェイルオーバー後もエンドポイント名は変わらず、IP だけが変わるため、接続先は名前で指定する（DNS の基礎 Q&A）
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：PostgreSQL は `rds.force_ssl=1` でアプリからの接続を TLS 必須にできる
- [RDB の使い分け（Aurora MySQL / Aurora DSQL）](rdb-aurora-dsql.md)：特別版。Aurora MySQL と Aurora DSQL の選び方
