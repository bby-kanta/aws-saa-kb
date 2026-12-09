---
slug: cloudfront-origin-protection
title: CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）
domain: ネットワークセキュリティ
---

# CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）

## 仕組みの要点

- S3 オリジン：AWS::CloudFront::OriginAccessControl / aws_cloudfront_origin_access_control（オリジンアクセスコントロール、OAC）をオリジンに指定し、AWS::S3::BucketPolicy / aws_s3_bucket_policy（バケットポリシー）で Principal "Service": "cloudfront.amazonaws.com" と Condition の AWS:SourceArn（ディストリビューションの ARN）を指定して s3:GetObject を許可します。aws_s3_bucket_public_access_block（パブリックアクセスのブロック）は全部有効のままで動きます。
- SSE-KMS（aws_kms_key、カスタマー管理キー）のバケットは、キーポリシーでも同じ Principal と条件で kms:Decrypt を許可します。古い aws_cloudfront_origin_access_identity（OAI）は SSE-KMS 非対応です。
- S3 の静的ウェブサイトのエンドポイント（aws_s3_bucket_website_configuration）は公開前提で、OAC では守れません。
- ALB オリジン：OAC は使えません。aws_security_group（セキュリティグループ）の送信元を AWS マネージドプレフィックスリスト com.amazonaws.global.cloudfront.origin-facing にし、origin の custom_header（カスタムヘッダー）を aws_lb_listener_rule（リスナールール）で確認します。
- 利用者を絞る：AWS::CloudFront::KeyGroup / aws_cloudfront_key_group（キーグループ）をキャッシュ動作の trusted_key_groups に指定し、署名付き URL（1ファイル、URL が変わる）か署名付き Cookie（多数のファイル、URL は変わらない）を使います。
- 国単位の制限は restrictions の geo_restriction（地理的制限、whitelist / blacklist）で 403 を返します。price_class（価格クラス）は配信に使うエッジの範囲と費用の設定で、アクセス制限ではありません。
- CloudFront に付けた WAF や地理的制限は、CloudFront を通るリクエストにしか効きません。

## OAC は CloudFront 側と S3 側の両方で設定する

aws_cloudfront_origin_access_control（OAC）は CloudFront 側のリソースです。S3 側では、その署名付きリクエストを受け入れる aws_s3_bucket_policy（バケットポリシー）を書きます。両方そろったときだけ、S3 は 200 を返します。

- **CloudFront 側：** aws_cloudfront_origin_access_control を作り（origin_access_control_origin_type = "s3"、signing_behavior = "always"、signing_protocol = "sigv4"）、aws_cloudfront_distribution の origin ブロックの origin_access_control_id で参照します。役割は、CloudFront が S3 へのリクエストに SigV4 の署名を付けることです。
- **S3 側：** aws_s3_bucket_policy に、Principal Service = cloudfront.amazonaws.com、Action = s3:GetObject、Condition AWS:SourceArn = ディストリビューションの ARN を書きます。aws_s3_bucket_public_access_block（パブリックアクセスのブロック）は有効のままです。役割は、署名付きリクエストを受け入れることです。
- 片方だけだと 403 になります。
- バケットポリシーはディストリビューションの ARN を使うので、aws_cloudfront_distribution を先に作り、その ARN を aws_s3_bucket_policy に渡します。モジュールを分ける場合も、この順番になります。

## 署名付き URL と署名付き Cookie のインフラの流れ

どちらも、公開鍵と秘密鍵の組を使います。事前に、公開鍵を aws_cloudfront_public_key（CloudFront の公開鍵）として登録し、aws_cloudfront_key_group（キーグループ）にまとめ、キャッシュ動作の trusted_key_groups に指定します。秘密鍵は aws_secretsmanager_secret（Secrets Manager のシークレット）に置き、アプリだけが読みます。

**署名付き URL**

