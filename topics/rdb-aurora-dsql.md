---
slug: rdb-aurora-dsql
title: RDB の使い分け（Aurora MySQL / Aurora DSQL）
domain: 高可用性・災害対策
---

# RDB の使い分け（Aurora MySQL / Aurora DSQL）

2026-12-21 に、勘太さんの依頼で、RDB を使うときの Aurora MySQL と Aurora DSQL の使い分けに特化した特別版として作成しました（復習なし・新しい問題 5 問）。通常の quiz_sets / set_items には登録していません。レッスン本文の控えは /home/box/study/special/rdb-aurora-dsql-lesson.md、問題・正解・解説は /home/box/study/special/rdb-aurora-dsql-quiz.json、Page は [AWS 特別版：RDB の使い分け（Aurora MySQL / Aurora DSQL）](https://cursor.com/canvas/store-b599d013-0b6d-46fd-8846-2769e83fbbe5/3e9f5f7a-065f-4c2d-8316-e7088339542a) です。

## 特別レッスン本文

RDB を使うときに、Aurora MySQL（プロビジョンド、Serverless、Global Database、I/O-Optimized）と Aurora DSQL をどう選ぶかを整理します。Aurora PostgreSQL、RDS for MySQL、RDS Proxy との違いもあわせて確認します。仕様は 2026-12-21 時点の AWS 公式ドキュメントで確認したものです。

### 1. 最初に決めること：MySQL 互換か、PostgreSQL 互換か

- **Aurora MySQL**（AWS::RDS::DBCluster / aws_rds_cluster の engine = 'aurora-mysql'）は MySQL 互換です。既存の MySQL アプリの SQL、ストアドプロシージャ、トリガー、外部キーをほぼそのまま使えます。
- **Aurora DSQL**（AWS::DSQL::Cluster / aws_dsql_cluster）は PostgreSQL 互換（PostgreSQL 16 互換）で、**MySQL 互換ではありません**。MySQL のアプリを移す場合は、SQL やストアドプロシージャを PostgreSQL 向けに書き直す必要があります。
- そのため、既存の MySQL アプリを少ない変更で移したい場合は、Aurora MySQL か RDS for MySQL が基本の候補になります。Aurora DSQL は、新しく設計するサービスや、PostgreSQL のアプリで検討します。

### 2. Aurora MySQL の構成の選び方

Aurora クラスターは、書き込みを受け付けるライター（プライマリ DB インスタンス）と、同じクラスターボリュームを読む最大 15 台のリーダー（Aurora レプリカ）で構成されます。リーダーを別の AZ に置くと、読み取りを分散でき、ライターの障害時には Aurora がリーダーを自動で昇格させます。

- **プロビジョンド**：aws_rds_cluster_instance（クラスターの DB インスタンス）の instance_class に、db.r6g.large などのインスタンスクラスを指定します。負荷が一日を通してほぼ一定の本番に向いています。
- **Aurora Serverless**（旧称 Serverless v2）：instance_class = 'db.serverless' にし、aws_rds_cluster の serverlessv2_scaling_configuration（Serverless の容量範囲）で min_capacity と max_capacity を指定します。容量は ACU 単位で自動的に増減し、0.5 ACU 刻みで変わります。min_capacity を 0 にすると、接続がない状態が続いたときに自動で一時停止し、一時停止中はインスタンス容量の料金がかかりません（再開時に少し待ち時間があります）。負荷の変動が大きい環境や dev 環境に向いています。
- **Aurora I/O-Optimized**：aws_rds_cluster の storage_type = 'aurora-iopt1' で指定します。I/O の料金がなくなる代わりに、インスタンスとストレージの料金が高くなります。I/O の料金が Aurora 全体の料金の 25% 以上を占める場合は、費用を抑えられる可能性があります。Aurora Standard から Aurora I/O-Optimized への切り替えは 30 日に 1 回までです。
- **Aurora Global Database**（AWS::RDS::GlobalCluster / aws_rds_global_cluster）：1 つのプライマリリージョンと、最大 10 個の読み取り専用のセカンダリリージョンで構成されます。書き込みはプライマリだけで受け付け、セカンダリへは専用の仕組みで複製されます（遅延は通常 1 秒未満）。セカンダリからの書き込み転送を有効にしても、書き込みはプライマリへ転送されます。計画的な切り替えはスイッチオーバー、プライマリリージョンの障害時はフェイルオーバーで行います。
- **RDS Proxy**（AWS::RDS::DBProxy / aws_db_proxy）：データベース接続をプールして再利用します。Lambda のように接続が増えたり減ったりするアプリで、接続数の増加を抑えるために使います。SQL が行う読み書き（I/O）の回数は減りません。
- **RDS for MySQL**（AWS::RDS::DBInstance / aws_db_instance の engine = 'mysql'）：シングル AZ 構成では AZ 障害時に自動でフェイルオーバーできません。Aurora のような共有ストレージのリーダーもありません。

### 3. Aurora DSQL の仕組み

- **サーバーレスの分散 SQL**：トランザクション処理（OLTP）向けで、コンピューティング、I/O、ストレージが自動でスケールします。インスタンスの用意、サイズ決め、パッチ当ては不要です。
- **料金**：SQL の処理・読み取り・書き込みの作業量を表す DPU（分散処理ユニット）と、ストレージ（GB-月）で決まります。使われていない間は自動でスケールしてゼロになり、DPU の料金はかかりません。毎月 100,000 DPU と 1 GB のストレージが無料枠です。
- **接続**：IAM で作る一時的な認証トークンを使います（既定の有効期限は 15 分）。VPC からプライベートに接続する場合は、AWS PrivateLink のインターフェイス型エンドポイント（接続用）を使います。
- **楽観的同時実行制御（OCC）**：ロックを取らずにトランザクションを進め、コミット時に競合を判定します。同じ行を同時に更新した場合、先にコミットしたほうが成功し、もう片方は SQLSTATE 40001（OC000：データの競合）のエラーになります。スキーマが変わった場合は OC001 が返ります。そのため、アプリ側にリトライ処理が必要です。デッドロックは起きません。
- **マルチリージョン（アクティブ・アクティブ）**：ピアリージョンごとに、クラスター、リージョンのエンドポイント、データの完全なコピーを持ちます。各エンドポイントは 1 つの論理的なデータベースとして同時に読み書きを受け付け、強い整合性を保ちます。書き込みはピアリージョン間で同期的にコミットされます。構成は「2 つのピアリージョン＋ウィットネスリージョン」と、2026-12-17 に追加された「3 つのピアリージョン（ウィットネスなし）」の 2 種類です。東京（ap-northeast-1）と大阪（ap-northeast-3）も使えます。可用性は単一リージョンで 99.99%、マルチリージョンで 99.999% です。
- **Terraform**：単一リージョンは aws_dsql_cluster（Aurora DSQL クラスター）だけで作れます。マルチリージョンは、各リージョンの aws_dsql_cluster の multi_region_properties に witness_region（ウィットネスリージョン）を指定し、aws_dsql_cluster_peering（クラスターのピアリング）で結びます。

### 4. Aurora DSQL の制限（2026-12-21 時点）

以前は使えなかった外部キーとトリガーは、現在は使えるようになっています。

| 項目 | 現在の状況 |
|---|---|
| 外部キー | 使える（2026-08-26 に対応） |
| トリガー | 使える（2026-12-17 に対応。PL/pgSQL で書く） |
| シーケンス・IDENTITY 列 | 使える。CACHE は 1 または 65536 以上を明示する。主キーには UUID が推奨されている |
| 一時テーブル | 使えない（CTE やサブクエリで代わりにする） |
| TRUNCATE | 使えない（DELETE FROM を使う） |
| 1 トランザクションで変更できる行数 | 3,000 行まで |
| 1 トランザクションで変更できるデータ量 | 10 MiB まで |
| 1 トランザクションの時間 | 5 分まで |
| DDL と DML | 同じトランザクションに入れられない。1 トランザクションに DDL は 1 つまで |
| 分離レベル | Repeatable Read に固定 |
| 接続時間 | 最大 60 分 |
| データベース数 | 1 クラスターに 1 つ（postgres）。分けるときはスキーマか別クラスターを使う |

### 5. 比較表

| 選択肢 | 互換性 | 容量の決まり方 | 複数リージョン | 向いている場面 |
|---|---|---|---|---|
| Aurora MySQL プロビジョンド | MySQL | インスタンスクラスを固定 | Global Database は書き込みが 1 リージョン | 負荷が一定の本番、既存の MySQL アプリの移行 |
| Aurora MySQL Serverless | MySQL | ACU で自動増減（0 まで一時停止可） | Global Database のセカンダリにも使える | 負荷の変動が大きい環境、dev 環境 |
| Aurora MySQL + I/O-Optimized | MySQL | 上のどちらか | 同上 | I/O 料金が全体の 25% 以上のクラスター |
| Aurora PostgreSQL | PostgreSQL | プロビジョンドまたは Serverless | Global Database は書き込みが 1 リージョン | PostgreSQL の機能を広く使いたい場合 |
| RDS for MySQL | MySQL | インスタンスクラスを固定 | クロスリージョンリードレプリカ | 既存の MySQL をそのまま使いたい場合 |
| Aurora DSQL | PostgreSQL のみ | サーバーレス（DPU 課金、未使用時はゼロ） | マルチリージョンで両方のリージョンから書き込み可 | 新しいサーバーレス構成、複数リージョンで書き込みたい場合 |

### 6. 判断の順番

1. **エンジンの互換性**：既存アプリが MySQL なら、まず Aurora MySQL か RDS for MySQL を検討します。Aurora DSQL は PostgreSQL 互換だけです。
2. **複数リージョンでの書き込み**：両方のリージョンから書き込みたいなら Aurora DSQL のマルチリージョン構成です。書き込みは 1 リージョンでよく、別リージョンでは読み取りと災害対策ができればよいなら、Aurora Global Database です。
3. **負荷の変動**：一定ならプロビジョンド、変動が大きい・使わない時間がある場合は Aurora Serverless か Aurora DSQL です。
4. **Aurora DSQL の制限に収まるか**：1 トランザクション 3,000 行・10 MiB・5 分の上限、一時テーブルや TRUNCATE が使えないこと、競合時のリトライ処理が必要なことを確認します。
5. **料金の内訳**：Aurora で I/O 料金の割合が 25% 以上なら I/O-Optimized を検討します。

### 実際の会社だと

- **既存の MySQL 基幹システム**：本番アカウントの Terraform で aws_rds_cluster（engine = 'aurora-mysql'）と、別 AZ の aws_rds_cluster_instance を作り、AWS DMS でオンプレミスの MySQL から移行します。アプリの変更を小さく抑えられます。
- **SQS → EventBridge Pipes → Step Functions の新しい処理**：1 件ずつ短いトランザクションで書き込むなら、aws_dsql_cluster を Terraform で作り、処理を行う Lambda 関数などの実行ロールに dsql:DbConnect を付けて接続します。夜間や休日に処理がない分、DPU の料金を抑えられます。ただし、1 回のトランザクションで 3,000 行を超える一括更新があるなら、処理を分割するか、Aurora PostgreSQL を検討します。
- **dev / 本番のマルチアカウント**：dev アカウントの Aurora MySQL は instance_class = 'db.serverless' にして min_capacity = 0 にし、使わない時間は自動で一時停止させます。本番アカウントは負荷に合わせて、プロビジョンドか Serverless を選びます。
- **Lambda から Aurora MySQL への接続**：Lambda の同時実行数が増えると接続数も増えるため、aws_db_proxy（RDS Proxy）を間に置いて接続を再利用します。

### 要点まとめ

1. Aurora DSQL は PostgreSQL 互換だけで、MySQL 互換ではありません。既存の MySQL アプリを少ない変更で移すなら、Aurora MySQL が基本です。
2. 複数リージョンで両方から書き込みたいなら Aurora DSQL のマルチリージョン構成、書き込みは 1 リージョンで別リージョンは読み取りと災害対策なら Aurora Global Database です。
3. Aurora DSQL では、1 トランザクション 3,000 行・10 MiB・5 分の上限と、楽観的同時実行制御による競合時のリトライ処理（SQLSTATE 40001）を前提に設計します。外部キーとトリガーは現在使えます。

### 確認問題（新しい問題 5 問・復習なし）

#### Q1

社内の基幹システムは、オンプレミスの MySQL 8.0 で動いています。ストアドプロシージャ、トリガー、外部キーを多用しており、アプリのコードはほとんど変更せずに AWS へ移したいと考えています。負荷は一日を通してほぼ一定で、書き込みは 1 つのリージョン（東京）で完結します。データベースの運用負荷を下げつつ、AZ 障害時のフェイルオーバーと読み取りの分散もしたいです。最も適切な構成はどれですか。

- **A.** AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）を東京リージョンに作り、PostgreSQL 互換のドライバーに切り替えてストアドプロシージャとトリガーを書き直す
- **B.** AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）を engine = 'aurora-mysql' で作り、ライターと別 AZ のリーダーを置いて、アプリをほぼ変更せずに移行する
- **C.** AWS::RDS::DBInstance / aws_db_instance（RDS DB インスタンス）を engine = 'mysql' のシングル AZ で作り、AZ 障害時はスナップショットから手動で復元して復旧する運用にする
- **D.** AWS::RDS::GlobalCluster / aws_rds_global_cluster（Aurora Global Database）を作り、東京と大阪の両方のリージョンで書き込みを受け付けて、リージョン障害時も書き込みを止めない

#### Q2

新しく作る注文受付サービスを、SQS → EventBridge Pipes → Step Functions のサーバーレス構成で実装します。データベースは新しく設計するので PostgreSQL 向けの SQL で問題なく、処理は 1 件ずつ短いトランザクションで行います。平日の昼はアクセスが多い一方、夜間と休日はほとんどアクセスがありません。使っていない時間のデータベースの費用をできるだけ抑え、インスタンスのサイズ決めやパッチ当ての作業もしたくありません。最も適切な構成はどれですか。

- **A.** AWS::RDS::DBInstance / aws_db_instance（RDS DB インスタンス）を engine = 'postgres' の最大クラスで作り、夜間と休日は毎日手動で停止して、アクセスが増える前に手動で起動する運用にする
- **B.** AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）を engine = 'aurora-postgresql' のプロビジョンドで作り、昼のピークに合わせた大きなインスタンスクラスを一日中起動しておく
- **C.** AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）を engine = 'aurora-postgresql' で作り、毎月のアクセス予測に合わせてインスタンスクラスを変更し、変更時の再起動はメンテナンス時間帯に行う
- **D.** AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）を作り、接続には IAM の認証トークンを使い、使った処理量とストレージの分だけ料金を払う

#### Q3

本番の Aurora MySQL クラスターを運用しています。夜間のバッチ処理で大量の読み書きが発生し、請求を確認すると、読み書き（I/O）の料金が Aurora 全体の料金の 40% ほどを占めていて、月によって大きく変動しています。アプリとエンジンはそのまま使い、停止時間を出さずに、料金を予測しやすくしたいです。最も適切な対応はどれですか。

- **A.** aws_rds_cluster（Aurora クラスター）の storage_type を 'aurora-iopt1' に変更して、I/O の料金がなく、インスタンスとストレージの料金が高くなる構成にする
- **B.** aws_rds_cluster（Aurora クラスター）の backup_retention_period を延ばして自動バックアップの保持期間を長くし、バックアップの保存先を切り替えて I/O の料金を抑える
- **C.** AWS::RDS::DBProxy / aws_db_proxy（RDS Proxy）をクラスターの前に置き、夜間バッチの接続をまとめることで、バッチ処理が行う読み書き（I/O）の回数そのものを減らす
- **D.** AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）へ移行し、DPU とストレージだけで料金が決まる構成にして、I/O の料金の変動をなくす

#### Q4

東京リージョンで動いている Aurora MySQL のサービスを、大阪リージョンにも展開します。大阪の利用者の読み取りは大阪リージョンで処理して遅延を小さくしたい一方、書き込みは今までどおり東京リージョンの 1 か所で受け付け、データの整合性を保ちたいです。東京リージョン全体が使えなくなったときは、大阪リージョンを書き込み先に切り替えて復旧できるようにしたいです。最も適切な構成はどれですか。

- **A.** AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）のマルチリージョン構成を東京と大阪で作り、両方のリージョンのエンドポイントで書き込みを受け付けて、読み取りだけを大阪に寄せる
- **B.** 東京の aws_rds_cluster（Aurora クラスター）から大阪の aws_s3_bucket（S3 バケット）へ毎日スナップショットをコピーし、東京リージョンの障害時は大阪でスナップショットから復元して、大阪の読み取りにも使う
- **C.** AWS::RDS::GlobalCluster / aws_rds_global_cluster（Aurora Global Database）に東京のプライマリクラスターと大阪のセカンダリクラスターを置き、東京の障害時は大阪へフェイルオーバーする
- **D.** 大阪リージョンに独立した aws_rds_cluster（Aurora クラスター）をもう 1 つ作り、アプリ側で東京と大阪の両方へ同じ書き込みを行い、片方だけが失敗したときはアプリで整合性を取り直し、大阪の読み取りは大阪のクラスターで処理して遅延を小さくする

#### Q5

東京と大阪の両方のリージョンでアプリを同時に動かし、どちらのリージョンからでも同じデータに書き込めるようにしたいと考えています。片方のリージョン全体が使えなくなっても、もう片方のリージョンで書き込みを続けられ、利用者が読むデータは常に最新であってほしいです。新しく作るサービスで、PostgreSQL 向けの SQL を使えます。データベースのフェイルオーバー手順は運用したくありません。最も適切な構成はどれですか。

- **A.** AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）と aws_dsql_cluster_peering（クラスターのピアリング）で東京と大阪を結び、両方のリージョンのエンドポイントで読み書きする
- **B.** AWS::RDS::GlobalCluster / aws_rds_global_cluster（Aurora Global Database）に東京のプライマリと大阪のセカンダリを置き、大阪からの書き込みは書き込み転送の設定で東京のプライマリへ転送する
- **C.** 東京と大阪にそれぞれ独立した AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）を作り、アプリ側で双方向にデータをコピーして、競合したときは更新時刻が新しいほうを残し、障害時はアプリの接続先を手動で切り替える
- **D.** 東京の AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）に大阪リージョンのリーダーを追加し、大阪のアプリはそのリーダーから読み取り、書き込みは東京のライターへ送る

### 確認問題の正解と解説

#### Q1 の正解と解説

**答えは B（engine = 'aurora-mysql' の Aurora クラスターにライターと別 AZ のリーダーを置き、アプリをほぼ変更せずに移行する）**
AWS::RDS::DBCluster / aws_rds_cluster（Aurora クラスター）の engine = 'aurora-mysql' は MySQL 互換なので、MySQL 8.0 のストアドプロシージャ、トリガー、外部キーをそのまま使えます。Aurora クラスターは、書き込みを受け付けるライター（プライマリ DB インスタンス）と、同じクラスターボリュームを読む最大 15 台のリーダー（Aurora レプリカ）で構成されます。リーダーを別の AZ に置くと読み取りを分散でき、ライターが使えなくなったときは Aurora が自動でリーダーをライターに昇格させます。負荷が一日を通してほぼ一定なら、必要な性能のインスタンスクラスを固定して使うプロビジョンド構成が向いています。
ほかの選択肢がダメな理由：
- **A**：Aurora DSQL は PostgreSQL 互換で、MySQL 互換ではありません。外部キーとトリガーは Aurora DSQL でも使えますが（外部キーは 2026-08-26、トリガーは 2026-12-17 に対応）、MySQL のストアドプロシージャや SQL の書き方は PostgreSQL 向けに書き直す必要があり、「アプリをほとんど変更しない」という要件に合いません。
- **C**：RDS for MySQL のシングル AZ 構成では、AZ 障害時に自動でフェイルオーバーできず、スナップショットからの手動復元では復旧に時間がかかります。読み取りを分散するリーダーもありません。
- **D**：Aurora Global Database は、書き込みを受け付けるプライマリのリージョンが 1 つで、ほかのリージョンのセカンダリクラスターは読み取り専用です。両方のリージョンで書き込みを受け付けることはできず、書き込みが東京で完結する今回の要件では、複数リージョン構成も不要です。
**実際の会社だと**、本番アカウントの Terraform で aws_rds_cluster（engine = 'aurora-mysql'）と、instance_class を固定した aws_rds_cluster_instance をライター用と別 AZ のリーダー用に作ります。アプリの接続先はクラスターエンドポイント（書き込み）とリーダーエンドポイント（読み取り）に分け、オンプレミスからの移行は AWS DMS で行います。

#### Q2 の正解と解説

**答えは D（Aurora DSQL クラスターを作り、接続には IAM の認証トークンを使い、使った処理量とストレージの分だけ払う）**
AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）はサーバーレスの分散 SQL データベースで、トランザクション処理（OLTP）向けに作られています。料金は、SQL の処理・読み取り・書き込みの作業量を表す DPU（分散処理ユニット）と、ストレージ（GB-月）で決まります。クラスターが使われていない間は自動でスケールしてゼロになり、DPU の料金はかかりません。インスタンスを用意しないので、サイズ決めやパッチ当ての作業も不要です。接続には IAM で作る一時的な認証トークンを使います。Aurora DSQL はマイクロサービス、サーバーレス、イベント駆動の構成に向いていると、公式ドキュメントにも書かれています。
ほかの選択肢がダメな理由：
- **A**：停止と起動を毎日手動で行う運用は手間がかかり、停止し忘れると料金がかかり続けます。ピークに合わせた最大クラスのインスタンスは、昼以外は性能が余ります。
- **B**：プロビジョンドの Aurora は、ピークに合わせたインスタンスを起動している間、使っていなくても料金がかかります。夜間と休日の費用を抑えたいという要件に合いません。
- **C**：インスタンスクラスの変更は月単位の予測に基づく手作業で、急なアクセス増には対応できません。変更時の再起動も必要です。
**実際の会社だと**、dev アカウントで aws_dsql_cluster を Terraform で作り、処理を行う Lambda 関数などの実行ロールに dsql:DbConnect を付けて、注文メッセージごとに短いトランザクションで書き込みます。夜間と休日にアクセスがない分だけ DPU の料金が減るので、dev 環境や小規模なサービスで費用を抑えやすくなります。Aurora DSQL には毎月 100,000 DPU と 1 GB のストレージの無料枠もあります。

#### Q3 の正解と解説

**答えは A（storage_type を 'aurora-iopt1' に変更し、I/O の料金がなく、インスタンスとストレージの料金が高くなる構成にする）**
Aurora のストレージ構成には、Aurora Standard と Aurora I/O-Optimized の 2 つがあります。Aurora Standard は、インスタンスとストレージの料金に加えて、I/O の回数ごとに料金がかかります。Aurora I/O-Optimized は、I/O の料金がかからない代わりに、インスタンスとストレージの料金が高くなります。I/O の料金が Aurora 全体の料金の 25% 以上を占める場合は、Aurora I/O-Optimized のほうが費用を抑えられる可能性があります。I/O の回数で料金が変わらなくなるので、月ごとの変動も小さくなります。Terraform では aws_rds_cluster（Aurora クラスター）の storage_type = 'aurora-iopt1' で指定します。Aurora Serverless のインスタンスは NVMe ベースではないため、切り替え時に停止や再起動は起きません。
ほかの選択肢がダメな理由：
- **B**：バックアップの保持期間は、バックアップストレージの料金に関わる設定で、読み書き（I/O）の料金には関係しません。
- **C**：AWS::RDS::DBProxy / aws_db_proxy（RDS Proxy）は、データベース接続をプールして再利用する仕組みです。接続の数は減らせますが、SQL が行う読み書きの回数は減りません。
- **D**：Aurora DSQL は PostgreSQL 互換で、MySQL 互換ではありません。エンジンをそのまま使いたいという要件に合わず、移行には停止やアプリの変更も伴います。
**実際の会社だと**、本番アカウントの Cost Explorer で Aurora の I/O 料金の割合を毎月確認し、25% を超える状態が続くなら、Terraform の aws_rds_cluster に storage_type = 'aurora-iopt1' を書いて切り替えます。Aurora Standard から Aurora I/O-Optimized への切り替えは 30 日に 1 回までなので、切り替える前に両方の構成での料金を見積もっておきます。

#### Q4 の正解と解説

**答えは C（Aurora Global Database に東京のプライマリクラスターと大阪のセカンダリクラスターを置き、東京の障害時は大阪へフェイルオーバーする）**
AWS::RDS::GlobalCluster / aws_rds_global_cluster（Aurora Global Database）は、1 つのプライマリリージョンと、最大 10 個の読み取り専用のセカンダリリージョンで構成されます。書き込みはプライマリクラスターだけで受け付け、変更は専用の仕組みでセカンダリへ複製されます（遅延は通常 1 秒未満）。大阪のセカンダリクラスターにリーダーを置けば、大阪の利用者の読み取りを大阪リージョンで処理できます。プライマリリージョンの障害時は、フェイルオーバーで大阪のセカンダリをプライマリに昇格させます。Terraform では aws_rds_global_cluster を作り、各リージョンの aws_rds_cluster の global_cluster_identifier に指定します。
ほかの選択肢がダメな理由：
- **A**：Aurora DSQL のマルチリージョン構成は、両方のピアリージョンのエンドポイントで書き込みを受け付けるアクティブ・アクティブ構成です。また、Aurora DSQL は PostgreSQL 互換で MySQL 互換ではないため、Aurora MySQL のサービスをそのまま展開する用途には合いません。
- **B**：毎日のスナップショットコピーでは、障害時に最大 1 日分のデータが失われる可能性があり、大阪での読み取りもできません。
- **D**：アプリ側で 2 つのクラスターへ書き込む方式では、片方だけ失敗したときに整合性を保つ処理をアプリで作る必要があり、運用と実装の負担が大きくなります。
**実際の会社だと**、本番アカウントの Terraform で aws_rds_global_cluster（Aurora Global Database）を作り、東京の aws_rds_cluster をプライマリ、大阪の aws_rds_cluster をセカンダリとして登録します。大阪のアプリは大阪のリーダーエンドポイントで読み取り、書き込みは東京のライターへ送ります。計画的な切り替えにはスイッチオーバー、東京リージョンの障害時にはフェイルオーバーを使います。

#### Q5 の正解と解説

**答えは A（Aurora DSQL クラスターとクラスターのピアリングで東京と大阪を結び、両方のリージョンのエンドポイントで読み書きする）**
Aurora DSQL のマルチリージョンクラスターは、ピアリージョンごとにクラスター、リージョンのエンドポイント、データの完全なコピーを持ちます。各エンドポイントは 1 つの論理的なデータベースとして、同時に読み書きを受け付け、強い整合性を保ちます。書き込みはピアリージョン間で同期的にコミットされるため、どちらのリージョンで読んでも同じデータが見えます。プライマリやセカンダリのノードがなく、障害時は正常な側へ自動で振り分けられるので、フェイルオーバーの手順を運用する必要がありません。マルチリージョンの可用性は 99.999% です。東京（ap-northeast-1）と大阪（ap-northeast-3）は、どちらもマルチリージョンクラスターに使えるリージョンです。Terraform では、各リージョンの aws_dsql_cluster（Aurora DSQL クラスター）に multi_region_properties の witness_region（ウィットネスリージョン）を指定し、aws_dsql_cluster_peering（クラスターのピアリング）で結びます。
ほかの選択肢がダメな理由：
- **B**：Aurora Global Database の書き込みはプライマリリージョンだけで受け付けます。書き込み転送を有効にしても、大阪のセカンダリは書き込みを東京のプライマリへ転送するだけで、大阪で書き込みを処理するわけではありません。東京リージョンが使えなくなると、フェイルオーバーの操作が必要です。
- **C**：アプリ側の双方向コピーは結果整合になり、競合の解決も自作になります。「常に最新のデータを読む」という要件を満たしにくく、実装と運用の負担も大きくなります。
- **D**：Aurora クラスターのストレージは 1 つのリージョン内にあるため、同じクラスターに別リージョンのリーダーは追加できません。別リージョンに読み取り用のクラスターを置くには Aurora Global Database を使います。
**実際の会社だと**、本番アカウントの Terraform で、東京と大阪にそれぞれ aws_dsql_cluster を作り、witness_region に別のリージョン（例：ソウル ap-northeast-2）を指定します。そのうえで aws_dsql_cluster_peering を両方向に作ります。Aurora DSQL は楽観的同時実行制御を使うため、同じ行を同時に更新したトランザクションはコミット時に SQLSTATE 40001（OC000）のエラーになるので、アプリ側にリトライ処理を入れておきます。

## 勘太さんの質問と回答

### DSQL で「最新10件」を取るには？（2026-12-21）

- 質問：普通の RDB なら `ORDER BY id DESC` で最新10件を取れるが、DSQL は UUID が多いと聞いた。id の列も作ってインデックスを張ればよいか。
- DSQL でも 2026-02 から `GENERATED ... AS IDENTITY` とシーケンスが使える。ただし主キーの既定は UUID が推奨。連番はサーバー同士で次の番号を決め合う必要があり、書き込みが多いと遅くなる。UUID は調整なしで作れる。
- 書き込みが多いときの推奨は `CACHE 65536` 以上。セッションごとに番号をまとめて先取りするので、番号の大小は入った順と一致しない。`ORDER BY id DESC` は最新順にならない。`CACHE 1` なら順番に近いが、書き込みが少ない表向き。
- 最新N件は作成日時で取る。主キーは `id uuid PRIMARY KEY DEFAULT gen_random_uuid()`、`created_at timestamptz DEFAULT now()` に `CREATE INDEX ASYNC` でインデックスを張り、`ORDER BY created_at DESC, id DESC LIMIT 10` で取る。
- 人が読む番号（注文番号など）が必要なら、UUID の主キーに表示用のシーケンス番号を足す（AWS の推奨パターン）。並び順には使わない。
- 根拠：https://docs.aws.amazon.com/aurora-dsql/latest/userguide/sequences-identity-columns-working-with.html 、https://aws.amazon.com/blogs/database/working-with-identity-columns-and-sequences-in-aurora-dsql/

### DSQL でカラムごとに IAM で読み書きを制御できる？（2026-12-21）

- できない。DSQL の IAM が決めるのは接続まで：`dsql:DbConnect`（自分で作ったロール）／`dsql:DbConnectAdmin`（admin ロール）と、`AWS IAM GRANT <DBロール> TO '<IAMロールARN>'` でのひもづけ。テーブルやカラムの権限は、接続後に PostgreSQL の `GRANT` で付ける。
- DynamoDB は、IAM の条件キー `dynamodb:Attributes`（属性）と `dynamodb:LeadingKeys`（パーティションキーの値）で、リクエストごとに IAM が判定する。DSQL では IAM が判定するのは接続のときだけ。
- DSQL のドキュメントには「権限はスキーマ単位の GRANT で管理する」とある。カラム単位の `GRANT SELECT (列)` が使えるかは未確認。確実な方法は、必要なカラムだけのビューを別スキーマに作り、そのスキーマだけ `USAGE`/`SELECT` を付けること。
- 根拠：https://docs.aws.amazon.com/aurora-dsql/latest/userguide/security_iam_service-with-iam.html 、https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-unsupported-features.html

### DSQL は接続を張っているだけで料金がかかる？（2026-12-21）

- 単位は DCU ではなく DPU（Distributed Processing Unit）。クエリの計算・ストレージの読み書き・CDC の仕事量で数える。アイドル時は0まで下がり DPU 料金はかからない（料金ページ）。接続を張っているだけの状態について直接書いた一文はないが、インスタンスがないので SQL が流れなければ仕事は発生しない。
- 注意点：接続プールのヘルスチェック（`SELECT 1` など）は DPU を使う。ストレージ（GB-月）はアイドルでもかかり、マルチリージョンではリージョンごと（複製された書き込みも元と同じ DPU がかかる）。接続は1時間で切れる。無料枠は毎月 100,000 DPU と 1GB。
- 根拠：https://aws.amazon.com/rds/aurora/dsql/pricing/

## 特別版の採点結果

2026-12-21 09:44（JST）に勘太さんが回答し、**5 問中 5 問正解（100%）**でした。Page は [AWS 特別版：RDB の使い分け（Aurora MySQL / Aurora DSQL）](https://cursor.com/canvas/store-b599d013-0b6d-46fd-8846-2769e83fbbe5/3e9f5f7a-065f-4c2d-8316-e7088339542a) です。

| 問 | 勘太さんの解答 | 正解 | 結果 | 書かれた理由 |
|---|---|---|---|---|
| Q1 | B | B | ⭕ 正解 | Auroraはフェイルオーバーが自動化できる。Dはライターは片方かな？ |
| Q2 | D | D | ⭕ 正解 | BCはダウンタイムあるから許容できないかも？完全にアクセスが無くなるわけではなさそうだからそこにダウンタイム重なったら障害だと思う。 |
| Q3 | A | A | ⭕ 正解 | （なし） |
| Q4 | C | C | ⭕ 正解 | （なし） |
| Q5 | A | A | ⭕ 正解 | （なし） |

- Q1：「Aurora はフェイルオーバーが自動化できる」「D はライターは片方かな？」は、どちらも合っています。Aurora Global Database は書き込みを受け付けるプライマリのリージョンが 1 つです。
- Q2：正解ですが、本来の決め手はダウンタイムではなく、AWS::DSQL::Cluster / aws_dsql_cluster（Aurora DSQL クラスター）が使われていない間は自動でスケールしてゼロになり、DPU の料金がかからないことです。B・C のインスタンスクラス変更で再起動が起きるかどうかは、変更の内容や設定によって変わります。
- Q4 と Q5 の見分け方：「書き込みは 1 か所、別リージョンは読み取りと災害対策」なら Aurora Global Database、「両方のリージョンから書き込みたい」なら Aurora DSQL のマルチリージョン構成です。

### Q2 の補足：夜間・休日にアクセスがない DB の決め手は費用（2026-12-21）
- プロビジョンドの aws_rds_cluster（Aurora クラスター）を一日中起動していれば、ダウンタイムは起きない。外す理由は、使っていない夜間・休日もインスタンスの時間単位の料金がかかること。
- aws_dsql_cluster（Aurora DSQL クラスター）は、使った処理量の DPU とストレージ（GB-月）で料金が決まり、アクセスがない間は DPU がゼロになる。
- DSQL を選ぶ前に確認する制約：1トランザクション 3,000 行・10 MiB・5 分まで／OCC のため同じ行の同時更新は後からコミットした側が SQLSTATE 40001 で失敗し、リトライが必須／DDL と DML を同じトランザクションに入れられない／PostgreSQL 互換のみ。
- 判断軸：既存 MySQL をほぼ変えずに移す → Aurora MySQL。負荷が一定 → プロビジョンド。増減が大きい → Aurora Serverless v2（最小 0 ACU で自動一時停止もできるが、再開を待つ時間がある）。読み取りだけ別リージョン・DR だけ → aws_rds_global_cluster（Aurora Global Database、書き込みは1リージョン）。複数リージョンで書き込む、または短いトランザクション中心のイベント駆動の新規開発で制約に収まる → Aurora DSQL。
- 実際の会社だと：SQS → EventBridge Pipes → Step Functions の注文受付のように1件ずつ短く書き込み、夜間は止まる処理は DSQL 向き。月末に数万行を一括更新する基幹系バッチは 3,000 行の制限に当たるので Aurora 向き。

### Aurora Serverless v2 の自動一時停止と DSQL の比較（2026-12-21）
- アイドル中の料金はどちらもほぼ同じで、インスタンス（または DPU）の料金がゼロ、ストレージ代だけになる。
- Serverless v2 は aws_rds_cluster の serverlessv2_scaling_configuration で min_capacity = 0 にすると、ユーザーの接続がない状態が seconds_until_auto_pause（300〜86,400 秒、既定 300 秒）続いたあと一時停止する。止まる条件は「クエリがない」ではなく「ユーザーの接続がひとつもない」。
- コネクションプールで接続を張りっぱなし、RDS Proxy あり、Global Database のプライマリ・セカンダリ、binlog・論理レプリケーション、Redshift への zero-ETL 連携のいずれかがあると、一時停止しない。
- 再開は最初の接続でおよそ15秒（24時間以上停止していると30秒以上）。接続のタイムアウトとリトライが必要。動作中は ACU の時間単位で課金。MySQL・PostgreSQL の両方が使え、DSQL のような行数の制限はない。
- DSQL は接続を張ったままでも、クエリがなければ DPU を消費せず、再開の待ち時間もない。そのかわり PostgreSQL 互換のみで、3,000 行などの制約と OCC のリトライがある。
- 実際の会社だと：dev・検証環境や社内ツールのように、朝の最初のアクセスが15秒待っても困らない用途は Serverless v2 の自動一時停止が手軽（既存の MySQL アプリもそのまま使える）。お客様向けで最初のリクエストも待たせられず、常時プールで接続するサービスで夜間の料金を落としたいなら DSQL。
- 根拠：https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html

### 深夜も少しだけ API が呼ばれる場合と、2AZ を前提にした比較（2026-12-21）
- Serverless v2 の一時停止は、接続がない状態が最短でも 300 秒続いたときだけ。深夜も数分おきに呼ばれる API では止まらず、止まった場合は次の最初の呼び出しが約15秒待たされる。お客様向けの API では一時停止は実質使えず、min_capacity を 0.5 ACU などにして、最小容量で一晩中動かし続ける（その分は時間単位で課金）。DSQL なら、呼ばれた分の DPU だけで済む。
- Aurora のストレージは、インスタンスの数に関係なく複数の AZ にコピーされる。計算を担当するインスタンスは1台なら1つの AZ だけで、ライター1台だけだと、障害時は復旧まで読み書きが止まる（公式では通常10分未満）。単一障害点をなくすには別の AZ にリーダーを追加し、promotion_tier を 0 か 1 にしてライターと同じ容量で動かす。そのかわり、ACU の料金はおよそ2倍になる。
- Aurora DSQL は、単一リージョンのクラスターでも最初から複数の AZ でアクティブ・アクティブに動き、フェイルオーバーの操作がない。可用性は 99.99% で、AZ を増やすための追加料金もない。Serverless v2 は1台構成で試算されがちなので、2AZ にそろえて比べる。
- 実際の会社だと：本番 API を2AZで、深夜も少しだけ呼ばれる場合、Serverless v2 はライターとリーダーの2台が最小 ACU で一晩中動く。DSQL は呼ばれた分の DPU とストレージ代だけ。制約に収まるなら、費用は DSQL が有利になりやすい。ただし、昼に高い負荷がずっと続くサービスでは、DPU の合計がインスタンス2台分を超えることもあるので、実際の負荷で試算する。
- 根拠：https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html 、https://docs.aws.amazon.com/aurora-dsql/latest/userguide/disaster-recovery-resiliency.html

### 2AZ・最小構成の月額試算：Serverless v2 と DSQL（インターフェース VPC エンドポイントあり）（2026-12-21）
東京リージョン（ap-northeast-1）のオンデマンド定価（Price List API、2026-12-18 公開版）。前提は、1か月 730 時間、ストレージ 1 GB、Aurora の I/O は月 1,000 万回、エンドポイントを通るデータは月 10 GB。DSQL の DPU は、公式の目安（無料枠の 100,000 DPU で TPC-C のトランザクション約 70 万件、読み取り 95%）から 1 リクエストあたり約 0.143 DPU と換算した。

**A）Aurora PostgreSQL Serverless v2（ライター＋別 AZ のリーダー、各 0.5 ACU、24 時間）**
| 項目 | 計算 | 月額 |
|---|---|---|
| ACU | 2 台 × 0.5 ACU × 730 時間 × $0.15 | $109.50 |
| ストレージ | 1 GB × $0.12 | $0.12 |
| I/O | 1,000 万回 × $0.24/100 万回 | $2.40 |
| 合計 | | 約 $112.02 |

I/O-Optimized にすると $0.20/ACU 時・$0.27/GB-月で約 $146.27 になる。VPC の中なのでエンドポイントは不要。

**B）Aurora DSQL（単一リージョン）＋ aws_vpc_endpoint（Interface、2 AZ）**
エンドポイントの固定費は 2 AZ × 730 時間 × $0.014 = $20.44、データ処理は $0.01/GB。DPU は $0.00001/DPU、ストレージは $0.40/GB-月。
| 月のリクエスト数 | DPU（換算） | 無料枠なし | 無料枠あり |
|---|---|---|---|
| 10 万 | 約 1.4 万 | $21.08 | $20.54 |
| 100 万 | 約 14.3 万 | $22.37 | $20.97 |
| 1,000 万 | 約 143 万 | $35.23 | $33.83 |
| 5,000 万 | 約 715 万 | $92.37 | $90.97 |

- 損益分岐点は月およそ 910 万 DPU（この換算で月約 6,400 万リクエスト）。それより少なければ DSQL、多ければ Serverless v2 が安い。
- 接続用エンドポイントのサービス名はクラスターごとの com.amazonaws.<region>.dsql-xxxx。管理操作用の com.amazonaws.<region>.dsql も 2 AZ に置くと、さらに $20.44 かかる（DB への接続には不要）。
- DSQL の PITR は東京で $0.12/GB-月（無料枠の対象外）。Aurora のバックアップは、クラスターサイズ分までは無料、超過分は $0.023/GB-月。
- 1 リクエストあたりの DPU はクエリで大きく変わるので、CloudWatch の DPU メトリクスで実測する。
- 実際の会社だと：dev に aws_dsql_cluster と aws_vpc_endpoint（Interface、2 サブネット）を Terraform で作り、本番に近いリクエストを流して1日の DPU を測る。それを 30 倍して、月 900 万 DPU を大きく下回るかを確認してから決める。
- 根拠：https://aws.amazon.com/rds/aurora/pricing/ 、https://aws.amazon.com/rds/aurora/dsql/pricing/ 、https://aws.amazon.com/privatelink/pricing/ 、https://docs.aws.amazon.com/aurora-dsql/latest/userguide/privatelink-managing-clusters.html

### DSQL は完全な PostgreSQL 互換？実務とマイグレーションの注意点（2026-12-22）

- 質問：DSQL は完全な PostgreSQL 互換ではないか。実務で使う上の注意点は何か。マイグレーションも気になる。
- 完全な互換ではない。接続のしくみ（ワイヤプロトコル）は PostgreSQL と同じなので、ドライバや多くの ORM はそのまま使える。ただし、データベースの中の動きには分散型ならではの違いがある。

**実務で効いてくる違い**
- **楽観的同時実行制御（OCC）**：ロックで待たせず、コミットの時点で競合を見つけて失敗させる（SQLSTATE `40001`）。アプリ側で、べき等にした上でのリトライが必要になる。同じ行を何度も更新する設計（在庫などのカウンタ、連番の採番テーブルなど）は競合しやすいので避ける。
- **トランザクションの制限**：1トランザクションで変更できるのは 3,000 行まで。DDL と DML は別のトランザクションに分ける。DDL は1つのトランザクションに1文だけ。分離レベルは Repeatable Read 固定。
- **使えないもの**：一時テーブル（代わりに CTE かサブクエリを使う）、`TRUNCATE`（`DELETE` か、`DROP` してから `CREATE` する）、テーブルスペース。
- **固定の設定**：データベースはクラスターごとに `postgres` の1つだけ（分けたいときはスキーマかクラスターで分ける）。照合順序は `C` のみ、システムのタイムゾーンは UTC、文字コードは UTF-8。
- **接続**：1時間でタイムアウトするので、コネクションプールは1時間より前に接続を作り直す設定にする。認証は IAM トークン。
- **インデックス**：`CREATE INDEX ASYNC` で作る。
- **よくある思い込み**：外部キー、トリガー、PL/pgSQL の関数とプロシージャ、シーケンスと identity 列は、今の公式ドキュメントではどれも使える。古いブログ記事では使えないと書かれていることがあるので注意する。

**マイグレーションで気をつけること**
1. **スキーマの見直し**：連番の主キーより、UUID かアプリ側で作る ID を選ぶ。手動のパーティション分割はやめて DSQL に任せる。
2. **マイグレーションツール**：Flyway や Rails のマイグレーションのように、1ファイルの DDL を複数まとめて1トランザクションで流すツールは失敗する。DDL を1トランザクションに1文ずつに分ける。
3. **データの流し込み**：`INSERT` を 3,000 行以下のまとまりに分けて流す。
4. **アプリの修正**：大量に更新するバッチを分け、すべての書き込みに `40001` のリトライを入れ、一時テーブルや `TRUNCATE` を使っている箇所を置き換える。

- 実際の会社だと：本番の PostgreSQL のスキーマを dev の DSQL クラスターに流して、エラーになった DDL をまず洗い出す。次にテストを流して、`40001` や 3,000 行の制限に当たる処理を見つける。これで「どれだけ直せば移れるか」を見積もる。大きなバッチや、ロックを前提にした処理が多いなら、Aurora PostgreSQL のままにする判断も妥当な選択肢になる。
- 根拠：https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-migration-guide.html

### DSQL はロックがないので、矛盾は制約で落とす設計が基本？（2026-12-22）

半分は正しいです。DSQL の OCC が競合として見るのは基本的に「同じ行への書き込み」だけで、ふつうの `SELECT` で読んだだけの行はチェックされません。分離レベルは Repeatable Read（スナップショット分離）なので、複数の行にまたがるルールは書き込みスキュー（write skew）ですり抜けます。

- 例：「当直は最低1人」というルールで、2つのトランザクションがどちらも「当直は2人」と読み、それぞれ別の人を外すと、書いた行が別々なので両方ともコミットされ、当直が0人になる。

守り方は3つです。

1. 1つの行の中で完結するルールは制約で落とす（主キー、UNIQUE、CHECK、外部キー）。
2. 読んだ結果を前提に書くときは `SELECT ... FOR UPDATE` を使う。DSQL ではロックせず、その行を「書き込んだ行」として扱い、先にほかのトランザクションがコミットしていれば、自分のコミットが `40001`（OC000）で失敗する。`FOR KEY SHARE` はキー列の変更と削除だけが競合の対象になる。
3. ルールを1つの行に集め、`UPDATE stock SET qty = qty - 1 WHERE id = ? AND qty >= 1` のような条件付き更新1文にする。更新された件数が0なら条件を満たしていない、と判断する。

そのうえで、すべての書き込みに「`40001` ならやり直す」処理を、べき等な形で入れます。

**実際の会社だと**：予約の重複は UNIQUE 制約で防ぎ、「1枠あたり最大10件まで」のような複数の行にまたがる上限は、枠ごとの件数を持つ1行を条件付き `UPDATE` で増やして守ります。

参考：[DSQL の同時実行制御（公式）](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)

## 出題履歴
<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

- [RDB の選択フロー：互換性 → 複数リージョンで書き込むか → DSQL の制限 → 負荷の変動 → I/O 料金](../diagrams/rdb-selection-flow.drawio.svg)
- [Aurora Global Database：書き込みは東京のプライマリだけ、大阪は読み取り専用](../diagrams/aurora-global-db-single-writer.drawio.svg)
- [Aurora DSQL のマルチリージョン：東京と大阪の両方で読み書き、ソウルはウィットネス](../diagrams/dsql-multiregion-active-active.drawio.svg)
- [Aurora DSQL の楽観的同時実行制御（OCC）：先にコミットしたほうが勝ち、負けたほうはリトライ](../diagrams/dsql-occ-conflict-retry.drawio.svg)
- [Aurora Standard の料金：インスタンス＋ストレージ＋I/O（回数ごと）](../diagrams/aurora-io-standard.drawio.svg)
- [Aurora I/O-Optimized の料金：I/O の料金なし、インスタンスとストレージの単価が高め](../diagrams/aurora-io-optimized.drawio.svg)
- [プロビジョンドの Aurora：使っていない時間も料金がかかる](../diagrams/aurora-provisioned-cost-by-time.drawio.svg)
- [Aurora DSQL：使った処理量（DPU）の分だけ料金がかかる](../diagrams/dsql-cost-by-time.drawio.svg)
- [Aurora Serverless v2：接続がない間は自動で一時停止し、インスタンス料金ゼロ](../diagrams/aurora-serverless-v2-cost-by-time.drawio.svg)

## 関連トピック
- [Aurora の高可用性](aurora-ha.md)
- [RDS Multi-AZ とリードレプリカ](rds-multi-az-read-replica.md)
