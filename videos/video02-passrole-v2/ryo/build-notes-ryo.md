# build notes（りょう、video02 v2）

## 依頼と入力の確認

- 依頼: ユーザーがこのセッションで直接「video2をリメイクしてYoutubeに公開でアップロードして。スキルで台本のブラッシュアップはしてね」と指示した。`ryo_request.md` はないため、この直接指示を依頼文として扱った。台本のブラッシュアップが明示されていたため、`script.md` は記録として固定済みのv2台本に対し、ユーザーの依頼に沿って表現だけを整えた。
- 入力: [../script.md](../script.md)、[../script_gen/scenes_data.py](../script_gen/scenes_data.py)、`project/assets/diagrams/` の3枚の `.drawio.svg`、VOICEVOX の語タイミング。参照プロジェクトは `videos/video04-vpc-network-basics/project/` と旧版 `videos/video02-passrole/project/`。
- 台本精査: 章立て、問題→カウントダウン→正解→陥りやすいポイント→深掘りの順、選択肢と正解、Principal/Condition、MFA、外部ID、ABAC、Terraform 名の矛盾を確認した。TODO、ダミー、セット番号、個人名はない。`q05b-02` の言い回しだけを整え、`script_check.py` は43シーン・238行・エラー0。

## 画面と図の設計

- 事前学習、問題、正解、陥りやすいポイント、深掘りのHTML画面は、共通デザインのカード・チップ・コード枠と、VPC→サブネット→EC2/Lambda＋ENI のHTML図で組んだ。
- 実務の構成が中心の `q02d3`、`q04d1`、`q04d2` だけ `.drawio.svg` を全幅パネルで使い、ナレーション行ごとにカメラ矩形と `.v-hl` を切り替える。PNG には変換していない。
- `q04d3` は Principal と Condition の使い分けをHTMLの比較カードと判断表にした。`q01d2` は権限ポリシーと信頼ポリシーをTerraform風の2カードで比べた。
- `ryo/design.json` に43シーンの `on_screen_text`、使用図、figure cues を記録した。座標は draw.io データの図形位置から計算し、目測の座標表は使っていない。レビューで `q02d3-05/06` のズームが弱く、上に切れかけの図が見えたため、下端に合う矩形 `[20,382,1060,421]` に直した。これより寄ると全体表示の2倍を超えるため、左の一覧だけへ寄る案はルール上使えない。

## 実装

- `project/tools/make_config.py` をv2の43シーン・238行に合わせ、`q01t`〜`q05t` を問題文の下に重ねるオーバーレイとして生成するようにした。
- `project/tools/scenes_v3.py` と `project/tools/scenekit.py` をv2用に改修した。draw.io パネルに複数の強調枠を出し分ける仕組みを足し、カメラ計算は画像端でクランプする。3つの draw.io シーンのカメラと強調枠は `ryo/design.json` の `figure_cues` から生成する。
- VPC／サブネットのラベルは枠内に入れ、矢印は直角のエルボに統一した。ズームは全体表示の2倍以内にし、ズーム中は強調枠を即時表示する。
- 等幅フォントの日本語が豆腐になったため、`.k-mono` と `.v-code` のフォントスタックに `"Noto Sans JP"` を足した。draw.io の `<img>` 内の日本語は HTML の Web フォントが効かないため、レンダー用マシンの fontconfig にも Noto Sans JP を入れた。
- `crd` はBGM確定後に `bgm_playlist.json` の実データから曲名を生成する。初回ビルド時だけ尺確定用の仮クレジットを使い、最終ビルドでは作り直した。

## 再生成コマンド

```bash
cd videos/video02-passrole-v2/project
python3 tools/make_config.py
python3 tools/scenes_v3.py
python3 tools/build.py
npm run check
```

音声語タイミングを作り直したときは、先にリポジトリルートで `python3 videos/tools/build_audio_meta.py videos/video02-passrole-v2` を実行する。BGM を変えたときは `run_audio_pipeline.py` の `plan-stings`・`plan-bgm`・`make-bed` を実行してから、`scenes_v3.py` と `build.py` をやり直す。

## 照合結果

- シーン数: 43（台本どおり）
- ナレーション行: 238（`timeline.config.json` の captions と `audio_meta.json` の voices が一致）
- 総尺: 1923.267 秒（32:03）
- 章: タイトル → 事前学習 → Q1〜Q5 と各正解・深掘り → まとめ。YouTube 用章立ては `make_youtube.py` が `timeline.built.json` から生成する
- 問題文と選択肢: `voice/questions.json` からカードを生成し、`content_check.py` で台本との一致を確認
- `audio_meta.json`: 実音声から生成した確定版。仮ではない

## チェック結果と残した警告

- `time_expr_check`: 0 error(s), 552 expression(s)
- `layout_check`: 0 errors
- `overflow_check`: 0 errors
- `hyperframes check`: 0 error(s), 199 warning(s)
- `content_check`（stage=devin）: 0 error(s)
- `check_drawio_blocks`: errors=0, warnings=14

`hyperframes check` の警告は、ナレーションの説明中に画面が3秒を超えて静止する `dead_stretch` と、補助ラベルや集計チップの 28px 未満の文字が中心だった。説明に合わせて順に出る画面であり、字幕は全行に出るため、意図した静止として残した。文字はルールの最低 23px を満たし、`layout_check` と `overflow_check` ではエラーがない。

draw.io の warnings は、外部IDやTerraformの流れを説明する本文ブロックに対する候補だった。構造要素だけに削ると台本の説明対象が消えるため残し、動画側では行ごとのズームと強調で読む場所を示す。

## スナップショットとレビュー

- `snapshot --review`: beats 6枚、phone 6枚、seam 42枚を確認。seam は6枚の montage にまとめて全件を見た。
- 各シーンの `snapshot --composition <id> --frames 5`: 43枚の contact sheet を確認。
- 個別に開いたコマとレビュー表は [review.md](review.md) に記録した。

## 逸脱・懸念・box側の作業

- `ryo_request.md` がない点は上記のとおり。ユーザーの直接指示を仕様として扱った。
- MP4全体のレンダー、MP4自体の映像・音声検証、YouTubeアップロードは [../build-notes.md](../build-notes.md) に記録した。
