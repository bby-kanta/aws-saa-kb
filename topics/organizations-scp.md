---
slug: organizations-scp
title: Organizations と SCP
domain: IAM・アクセス管理
---

# Organizations と SCP

## 仕組みの要点

- AWS::Organizations::Policy / aws_organizations_policy（SCP、サービスコントロールポリシー）は、OU（組織単位）やアカウントに付けて、使える権限の上限を決めます。SCP 自体は権限を与えません。
- SCP は上位の OU から下位へ継承されます。管理アカウントには効きません。
- 実際に使える権限は、SCP と IAM ポリシーの両方で許可された部分だけです。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-12 は「SCP が分からなかった」として未回答でした。その後のレッスンで学習済みです。

## 実際の会社だと

本番 OU に「東京・大阪以外のリージョンは使用禁止」「CloudTrail の停止禁止」の SCP を付けます。dev OU はゆるめにして、検証の自由度を残します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 2 Q5](../sets/2026-11-12-set2.md) | Organizations と SCP | ❌（未回答→C） |
| 2026-11-14 | [Set 7 Q2](../sets/2026-11-14-set7.md) | Organizations と SCP | ⭕ |
| 2026-11-18 | [Set 12 Q6](../sets/2026-11-18-set12.md) | Organizations と SCP | 期限切れ |
| 2026-11-18 | [Set 13 Q6](../sets/2026-11-18-set13.md) | Organizations と SCP | 期限切れ |
<!-- AUTO:history:end -->

## 図

AWS::Organizations::Policy / aws_organizations_policy（SCP、サービスコントロールポリシー）は OU（組織単位）やアカウントに付ける許可の上限で、それ自体は権限を与えません。Principal（呼び出し元）も書けません。下図の左から 2 番目が、評価の中での SCP の位置です。管理アカウントには効きません。OU 階層と継承だけの図は、まだありません。

![SCP・アイデンティティポリシー・リソースベースポリシーの評価](../diagrams/iam-policy-evaluation-scp-identity-resource.drawio.svg)

## 関連トピック

- [ポリシーの評価と条件キー](iam-policy-evaluation.md)：SCP も評価の上限として効く
- [権限境界（Permissions Boundary）](permissions-boundary.md)：どちらも権限の上限で、権限を与えない
