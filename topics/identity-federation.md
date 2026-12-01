---
slug: identity-federation
title: フェデレーションと IAM Identity Center
domain: IAM・アクセス管理
---

# フェデレーションと IAM Identity Center

## 仕組みの要点

- SAML 2.0 などで外部の IdP（ID 管理サービス）とつなぎ、社員は AWS に IAM ユーザーを作らずに一時認証情報で入ります。
- AWS IAM Identity Center は、複数アカウントへのアクセスを aws_ssoadmin_permission_set（権限セット）で一元管理します。ID ソースには Okta などの外部 IdP や AD を使えます。
- 社員向けは Identity Center、アプリの利用者（顧客）向けは Amazon Cognito と使い分けます。

## よく混同する点・勘太さんの誤答傾向

- まだ誤答はありません。誤答や混同が出たら、日付と選んだ選択肢を書き足します。

## 実際の会社だと

Okta を IdP にして Identity Center と連携し、部署ごとに dev / 本番アカウントの権限セットを割り当てます。退職者は Okta で無効化すれば、AWS にも入れなくなります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 2 Q3](../sets/2026-11-12-set2.md) | フェデレーション（SAML/IAM Identity Center） | ⭕ |
| 2026-11-13 | [Set 5 Q4](../sets/2026-11-13-set5.md) | Cognito と IAM Identity Center の使い分け | 期限切れ |
| 2026-11-13 | [Set 6 Q4](../sets/2026-11-13-set6.md) | Identity Center の ID ソースに AD を使う | 期限切れ |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [IAM ロールとインスタンスプロファイル](iam-roles.md)：Okta などの IdP からロールで AWS に入る
- [Amazon Cognito](cognito.md)：社員向け（Identity Center）と利用者向け（Cognito）の使い分け
- [AWS Directory Service](directory-service.md)：Identity Center の ID ソースに AD を使う
