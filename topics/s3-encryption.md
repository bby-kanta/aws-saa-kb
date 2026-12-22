---
slug: s3-encryption
title: S3 の暗号化（SSE-S3 と SSE-KMS）
domain: データ保護・暗号化
---

# S3 の暗号化（SSE-S3 と SSE-KMS）

## 仕組みの要点

- 2023 年 1 月以降、S3 は何も設定しなくても、すべての新しいオブジェクトを既定で SSE-S3（S3 が管理する鍵）で暗号化します。
- SSE-KMS は、aws_kms_key（カスタマー管理キー）を使って暗号化します。Terraform では aws_s3_bucket の server_side_encryption_configuration に sse_algorithm = "aws:kms" と kms_master_key_id = aws_kms_key の ARN を書きます。
- SSE-KMS のオブジェクトを読む（GetObject）ときは、S3 がデータキーの復号を KMS に依頼します（kms:Decrypt）。そのため、S3 の権限と鍵の権限の両方が必要です。

## SSE-KMS で何が良くなるか

### SSE-S3 との比較

| 観点 | SSE-S3 | SSE-KMS（カスタマー管理キー） |
|---|---|---|
| 鍵を管理するのは | S3 | 利用者（aws_kms_key） |
| 読むのに必要な権限 | s3:GetObject | s3:GetObject と kms:Decrypt の両方 |
| 鍵を使った記録 | 残らない | aws_cloudtrail に Decrypt の記録（誰が・いつ・どの鍵） |
| 鍵のローテーション | S3 が行う | enable_key_rotation = true で自動ローテーション |
| 鍵を止めて読めなくする | できない | キーを無効にすると、データを消さずに読めなくできる |
| 別アカウントからの利用 | 制御できない | キーポリシーでクロスアカウントの利用を制御 |
| KMS のリクエスト料金 | かからない | かかる（bucket_key_enabled = true で減らせる） |

### 良くなる点（4 つ）

1. **権限の層が 1 つ増える**：s3:GetObject があっても、aws_kms_key のキーポリシーで kms:Decrypt を許可されていなければ AccessDenied になります。S3 の権限を広く付けてしまった場合でも、鍵の権限で絞れます。
2. **鍵を使った記録が残る**：Decrypt のたびに、誰が・いつ・どの鍵を使ったかが aws_cloudtrail に記録されます。
3. **鍵を自分で管理できる**：enable_key_rotation = true で自動ローテーションします。キーを無効にすると、データを消さずに読めなくできます（再度有効にすると読めます）。
4. **クロスアカウントの利用を鍵で制御できる**：キーポリシーで、別のアカウントの IAM ユーザー / ロールに鍵の利用を許可するかを決められます。

### 注意点（悪い点）

- **コスト**：KMS のリクエストは課金されます。S3 への読み書きのたびに KMS を呼ぶと増えます。
- **上限**：KMS には 1 秒あたりのリクエスト数の上限（クォータ）があり、大量のアクセスでスロットリングされることがあります。
- **S3 バケットキー**：aws_s3_bucket の bucket_key_enabled = true（S3 バケットキー）にすると、S3 がバケット単位のキーを使い回すので、KMS への呼び出しを大幅に減らせます。コストと上限の対策になります。
- **OAI は非対応**：古い aws_cloudfront_origin_access_identity（OAI）では、SSE-KMS（カスタマー管理キー）のバケットを読めません。aws_cloudfront_origin_access_control（OAC）を使い、キーポリシーにも cloudfront.amazonaws.com と AWS:SourceArn で kms:Decrypt を許可します。

## よく混同する点・勘太さんの誤答傾向

- 「暗号化されているか」ではなく、「鍵を誰が管理し、鍵の権限で絞れるか」が SSE-KMS を選ぶ理由です。SSE-S3 でも保存データは暗号化されています。

## 実際の会社だと

個人情報（PII）や決済情報を置くバケットは SSE-KMS にし、セキュリティ用アカウントで管理する aws_kms_key を使います。鍵の利用は CloudTrail で追い、退職や事故のときはキーを無効にして読めなくします。アクセスログや静的ファイル（画像・CSS など）のバケットは、鍵の権限で絞る必要がないので SSE-S3 のままにします。設定は Terraform で管理します。

## 出題履歴
<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

![SSE-KMS：読むには S3 の権限と鍵の権限の両方が必要](../diagrams/sse-kms-two-permission-layers.drawio.svg)

呼び出し元 A（s3:GetObject と kms:Decrypt の両方あり）は、チェック①（バケットポリシーまたは IAM ポリシーの s3:GetObject）とチェック②（aws_kms_key のキーポリシーの kms:Decrypt）を通って 200 になります。呼び出し元 B（s3:GetObject だけ）は、チェック①は通りますが、S3 がデータキーの復号を KMS に依頼したところで拒否され、AccessDenied になります。2023 年 1 月以降、S3 は設定なしでも既定で SSE-S3 で暗号化するので、SSE-KMS にする意味は鍵の権限という 2 つ目の確認を足せることです。

![SSE-KMS：鍵の利用記録と鍵の管理](../diagrams/sse-kms-audit-and-key-control.drawio.svg)

S3 が復号のたびに aws_kms_key へ kms:Decrypt を呼び、その記録が aws_cloudtrail に残ります（誰が・いつ・どの鍵）。aws_kms_key では、enable_key_rotation = true の自動ローテーション、キーの無効化（データを消さずに読めなくする）、キーポリシーによるクロスアカウントの利用の制御ができます。KMS のリクエストは課金され上限があるので、bucket_key_enabled = true（S3 バケットキー）で KMS への呼び出しを減らします。


## 解説動画

Q5。OAI では SSE-KMS のバケットを読めない理由、OAC に切り替えてバケットポリシーとキーポリシーの両方で CloudFront を許可すること、SSE-KMS で何が良くなるか（鍵の利用記録と鍵の管理）を扱っています。

- [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](../videos/video03-cloudfront/README.md)（[YouTube](https://youtu.be/NfkFAN2YpBQ)、公開、32:22）

## 関連トピック

- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：チェック①の S3 側の権限
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](cloudfront-origin-protection.md)：OAI は SSE-KMS 非対応、OAC ならキーポリシーで kms:Decrypt を許可できる
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：KMS の Decrypt の記録（誰が・いつ・どの鍵）
- [AWS KMS（キー・キーポリシー・エンベロープ暗号化）](kms.md)：KMS キーの種類・キーポリシー・ローテーション
