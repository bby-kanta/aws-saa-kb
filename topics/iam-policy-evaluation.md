---
slug: iam-policy-evaluation
title: ポリシーの評価と条件キー
domain: IAM・アクセス管理
---

# ポリシーの評価と条件キー

## 仕組みの要点

- 評価の順は、明示的な Deny（拒否）＞ Allow（許可）＞ 何も書かれていない場合の暗黙の拒否です。
- aws_s3_bucket_policy（バケットポリシー）のようなリソースベースポリシーには、Principal（呼び出し元）の要素があります。アイデンティティベースポリシーは付けた相手が呼び出し元なので Principal を書きません。
- aws:PrincipalOrgID（組織 ID の条件キー）で、自社の AWS Organizations 内からの呼び出しだけに絞れます。
- 同じアカウントでは、アイデンティティベースポリシーまたはリソースベースポリシーのいずれかで Allow（許可）があれば足ります（明示的な Deny（拒否）がなく、SCP や権限境界でも禁止されていない場合）。別アカウントでは、呼び出し側のアイデンティティポリシーと、リソース側のリソースベースポリシーの両方の Allow が必要です。
- ABAC（タグによるアクセス制御）は aws:PrincipalTag と aws:ResourceTag を Condition で比べて権限を決めます。

## よく混同する点・勘太さんの誤答傾向

- リソースベースポリシーにだけある要素を Action と答えたことがあり、2回目は「分からない」でした。Principal と Action の役割の区別が曖昧なまま残っています（混同2回で苦手確定）。

## 実際の会社だと

S3 バケットポリシーに aws:PrincipalOrgID を書いて、グループ会社の全アカウントからだけ読めるようにする設定がよく使われます。明示的な Deny で「決まった経路以外は拒否」を書くのも定番です。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 1 Q3](../sets/2026-11-12-set1.md) | ポリシー評価（明示的Deny優先） | 期限切れ |
| 2026-11-12 | [Set 3 Q1](../sets/2026-11-12-set3.md) | リソースベースポリシー（Principal要素） | ❌（B→C） |
| 2026-11-12 | [Set 3 Q5](../sets/2026-11-12-set3.md) | 条件キー aws:PrincipalOrgID | 期限切れ |
| 2026-11-13 | [Set 6 Q5](../sets/2026-11-13-set6.md) | リソースベースポリシー（Principal要素） | 期限切れ |
| 2026-11-14 | [Set 7 Q3](../sets/2026-11-14-set7.md) | リソースベースポリシー（Principal要素） | ❌（?→C） |
| 2026-11-14 | [Set 7 Q5](../sets/2026-11-14-set7.md) | 条件キー aws:PrincipalOrgID | ⭕ |
| 2026-11-16 | [Set 8 Q1](../sets/2026-11-16-set8.md) | リソースベースポリシー（Principal要素） | ⭕ |
| 2026-11-16 | [Set 8 Q5](../sets/2026-11-16-set8.md) | ABAC（タグで権限を制御） | ⭕ |
<!-- AUTO:history:end -->

## 図

評価の流れと、3種類のポリシーの違いです。明示的な Deny（拒否）がどのポリシーにあっても最優先です。同じアカウントでは、アイデンティティベースまたはリソースベースのいずれかで Allow（許可）があれば足ります。別アカウントでは、呼び出し側のアイデンティティポリシーと、リソース側のリソースベースポリシーの両方の Allow が必要です。権限境界（permissions_boundary）やセッションポリシーがある場合は、それらでも許可されている必要があります。

![SCP・アイデンティティポリシー・リソースベースポリシーの評価](../diagrams/iam-policy-evaluation-scp-identity-resource.drawio.svg)

## 解説動画

Q4。タグ条件で入れる範囲を絞ることと、SCP がアカウント・OU 単位で効くことを扱っています。

- [踏み台なしでEC2に入る｜Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/rrklHyVG0Fk)、非公開、23:52）

Q1。Principal はリソースベースポリシーにだけ書くことと、条件キー（iam:PassedToService、aws:MultiFactorAuthPresent など）を扱っています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [権限境界（Permissions Boundary）](permissions-boundary.md)：権限境界も評価に入り、交わりだけが有効
- [Organizations と SCP](organizations-scp.md)：SCP も評価の上限として効く
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：リソースベースポリシーの代表例（Principal 要素）
- [ルートユーザーの保護と MFA](root-user-mfa.md)：条件キー aws:MultiFactorAuthPresent
- [EventBridge Pipes](eventbridge-pipes.md)：別アカウントの SQS へ送るときも、アイデンティティとキューポリシーの両方の Allow が必要
