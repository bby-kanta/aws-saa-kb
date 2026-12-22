---
slug: s3-bucket-policy
title: S3 バケットポリシーと経路の制限
domain: ネットワークセキュリティ
---

# S3 バケットポリシーと経路の制限

## 仕組みの要点

- aws_s3_bucket_policy（バケットポリシー）はリソースベースポリシーで、Principal（呼び出し元）を指定します。別アカウントからのアクセスは、呼び出し側の IAM ポリシーとバケットポリシーの両方で許可が必要です。
- aws:SourceVpce（エンドポイント ID）・aws:SourceVpc（VPC ID）の条件キーで、通信の経路を限定できます。「このエンドポイント以外は Deny」と書くと、IAM の許可があっても他の経路からは読めません。
- VPC エンドポイント経由のリクエストの送信元はプライベート IP なので、aws:SourceIp（グローバル IP の条件）には一致しません。
- 公式ドキュメントでは、VPC エンドポイントを通るリクエストには aws:SourceIp ではなく aws:VpcSourceIp を使うよう案内されています。経路そのものを限定するときは aws:SourceVpce / aws:SourceVpc を使います。
- バケット名での許可・拒否は、バケットポリシーやエンドポイントポリシー、IAM など L7（S3 API）の層で行います。セキュリティグループやネットワーク ACL ではバケットを区別できません。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-03 の Set 25 Q4 で、ゲートウェイ型エンドポイント経由の AccessDenied を aws_network_acl（ネットワーク ACL）の拒否（D）と考えました（正解は C）。エンドポイント経由のリクエストの送信元はプライベート IP なので、グローバル IP を指定した aws:SourceIp（送信元 IP の条件キー）には一致しません。経路を許可するには aws:SourceVpc（VPC ID）や aws:SourceVpce（エンドポイント ID）を使います。ネットワーク ACL で拒否されるとタイムアウトになり、AccessDenied は aws_s3_bucket_policy（バケットポリシー）など S3 側のポリシーで拒否されたときに返ります。
- 2026-12-05 の Set 26 Q5 は同じ問題の復習で、「分からない（未選択）」として 2 回連続の誤答になりました。前回の D（ネットワーク ACL）との見分け（AccessDenied かタイムアウトか、aws:SourceIp ではなく aws:SourceVpce / aws:SourceVpc）を、もう一度押さえる必要があります。

## 実際の会社だと

機密データのバケットには aws:SourceVpce の Deny を付け、Okta からスイッチロールした管理者でも、決まったエンドポイントを通らない限り読めないようにします。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 3 Q4](../sets/2026-11-12-set3.md) | クロスアカウントのリソースアクセス（IAMポリシー＋バケットポリシー） | 期限切れ |
| 2026-11-14 | [Set 7 Q4](../sets/2026-11-14-set7.md) | クロスアカウントのリソースアクセス（IAMポリシー＋バケットポリシー） | ⭕ |
| 2026-12-01 | [Set 25 Q2](../sets/2026-12-01-set25.md) | S3 バケットポリシーの aws:SourceVpce 条件 | ⭕ |
| 2026-12-01 | [Set 25 Q4](../sets/2026-12-01-set25.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | ❌（D→C） |
| 2026-12-03 | [Set 26 Q5](../sets/2026-12-03-set26.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | ❌（未回答→C） |
| 2026-12-07 | [Set 29 Q1](../sets/2026-12-07-set29.md) | CloudFront 経由だけで S3 を読ませる（オリジンアクセスコントロールとバケットポリシー） | ⭕ |
| 2026-12-07 | [Set 29 Q5](../sets/2026-12-07-set29.md) | SSE-KMS で暗号化したバケットを CloudFront から読む（OAI から OAC への移行と KMS キーポリシー） | ❌（A→B） |
| 2026-12-08 | [Set 30 Q3](../sets/2026-12-08-set30.md) | S3 の中の個人情報の洗い出し（Macie） | ❌（未回答→D） |
| 2026-12-22 | [Set 34 Q6](../sets/2026-12-22-set34.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | 未回答 |
<!-- AUTO:history:end -->

## 図

バケット名や経路の条件は、バケットポリシーやエンドポイントポリシーなど L7 の層で判定します。セキュリティグループやネットワーク ACL で拒否された場合はタイムアウトになり、AccessDenied はポリシー側の拒否です。

![S3 ゲートウェイ型エンドポイントと L3/L4・L7 の判定](../diagrams/s3-gateway-endpoint-l3-l4-vs-policy.drawio.svg)

aws_s3_bucket_policy（バケットポリシー）はリソースベースポリシーの代表例で、Principal（呼び出し元）を書きます。別アカウントから読む場合は、下図の最終判定のとおり、呼び出し側の IAM ポリシーとバケットポリシーの両方の Allow（許可）が必要です。同じアカウントでは、いずれか一方の Allow でも足ります（明示的な Deny や SCP で禁止されていない場合）。

![SCP・アイデンティティポリシー・リソースベースポリシーの評価](../diagrams/iam-policy-evaluation-scp-identity-resource.drawio.svg)


## 解説動画

Q1。OAC 用のバケットポリシー（Principal は cloudfront.amazonaws.com、AWS:SourceArn で自分のディストリビューションに限定）と、Referer・IP の列挙・VPC エンドポイントでは「CloudFront 経由だけ」にならない理由を扱っています。

- [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](../videos/video03-cloudfront/README.md)（[YouTube](https://youtu.be/NfkFAN2YpBQ)、公開、32:22）

## 関連トピック

- [ポリシーの評価と条件キー](iam-policy-evaluation.md)：リソースベースポリシーの代表例（Principal 要素）
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：別アカウントからの S3 アクセスは両側の許可が必要
- [IAM の監査ツール](iam-audit-tools.md)：Access Analyzer で外部公開されたバケットを検出
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：aws:SourceVpce でバケット側から経路を限定
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：ネットワーク ACL で拒否されるとタイムアウトになり、AccessDenied は返らない
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](cloudfront-origin-protection.md)：OAC 用のバケットポリシー（cloudfront.amazonaws.com と AWS:SourceArn）
- [セキュリティ検出・一元管理サービス（GuardDuty・Inspector・Macie・Security Hub・Detective・Firewall Manager）](security-detection-services.md)：バケットポリシーは誰が読めるか、Macie は中に何が入っているか
- [S3 の暗号化（SSE-S3 と SSE-KMS）](s3-encryption.md)：SSE-KMS では S3 の権限に加えて鍵の権限（kms:Decrypt）も必要