1. 利用者がアプリにログインします。Route 53（または別のアプリのドメイン）から、パブリックサブネットの aws_lb（ALB）を通り、プライベートサブネットのアプリ（EC2／ECS）へ届きます。
2. アプリが Secrets Manager から秘密鍵を読み、1 ファイル用の署名付き URL を作って返します（例：`https://dxxx.cloudfront.net/docs/report.pdf?Expires=…&Signature=…&Key-Pair-Id=K…`）。
3. ブラウザが、その URL で CloudFront に GET します。
4. CloudFront が、キーグループの公開鍵で署名と有効期限を確認します。失敗すると 403 です。
5. 成功し、キャッシュに無いとき（キャッシュミス）は、OAC（aws_cloudfront_origin_access_control）で署名して、プライベートな aws_s3_bucket から取得します。
6. ファイルを利用者に返します。ファイルごとに URL が必要です。

![署名付き URL のインフラの流れ](../diagrams/cloudfront-signed-url-flow.drawio.svg)

**署名付き Cookie**

手順 ① と ④〜⑥ は署名付き URL と同じです。違うのは ② と ③ です。

2. アプリが Set-Cookie を 3 つ返します（CloudFront-Policy または CloudFront-Expires、CloudFront-Signature、CloudFront-Key-Pair-Id）。ポリシーの Resource は `/videos/course1/*` のようなワイルドカードにできます。
3. プレイヤーは index.m3u8 と多数の .ts ファイルを通常の URL でリクエストし、ブラウザが Cookie を自動で送ります。

Cookie のドメインは CloudFront のドメインと一致させる必要があります。アプリと同じ example.com 配下のカスタムドメインにします（例：app.example.com と cdn.example.com）。

![署名付き Cookie のインフラの流れ](../diagrams/cloudfront-signed-cookie-flow.drawio.svg)

## OAI と OAC の違い

どちらも「S3 を CloudFront からだけ読めるようにする」仕組みです。aws_cloudfront_origin_access_identity（OAI）が旧方式（レガシー、非推奨）で、aws_cloudfront_origin_access_control（OAC）がそれに代わる推奨の方式です。違いは、S3 側から見て「誰がアクセスしてきたか」の表し方です。

| | OAI（旧方式・レガシー） | OAC（推奨） |
|---|---|---|
| S3 から見たアクセス元 | CloudFront 専用の OAI ユーザー | CloudFront というサービス |
| オリジンへの指定 | `origin { s3_origin_config { origin_access_identity = aws_cloudfront_origin_access_identity.x.cloudfront_access_identity_path } }` | `origin { origin_access_control_id = aws_cloudfront_origin_access_control.x.id }` |
| バケットポリシーの Principal | `"AWS": "arn:aws:iam::cloudfront:user/CloudFront Origin Access Identity EXXXXXXXX"` | `"Service": "cloudfront.amazonaws.com"` と Condition の `AWS:SourceArn`（ディストリビューションの ARN） |
| リクエストの署名 | 専用ユーザーとしてアクセス | リクエストごとに SigV4 の署名を付ける（signing_protocol = "sigv4"、signing_behavior = "always"） |
| SSE-KMS（aws_kms_key、カスタマー管理キー） | 使えない。KMS のキーポリシーに OAI を書けず、kms:Decrypt を許可できない | 使える。キーポリシーにも同じ Principal と条件で kms:Decrypt を許可する |
| リージョン | 2022 年 12 月以降に追加されたリージョン（オプトインリージョン）の S3 は使えない | すべてのリージョンで使える |
| HTTP メソッド | 読み取りだけ（PUT / DELETE は送れない） | PUT / DELETE も送れる |

![OAI（aws_cloudfront_origin_access_identity）：旧方式](../diagrams/oai-basics.drawio.svg)

CloudFront 側で aws_cloudfront_origin_access_identity を作り、origin の s3_origin_config に指定します。S3 へのアクセスは CloudFront 専用の OAI ユーザーとして行われ、aws_s3_bucket_policy の Principal は "AWS" の OAI ユーザーです。下の制限（SSE-KMS、2022 年 12 月以降のリージョン、PUT / DELETE）のため、レガシー扱いです。

![OAC（aws_cloudfront_origin_access_control）：推奨](../diagrams/oac-basics.drawio.svg)

