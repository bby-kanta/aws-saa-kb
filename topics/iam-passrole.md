---
slug: iam-passrole
title: iam:PassRole（サービスにロールを渡す権限）
domain: IAM・アクセス管理
---

# iam:PassRole（サービスにロールを渡す権限）

## 仕組みの要点

- EC2 や Lambda にロールを渡して起動するとき、操作する人には iam:PassRole（ロールを渡す権限）が必要です。Resource には渡すロールの ARN を書きます。
- ロールの信頼ポリシーには、ロールを引き受けるサービス（ec2.amazonaws.com など）を書きます。開発者を書く場所ではありません。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-16 に「信頼ポリシーに開発者を追加する」と答えました。信頼ポリシー（誰が引き受けるか）と PassRole（誰が渡せるか）を混同しています。

## 実際の会社だと

dev アカウントでは、開発者のロールに「app- で始まるロールだけ PassRole 可」と書き、管理者用ロールを EC2 に付けて権限を広げることを防ぎます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-16 | [Set 8 Q2](../sets/2026-11-16-set8.md) | iam:PassRole（サービスにロールを渡す権限） | ❌（A→B） |
| 2026-11-17 | [Set 10 Q5](../sets/2026-11-17-set10.md) | iam:PassRole（サービスにロールを渡す権限） | ⭕ |
| 2026-12-06 | [Set 28 Q5](../sets/2026-12-06-set28.md) | iam:PassRole（サービスにロールを渡す権限） | ❌（C→B） |
<!-- AUTO:history:end -->

## 図
![Q5：EC2 にロールを渡して起動する（iam:PassRole）](../diagrams/q5-passrole.drawio.svg)

Set 28 Q5（正解 B）：開発者に ec2:RunInstances と、AppRole の ARN だけに限定した iam:PassRole を付けます。EC2 は、インスタンスプロファイルを通じて AppRole を使います。

## 関連トピック

- [IAM ロールとインスタンスプロファイル](iam-roles.md)：ロールを EC2 や Lambda に渡すときの権限
- [権限境界（Permissions Boundary）](permissions-boundary.md)：PassRole と権限境界で権限の昇格を防ぐ
