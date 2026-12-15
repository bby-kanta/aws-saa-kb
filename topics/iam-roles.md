---
slug: iam-roles
title: IAM ロールとインスタンスプロファイル
domain: IAM・アクセス管理
---

# IAM ロールとインスタンスプロファイル

## 仕組みの要点

- AWS::IAM::Role / aws_iam_role（IAM ロール）は、引き受けた人やサービスに一時的な認証情報を払い出す仕組みです。長期のアクセスキーを持たせずに済みます。
- AssumeRolePolicyDocument / assume_role_policy（信頼ポリシー）で「誰が引き受けられるか」、ロールに付けるアイデンティティベースポリシーで「引き受けた後に何ができるか」を決めます。
- EC2 には AWS::IAM::InstanceProfile / aws_iam_instance_profile（インスタンスプロファイル）経由でロールを渡します。インスタンス内のアプリはメタデータから一時認証情報を自動で取得します。
- Lambda には AWS::Lambda::Function の Role / aws_lambda_function の role（実行ロール）を指定します。

## よく混同する点・勘太さんの誤答傾向

- 信頼ポリシー（誰が引き受けるか）と、ロールを渡す権限 iam:PassRole（開発者側に必要）を取り違えやすいです（→ [iam:PassRole](iam-passrole.md) の誤答）。
- 2026-12-07：Set 28 Q5 で、「EC2 には元から IAM ロールが紐づく」と思い、sts:AssumeRole を選んだ（正解は iam:PassRole）。ロールは、起動する人がインスタンスプロファイル経由で渡します。詳しくは [iam:PassRole](iam-passrole.md) を参照してください。

## 実際の会社だと

社員は Okta で認証し、AWS アクセスポータルで権限セットを選んで入口アカウントの aws_iam_role（入口ロール。名前は `AWSReservedSSO_*`）に入ってから、dev / 本番アカウントのロールへスイッチロールします。アプリ用の EC2 はインスタンスプロファイルでロールを受け取り、アクセスキーはサーバーに置きません。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 1 Q1](../sets/2026-11-12-set1.md) | IAMロール | 期限切れ |
| 2026-11-12 | [Set 1 Q5](../sets/2026-11-12-set1.md) | EC2にロールを付与（インスタンスプロファイル） | 期限切れ |
| 2026-11-12 | [Set 2 Q1](../sets/2026-11-12-set2.md) | IAMロール | ⭕ |
| 2026-11-12 | [Set 2 Q2](../sets/2026-11-12-set2.md) | EC2にロールを付与（インスタンスプロファイル） | ⭕ |
| 2026-11-13 | [Set 5 Q5](../sets/2026-11-13-set5.md) | Lambda 実行ロール（サービスにロールを渡す・復習） | 期限切れ |
<!-- AUTO:history:end -->

## 図

- [フェデレーションと IAM Identity Center](identity-federation.md) に、Okta → アクセスポータル → 入口アカウントの `AWSReservedSSO_*` ロール → スイッチロールで dev / 本番へ、の図があります。
- EC2 にロールを渡して起動する流れは、[iam:PassRole](iam-passrole.md) の図（Set 28 Q5）にあります。

![Q5：EC2 にロールを渡して起動する（iam:PassRole）](../diagrams/q5-passrole.drawio.svg)

開発者が iam:PassRole で AppRole を渡し、EC2 がインスタンスプロファイル経由で AppRole を使います。信頼ポリシーの Principal は ec2.amazonaws.com です。

## 解説動画

インスタンスプロファイル（AmazonSSMManagedInstanceCore）と、人が使う側の権限を扱っています。

- [踏み台なしでEC2に入る｜Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/rrklHyVG0Fk)、非公開、23:52）

EC2 に最初からロールが付いているわけではなく、起動する人が iam:PassRole で渡し、起動後もそのロールを使い続けることを扱っています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [iam:PassRole（サービスにロールを渡す権限）](iam-passrole.md)：ロールを EC2 や Lambda に渡すときの権限
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：AssumeRole で別アカウントのロールを使う
- [フェデレーションと IAM Identity Center](identity-federation.md)：Okta などの IdP からロールで AWS に入る
- [IAM ユーザーとグループ](iam-users-groups.md)：長期の認証情報（ユーザー）と一時認証情報（ロール）の対比
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：AmazonSSMManagedInstanceCore を付けたインスタンスプロファイルで SSM に登録する
