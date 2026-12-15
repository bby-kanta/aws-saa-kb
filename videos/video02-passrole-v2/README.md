# サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所（v2）

- YouTube: https://youtu.be/Was1xjUdi5g（公開）
- 尺: 32:03（1920×1080、30 fps）
- 元にした出題: 勉強 Bot の事前学習と全5問。出題の記録は [2026-11-16](../../sets/2026-11-16-set8.md)。深掘りの一部には [2026-12-06 の PassRole の会話](../../sets/2026-12-06-set28.md) も使っています
- 制作日: 2026-12-16（JST）、アップ日: 2026-12-16（JST）
- 旧版: [video02-passrole](../video02-passrole/README.md)（公開済み。v2 は別動画として作り直した版）

EC2 や Lambda に IAM ロールを付けるとき、必要なのは AssumeRole ではなく iam:PassRole です。「ロールになる」のと「ロールを渡す」の違い、権限ポリシーと信頼ポリシーの違い、Principal と Condition の使い分けを、事前学習から全5問まで通して整理した改訂版です。

![サムネイル](thumbnail.png)

## 構成

タイトル → 勉強 Bot の事前学習（PassRole、AssumeRole、2種類のポリシー）→ Q1〜Q5（問題文 + 5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット

v1 からの主な追加は権限ポリシーと信頼ポリシーの違い（Q1 深掘り②）と、Principal と Condition の使い分け（Q4 深掘り③）です。実務の構成図は `.drawio.svg` を使い、Terraform の apply、外部 ID なし・ありの流れをナレーションに合わせてズームします。

## チャプター

- 0:00 タイトル
- 0:10 事前学習：ロールに「なる」と「渡す」、2種類のポリシー
- 5:15 Q1：リソース側のポリシーにだけ書く要素は？
- 5:47 Q1 正解：C Principal
- 6:37 Q1 深掘り①：Principalが要るポリシー・要らないポリシー
- 7:28 Q1 深掘り②：権限ポリシーと信頼ポリシーの違い
- 9:04 Q2：EC2を起動できない。足りない権限は？
- 10:06 Q2 正解：B iam:PassRole
- 11:32 Q2 深掘り①：EC2に最初からロールは付いていない
- 12:10 Q2 深掘り②：渡したロールは使い続ける・EC2だけではない
- 13:39 Q2 深掘り③：Terraformのapplyで使われるPassRole
- 14:53 Q2 深掘り④：PassRoleは渡す人のポリシーに書く
- 15:49 Q2 深掘り⑤：信頼ポリシーに開発者は不要（着地）
- 17:38 Q3：MFAでサインインした人だけに許可するには？
- 18:23 Q3 正解：D aws:MultiFactorAuthPresent
- 19:29 Q3 深掘り：MFA条件の2つの型と注意点
- 20:41 Q4：他の顧客に自社のデータを読ませないには？
- 21:56 Q4 正解：A sts:ExternalId を必須にする
- 23:01 Q4 深掘り①②：外部IDなし（混乱した代理問題）と、あり
- 25:41 Q4 深掘り③：PrincipalとConditionの使い分け
- 27:44 Q5：プロジェクトが増えてもポリシーを書き換えない方法は？
- 28:45 Q5 正解：B タグの一致だけで許可する（ABAC）
- 29:34 Q5 深掘り：ABACのしくみ・タグの出どころ・注意点
- 30:54 まとめ

## クレジット

- ナレーション: VOICEVOX:ずんだもん（話速 約 1.32）
- BGM（プレイリスト。1曲を最後まで流してから次へ）
  - 鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
  - 稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
  - 鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
  - シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
  - 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
  - いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
  - Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
  - ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
  - Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
  - ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
- 正解パート: Regu『START!!』（[OpenTracks 2355](https://opentracks.com/bgm/detail/2355)）

音源ファイルは OpenTracks の規約で再配布できないため、このリポジトリには置いていません。並びと開始時刻は [bgm_playlist.json](bgm_playlist.json) と [sting_plan.json](sting_plan.json) にあります。

## 関連トピック・出題記録

- [iam:PassRole（サービスにロールを渡す権限）](../../topics/iam-passrole.md)
- [IAM ロールとインスタンスプロファイル](../../topics/iam-roles.md)
- [ポリシーの評価と条件キー](../../topics/iam-policy-evaluation.md)
- [ルートユーザーの保護と MFA](../../topics/root-user-mfa.md)
- [クロスアカウントアクセスと外部 ID](../../topics/cross-account-access.md)
- [権限境界（Permissions Boundary）](../../topics/permissions-boundary.md)
- [フェデレーションと IAM Identity Center](../../topics/identity-federation.md)
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](../../topics/vpc-endpoints.md)
- 出題の記録: [2026-11-16](../../sets/2026-11-16-set8.md)、[2026-12-06](../../sets/2026-12-06-set28.md)

## このディレクトリの中身

| パス | 内容 |
|---|---|
| [plan.md](plan.md) | 企画書 |
| [script.md](script.md) | 台本（読み方まで含む） |
| [ryo/design.json](ryo/design.json) | 画面と図の設計 |
| [ryo/build-notes-ryo.md](ryo/build-notes-ryo.md) | 画面実装の記録 |
| [ryo/review.md](ryo/review.md) | 全シーンの見た目レビュー |
| [build-notes.md](build-notes.md) | 音声・BGM・レンダー・公開の手順メモ |
| [retrospective.md](retrospective.md) | 振り返り |
| [youtube.md](youtube.md) / [youtube_description.txt](youtube_description.txt) | YouTube 用のタイトル・説明文・チャプター |
| [bgm_playlist.json](bgm_playlist.json) / [sting_plan.json](sting_plan.json) | BGM の並びと、正解パートの START!! の配置 |
| [voice/](voice/) | 行 JSON、音声合成設定、語タイミング |
| [script_gen/](script_gen/) | 台本生成スクリプト |
| [thumbnail-src/](thumbnail-src/) | サムネイル HTML |
| [project/](project/) | HyperFrames プロジェクト（シーンソース、生成済み compositions、タイムライン、ツール） |

含めていないもの: レンダー済み mp4、生成した音声 wav、BGM の mp3 / wav、フォントの `.ttf`、`node_modules`、`.hyperframes` のキャッシュ。フォントは OFL 本文だけを置き、Noto Sans JP の `.ttf` は再ビルド時に入手します。

## 再ビルド

詳細は [build-notes.md](build-notes.md) を見てください。台本チェック、VOICEVOX の音声合成、語タイミング生成、シーンとタイムライン生成、BGM と START!! の配置、チェック、レンダーの順です。draw.io 図の日本語は `<img>` 内でレンダーされるため、レンダーするマシンの fontconfig に Noto Sans JP を入れておきます。
