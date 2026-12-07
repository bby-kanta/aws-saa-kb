# サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所

- YouTube: https://youtu.be/-Q-4HKSpflQ（非公開）
- 尺: 27:21（1920×1080、30 fps）
- 元にした出題: 勉強 Bot の事前学習と全5問（補強問題なし）。出題の記録は [2026-11-16](../../sets/2026-11-16-set8.md)。深掘りの一部には [2026-12-06 の PassRole の会話](../../sets/2026-12-06-set28.md) も使っています
- 制作日: 2026-12-07（JST）、アップ日: 2026-12-07（JST）
- サムネイル: b（「なる」と「渡す」の対比）

EC2 や Lambda に IAM ロールを付けるとき、必要なのは AssumeRole ではなく iam:PassRole です。「ロールに『なる』AssumeRole」と「ロールを『渡す』PassRole」の違いと、それぞれの権限をどこに書くのかを、事前学習から全5問まで通して整理した動画です。

![サムネイル](renders/thumbnail_b.png)

## 構成

タイトル → 勉強 Bot の事前学習（PassRole を中心にロールの使われ方）→ Q1〜Q5（問題文 + 画面下端の5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット

オリジナルの構成図には、VPC・サブネット・ENI を入れています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。Q4 の外部 ID の図は、図 Bot の「なし／あり」2枚をズームして使っています。

代表フレーム:

| 場面 | フレーム |
|---|---|
| タイトル | ![タイトル](renders/frames/ttl_0003.00s.png) |
| Q1 の5秒カウントダウン | ![カウントダウン](renders/frames/q1t_count_0313s.png) |
| Q2 深掘り：Terraform の apply で使われる PassRole | ![Q2深掘り](renders/frames/q2d3_0730s.png) |
| Q4 深掘り：外部 ID なし（混乱した代理問題） | ![Q4なし](renders/frames/q4d1_1290s.png) |
| Q4 深掘り：外部 ID あり | ![Q4あり](renders/frames/q4d2_1360s.png) |

## チャプター

時刻は書き出し時の実測です。説明欄用の全文は [youtube.md](youtube.md) と [youtube_description.txt](youtube_description.txt) にあります。

- 0:00 タイトル
- 0:09 事前学習：PassRoleを中心にロールの使われ方
- 4:46 Q1：リソース側のポリシーにだけ書く要素は？（正解 C）
- 5:15 Q1 正解：C Principal
- 6:05 Q1 深掘り：Principalが要るポリシー・要らないポリシー
- 6:56 Q2：EC2を起動できない。足りない権限は？（正解 B）
- 7:55 Q2 正解：B iam:PassRole
- 9:20 Q2 深掘り①：EC2に最初からロールは付いていない
- 9:59 Q2 深掘り②：渡したロールは使い続ける・EC2だけではない
- 11:28 Q2 深掘り③：Terraformのapplyで使われるPassRole
- 12:42 Q2 深掘り④：PassRoleは渡す人のポリシーに書く
- 13:38 Q2 深掘り⑤：信頼ポリシーに開発者は不要（着地）
- 15:24 Q3：MFAでサインインした人だけに許可するには？（正解 D）
- 16:06 Q3 正解：D aws:MultiFactorAuthPresent
- 17:13 Q3 深掘り：MFA条件の2つの型と注意点
- 18:25 Q4：他の顧客に自社のデータを読ませないには？（正解 A）
- 19:37 Q4 正解：A sts:ExternalId を必須にする
- 20:42 Q4 深掘り：外部IDなし（混乱した代理問題）と、あり
- 23:21 Q5：プロジェクトが増えてもポリシーを書き換えない方法は？（正解 B）
- 24:20 Q5 正解：B タグの一致だけで許可する（ABAC）
- 25:09 Q5 深掘り：ABACのしくみ・タグの出どころ・注意点
- 26:25 まとめ

## クレジット

