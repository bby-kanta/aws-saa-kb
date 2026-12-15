# build notes（video02 v2）

このファイルは、動画全体の音声・BGM・レンダー・公開に関する再現メモです。画面実装側の記録は [ryo/build-notes-ryo.md](ryo/build-notes-ryo.md) にあります。

## 入力

- 台本: [script.md](script.md)（43シーン、238行。`python3 .agents/skills/video-script/scripts/script_check.py videos/video02-passrole-v2` でエラー0）
- 音声: VOICEVOX ずんだもん（speaker 3）、speedScale 1.32、-16 LUFS へ正規化
- BGM: OpenTracks のプレイリスト（[bgm_playlist.json](bgm_playlist.json)）と、正解パートの Regu『START!!』（[sting_plan.json](sting_plan.json)）
- 画面: HyperFrames 0.10.15。生成済みの `project/timeline.built.json` の総尺は 1923.267 秒（32:03）

## 再現コマンド

リポジトリのルートで実行します。

```bash
python3 .agents/skills/video-script/scripts/script_check.py videos/video02-passrole-v2
PATH="$HOME/.local/ffmpeg9/bin:$PATH" python3 videos/tools/preflight_video_env.py --require-voicevox --require-bgm-dir
python3 videos/tools/synth_voice.py videos/video02-passrole-v2 --lines voice/all_lines.json --settings voice/synth_settings.json
python3 videos/tools/build_audio_meta.py videos/video02-passrole-v2
cd videos/video02-passrole-v2/project
python3 tools/scenes_v3.py
python3 tools/build.py
cd ../../..
PATH="$HOME/.local/ffmpeg9/bin:$PATH" python3 videos/tools/run_audio_pipeline.py videos/video02-passrole-v2 --only plan-stings --only plan-bgm --only make-bed
cd videos/video02-passrole-v2/project
python3 tools/scenes_v3.py
python3 tools/build.py
npm run check
mkdir -p ../renders
PATH="$HOME/.local/ffmpeg9/bin:$PATH" HF_SEGMENTED_CAPTURE=true npx --yes hyperframes@0.10.15 render --output ../renders/video02_v2_full.mp4
cd ../../..
PATH="$HOME/.local/ffmpeg9/bin:$PATH" AWS_SAA_BGM_DIR=/opt/aws-saa-assets/bgm python3 videos/tools/run_audio_pipeline.py videos/video02-passrole-v2 --only review-mp4
```

BGM の音源は OpenTracks の規約でリポジトリに入れません。`AWS_SAA_BGM_DIR` か `/opt/aws-saa-assets/bgm` に、OpenTracks から入手した音源を置きます。

draw.io の `.drawio.svg` は `<img>` として読むため、HTML 側の Web フォントが効きません。日本語を豆腐にしないため、レンダーするマシンでは `project/assets/fonts/NotoSansJP-VF.ttf` を `~/.local/share/fonts/` にコピーして `fc-cache -f` を実行し、`fc-match 'Helvetica:lang=ja'` が Noto Sans JP を返す状態にしておきます。今回のレンダー用 VM ではこの手順を済ませました。

## チェック

```bash
node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/video02-passrole-v2/project
python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/video02-passrole-v2 --review
python3 .agents/skills/ryo-hyperframes/scripts/layout_check.py videos/video02-passrole-v2/project
python3 .agents/skills/ryo-hyperframes/scripts/time_expr_check.py videos/video02-passrole-v2/project/scenes-src
python3 videos/tools/check_drawio_blocks.py videos/video02-passrole-v2/project/assets/diagrams/*.drawio.svg
```

2026-12-16 時点では、最初の3つと `time_expr_check` はエラー0、draw.io の説明ブロック検査は errors=0 / warnings=14 です。warnings は、外部 ID と Terraform の流れを説明する本文ブロックで、動画ではカメラと強調枠を使って行ごとに見せるため残しています。

`content_check.py --stage pre-render` は、box の `/workspace/hyperframes-aws` とは違うこのリポジトリ内でそのまま実行すると、古い動画にソースとして残るフォントを残りファイルと判定し、共有 BGM のパスも合いません。そのため `/tmp/aws-saa-video02-workspace` に対象動画をハードリンクで写し、`bgm/opentracks` と `bgm/sfx/opentracks/2355/track1.mp3` へのリンクを足した box 相当の配置で実行し、エラー0を確認しました。動画本体、音声、BGM、START!!、章立て、字幕と台本の一致はこの配置で検査できています。

## YouTube メタデータ

`python3 videos/tools/upload_youtube.py whoami` でチャンネル「燕プログラマー」を確認しました。`upload ... --privacy public --dry-run --skip-video-check` は、タイトル44文字、説明文2936文字 / 4954バイト、サムネイル99,345バイトで validation errors なしです。説明文は最初 5,047バイトで上限を超えたため、構成図の説明文を短くして 5,000バイト以内に収めました。

## MP4 検証

2026-12-16 に `renders/video02_v2_full.mp4` を 11分55.5秒でレンダーしました。結果は 1920×1080、30fps、32:03.300、95,772,435 bytes、映像 h264、音声 AAC 48kHz stereo です。`ffmpeg -v error -i ... -f null -` のデコードエラーはなく、30秒ごとと主要シーン境界を合わせた88枚のフレーム抽出に成功しました。2枚のコンタクトシートと、draw.io 図・正解パート・クレジットの個別フレームを目視し、真っ黒・真っ白・前のシーンの残り・字幕帯との重なりはありませんでした。シーン入りの0.2〜0.8秒は要素を順に出す演出です。

音声は integrated -13.3 LUFS、LRA 3.5 LU、true peak -1.1 dBFS、1秒以上の無音区間なしです。START!! は5か所とも直接相関ではナレーションのダッキングで低いものの、ミックス前の `bed.wav` との照合で配置を確認しました（`speech_gap_bed_correlation` は0.9952〜0.9986）。耳で聴いた確認はしていません。

`content_check.py --stage pre-upload` も、pre-render と同じ box 相当の一時配置でエラー0でした。YouTube の dry-run では MP4 95,772,435 bytes を含めて validation errors なしでした。

## YouTube へのアップロード

2026-12-16 に `python3 videos/tools/upload_youtube.py upload videos/video02-passrole-v2 --privacy public` でアップロードしました。結果は video ID `Was1xjUdi5g`、URL <https://youtu.be/Was1xjUdi5g>、Studio <https://studio.youtube.com/video/Was1xjUdi5g/edit>、privacyStatus `public`、サムネイル設定済みです。API で再確認した時点でも `privacyStatus` は `public`、`uploadStatus` は `uploaded` でした。直後は YouTube 側の processing が `processing` で、HD 化と長さの反映は処理完了待ちです。

公開 URL は [README.md](README.md)、[../README.md](../README.md)、[../../data/videos.json](../../data/videos.json)、関連トピックへ記録しました。旧版 <https://youtu.be/-Q-4HKSpflQ> は公開のまま残し、旧版へのリンクも併記しています。
