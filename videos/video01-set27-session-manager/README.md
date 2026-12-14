# 踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限

- YouTube: https://youtu.be/P4zVW7v3yrU（公開前）
- 尺: 23:52（1920×1080、30 fps）
- 元にした出題: [Set 27（2026-12-05）](../../sets/2026-12-05-set27.md)（レッスン付き、5問すべて。補強問題なし）
- 制作日: 2026-12-06（JST）、アップ日: 2026-12-07（JST）

プライベートサブネットの EC2 に、踏み台も 22 番の受信ルールも SSH 鍵もなしで入る構成を、勉強 Bot の事前学習からセット27の全5問まで通して整理した動画です。

![サムネイル](renders/thumbnail_v2.png)

## 構成

タイトル → 勉強 Bot の事前学習（5分レッスン「踏み台なしでインスタンスに入る」）→ Q1〜Q5（問題文 + 画面下端の5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット

オリジナルの構成図には、VPC・サブネット・ENI を入れています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。

代表フレーム:

| 場面 | フレーム |
|---|---|
| タイトル | ![タイトル](renders/frames/ttl_0009.53s.png) |
| 事前学習（NAT のないサブネットとエンドポイント） | ![事前学習](renders/frames/l03_0138.47s.png) |
| Q1 の5秒カウントダウン | ![カウントダウン](renders/frames/q1t_count_0333.33s.png) |
| Q2 正解（インターフェイス型エンドポイント） | ![Q2](renders/frames/q2b_0555.90s.png) |
| Q5 正解（ゲートウェイ型エンドポイント） | ![Q5](renders/frames/q5b_1295.87s.png) |

## チャプター

時刻は書き出し時の実測です。説明欄用の全文は [youtube.md](youtube.md) と [youtube_description.txt](youtube_description.txt) にあります。

- 0:00 タイトル／事前学習：踏み台構成の3つの課題
- 0:42 事前学習：Session Managerの仕組み
- 1:36 事前学習：NATのないサブネットにはエンドポイント
- 2:19 事前学習：誰が入れるか、何を記録するか
- 2:56 事前学習：EC2 Instance Connectエンドポイントとの違い
- 3:25 事前学習：実際の会社だと
- 4:03 事前学習：3行まとめ
- 4:35 Q1：踏み台なしでEC2に入る構成は？（正解 C）
- 5:37 Q1 正解：C Session Manager
- 6:05 Q1 陥りやすいポイント
- 6:50 Q1 深掘り
- 7:30 Q2：マネージドノードに出てこない原因は？（正解 B）
- 8:38 Q2 正解：B インターフェイス型エンドポイント3つ
- 9:16 Q2 陥りやすいポイント
- 9:51 Q2 深掘り
- 10:51 Q3：コマンドの記録はどこに残す？（正解 D）
- 11:39 Q3 正解：D セッションログ
- 12:18 Q3 陥りやすいポイント
- 13:28 Q3 深掘り（TLS、Traffic Mirroring、終端の原則）
- 17:13 Q4：開発チームだけdevに入れるには？（正解 B）
- 18:21 Q4 正解：B リソースタグで絞る
- 18:53 Q4 陥りやすいポイント
- 19:34 Q4 深掘り
- 20:10 Q5：プライベートからS3へ、課金機器なしで届くには？（正解 A）
- 21:12 Q5 正解：A ゲートウェイ型エンドポイント
- 21:36 Q5 陥りやすいポイント
- 22:09 Q5 深掘り
- 22:50 まとめ

## クレジット

