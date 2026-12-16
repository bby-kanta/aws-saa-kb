# ショート台本 v1：terraform applyでは実行側のPassRoleが効く

- タイトル（承認済み）: **terraform applyでは実行側のPassRoleが効く**
- 元動画: video02-passrole-v2（q02d3）
- 想定尺: 55 秒

## 1. 読み方表

| 画面・台本での表記 | VOICEVOX用の読み | メモ |
|---|---|---|
| terraform | テラフォーム |  |
| terraform apply | テラフォーム、アプライ |  |
| CI | シーアイ |  |
| PowerUserAccess | パワーユーザーアクセス |  |
| AdministratorAccess | アドミニストレーターアクセス |  |
| iam:PassedToService | アイアム、パストトゥーサービス |  |
| AccessDenied | アクセスデナイド |  |
| IAM | アイアム |  |
| PassRole | パスロール |  |
| AssumeRole | アシュームロール |  |
| ARN | アーン |  |
| Principal | プリンシパル |  |
| Condition | コンディション |  |
| EC2 | イーシーツー |  |
| Lambda | ラムダ |  |
| JSON | ジェイソン |  |

## 2. カット一覧

| id | カット | 推定秒 | 見せたいこと | 効果音 |
|---|---|---:|---|---|
| hook | テーマ | 3 | Terraform と PassRole の文字を大きく | `hit` 頭、`pop` @hook-01 |
| c01 | ARNが渡される | 6 | Terraform → Lambda 作成 API → 実行ロール ARN | `whoosh` 頭、`pop` @c01-01、`ding` @c01-02 |
| c02 | 必要なのは実行側 | 6 | 開発者・CI ロール → PassRole を強調 | `whoosh` 頭、`pop` @c02-01、`ding` @c02-02 |
| c03 | ないと失敗 | 6 | AccessDenied を赤く → 実行ロール側だけでは足りない | `whoosh` 頭、`buzz` @c03-01、`ding` @c03-02 |
| c04 | PowerUserAccessの落とし穴 | 6 | PowerUserAccess のカード → IAM 操作なしに NG | `whoosh` 頭、`pop` @c04-01、`buzz` @c04-02 |
| c05 | 今まで成功した理由 | 6 | AdministratorAccess と CI 設定の 2 枚 | `whoosh` 頭、`pop` @c05-01、`pop` @c05-02 |
| c06 | ロールARNで絞る | 6 | Resource に app- のロールだけ残す | `whoosh` 頭、`pop` @c06-01、`ding` @c06-02 |
| c07 | 渡し先サービスで絞る | 6 | iam:PassedToService → lambda.amazonaws.com | `whoosh` 頭、`pop` @c07-01、`ding` @c07-02 |
| c08 | 流れのまとめ | 6 | CI ロール → apply → Lambda の流れを順に強調 | `whoosh` 頭、`pop` @c08-01、`ding` @c08-02 |
| end | まとめの一言 | 4 | 実行側に PassRole と大きく | `hit` 頭、`pop` @end-01 |

## 3. ナレーション

### HOOK テーマ（推定 3秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| hook-01 | 2.9 | TerraformでPassRole、誰に必要？ | テラフォームでパスロール、だれに必要？ |

### C01 ARNが渡される（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c01-01 | 2.7 | TerraformでLambdaにロールを付けると、 | テラフォームでラムダにロールを付けると、 |
| c01-02 | 2.5 | 作成APIにそのARNが渡されます。 | 作成エーピーアイにそのアーンが渡されます。 |

### C02 必要なのは実行側（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c02-01 | 2.7 | 必要なのは、実行する側のPassRoleです。 | 必要なのは、実行する側のパスロールです。 |
| c02-02 | 2.3 | 開発者やCIのロールに書きます。 | 開発者やシーアイのロールに書きます。 |

### C03 ないと失敗（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c03-01 | 2.5 | ない場合は、AccessDeniedで失敗します。 | ない場合は、アクセスデナイドで失敗します。 |
| c03-02 | 2.6 | Lambda実行ロール側だけでは足りません。 | ラムダ実行ロール側だけでは足りません。 |

### C04 PowerUserAccessの落とし穴（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c04-01 | 2.7 | PowerUserAccessでも失敗しやすいです。 | パワーユーザーアクセスでも失敗しやすいです。 |
| c04-02 | 2.7 | IAM操作がほとんど入っていないためです。 | アイアム操作がほとんど入っていないためです。 |

### C05 今まで成功した理由（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c05-01 | 2.8 | AdministratorAccessならPassRoleも入ります。 | アドミニストレーターアクセスならパスロールも入ります。 |
| c05-02 | 2.6 | CIに誰かが付けていることもあります。 | シーアイに誰かが付けていることもあります。 |

### C06 ロールARNで絞る（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c06-01 | 2.9 | Resourceは、渡してよいロールARNに絞ります。 | リソースは、渡してよいロールのアーンに絞ります。 |
| c06-02 | 2.6 | ワイルドカードでapp-だけにもできます。 | ワイルドカードでアップハイフンだけにもできます。 |

### C07 渡し先サービスで絞る（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c07-01 | 2.8 | iam:PassedToServiceで渡し先も絞ります。 | アイアム、パストトゥーサービスで渡し先も絞ります。 |
| c07-02 | 2.7 | lambda.amazonaws.comだけにできます。 | ラムダ、ドット、アマゾンエーダブリューエス、ドット、コムだけにできます。 |

### C08 流れのまとめ（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c08-01 | 2.8 | CIロールがapplyし、Lambdaへロールを渡す。 | シーアイロールがアプライし、ラムダへロールを渡す。 |
| c08-02 | 2.3 | 実行側のPassRoleが効きます。 | 実行側のパスロールが効きます。 |

### END まとめの一言（推定 4秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| end-01 | 3.0 | Terraformでは、実行側にPassRole。 | テラフォームでは、実行側にパスロール。 |

## 4. 事実確認のメモ

| 台本の主張 | 根拠 |
|---|---|
| terraform apply では実行する開発者や CI ロールに PassRole が要る | video02-passrole-v2 script.md q02d3 |
| PowerUserAccess では IAM 操作が不足して失敗しやすい | video02-passrole-v2 script.md q02d3 |
| PassRole は Resource と iam:PassedToService で絞れる | video02-passrole-v2 script.md q02d3 |