aws_cloudfront_origin_access_control（sigv4、always）を origin_access_control_id でオリジンに付け、リクエストごとに SigV4 の署名を付けます。aws_s3_bucket_policy の Principal は "Service": "cloudfront.amazonaws.com"、Condition は AWS:SourceArn です。SSE-KMS のときは、aws_kms_key のキーポリシーにも同じ Principal と条件で kms:Decrypt を許可します。

## よく混同する点・勘太さんの誤答傾向

（まだ回答がありません。set 29 の採点後に追記します）

## 実際の会社だと

本番アカウントの 1 つの aws_cloudfront_distribution に、静的ファイル用の S3 オリジン（OAC 付き）と、/api/* 用の ALB オリジン（プレフィックスリストとカスタムヘッダー）を並べる構成がよくあります。カスタムヘッダーの値は Secrets Manager に置いて定期的に入れ替えます。有料コンテンツのパスだけに trusted_key_groups を付けます。変更は Okta → IAM Identity Center の踏み台ロールで本番を確認し、適用は CI の terraform apply で行います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-07 | [Set 29 Q1](../sets/2026-12-07-set29.md) | CloudFront 経由だけで S3 を読ませる（オリジンアクセスコントロールとバケットポリシー） | ⭕ |
| 2026-12-07 | [Set 29 Q2](../sets/2026-12-07-set29.md) | CloudFront を迂回した ALB への直接アクセスを防ぐ（マネージドプレフィックスリストとカスタムヘッダー） | ❌（A→D） |
| 2026-12-07 | [Set 29 Q3](../sets/2026-12-07-set29.md) | 有料会員だけに配信する（署名付き Cookie と信頼されたキーグループ） | ❌（B→A） |
| 2026-12-07 | [Set 29 Q4](../sets/2026-12-07-set29.md) | 国単位で配信を止める（CloudFront の地理的制限と price_class の違い） | ⭕ |
| 2026-12-07 | [Set 29 Q5](../sets/2026-12-07-set29.md) | SSE-KMS で暗号化したバケットを CloudFront から読む（OAI から OAC への移行と KMS キーポリシー） | ❌（A→B） |
<!-- AUTO:history:end -->

## 図

![S3 オリジンで OAC を使う仕組み](../diagrams/set29-pre-s3-oac.drawio.svg)

aws_cloudfront_distribution が aws_cloudfront_origin_access_control（OAC）で SigV4 署名して S3 へ取りに行きます。aws_s3_bucket_policy（バケットポリシー）の Principal は cloudfront.amazonaws.com、Condition は AWS:SourceArn（このディストリビューションの ARN）です。aws_s3_bucket_public_access_block は有効のままで、S3 の URL へ直接アクセスすると 403 になります。

![OAI では SSE-KMS（カスタマー管理キー）のバケットを読めない](../diagrams/set29-explain-oai-sse-kms-ng.drawio.svg)

OAI（aws_cloudfront_origin_access_identity）は、バケットポリシーでは許可できても、KMS のキーポリシーに Principal として書けません。kms:Decrypt を許可できないので、SSE-KMS のバケットは読めず失敗します。

![OAC に切り替え、バケットポリシーとキーポリシーの両方で許可する](../diagrams/set29-explain-oac-sse-kms-ok.drawio.svg)

OAC に切り替え、aws_s3_bucket_policy で s3:GetObject、aws_kms_key のキーポリシーで kms:Decrypt を、どちらも Principal cloudfront.amazonaws.com と AWS:SourceArn の条件で許可します。

![ALB オリジンを CloudFront 経由だけに絞る仕組み](../diagrams/set29-pre-alb-origin-protect.drawio.svg)

ALB には OAC を使えません。VPC のパブリックサブネットにある ALB の aws_security_group で、送信元を AWS マネージドプレフィックスリスト com.amazonaws.global.cloudfront.origin-facing にし、origin の custom_header（X-Origin-Verify）を aws_lb_listener_rule で確認します。WAF（aws_wafv2_web_acl）と geo_restriction は CloudFront にだけ効き、直接アクセスは SG とヘッダーの確認で止めます。

![署名付き URL の仕組み](../diagrams/set29-pre-signed-url.drawio.svg)

aws_cloudfront_public_key をまとめた aws_cloudfront_key_group を trusted_key_groups に指定します。ログイン後にアプリが、1 つのファイルの URL に署名と有効期限を付けて渡します。URL はファイルごとに変わります。

![署名付き Cookie の仕組み](../diagrams/set29-pre-signed-cookie.drawio.svg)

キーグループは署名付き URL と同じです。アプリが署名と有効期限を Cookie に入れて渡すので、HLS（.m3u8 と .ts）のような多数のファイルを、URL を変えずにまとめて許可できます。

![S3 の署名付き URL は CloudFront を通らない](../diagrams/set29-explain-s3-presigned-bypass.drawio.svg)

S3 の署名付き URL（presigned URL）は S3 に直接届くので、CloudFront のキャッシュも WAF も使われません。

![署名付き Cookie なら通信は CloudFront を通る](../diagrams/set29-explain-cloudfront-signed-cookie-path.drawio.svg)

CloudFront の署名付き Cookie は CloudFront にアクセスさせるので、キャッシュも WAF も使えます。

![地理的制限（geo_restriction）の仕組み](../diagrams/set29-pre-geo-restriction.drawio.svg)

利用者の IP アドレスから国を判定し、whitelist に無い国には 403 を返します（配信権のある国だけに配信する場合など）。

![price_class は「使うエッジの範囲」と費用の設定](../diagrams/set29-pre-price-class.drawio.svg)

PriceClass_100 は北米・欧州、200 はそこにアジア・中東・アフリカを加えた範囲、All はすべてのエッジです。範囲外の地域の利用者も、選んだ範囲の遠いエッジから配信されます。アクセス制限ではありません。

![OAC は CloudFront 側と S3 側の両方で設定する](../diagrams/oac-two-sided-setup.drawio.svg)

左は CloudFront 側（OAC を作り、origin_access_control_id で参照して SigV4 の署名を付ける）、右は S3 側（バケットポリシーで cloudfront.amazonaws.com と AWS:SourceArn を書き、署名付きリクエストを受け入れる）です。両方設定すると 200、片方だけだと 403 です。

![OAI（aws_cloudfront_origin_access_identity）：旧方式](../diagrams/oai-basics.drawio.svg)

CloudFront 専用の OAI ユーザーとして S3 にアクセスする旧方式。バケットポリシーの Principal は "AWS" の OAI ユーザー。SSE-KMS、2022 年 12 月以降のリージョン、PUT / DELETE に対応しない。

![OAC（aws_cloudfront_origin_access_control）：推奨](../diagrams/oac-basics.drawio.svg)

CloudFront というサービスとして、SigV4 署名付きで S3 にアクセスする推奨方式。バケットポリシー（と任意で aws_kms_key のキーポリシー）の Principal は "Service": "cloudfront.amazonaws.com" と AWS:SourceArn。SSE-KMS、すべてのリージョン、PUT / DELETE に対応。


## 解説動画

主題です。S3 オリジンは OAC とバケットポリシー、ALB オリジンはセキュリティグループの CloudFront 用プレフィックスリストとカスタムヘッダー、という守り方の違い、署名付き URL と署名付き Cookie の流れ、geo_restriction と price_class の違い、OAI と OAC と SSE-KMS を、事前学習から全5問まで通して整理しています。

- [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](../videos/video03-cloudfront/README.md)（[YouTube](https://youtu.be/NfkFAN2YpBQ)、公開、32:22）

## 関連トピック

- [Amazon CloudFront](cloudfront.md)：ディストリビューションの基本とエッジロケーション
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：OAC では Principal に cloudfront.amazonaws.com、AWS:SourceArn で自分のディストリビューションに限定
- [AWS WAF](waf.md)：CloudFront に付けた WAF は、ALB への直接アクセスには効かない
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：ALB のセキュリティグループの送信元を CloudFront 用のマネージドプレフィックスリストにする
- [S3 の暗号化（SSE-S3 と SSE-KMS）](s3-encryption.md)：SSE-KMS で良くなる点と注意点（OAI 非対応、バケットキー）
