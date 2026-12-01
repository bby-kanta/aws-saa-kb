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

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）に入ってから、dev / 本番アカウントのロールへスイッチロールします。アプリ用の EC2 はインスタンスプロファイルでロールを受け取り、アクセスキーはサーバーに置きません。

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

- まだありません。
- 作るなら：Okta → 入口ロール → dev / 本番ロールへのスイッチロールと、EC2 インスタンスプロファイルの関係図

## 関連トピック

- [iam:PassRole（サービスにロールを渡す権限）](iam-passrole.md)：ロールを EC2 や Lambda に渡すときの権限
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：AssumeRole で別アカウントのロールを使う
- [フェデレーションと IAM Identity Center](identity-federation.md)：Okta などの IdP からロールで AWS に入る
- [IAM ユーザーとグループ](iam-users-groups.md)：長期の認証情報（ユーザー）と一時認証情報（ロール）の対比