- ナレーション: VOICEVOX:ずんだもん（話速 約 1.32）
- BGM: 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（[OpenTracks 2591](https://opentracks.com/bgm/detail/2591)）
- BGM（正解パート）: Regu『START!!』（[OpenTracks 2355](https://opentracks.com/bgm/detail/2355)）

音源ファイルは OpenTracks の規約で再配布できないため、このリポジトリには置いていません。再ビルドするときは公式ページから必要なトラックを入手し、`AWS_SAA_BGM_DIR` が指す場所に置いてください。2591の記録は [project/assets/bgm/opentracks/SOURCE.md](project/assets/bgm/opentracks/SOURCE.md) にあります。

以降の動画の BGM は [候補一覧](../README.md#bgm-候補) からプレイリスト再生しますが、この動画（セット27）の曲は 2591 の 1 曲ループのまま変えません。

## 関連トピック・セット

- [踏み台なしのインスタンス接続（Session Manager）](../../topics/ssm-session-manager.md)
- [TLS と終端する場所（中身を取れる場所）](../../topics/tls-termination.md)
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](../../topics/vpc-endpoints.md)
- [AWS CloudTrail（API の操作履歴）](../../topics/cloudtrail.md)
- [VPC フローログ](../../topics/vpc-flow-logs.md)
- [VPC Traffic Mirroring](../../topics/traffic-mirroring.md)
- [IAM ロールとインスタンスプロファイル](../../topics/iam-roles.md)
- [ポリシーの評価と条件キー](../../topics/iam-policy-evaluation.md)
- [フェデレーションと IAM Identity Center](../../topics/identity-federation.md)
- [Set 27 の出題記録](../../sets/2026-12-05-set27.md)
- 同じ図のソース（ナレッジ側）: [diagrams/index.md](../../diagrams/index.md)

## このディレクトリの中身

| パス | 内容 |
|---|---|
| [plan.md](plan.md) | 企画書（最終 v4）。履歴として [plan_v3.md](plan_v3.md) / [plan_v2.md](plan_v2.md) も残してある |
| [script.md](script.md) | 台本（最終 v5。読み方まで含む） |
| [build-notes.md](build-notes.md) | 制作時の手順メモ（パスは元の作業箱の絶対パスのまま） |
| [youtube.md](youtube.md) / [youtube_description.txt](youtube_description.txt) | YouTube 用のタイトル・説明文・チャプター |
| [voice/](voice/) | 行 JSON、ユーザー辞書、`tts_fixes.json`、`synth.py`、モーラタイミング（`words/`） |
| [script_gen/](script_gen/) | 台本生成スクリプト |
| [thumbnail-src/](thumbnail-src/) | サムネイル HTML（v2） |
| [project/](project/) | HyperFrames プロジェクト（シーンソース、生成済み compositions、タイムライン、ツール） |
| [renders/](renders/) | サムネイルと代表フレーム（mp4 は含まない） |

含めていないもの: レンダー済み mp4、生成した音声 wav、BGM の mp3 / wav、`node_modules`、`.hyperframes` / `.media` のキャッシュ、旧版の台本（`script_v1.md`）と旧タイムライン。

## 再ビルドの手順（概要）

詳細は [build-notes.md](build-notes.md) と [project/package.json](project/package.json) を見てください。作業箱では次の順で作りました。

1. [OpenTracks 2591](https://opentracks.com/bgm/detail/2591) のトラック2と [OpenTracks 2355](https://opentracks.com/bgm/detail/2355) のトラック1を正規ダウンロードし、`<BGMルート>/opentracks/2591/track2.mp3` と `<BGMルート>/opentracks/2355/track1.mp3` に置く。`AWS_SAA_BGM_DIR` に `<BGMルート>` を設定する。
2. ローカルの VOICEVOX ENGINE 0.26.2 を起動する（speaker 3 = ずんだもん、speedScale 1.32）。ユーザー辞書は `voice/user_dict.json` をインポートする。
3. リポジトリのルートで `python3 videos/tools/run_audio_pipeline.py videos/video01-set27-session-manager` を実行する。行ごとの wav、`audio_meta.json`、最新の `timeline.built.json`、START!!の配置、BGMプレイリスト、`project/assets/bgm/bed.wav` が作られる。
4. `cd videos/video01-set27-session-manager/project && python3 tools/build.py` で `compositions/`・`index.html`・`timeline.built.json` を生成する。シーンの元ファイルを変える場合は、その前に `python3 tools/scenes_v2.py` を実行する。
5. `npx --yes hyperframes@0.10.15 check` のあと `render`。

フォント Noto Sans JP（OFL）は `project/assets/fonts/` に同梱しています。図ファイルのうち SVG は [diagrams/](../../diagrams/) と同じ図のコピー、PNG は動画用に書き出したものです。
