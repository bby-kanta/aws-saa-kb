---
slug: identity-federation
title: フェデレーションと IAM Identity Center
domain: IAM・アクセス管理
---

# フェデレーションと IAM Identity Center

## 仕組みの要点

- SAML 2.0 などで外部の IdP（ID 管理サービス）とつなぎ、社員は AWS に IAM ユーザーを作らずに一時認証情報で入ります。
- AWS IAM Identity Center は、複数アカウントへのアクセスを AWS::SSO::PermissionSet / aws_ssoadmin_permission_set（権限セット）で一元管理するサービスです。ID ソースには Okta などの外部 IdP や AD を使えます。旧名称は AWS SSO です。
- AWS アクセスポータルは Identity Center の利用者向けの Web 画面であり、別サービスではありません。URL は `https://xxxx.awsapps.com/start`（または `https://d-xxxxxxxxxx.awsapps.com/start`）です。Accounts タブに、割り当てられたアカウントと権限セット名が並びます。Applications タブもあります。
- 権限セットをアカウントに割り当てると、そのアカウント内に `AWSReservedSSO_権限セット名_接尾辞` という名前の AWS::IAM::Role / aws_iam_role（IAM ロール）が自動作成されます。ポータルで権限セットを選ぶと、このロールを引き受けます。
- Okta を外部 IdP にするときは、認証は SAML、ユーザーとグループの同期は SCIM で行います。所属グループへの権限セットの割り当てによって、ポータルに出る選択肢が増減します。
- ポータルの「アクセスキー」は IAM ユーザーの長期キーではありません。選んだ権限セットと同じロールの一時認証情報（アクセスキー ID・シークレットアクセスキー・セッショントークン）で、CLI から使います。
- 入口アカウントの `AWSReservedSSO_*` ロールに入ったあと、sts:AssumeRole（スイッチロール）で dev / 本番など別アカウントのロールへ移ることがあります。先方の信頼ポリシーが、入口の `AWSReservedSSO_*` ロールを信頼します。
- 社員の複数アカウントアクセスは IAM Identity Center、アプリの利用者（顧客）向けは Amazon Cognito と使い分けます。
- 画面の URL が `https://signin.aws.amazon.com/saml` で、ロール ARN のラジオボタン一覧が出る場合は、Identity Center ではなく IAM の SAML フェデレーションです（アカウントごとに IAM の SAML プロバイダーとロールを用意し、SAML の Role 属性で選択肢を渡します）。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-02：アクセスポータルと IAM Identity Center の違いが分からない、という質問がありました。アクセスポータルは Identity Center の利用者向け画面であり、別サービスではありません。
- ポータルの「アクセスキー」を、IAM ユーザーの長期アクセスキーと混同しやすいです。こちらは権限セットのロールを引き受けたときの一時認証情報です。

## 実際の会社だと

社員は Okta でログインすると、AWS アクセスポータルが開きます。Accounts タブには入口アカウントと、割り当てられた権限セットが並びます。所属グループによって、見える権限セットの選択肢が増減します。権限セットを選んで入口アカウントの `AWSReservedSSO_*` ロールに入ったあと、スイッチロールで dev / 本番アカウントのロールへ移ります。CLI を使うときは、ポータルの「アクセスキー」から同じロールの一時認証情報を取得します。退職者は Okta で無効化すれば、AWS にも入れなくなります。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-12 | [Set 2 Q3](../sets/2026-11-12-set2.md) | フェデレーション（SAML/IAM Identity Center） | ⭕ |
| 2026-11-13 | [Set 5 Q4](../sets/2026-11-13-set5.md) | Cognito と IAM Identity Center の使い分け | 期限切れ |
| 2026-11-13 | [Set 6 Q4](../sets/2026-11-13-set6.md) | Identity Center の ID ソースに AD を使う | 期限切れ |
| 2026-12-05 | [Set 27 Q4](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
<!-- AUTO:history:end -->

## 図

![IAM Identity Center と AWS アクセスポータルの流れ](../diagrams/iam-identity-center-access-portal.drawio.svg)

Okta で認証し、アクセスポータルで権限セットを選んで入口アカウントの `AWSReservedSSO_*` ロールを引き受け、必要ならスイッチロールで dev / 本番へ移る流れです。ポータルの「アクセスキー」は CLI 用の一時認証情報です。

## 解説動画

Q4。許可セットごとに `ssm:StartSession` の範囲を分ける例を扱っています。

- [踏み台なしでEC2に入る｜Session Managerのつなぎ方・コマンド記録・権限](../videos/video01-set27-session-manager/README.md)（[YouTube](https://youtu.be/rrklHyVG0Fk)、非公開、23:52）

事前学習の Okta → IAM Identity Center の例、Q3 でフェデレーションでは MFA 条件キーが入らないこと、Q5 のグループからタグを出す例を扱っています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [IAM ロールとインスタンスプロファイル](iam-roles.md)：Okta などの IdP からロールで AWS に入る。入口ロールからのスイッチロールも含む
- [クロスアカウントアクセスと外部 ID](cross-account-access.md)：入口アカウントのロールから sts:AssumeRole で別アカウントのロールへ移る
- [Amazon Cognito](cognito.md)：社員向け（Identity Center）と利用者向け（Cognito）の使い分け
- [AWS Directory Service](directory-service.md)：Identity Center の ID ソースに AD を使う
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：Okta などの IdP はログイン（認証）を担当し、社内ドメインの名前解決は本社の Active Directory の DNS が担当する、という役割の違い
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：許可セットごとに ssm:StartSession の範囲を分ける
- [AWS Client VPN（在宅の社員の PC から VPC に接続する）](client-vpn.md)：同じ Okta を、VPC への接続の SAML 認証にも使う（承認ルールは Okta のグループごと）
