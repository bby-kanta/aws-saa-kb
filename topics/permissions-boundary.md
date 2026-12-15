---
slug: permissions-boundary
title: 権限境界（Permissions Boundary）
domain: IAM・アクセス管理
---

# 権限境界（Permissions Boundary）

## 仕組みの要点

- PermissionsBoundary / permissions_boundary（権限境界）は、ユーザーやロールが持てる権限の上限を決めます。それ自体は権限を与えません。
- 実際に使える権限は、アイデンティティベースポリシーと権限境界の重なった部分（交わり）だけです。

## よく混同する点・勘太さんの誤答傾向

- 権限境界は上限なので、悪用対策（外部 ID など）や付与の代わりにはなりません（[クロスアカウントアクセス](cross-account-access.md) の誤答で権限境界を選んだことがあります）。

## 実際の会社だと

開発チームに IAM ロールの作成を任せるとき、作成するロールには必ず決められた権限境界を付ける、という条件を付けます。こうすると、開発者が自分より強いロールを作れません。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 3 Q2](../sets/2026-11-12-set3.md) | 権限境界（Permissions Boundary） | ⭕ |
| 2026-11-12 | [Set 3 Q3](../sets/2026-11-12-set3.md) | 権限境界の評価（交わり） | 期限切れ |
| 2026-11-12 | [Set 4 Q4](../sets/2026-11-12-set4.md) | 権限境界の評価（交わり） | 期限切れ |
| 2026-11-14 | [Set 7 Q1](../sets/2026-11-14-set7.md) | 権限境界の評価（交わり） | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 解説動画

Q4 の選択肢です。権限境界はロールができることの上限を決めるもので、「誰の依頼か」は確認できない、というつまずきを扱っています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [ポリシーの評価と条件キー](iam-policy-evaluation.md)：権限境界も評価に入り、交わりだけが有効
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：外部 ID の代わりにはならない（誤答で混同）
- [Organizations と SCP](organizations-scp.md)：どちらも権限の上限で、権限を与えない
- [iam:PassRole（サービスにロールを渡す権限）](iam-passrole.md)：PassRole と権限境界で権限の昇格を防ぐ
