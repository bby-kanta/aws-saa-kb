# S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問

- YouTube: https://youtu.be/NfkFAN2YpBQ（公開、チャンネル: 燕プログラマー）
- 尺: 32:22（1920×1080、30 fps）
- 元にした出題: 勉強 Bot の 2026/12/07 の CloudFront の回の事前学習「CloudFront のオリジンを守る、利用者を絞る」と新しい問題 Q1〜Q5（復習 Q6〜Q8 は入れない。補強問題なし）。出題の記録は [2026-12-07](../../sets/2026-12-07-set29.md)。深掘りには図 Bot の 2026/12/09 の会話（ALB の前段に CloudFront を置く理由、SSE-KMS で何が良くなるか）も使っています
- 制作日: 2026-12-09（JST）、アップ日時: 2026-12-09 11:58（JST）。アップ直後は YouTube 側の処理待ちで「保留中」と表示され、処理が終わると公開になります
- サムネイル: 専用のサムネイルは作っていません

CloudFront に WAF を付けても、オリジンに直接アクセスできてしまえば WAF もキャッシュも通りません。S3 オリジンは OAC とバケットポリシーで、ALB オリジンはセキュリティグループの CloudFront 用マネージドプレフィックスリストとカスタムヘッダーで守る、という違いと、CloudFront の入口で利用者を絞る方法（署名付き URL / Cookie、地理的制限）を、事前学習から全5問まで通して整理した動画です。

## 構成

タイトル → 勉強 Bot の事前学習（冒頭に「エッジロケーションとは」「オリジンとは」を追加。オリジンを守る、利用者を絞る）→ Q1〜Q5（問題文 + 画面下端の5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット

いちばん厚いのは Q2 の深掘り（ALB の前段に CloudFront を置く意味、エッジで止める良さ、費用感、WAF は CloudFront と ALB の両方に置ける、WAF を2回通さない工夫）で、次が Q5 の深掘り（OAI と OAC、SSE-KMS で良くなること）です。

オリジナルの構成図には、VPC・サブネット・ENI を入れています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。S3・KMS・CloudFront だけの概念図は VPC なしのままです。図の動画用の版（PNG）は [project/assets/diagrams/](project/assets/diagrams/) に、図 Bot が描いた 10 枚の .drawio は [project/assets/diagrams/src/](project/assets/diagrams/src/) にあります。

代表フレーム:

| 場面 | フレーム |
|---|---|
| タイトル | ![タイトル](renders/frames/at-5s.jpg) |
| Q1 正解：B OAC とバケットポリシー | ![Q1正解](renders/frames/at-392s.jpg) |
| Q2 正解：D プレフィックスリストとカスタムヘッダー | ![Q2正解](renders/frames/at-1095s.jpg) |
| Q3 深掘り：署名付き URL の流れ | ![Q3深掘り](renders/frames/at-1180s.jpg) |
| Q5 深掘り：SSE-KMS で何が良くなるか | ![Q5深掘り](renders/frames/at-1775s.jpg) |
| クレジット | ![クレジット](renders/frames/at-1936s.jpg) |

## チャプター

時刻は書き出し時の実測です。説明欄用の全文は [youtube.md](youtube.md) と [youtube_description.txt](youtube_description.txt) にあります。

- 0:00 タイトル
- 0:11 事前学習：エッジとオリジン、オリジンを守る、利用者を絞る
- 5:12 Q1：S3を CloudFront 経由だけで読ませる方法は？
- 6:29 Q1 正解：B OAC とバケットポリシー
- 7:12 Q1 深掘り：ほかの選択肢を1つずつ切る
- 8:43 Q2：ALB への直接アクセスを止めるには？
- 9:56 Q2 正解：D プレフィックスリストとカスタムヘッダー
- 11:02 Q2 深掘り：ALB の前段に CloudFront を置く意味から、WAF の二重通過まで
- 16:57 Q3：有料会員だけに HLS 動画を配信するには？
- 18:08 Q3 正解：A 署名付き Cookie
- 18:55 Q3 深掘り：URL と Cookie の流れを比べる
- 21:34 Q4：国単位で配信を止めるには？
- 22:48 Q4 正解：C geo_restriction
- 23:34 Q4 深掘り：price_class・Route 53・ALB との違い
- 24:48 Q5：SSE-KMS のバケットを CloudFront から読むには？
- 26:10 Q5 正解：B OAC に切り替え、2つのポリシーで許可
- 27:20 Q5 深掘り：OAI と OAC、SSE-KMS で良くなること
- 31:11 まとめ

## クレジット

