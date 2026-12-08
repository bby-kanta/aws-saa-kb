---
slug: aws-backup
title: AWS Backup
domain: 高可用性・災害対策
---

# AWS Backup

## 仕組みの要点

- aws_backup_plan（バックアッププラン）でスケジュールと保持期間を決め、copy_action（コピールール）で別リージョンにもコピーします。
- aws_backup_selection（リソースの割り当て）でタグを指定すると、EBS・RDS・EFS などをまとめて対象にできます。

## バックアップの全体像（2026-12-08 追加）

「バックアップが難しい。一通りまとめて欲しい」への回答です。

### 1. Data Lifecycle Manager と AWS Backup の対象範囲

- Data Lifecycle Manager（aws_dlm_lifecycle_policy）は、EBS のスナップショットと AMI 専用です。RDS と EFS は対象外です。
- AWS Backup は、EBS、EC2、RDS、Aurora、EFS、DynamoDB、FSx、S3 などをまとめて扱えます。
- 問題文に「複数のサービスをまとめて」「1か所で管理」とあれば AWS Backup、「EBS だけ」なら DLM でも足ります。

### 2. AWS Backup の部品（Terraform のリソース名）

| リソース | 役割 |
|---|---|
| aws_backup_vault（バックアップボルト） | バックアップの保存先。リージョンごとに作る |
| aws_backup_plan（バックアッププラン） | `rule` にスケジュール（cron）、保持期間（`lifecycle`）、コピー先（`copy_action`）を書く |
| aws_backup_selection（リソースの割り当て） | 対象リソースをタグ（例：`backup=daily`）か ARN で指定する。`iam_role_arn` に AWS Backup が使うロールを渡す（iam:PassRole が必要） |
| aws_backup_vault_lock_configuration（Vault Lock） | ボルトのバックアップを、保持期間のあいだ削除できなくする |

- copy_action は別リージョン（例：東京 → 大阪）にも、別アカウントのボルトにもコピーできます。
- Vault Lock は、コンプライアンスモードだと設定後の猶予期間（最短 3 日）が過ぎると、管理者でも削除や設定変更ができません。ランサムウェアや誤削除への対策です。

### 3. 各サービス自身のバックアップ（AWS Backup を使わない場合）

| サービス | 仕組み |
|---|---|
| RDS | 自動バックアップは最大 35 日で、ポイントインタイムリカバリ（PITR、任意の時刻に戻す）ができる。手動スナップショットは削除するまで残る。**戻すときは常に新しい DB インスタンスができる**（既存のインスタンスは上書きされない） |
| Aurora | 上に加えてバックトラック（同じクラスターのまま過去に巻き戻す。新しいクラスターは作らない） |
| DynamoDB | PITR（最大 35 日）とオンデマンドバックアップ |
| S3 | バックアップというより、バージョニング（上書き・削除前の版を残す）とレプリケーション（別バケットに複製）で守る |
| EBS | スナップショットは S3 に増分で保存される（2 回目以降は変更分だけ）。別リージョンへのコピーもできる |

### 4. 試験のキーワード対応

| 問題文の言葉 | 答え |
|---|---|
| 複数サービスをまとめて・1 か所で管理 | AWS Backup（DLM ではない） |
| 別リージョンにもコピー | `copy_action`（AWS Backup）、またはスナップショットのリージョン間コピー |
| 誤って削除されても・ランサムウェア | Vault Lock、または S3 オブジェクトロック |
| 数秒前の状態に戻したい | PITR、または Aurora バックトラック |
| 既存の DB インスタンスに戻す | できない。RDS の復元は新しいインスタンスになる |
| どれだけ前のデータまで戻せるか／どれだけ早く復旧できるか | RPO／RTO（DR 戦略の話） |

### 5. DR 戦略と RPO／RTO

- RPO（Recovery Point Objective）は、どれだけ前のデータまで戻せるかです。RTO（Recovery Time Objective）は、どれだけ早く復旧できるかです。
- 費用の安い順に、バックアップ＆リストア（RPO／RTO は数時間）、パイロットライト（数十分。DB だけ常時複製）、ウォームスタンバイ（数分。縮小版を常時稼働）、マルチサイト アクティブ／アクティブ（ほぼゼロ）です。詳しくは [DR 戦略と RTO・RPO](dr-strategies.md) を参照してください。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-21 に「各サービスの自動バックアップを個別に設定」を選びました。保持期間やコピー先を1か所で管理する要件は AWS Backup です。
- 2026-12-07（Set 29 Q8）に Data Lifecycle Manager（aws_dlm_lifecycle_policy）を選びました。DLM は EBS のスナップショットと AMI 専用で、RDS や EFS は対象外です。「複数のサービスをまとめて・1か所で管理」とあれば AWS Backup です。AWS Backup は 2 回（Set 15、Set 29）間違えています。

## 実際の会社だと

backup=daily のタグを付けたリソースを自動で対象にし、大阪リージョンにもコピーします。監査対応のため、保持期間は Backup Vault Lock で消せないようにします。

情報システム部門が AWS Organizations のバックアップポリシー（aws_organizations_policy、type = BACKUP_POLICY）で、全アカウントに共通のバックアッププランを配ります。各チームはリソースに `backup=daily` のタグを付けるだけで、プランや保管先は作りません。Terraform では、チームのコードにタグを足す差分だけが入ります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-18 | [Set 12 Q1](../sets/2026-11-18-set12.md) | DR 戦略：バックアップと復元（AWS Backup のリージョン間コピー） | 期限切れ |
| 2026-11-19 | [Set 15 Q5](../sets/2026-11-19-set15.md) | AWS Backup | ❌（D→C） |
| 2026-12-07 | [Set 29 Q8](../sets/2026-12-07-set29.md) | AWS Backup | ❌（B→C） |
<!-- AUTO:history:end -->

## 図

![AWS Backup の部品](../diagrams/aws-backup-components.drawio.svg)

プラン（いつ・何日残す・どこへコピー）、割り当て（何を）、ボルト（どこに）は別々のリソースです。東京のボルトにバックアップを保存し、copy_action で大阪のボルトにコピーします。Vault Lock はボルトに設定します。

![Data Lifecycle Manager と AWS Backup の対象範囲](../diagrams/dlm-vs-aws-backup-scope.drawio.svg)

DLM は EBS のスナップショットと AMI だけです。RDS と EFS は対象外です。複数サービスをまとめるなら AWS Backup です。

![DR 戦略と RPO / RTO](../diagrams/dr-strategies-rpo-rto.drawio.svg)

費用が高いほど RPO／RTO は短くなります（数時間 → ほぼゼロ）。

## 関連トピック

- [DR 戦略と RTO・RPO](dr-strategies.md)：バックアップと復元の戦略
