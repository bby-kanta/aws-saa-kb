# 解説動画

AWS SAA 学習の解説動画（HyperFrames のソースと YouTube の URL）を置く場所です。勉強 Bot のセットと事前学習、図 Bot の図を材料に作ります。

新しい動画ができたら、このディレクトリにソースを追加し、関連する `topics/` とセット記録へ相互リンクします。セット記録（`sets/`）は `export_kb.py` が再生成するので、手で書かず `data/videos.json` に追記します。

## 一覧

| 動画 | セット | 尺 | YouTube |
|---|---|---|---|
| [踏み台なしでEC2に入る｜Session Managerのつなぎ方・コマンド記録・権限](video01-set27-session-manager/README.md) | [Set 27](../sets/2026-12-05-set27.md) | 23:52 | [youtu.be/rrklHyVG0Fk](https://youtu.be/rrklHyVG0Fk)（非公開） |
| [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](video02-passrole-v2/README.md) | [2026-11-16](../sets/2026-11-16-set8.md)、[2026-12-06](../sets/2026-12-06-set28.md) | 32:03 | [youtu.be/Was1xjUdi5g](https://youtu.be/Was1xjUdi5g)（公開） / [旧版](https://youtu.be/-Q-4HKSpflQ) |
| [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](video03-cloudfront/README.md) | [2026-12-07](../sets/2026-12-07-set29.md) | 32:22 | [youtu.be/NfkFAN2YpBQ](https://youtu.be/NfkFAN2YpBQ)（公開） |
| [CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問](video04-vpc-network-basics/README.md) | 特別回（セットなし。[VPC ネットワーク基礎](../topics/vpc-basics.md)） | 46:52 | [youtu.be/-AvFs24zhHA](https://youtu.be/-AvFs24zhHA)（公開） / [旧版](https://youtu.be/xxKSO-Z9ggE) |

## 置き方（今後の動画でも同じ）

1. `videos/<slug>/` を作り、再ビルドに必要なソース（企画・台本・シーンコード・ツール・音声行 JSON・ユーザー辞書・制作ノート）と、この動画用の `README.md` を置く。
2. README にはタイトル、YouTube の URL（公開前ならその旨）、尺、構成、チャプター、クレジット、再ビルド手順を書く。
3. 実装が終わった時点で `retrospective.md` の初版を置き、レンダー・公開後の気づきも同じファイルに足す（下の「振り返り」）。
4. 関連する `topics/` に「解説動画」欄を足し、こちらからもトピックへリンクする。トピックの「関連トピック」欄には動画へのリンクを書かない（片方向リンクの検査はトピック同士だけが対象）。
5. `data/videos.json` に `set_id` とパスを追記する（`export_kb.py` が `sets/` の「解説動画」欄に出す）。
6. `index.md` の案内と、この一覧表を更新する。

レンダー済みの mp4、生成した音声 wav、OpenTracks の音源ファイルは置きません（音源の再配布は規約でできないため、入手先だけを記します）。公開リポジトリなので、トークンやアカウント ID も書きません。

## 企画と台本（plan.md、script.md）

企画書と台本は、スキル [`video-script`](../.agents/skills/video-script/SKILL.md) のフォーマットで書きます。中身は企画と台本の段階で勘太さんと詰め、台本は `script_check.py` でエラー 0 にしてから依頼します。

## 実装の依頼（ryo_request.md）

りょうへの実装依頼は [REQUEST_GUIDE.md](REQUEST_GUIDE.md) に沿って書きます。渡すのは台本と依頼文（あれば実務パートの `.drawio.svg`）で、各シーンの画面と図の設計（`ryo/design.json`）はりょうが台本から書きます。台本の写しや、スキルにある共通の条件は依頼文に入れません。

## 振り返り（retrospective.md）

各動画フォルダに `retrospective.md` を置きます。りょうが実装からレンダー・サムネイルまでを終えた時点で初版を書き、公開後の気づきがあれば追記します。`build-notes.md` は再ビルド手順、`retrospective.md` は次回の改善用です。長い日記や作業ログの写しにせず、次回の企画・台本・依頼・ルールを変えるための事実と原因を短く書きます。

次の見出しを使います。

```markdown
# 振り返り

## 時間がかかった作業
- 何に時間・トークンがかかったか。原因は台本・設計・図・ツール・レビューのどこにあったか。

## 台本・設計へのフィードバック
- 次回の企画・台本・`design.json` で変えること。曖昧だった指定、不足していた情報、多すぎた情報。

## ルール・手順へのフィードバック
- 不要・過剰だったルール、逆に必要だったルール。

## 実装・レビューで詰まった点
- エラー、見た目、図、字幕、尺などで直しにくかったこと。

## box 側の気づき（音声・BGM・レンダー・公開）
- 実装時は未実施なら「未実施」と書き、完了後に追記する。
```

次の動画でも起きそうな詰まりどころは、[`.agents/skills/ryo-hyperframes/references/pitfalls.md`](../.agents/skills/ryo-hyperframes/references/pitfalls.md) に要点だけ移します（スキルの変更なので、勘太さんと合意してから）。ルールとして決まったものは `diagram-rules.md` か SKILL.md に移します。新しい動画の企画・台本・依頼では、過去の `retrospective.md` を全部読むかわりに `pitfalls.md` を読みます。

## 台本精査

実装だけでなく、音声合成やレンダリングに入る前にも `script.md` を全部読んで内容を確かめます。確かめる観点は `.agents/skills/ryo-hyperframes/SKILL.md` の手順 4「台本精査」と同じです。問題があれば制作に進まず、直し方と影響範囲を先に報告します。

## BGM 候補

音源は OpenTracks（旧 DOVA-SYNDROME）から公式ダウンロードする。試聴用の YouTube からは取らない。音源ファイル自体はこのリポジトリに置かない（再配布は規約でできないため、入手先だけを記す）。

今後の動画では、1 曲をループしない。制作前に候補をランダム順に並べ、各曲を最後まで流して 2.5 秒のクロスフェードで次の曲へつなぐ（プールを使い切るまで繰り返しなし。尺が足りなければ同じ曲が連続しないよう再シャッフル）。並びと開始時刻は各動画の `bgm_playlist.json` に残し、説明欄のクレジットは実際に使った曲をすべて載せる。発話中は約 −18 dB にダッキングする。

| 曲 | 作曲 | OpenTracks | 備考 |
|---|---|---|---|
| ちょっと忘れ物をしちゃった的なBGM | 鷹尾まさき | [2591](https://opentracks.com/bgm/detail/2591) | 非ループ。セット27（video01）で 1 曲ループとして使用。この動画は変えない |
| たんさくにっき | Tenkichi | [5705](https://opentracks.com/bgm/detail/5705) | 非ループ、5:57。2017-01-11 公開 |
| かんがえごと | ゆうり（Yuli Audio Craft） | [8794](https://opentracks.com/bgm/detail/8794) | 非ループ |
| サーカスがやってきた！街のBGM | シンシンワダ | [2138](https://opentracks.com/bgm/detail/2138) | ループ素材だが、プレイリストでは 1 回だけ最後まで流す |
| ちゅーとりある！ | Make a field Music | [5560](https://opentracks.com/bgm/detail/5560) | 非ループ |
| 一緒に遊ぼう | ハヤシユウ | [1731](https://opentracks.com/bgm/detail/1731) | 非ループのトラック1 |
| やる気がでまへん | いまたく | [9386](https://opentracks.com/bgm/detail/9386) | 声と重なりにくいトラック2（非ループ） |
| 探偵は喫茶にいる的なBGM | 鷹尾まさき | [2513](https://opentracks.com/bgm/detail/2513) | 2021 ReMIX の非ループ |
| 森の小さな楽団的なBGM01 | 鷹尾まさき | [4925](https://opentracks.com/bgm/detail/4925) | 非ループ |
| WILD BOYS | 稿屋 隆 | [351](https://opentracks.com/bgm/detail/351) | 2016年再ミックス。ループ素材だが 1 回だけ流す |

入れてない曲: Rainy Day Games / The Green Orbs（参考 https://youtu.be/ZcoMqIQfbPA）。公式入手先は [YouTube Audio Library](https://www.youtube.com/audiolibrary) で、Studio へのログインが必要なため未収録。

## 正解パートの BGM（START!!）

各問で、問題文とカウントダウンから正解発表へ切り替わった瞬間に、正解パートの BGM として START!! を最後まで流す（途中で切らない）。通常のプレイリスト BGM はその間フェードアウトして一時停止し、START!! が終わったら停止位置から再開する。START!! も −16 LUFS で、発話中は通常 BGM と同じく約 −18 dB にダッキングする。ナレーションの追加遅延はしない。正解パートが 16 秒より短くても次のシーンにはみ出してよい。次の問題の START!! と重なるときだけ切り詰める。

| 曲 | 作曲 | OpenTracks | 備考 |
|---|---|---|---|
| START!! | Regu | [2355](https://opentracks.com/bgm/detail/2355) | 約 16.12 秒のジングルをフル再生。参考動画: [youtu.be/yPbs__l4aZM](https://youtu.be/yPbs__l4aZM) |

## box でのチェック（フルレンダー前・アップロード前）

動画のルールは `.agents/skills/ryo-hyperframes/scripts/` の3つのスクリプトと `hyperframes check` で確かめます。りょうのレビュー（`ryo-hyperframes` スキルのレビュー A）と同じスクリプトで、box ではその上に `content_check.py --stage` で box 側のルールを足します。どれも読み取り専用で、エラーが出たら終了コード 1 です。

| いつ | content_check の stage | 足されるルール |
|---|---|---|
| フルレンダーの前 | `--stage pre-render` | BGM と音声 wav の実ファイルと長さ、`index.html` が参照するファイル、クレジット、START!! の配置（問題数ぶん・16 秒・切れない）、音声設定（ずんだもん・1.32 倍）、章立て（タイトル→事前学習→Q1〜QN と正解→まとめ、題名に｜）、`script.md` と `voice/all_lines.json` にセット番号がない、図の形式（video05 以降の `project/assets/diagrams/` は `.drawio.svg`。PNG だけの図、draw.io のデータが入っていない SVG、PNG を使うシーンは不可。video01〜04 は対象外）、作業フォルダのルール（この動画のフルレンダー 0 回、試作と本番は各 1 本まで、古い動画に動画・素材が残っていない、`bgm/samples` が空、BGM プールと START!! が残っている、古い動画の台本・ビルドノート・概要欄が残っている） |
| アップロードの前と3日ごとの見回り | `--stage pre-upload` | pre-render のルール＋概要欄（章がタイムラインと同じ、使った BGM・START!!・VOICEVOX のクレジット、余計な BGM 行がない）、サムネイル（1280×720 の PNG、2MB 以下、`thumbnail.json`）、フルレンダーは 1 回まで |

作業フォルダは、動画フォルダの親（`/workspace/hyperframes-aws`）として扱います。もう一度フルレンダーするときは、勘太さんが承認した理由を `videoNN/rerender_ok.txt` に1行（`YYYY-MM-DD 理由`）足すと、1行ごとに上限が1回増えます。KB の作業ツリーとブランチを変えずに origin/main の版を使うには、一時フォルダへ取り出して実行します。

```bash
KB=/home/box/study/aws-saa-kb; S=.agents/skills/ryo-hyperframes/scripts; T=$(mktemp -d)
V=/workspace/hyperframes-aws/videoNN-xxx
git -C $KB fetch -q origin
for f in content_check.py layout_check.py overflow_check.mjs; do git -C $KB show origin/main:$S/$f > $T/$f; done
git -C $KB show origin/main:.agents/skills/ryo-aws-diagram/scripts/diagram_check.py > $T/diagram_check.py   # content_check の図の形式チェックが使う（なくても origin/main から読む）
python3 $T/content_check.py $V --stage pre-render   # アップロード前は --stage pre-upload
python3 $T/layout_check.py $V/project              # 図の大きさ・線・矩形、ズーム 2 倍まで、1.2 倍超の強調枠、カメラ 0.8 秒以上と 1 倍への戻り、23px、図の横の要約カード
node $T/overflow_check.mjs $V/project              # 文字のはみ出し、同じ種類の箱の重なり、画面外
# hyperframes check は .hyperframes/ を書くので、一時コピーで実行する（素材は symlink）。版は project/package.json に合わせる
H=$T/project; mkdir -p $H/assets
for f in $V/project/* $V/project/.[!.]*; do case ${f##*/} in assets|.hyperframes|'.[!.]*') ;; *) cp -RP "$f" $H/ ;; esac; done
for a in $V/project/assets/*; do [ -e "$a" ] && ln -s "$a" $H/assets/; done
(cd $H && npx --yes hyperframes@0.10.15 check)
```

見るのは今作っている動画だけです。古い動画はルールができる前に作ったものなので、エラーが出ても直しません。どれかでエラーが出たら、レンダーやアップロードはせずに直すか報告します。

## 長編レンダリング前の事前確認

長編の HyperFrames render や音声パイプラインを始める前に、リポジトリルートで `videos/tools/preflight_video_env.py` を実行します。ffmpeg と Node.js が PATH 上で必要なバージョンか、VOICEVOX engine に接続できるか、BGM 音源ディレクトリがあるか、VOICEVOX engine やほかの処理が CPU を使い続けていないかを確かめます。

```bash
# 例: VOICEVOX と BGM を使う動画
python3 videos/tools/preflight_video_env.py --require-voicevox --require-bgm-dir
```

preflight では長編render用に ffmpeg 9 系と Node.js 22 系を既定の最低バージョンにしています。手元で別の場所に入っているときは、先に PATH を通してから実行してください。

## draw.io 説明ブロックとオレンジ線の検査

draw.io ソースを新規作成または編集したときは `videos/tools/check_drawio_blocks.py` で説明専用ブロックとオレンジ線のずれ候補を確認します。

```bash
python3 videos/tools/check_drawio_blocks.py diagrams/video04-*.drawio.svg
```

「実際の会社だと」「公式の決まり」のような明示的な説明ブロックは error です。長い本文や句点のある説明文は warning なので、リソース名・CIDR・通信方向などの構造要素か、説明だけの文章かを目視で判断します。

オレンジ線については、source/target に接続されていない接続線、存在しない cell を指す接続線、図形の辺ではなく内側や外側を指す接続位置、dx/dy 補正のある接続位置、本文の右端より大きく短いタイトル下の水平線、上下左右の余白が不均等な強調枠を warning にします。線の意味までは判定できないため、warning が出た箇所は PNG を開いて目視で判断します。このチェッカーは推測ベースなので、warning だけでは違反と決めません。

## ショートの音声（ささやき声と効果音）

ショートはまず BGM なしの mp4 を作り、公開するときは `videos/tools/mix_bgm_into_video.py` で OpenTracks の BGM をミックスします。

ショートは `videos/shorts/sNN-<topic>/` に置き、台本は `video-script` の `references/short-format.md`、制作（声・縦の画面・効果音・レンダー）はスキル `ryo-shorts` で行います。mp4 は勘太さんの Mac の `~/aws-saa-kb-shorts/` に保存し、リポジトリには置きません。

- **ささやき声**: `voice/synth_settings.json` の `voice_overrides` で、テーマの行（`hook-*`）だけ声を変えます。スタイルは名前で書き、`synth_voice.py` が VOICEVOX の `/speakers` から id を引きます（id は engine の版で変わることがあるため）。

  ```json
  "voice_overrides": [{"prefix": "hook-", "character": "ずんだもん", "style": "ささやき", "speed_scale": 1.32}]
  ```

- **効果音**: 台本のカット一覧の「効果音」の列から `plan_sfx.py` が再生時刻を `sfx_plan.json` に書き、`make_sfx_bed.py` が 1 本の WAV（`project/assets/sfx/bed.wav`）にします。種類は `whoosh` `pop` `hit` `ding` `buzz` `zoom` で、種類ごとのファイルは効果音キット（JSON）に書きます。実装で動きを足したときの効果音は、台本を書き換えずに `sfx_extra.json`（`{"c02": "`ding` @c02-01+0.45"}` の形）に書きます。`audio_pipeline.json` の `sfx` で、`run_audio_pipeline.py` からまとめて動かせます。

  ```json
  "sfx": {"enabled": true, "kit": "../sfx_kit.json", "audio_root": "${AWS_SAA_SFX_DIR}"}
  ```

- 効果音は [効果音ラボ](https://soundeffect-lab.info/agreement/) から取ります（商用・収益化した YouTube で利用可、クレジット不要）。キットは [`shorts/sfx_kit.json`](shorts/sfx_kit.json)（6 種類×2 個）です。BGM と同じく、音源ファイルはリポジトリに置かず、キットの `url`（載っているページ）と `file` を見て `$AWS_SAA_SFX_DIR/soundeffect-lab/` にダウンロードします。キットの `trim_start_s` は鳴り始めを合図に合わせるための頭の切り詰め、`max_s` は長い余韻の切り詰めです。効果音を使った作品を Content ID に登録することは規約で禁止されています。
- テスト: `python3 videos/tools/shorts_audio_selftest.py`（偽の VOICEVOX と生成した音で、声の切り替え・効果音の時刻・音量を確かめる）

## YouTube アップロード

`videos/tools/upload_youtube.py` を使うと、各動画フォルダの `youtube.md`・レンダー済み MP4・サムネイルを YouTube Data API v3 の再開可能アップロードで送信できます。実行には OAuth 2.0 の環境変数（`YOUTUBE_OAUTH_CLIENT_ID`、`YOUTUBE_OAUTH_CLIENT_SECRET`、`YOUTUBE_OAUTH_REFRESH_TOKEN`）が必要です。

```bash
# 認証済みチャンネルの確認
python3 videos/tools/upload_youtube.py whoami

# アップロード前のメタデータ検証（送信しない）
python3 videos/tools/upload_youtube.py upload videos/<slug> --dry-run

# 非公開でアップロード（既定は private。変更する場合は --privacy を指定）
python3 videos/tools/upload_youtube.py upload videos/<slug>
```

初回またはリフレッシュトークン再発行時は、`auth-url` で認可 URL を出力し、遷移後の URL を `exchange-code --code <URL>` に渡します。未審査の OAuth アプリから送信した動画は API の仕様で非公開に固定されるため、公開切替は YouTube Studio で行います。

公開までの流れは次の順にします。

1. API で非公開のままアップロードし、タイトル・説明文・チャプター・サムネイルを確かめる
2. YouTube Studio で処理完了と映像・音声を確認し、人間が公開へ切り替える
3. 公開後の URL を `videos/<slug>/README.md`、`videos/README.md`、`data/videos.json`、関連する `topics/` に反映する

同じ回の旧公開版があるときは、再構築版を公開するまで旧公開版と非公開の再構築版を併記します。一覧やトピックから非公開版だけへリンクしないようにします。
