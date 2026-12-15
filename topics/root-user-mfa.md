---
slug: root-user-mfa
title: ルートユーザーの保護と MFA
domain: IAM・アクセス管理
---

# ルートユーザーの保護と MFA

## 仕組みの要点

- ルートユーザーは全権限を持ち、IAM ポリシーでは制限できません。MFA（多要素認証）を設定し、アクセスキーは作らず、日常作業には使いません。
- IAM のポリシーでは条件キー aws:MultiFactorAuthPresent を使い、MFA で認証したセッションだけに重要な操作を許可できます。

## よく混同する点・勘太さんの誤答傾向

- MFA の強制は「ログイン設定」ではなく、ポリシーの Condition（条件）で書く点を押さえます。

## 実際の会社だと

ルートユーザーの MFA デバイスは情報システム部門の金庫で保管し、使うのは請求やアカウント閉鎖などルートでしかできない作業のときだけです。本番の削除系操作は aws:MultiFactorAuthPresent の条件付きでしか許可しない、という運用もあります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 1 Q4](../sets/2026-11-12-set1.md) | ルートユーザーの保護 | 期限切れ |
| 2026-11-12 | [Set 4 Q1](../sets/2026-11-12-set4.md) | MFA（多要素認証） | 期限切れ |
| 2026-11-16 | [Set 8 Q3](../sets/2026-11-16-set8.md) | 条件キー aws:MultiFactorAuthPresent（MFA必須） | ⭕ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 解説動画

Q3。aws:MultiFactorAuthPresent と BoolIfExists、長期のアクセスキーやフェデレーションではこのキーが入らない点を扱っています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [IAM ユーザーとグループ](iam-users-groups.md)：ユーザーの保護（MFA）
- [ポリシーの評価と条件キー](iam-policy-evaluation.md)：条件キー aws:MultiFactorAuthPresent