- ナレーション: VOICEVOX:ずんだもん（話速 約 1.32）
- BGM（プレイリスト。1曲を最後まで流してから次へ）:
  - Make a field Music『ちゅーとりある！』（[OpenTracks 5560](https://opentracks.com/bgm/detail/5560)）
  - 鷹尾まさき『探偵は喫茶にいる的なBGM』（[OpenTracks 2513](https://opentracks.com/bgm/detail/2513)）
  - ゆうり『かんがえごと』（[OpenTracks 8794](https://opentracks.com/bgm/detail/8794)）
  - 稿屋 隆『WILD BOYS』（[OpenTracks 351](https://opentracks.com/bgm/detail/351)）
  - いまたく『やる気がでまへん』（[OpenTracks 9386](https://opentracks.com/bgm/detail/9386)）
  - 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（[OpenTracks 2591](https://opentracks.com/bgm/detail/2591)）
  - 鷹尾まさき『森の小さな楽団的なBGM01』（[OpenTracks 4925](https://opentracks.com/bgm/detail/4925)）
  - Tenkichi『たんさくにっき』（[OpenTracks 5705](https://opentracks.com/bgm/detail/5705)）
  - ハヤシユウ『一緒に遊ぼう』（[OpenTracks 1731](https://opentracks.com/bgm/detail/1731)）
  - シンシンワダ『サーカスがやってきた！街のBGM』（[OpenTracks 2138](https://opentracks.com/bgm/detail/2138)）
- 正解パート: Regu『START!!』（[OpenTracks 2355](https://opentracks.com/bgm/detail/2355)）

音源ファイルは OpenTracks の規約で再配布できないため、このリポジトリには置いていません。並びと開始時刻は [bgm_playlist.json](bgm_playlist.json) と [sting_plan.json](sting_plan.json) にあります。再ビルドするときは公式ページから入手し、共有の BGM フォルダへ置いてください。候補の一覧は [../README.md](../README.md#bgm-候補) です。

## 関連トピック・出題記録

- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](../../topics/cloudfront-origin-protection.md)
- [Amazon CloudFront](../../topics/cloudfront.md)
- [AWS WAF](../../topics/waf.md)
- [S3 バケットポリシーと経路の制限](../../topics/s3-bucket-policy.md)
- [S3 の暗号化（SSE-S3 と SSE-KMS）](../../topics/s3-encryption.md)
- [セキュリティグループとネットワーク ACL](../../topics/security-groups-nacl.md)
- 出題の記録: [2026-12-07](../../sets/2026-12-07-set29.md)
- 同じ図のソース（ナレッジ側）: [diagrams/index.md](../../diagrams/index.md)（CloudFront の事前学習・解説の図、ALB の前段に CloudFront、SSE-KMS の2枚）

## このディレクトリの中身

| パス | 内容 |
|---|---|
| [sources.md](sources.md) | ソース一覧（承認済み） |
| [plan.md](plan.md) | 企画書 |
| [script.md](script.md) | 台本（読み方まで含む） |
| [build-notes.md](build-notes.md) | 制作時の手順メモ（パスは元の作業箱の絶対パスのまま） |
| [youtube.md](youtube.md) / [youtube_description.txt](youtube_description.txt) | YouTube 用のタイトル・説明文・チャプター |
| [make_youtube.py](make_youtube.py) | youtube.md と youtube_description.txt の生成 |
| [bgm_playlist.json](bgm_playlist.json) / [sting_plan.json](sting_plan.json) | BGM の並びと、正解パートの START!! の配置 |
| [voice/](voice/) | 行 JSON、ユーザー辞書、`tts_fixes.json`、`synth.py`、読み確認用のスクリプト、モーラタイミング（`words/`） |
| [script_gen/](script_gen/) | 台本生成スクリプト |
| [tools_v3/](tools_v3/) | 問題文の抽出、KB の図 SVG の PNG 化 |
| [stt/](stt/) | 読みの文字起こし確認（whisper-small） |
| [project/](project/) | HyperFrames プロジェクト（シーンソース、生成済み compositions、タイムライン、ツール、図） |
| [renders/frames/](renders/frames/) | 代表フレーム（mp4 は含まない） |

含めていないもの: レンダー済み mp4、生成した音声 wav、BGM のミックス（`project/assets/bgm/bed.wav`）と mp3、フォント（Noto Sans JP、OFL。前回の動画の [project/assets/fonts/](../video02-passrole/project/assets/fonts/) と同じもの）、`node_modules`、`.hyperframes` / `.media` のキャッシュ、ログ、図の確認用の縮小画像。

## 再ビルドの手順（概要）

詳細は [build-notes.md](build-notes.md) と [project/package.json](project/package.json) を見てください。作業箱では次の順で作りました。

1. 台本 `script_gen/scenes_pre.py`・`scenes_q.py` → `python3 script_gen/gen_script.py` → `python3 voice/yomi_check.py` → `python3 script_gen/yomi_section.py`。
2. BGM を [候補一覧](../README.md#bgm-候補) と [START!!](../README.md#正解パートの-bgmstart) の公式ページから正規ダウンロードする。フォント Noto Sans JP を `project/assets/fonts/` に置く。
3. ローカルの VOICEVOX ENGINE を起動する（speaker 3 = ずんだもん、speedScale 1.32）。ユーザー辞書は `voice/user_dict.json`（`python3 voice/register_dict.py`）。行ごとの修正は `voice/tts_fixes.json`。
4. `python3 voice/synth.py` で行ごとの wav を `project/assets/voice/` に出す。
5. `cd project` で `python3 tools/make_config.py` → `python3 tools/make_audio_request.py` → HyperFrames の音声付け（`audio_request.json` → `audio_meta.json`）→ `python3 tools/scenes_v4.py` → `python3 tools/build.py`。
6. 共有ツールで `../../tools/place_stings.py --video ..` → `../../tools/make_bgm.py --video ..` → もう一度 `python3 tools/build.py`。
7. `npx --yes hyperframes@0.10.15 check` のあと、レンダー前のチェックスクリプト `python3 /workspace/bot-ci/toshimitsu_check.py --stage pre-render` を通し、`render`。
8. `python3 verify.py`、`python3 verify_sting_mp4.py`、`python3 make_youtube.py`。
