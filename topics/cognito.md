---
slug: cognito
title: Amazon Cognito
domain: IAM・アクセス管理
---

# Amazon Cognito

## 仕組みの要点

- AWS::Cognito::UserPool / aws_cognito_user_pool（ユーザープール）は、アプリ利用者のサインアップ・サインインを担い、JWT（トークン）を発行します。
- AWS::Cognito::IdentityPool / aws_cognito_identity_pool（ID プール）は、トークンと引き換えに AWS の一時認証情報を払い出します。ブラウザやスマホから S3 に直接アクセスさせるときに使います。
- API Gateway の Cognito オーソライザーで、ユーザープールのトークンを検証できます。

## よく混同する点・勘太さんの誤答傾向

- ユーザープール（認証）と ID プール（AWS の一時認証情報）は役割が違います。社員向けは Identity Center です。

## 実際の会社だと

スマホアプリの会員ログインをユーザープールで作り、画像アップロードは ID プールの一時認証情報で S3 に直接送ります。サーバーを経由しないので負荷が下がります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-13 | [Set 5 Q1](../sets/2026-11-13-set5.md) | Cognito ユーザープール（サインアップ／サインイン） | 期限切れ |
| 2026-11-13 | [Set 5 Q2](../sets/2026-11-13-set5.md) | Cognito IDプール（一時認証情報で S3 へ直接アクセス） | 期限切れ |
| 2026-11-13 | [Set 5 Q3](../sets/2026-11-13-set5.md) | API Gateway の Cognito オーソライザー | 期限切れ |
| 2026-11-13 | [Set 5 Q4](../sets/2026-11-13-set5.md) | Cognito と IAM Identity Center の使い分け | 期限切れ |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：Cognito ユーザープール → ID プール → S3 直接アクセスの流れ図

## 関連トピック

- [フェデレーションと IAM Identity Center](identity-federation.md)：社員向け（Identity Center）と利用者向け（Cognito）の使い分け
