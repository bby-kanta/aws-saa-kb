---
name: ryo-shorts
description: aws-saa-kb リポジトリの videos/shorts/sNN-<topic>/script.md（ショート台本）から、縦 1080×1920 の YouTube ショートを作る。声の合成、縦の画面・カット・ズーム・アニメーション、効果音、BGM のミックス、チェック、YouTube へのアップロードと公開（public）までを行う。
argument-hint: <videos/shorts/sNN-<topic> へのパス>
triggers: ["user"]
allowed-tools:
  - read
  - grep
  - glob
permissions:
  allow:
    - Read(videos/**)
    - Read(.agents/skills/ryo-shorts/**)
    - Read(.agents/skills/ryo-hyperframes/references/**)
    - Read(.agents/skills/ryo-hyperframes/assets/design/**)
    - Read(.agents/skills/ryo-aws-diagram/**)
    - Read(.agents/skills/video-script/references/**)
    - Write(videos/shorts/**)
    - Exec(git)
    - Exec(python3)
    - Exec(npm)
    - Exec(npx)
    - Exec(node)
    - Exec(ffmpeg)
    - Exec(ffprobe)
    - Exec(cp)
    - Exec(ln)
    - Exec(mkdir)
    - Exec(ls)
    - Exec(find)
    - Exec(cat)
    - Exec(diff)
  deny:
    - Exec(sudo)
    - Exec(rm)
    - Exec(git push --force)
    - Exec(git push -f)
    - Exec(git reset --hard)
    - Exec(git clean)
---

# ryo-shorts

`$1` はショートのフォルダ（`videos/shorts/sNN-<topic>`）です。台本（`script.md`）は動画 Bot が [`short-format.md`](../video-script/references/short-format.md) の形で書き、勘太さんが OK したものです。このスキルでは台本から声・画面・効果音を作り、BGM 付き mp4 を作ります。制作後は YouTube へアップロードし、公開（public）に設定して状態を確認するところまでを行います。

## 役割

- **あなた**: 声の合成、縦の画面とカットの設計・実装、効果音の配置、チェック、見た目のレビュー、レンダー、BGM のミックス、YouTube へのアップロードと公開状態（public）の設定・確認を受け持つ。
- **動画 Bot**: 候補出し（`videos/shorts/plan.md`）と台本。台本の中身（何を言うか、カットの分け方、効果音の合図）は勘太さんと詰め終わっている。
- **勘太さん**: 内容と公開結果を確認する。Shorts プレーヤーの「関連動画」を付けるときだけ、YouTube Studio で手動設定する。YouTube の公開設定はりょうが行う。

## 読むもの

1. `$1/script.md` と、`- 元動画:` の行にある元動画の `script.md`・`project/scenes-src/`（流用する図を探すため）
2. [`references/layout.md`](references/layout.md)：縦の画面の割り付け、文字の大きさ、色、字幕
3. [`references/motion.md`](references/motion.md)：時刻の書き方、動きの部品と効果音の組み合わせ、決まり
4. [`references/publishing.md`](references/publishing.md)：BGM の選び方、ミックス、タイトルと説明文、YouTube アップロード
5. [`../video-script/references/short-format.md`](../video-script/references/short-format.md)：台本の形と効果音の語彙
6. draw.io の図を使うときだけ [`../ryo-hyperframes/references/diagram-rules.md`](../ryo-hyperframes/references/diagram-rules.md) の描き方と、色・部品の [`../ryo-hyperframes/assets/design/README.md`](../ryo-hyperframes/assets/design/README.md)

長尺の決まり（1920×1080、章立て、右側のカード、HTML の図はズームしない）はショートには当てはめません。

## 守ること

- `script.md`、`sources.md`、`plan.md` は記録です。書き換えません。効果音を足すときは `sfx_extra.json` に書きます。
- 書き込むのは `$1` の中だけです。テンプレート（`assets/template/`）とチェックスクリプトは書き換えません（直したいときは報告します）。
- mp4、wav、mp3、BGM と効果音の音源、フォント、`node_modules`、`.hyperframes/` はコミットしません（`.gitignore` で除いてあります）。効果音ラボと OpenTracks の音源は再配布が禁止なので、リポジトリにも外部にも置きません。
- force-push、`--no-verify`、履歴の書き換えはしません。main に直接 push したり、merge したりしません。
- リポジトリは公開です。トークンや秘密を書きません。

## 前提

- VOICEVOX エンジンが `127.0.0.1:50021` で動いている。ささやき声の id は `/speakers` から名前で引くので、エンジンにずんだもん「ささやき」があること。
- 効果音の音源: `export AWS_SAA_SFX_DIR=~/aws-saa-kb-sfx`（中に `soundeffect-lab/*.mp3`。ファイル名は `videos/shorts/sfx_kit.json`）
- フォント: `~/aws-saa-kb-fonts/NotoSansJP-VF.ttf`
- Python に Pillow（なければ `python3 -m pip install --user Pillow`）。等幅フォントは JetBrains Mono があれば使い、なければ DejaVu Sans Mono に切り替わる
- ffmpeg と Node（`npx --yes hyperframes@0.10.15` が動く。バージョンはテンプレートの `package.json` のピンに合わせる）
- YouTube へ送るときは、チャンネル「燕プログラマー」の OAuth 情報（`YOUTUBE_OAUTH_CLIENT_ID`、`YOUTUBE_OAUTH_CLIENT_SECRET`、`YOUTUBE_OAUTH_REFRESH_TOKEN`）が環境変数にあること。

始める前にリポジトリルートで `python3 videos/tools/preflight_video_env.py --require-voicevox` を実行します。足りないものがあれば、何が足りないかを報告して止まります。

## 手順

コマンドはリポジトリルートから実行します（`S=videos/shorts/sNN-<topic>`）。

1. **台本を確かめる**: `python3 .agents/skills/video-script/scripts/script_check.py $S` がエラー 0 件であること。そのうえで台本を全部読み、事実・数字・用語の食い違い、書きかけの言葉、元動画との食い違いを探します。問題があれば実装に進まず、直し方の案を付けて報告します。
2. **ブランチ**: `git fetch origin` のあと、`shorts/sNN-<topic>` があれば切り替え、なければ `origin/main` から作ります。関係ないローカル変更は上書きしません。
3. **テンプレートを置く**

   ```bash
   cp -R .agents/skills/ryo-shorts/assets/template/. $S/
   python3 $S/project/tools/make_config.py
   mkdir -p $S/project/assets/fonts
   ln -sf ~/aws-saa-kb-fonts/NotoSansJP-VF.ttf $S/project/assets/fonts/
   ```

   テンプレートの `hook.html`・`c01.html`・`end.html` は見本です。台本のカットに合わせて書き直し、`c02` 以降は同じ形で足します。
4. **声**: `python3 videos/tools/run_audio_pipeline.py $S --only voice --only audio-meta --only build-project`。`hook-` の行がささやき 1.32 倍、ほかがノーマル 1.32 倍になっていることを `voice/synth_manifest.json` で確かめます。BGM を後から足すので、声は `target_lufs` -10.0 にします。
5. **カットを作る**: カットごとに `project/scenes-src/<カットid>.html` を書きます。割り付けは `layout.md`、動きと時刻は `motion.md` に従います。
   - 台本の効果音の合図ごとに、同じ時刻の書き方で動きを付けます（`pop` @c01-02 なら `pop("#x", {{c01-02}})`）。
   - 図は元動画の HTML の図を持ってきて縦に組み直すか、`.drawio.svg` を置きます。寄るときは `.s-cam`／`.s-stage` と `zoomTo` を使います。
   - 台本に具体例がなくても、そのトピックの典型的なサービス活用例を制作側で考え、図やカードに入れます。例は「MFAなしなら本番S3の削除をDeny」のように、サービス名・操作・結果が分かる形にします。ナレーションは変えず、画面で補います。
   - ポリシーや設定の書き方を説明するカットでは、Terraformで書くならどうなるかをコードブロック風UIで見せます。HCLの `data`・`resource`・`module` の形を残しつつ、画面用に行数を絞ります。
   - 動きを足したら、合わせる効果音を `$S/sfx_extra.json` に書きます。
6. **組み立てと尺**: `python3 $S/project/tools/build.py`。総尺が 55〜59.5 秒に入るよう、`timeline.config.json` の `lead`・`tail`・`gaps`・`extra` を調整します。2 秒以上ずれるなら台本の問題として報告します。
7. **効果音**: `python3 videos/tools/run_audio_pipeline.py $S --only sfx`（`sfx_plan.json` と `project/assets/sfx/bed.wav` ができる）。効果音も BGM に負けないよう、キットの `peak_db` は 0.0 にします。カットや尺を変えたら、6 と 7 をやり直します。
8. **チェック**: 次の 2 つをエラー 0 件にします。1 つでも直したら両方やり直します。
   - `python3 .agents/skills/ryo-shorts/scripts/shorts_check.py $S`（尺、ささやきの頭出し、効果音と動きのずれ、3 秒以上止まらない、文字の大きさ）
   - `$S/project` で `npx --yes hyperframes@0.10.15 check --safe-zone=shorts`（安全領域、はみ出し、重なり、コントラスト）。レイアウトとコントラストの警告は残しません。意図した重なり・はみ出しは `layout.md` の属性で示します。
9. **見た目のレビュー**: `$S/project` で `npx --yes hyperframes@0.10.15 snapshot --review` と、カットごとに `snapshot --composition <カットid> --frames 5` を撮り、全カットを見ます。寄った瞬間・NG・強調の枠・字幕の 2 行は個別のコマを開きます。スマホの大きさ（幅 360px 程度）に縮めても字幕と図の文字が読めるかも見ます。見ていないカットを OK にしません。
10. **レンダー**

    ```bash
    mkdir -p ~/aws-saa-kb-shorts
    (cd $S/project && npx --yes hyperframes@0.10.15 render -q delivery -o ~/aws-saa-kb-shorts/sNN-<topic>.mp4)
    python3 videos/tools/review_rendered_mp4.py ~/aws-saa-kb-shorts/sNN-<topic>.mp4 --expected-duration <総尺> --interval-s 5
    ```

    1080×1920、尺、声と効果音が無音でないこと、デコードエラーがないことを確かめます。抜き出したコマでカットの切り替わりと最後のフレームを見ます。
11. **BGM**: [`references/publishing.md`](references/publishing.md) に従って OpenTracks の曲を選び、公式ダウンロードページから取り、BGM 付き mp4 を作ります。`review_rendered_mp4.py` を通し、ナレーションが BGM に負けないことを確かめます。
12. **`youtube.md`**: タイトルに `#AWS #SAA` を付け、説明文に元の長尺動画へのリンク、`#Shorts #AWS #SAA`、BGM・効果音・VOICEVOX のクレジットを書きます。形は `publishing.md` の例に合わせます。
13. **YouTube アップロードと公開**: `publishing.md` に従って `videos/tools/upload_youtube.py` の `--dry-run` を通し、問題がなければ公開（public）で送ります。アップロード後に公開状態が `public` であることを確かめ、返ってきた URL と公開状態を `youtube.md` に残します。公開状態の確認までを完了条件にします。Shorts の「関連動画」は API では設定できないので、説明文のリンクを必ず入れます。サムネイルは動画の 1 コマではなく、`publishing.md` の型で作った静止画を設定します。
14. **`build-notes.md`**: 台本で確かめたこと、カットごとの表 `| カットid | OK または 直した | メモ |`、尺、効果音の数（台本の分と `sfx_extra.json` の分）、チェックの結果 2 行（`shorts_check: exit 0`、`hyperframes check: エラー 0 件`）、mp4 のパス・尺・容量、使った BGM、アップロード URL、公開状態、気になったことを書きます。
15. **コミットと push**: `git status` と diff を見て、`$S` の中のソース（`script.md` 以外の自分が作ったもの）だけをコミットし、`shorts/sNN-<topic>` を通常の `git push` で push します。

## 最終報告

勘太さんに、次だけを日本語で伝えます。

- YouTube URL と Studio URL、公開状態、mp4 のパス、尺、カット数、効果音の数
- 使った BGM とクレジットを説明文に入れたこと
- チェック 2 つの結果と、見たコマの枚数
- ブランチと push の状態、直せなかったことや迷ったこと

耳で聴いていない場合は「耳では未確認」と書きます。Shorts の関連動画を Studio で手動設定していない場合は、そのことも書きます。