- ナレーション: VOICEVOX:ずんだもん（話速 約 1.32）
- BGM（プレイリスト。1曲を最後まで流してから次へ）:
  - ゆうり『かんがえごと』（[OpenTracks 8794](https://opentracks.com/bgm/detail/8794)）
  - 稿屋 隆『WILD BOYS』（[OpenTracks 351](https://opentracks.com/bgm/detail/351)）
  - 鷹尾まさき『森の小さな楽団的なBGM01』（[OpenTracks 4925](https://opentracks.com/bgm/detail/4925)）
  - いまたく『やる気がでまへん』（[OpenTracks 9386](https://opentracks.com/bgm/detail/9386)）
  - Make a field Music『ちゅーとりある！』（[OpenTracks 5560](https://opentracks.com/bgm/detail/5560)）
  - ハヤシユウ『一緒に遊ぼう』（[OpenTracks 1731](https://opentracks.com/bgm/detail/1731)）
  - 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（[OpenTracks 2591](https://opentracks.com/bgm/detail/2591)）
  - Tenkichi『たんさくにっき』（[OpenTracks 5705](https://opentracks.com/bgm/detail/5705)）
  - シンシンワダ『サーカスがやってきた！街のBGM』（[OpenTracks 2138](https://opentracks.com/bgm/detail/2138)）
  - 鷹尾まさき『探偵は喫茶にいる的なBGM』（[OpenTracks 2513](https://opentracks.com/bgm/detail/2513)）
- 正解パート: Regu『START!!』（[OpenTracks 2355](https://opentracks.com/bgm/detail/2355)）

音源ファイルは OpenTracks の規約で再配布できないため、このリポジトリには置いていません。並びと開始時刻は [bgm_playlist.json](bgm_playlist.json) と [sting_plan.json](sting_plan.json) にあります。再ビルドするときは公式ページから入手し、共有の BGM フォルダへ置いてください。候補の一覧は [../README.md](../README.md#bgm-候補) です。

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
- 同じ図のソース（ナレッジ側）: [diagrams/index.md](../../diagrams/index.md)（外部 ID なし／あり）

## このディレクトリの中身

| パス | 内容 |
|---|---|
| [plan.md](plan.md) | 企画書 |
| [script.md](script.md) | 台本（読み方まで含む） |
| [build-notes.md](build-notes.md) | 制作時の手順メモ（パスは元の作業箱の絶対パスのまま） |
| [youtube.md](youtube.md) / [youtube_description.txt](youtube_description.txt) | YouTube 用のタイトル・説明文・チャプター |
| [bgm_playlist.json](bgm_playlist.json) / [sting_plan.json](sting_plan.json) | BGM の並びと、正解パートの START!! の配置 |
| [voice/](voice/) | 行 JSON、ユーザー辞書、`tts_fixes.json`、`synth.py`、モーラタイミング（`words/`） |
| [script_gen/](script_gen/) | 台本生成スクリプト |
| [thumbnail-src/](thumbnail-src/) | サムネイル HTML（a / b。採用は b） |
| [project/](project/) | HyperFrames プロジェクト（シーンソース、生成済み compositions、タイムライン、ツール） |
| [renders/](renders/) | 採用サムネイル（b）と代表フレーム（mp4 は含まない） |

含めていないもの: レンダー済み mp4、生成した音声 wav、BGM の mp3 / wav、`node_modules`、`.hyperframes` / `.media` のキャッシュ、文字起こし用の作業ファイル。

## 再ビルドの手順（概要）

詳細は [build-notes.md](build-notes.md) と [project/package.json](project/package.json) を見てください。作業箱では次の順で作りました。

1. BGM を [候補一覧](../README.md#bgm-候補) と [START!!](../README.md#正解パートの-bgmstart) の公式ページから正規ダウンロードする。
2. ローカルの VOICEVOX ENGINE 0.26.2 を起動する（speaker 3 = ずんだもん、speedScale 1.32）。ユーザー辞書は `voice/user_dict.json` をインポートする。行ごとの修正は `voice/tts_fixes.json`。
3. `python3 voice/synth.py` で行ごとの wav を `project/assets/voice/` に出す。
4. `cd project && python3 tools/make_config.py && python3 tools/scenes_v3.py && python3 tools/make_audio_request.py`
5. HyperFrames の音声付け（`audio_request.json` → `audio_meta.json`）。
6. `python3 tools/build.py` のあと、共有ツールで `pick_bgm.py` → `scenes_v3.py`（クレジット更新）→ `place_stings.py` → `make_bgm.py` → もう一度 `build.py`。
7. `npx --yes hyperframes@0.10.15 check` のあと `render`。

フォント Noto Sans JP（OFL）は `project/assets/fonts/` に同梱しています。Q4 の PNG は [diagrams/](../../diagrams/) の外部 ID の図を動画用に置いたコピーです。
