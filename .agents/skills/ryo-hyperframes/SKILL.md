---
name: ryo-hyperframes
description: aws-saa-kb リポジトリの videos/*/ryo_request.md の依頼から HyperFrames コンポジションプロジェクトを実装する。
argument-hint: <ryo_request.md へのパス>
triggers: ["user"]
allowed-tools:
  - read
  - grep
  - glob
permissions:
  allow:
    - Read(videos/**)
    - Read(.agents/skills/ryo-hyperframes/scripts/**)
    - Read(.agents/skills/ryo-hyperframes/references/**)
    - Read(.agents/skills/ryo-hyperframes/assets/**)
    - Read(.agents/skills/ryo-aws-diagram/**)
    - Read(.agents/skills/video-script/references/**)
    - Write(videos/**)
    - Exec(git)
    - Exec(python)
    - Exec(python3)
    - Exec(npm)
    - Exec(npx)
    - Exec(node)
    - Exec(cp)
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

# ryo-hyperframes

`$1` は依頼ファイルのリポジトリ相対パスで、通常は `videos/<video-slug>/ryo_request.md` です。依頼元から受け取るのは台本と依頼文で、各シーンの画面の設計（図の作り方を含む）から実装・レビュー、音声・BGM、MP4 のレンダー、サムネイルまでをこのスキルで行います。

## 役割

- **あなた（りょう）**: 勘太さんの Mac で動く Devin CLI。担当は、台本から各シーンの画面と図を設計すること（`ryo/design.json`）、シーン HTML、タイムライン生成、プロジェクトのツール、ビルド検証、見た目と文章のレビュー、音声合成（VOICEVOX ずんだもん）、BGM のミックス、START!! の配置、チェックスクリプトの実行、MP4 のレンダー、サムネイル。
- **依頼元（動画 Bot）**: 最新の台本スキル（`video-script`）を確認し、Grok Bot 側の知見を集め、企画（`plan.md`）と台本（`script.md`、読み方まで）を書いて勘太さんの OK をもらう。そのあと `ryo_request.md` を書き、ブランチ `ryo/<slug>` に push してあなたに渡す。ここで依頼元の担当は終わる。台本についてのあなたの質問や、台本の直し依頼には応じる。台本の中身（シーンの分け方、ナレーション、どこに実務パートを入れるか）は、台本の段階で勘太さんと詰め終わっている。**見た目と文章のレビューは、あなたのレビューがすべて**です。
- 音声合成、BGM のミックス、START!! の配置はあなたの担当です。依頼か動画のルールで必要なものは諦めずに試します。依頼で対象外・変更禁止とされた音源と配置には触りません。エンジンや音源が足りずに終えられないときは、何が足りないかを正確に報告します。
- MP4 全体のレンダリングとサムネイル作成もあなたの担当で、依頼で範囲外とされていないかぎり行います。サムネイルは [`videos/THUMBNAIL.md`](../../../videos/THUMBNAIL.md) に従います。
- YouTube へのアップロード、main へのマージ、宣伝ツイートの担当はまだ決まっていません。これらは勘太さんの指示に従います。

## 読むもの

編集の前に、次を読みます。

1. 依頼ファイル（`$1`）
2. [`references/diagram-rules.md`](references/diagram-rules.md)：画面と図のルール、用語、見た目のチェックリスト
3. [`references/pitfalls.md`](references/pitfalls.md)：過去の動画で詰まった点
4. [`references/design-json.md`](references/design-json.md)：手順5で書く `ryo/design.json` の形
5. [`assets/design/README.md`](assets/design/README.md)：共通デザイン（部品・色・画面の割り付け）。部品の見本は同じフォルダの `catalog.html`
6. [`videos/README.md`](../../../videos/README.md)：動画フォルダの置き方、BGM と START!!、振り返りの書き方

`AGENTS.md` は学習 bot 向けの KB の運用ルールなので、この作業では読まなくてかまいません。

## 守ること

- 依頼ファイルは成果物の仕様書です。ブランチ、範囲、入力、受け入れ条件、報告の仕方に従います。
- 依頼はこのスキルに動画固有の条件を足せますが、ゆるめることはできません。食い違ったら厳しいほうに従います。どちらが厳しいか分からなければこのスキルに従い、食い違いを報告します。
- 今いるマシンの実際のリポジトリルートで作業し、リポジトリ相対パスを使います。`/home/box/` 以下のような box 専用のパスとスクリプトは、依頼でこのマシンにあると明示されないかぎり使いません。
- `ryo_request.md`、`script.md`、`plan.md` は記録です。書き換えも削除もしません。`ryo/design.json` はあなたが書く設計です（video04 までのように依頼元が書いた `design.json` があれば、それは記録として扱い、書き換えずに従います）。
- 書き込むのは対象の動画フォルダ（通常は `videos/<video-slug>/`）の中だけです（依頼で別のパスを許されたときを除く）。
- mp4、wav、mp3、BGM の音源、フォント、`node_modules`、キャッシュ、ログ、依頼で禁止されたバイナリはコミットしません。
- force-push、`--no-verify`、履歴の書き換え、破壊的な git コマンドは使いません。push するのは依頼で指定されたブランチだけです。

## 手順

1. `$1` を確かめます。空、`ryo_request.md` 以外のパス、存在しないファイルのときは、推測せずに止まって報告します。対象の動画フォルダは `$1` の親フォルダです。
2. 依頼を読み、指定された入力を読みます。通常は `script.md`、`plan.md`、`script_gen/`、届いている図（`project/assets/diagrams/*.drawio.svg`）、あれば `voice/scenes_meta.json`・`voice/dur_all.json`・`voice/new_lines.json`・`voice/lines_order.json` です。台本と設計は必ず実ファイルから読みます。古い依頼文の付録に写しが入っていても、付録は読みません。
3. **衝突を点検します。** 依頼文・`script.md`・既存の素材・参照プロジェクト・このスキルの間で食い違いがないかを、実装方針を決める前に確かめます。ルールとレビュー基準はこのスキルが優先です。台本と設計は内容の基準、既存の素材と参照プロジェクトは今のルールに合わせて使い直す材料です。古い指定（例：「提供 PNG をそのまま使う」）が今のルールとぶつかるときは厳しいほうに従い、ぶつかったことを報告します。
4. **台本精査（実装に入る前の必須確認）**: コンポジションを作る・変える前に、`script.md` を全部読んで内容の問題を探します。流し読みや、実装しながら気づく形にはしません。少なくとも次を確かめます。
   - 章立て、問題・正解・陥りやすいポイント・深掘り・まとめの順序と、尺の意図が一貫している
   - ナレーション本文に TODO、ダミー、個人名、セット番号、依頼者向けのメモ、古い言い回しが残っていない
   - 数字、CIDR、サービス名、Terraform/IaC 名、選択肢の番号と正解が、台本の中で矛盾していない
   - 各行の説明対象が分かり、図・表・強調の出し分けに必要な情報が読み取れる
   - 実務パートの印（`.agents/skills/video-script/references/script-format.md`。見出しのすぐ下の「実務の構成:」の行）が付いたシーンは、使う `.drawio.svg` が届いているか、届いていなければ描くのに足りる説明がある
   - `references/diagram-rules.md` と衝突する指定（説明だけの draw.io ブロック、小さい右側パネル前提など）がない

   問題があれば実装に進まずに報告します。`script.md` は記録なので書き換えず、直し方の案と影響範囲を示します。問題がなければ、そのことと確かめた観点を `ryo/build-notes-ryo.md` に書きます。
5. **画面と図を設計します。** 台本精査が通ったら、実装の前に各シーンの画面を決めて `ryo/design.json` に書きます。シーンの id・順番・ナレーションは台本のとおりにし、変えません。
   - 図は HTML/CSS で組むのが基本です。実務パートの印が付いたシーンだけ、draw.io の AWS 構成図を使います（`references/diagram-rules.md` の「図の選び方」）。
   - 実務パートの図は、届いた `.drawio.svg` を使います。届いていなければ、台本の説明をもとに `ryo-aws-diagram` スキルで描き、`project/assets/diagrams/` に置きます。
   - 台本の「見せたいこと」の行（video04 までの台本では「画面」「使う図」の行）は、何を見せたいかとして読みます。HTML と draw.io のどちらで描くか、配置、出し方は、このスキルのルールに沿ってあなたが決めます。
   - `design.json` の形は依頼元が書いていたものと同じです。`scenes[]` に `id`・`on_screen_text`（画面に出す文字と見せる順）・`assets`（使う `.drawio.svg`）・`notes`（HTML の図の部品と出す順）を書きます。draw.io の図をナレーションに合わせて寄せたり囲んだりするなら `figure_cues` を、図から要約スライドへ切り替えるなら `summary_switch_line` を書きます（書き方は [`references/design-json.md`](references/design-json.md)）。
   - `figure_cues` の座標は、`.drawio.svg` に入っている draw.io のデータ（図形ごとの位置と大きさ）から計算し、`<img>` の width/height で描かれる大きさに合わせます。目で測りません。
6. 参照プロジェクトを読みます。依頼で指定がなければ `videos/video04-vpc-network-basics/project/` を基準にし、その `AGENTS.md`、`tools/build.py`、`tools/make_config.py`、`timeline.config.json`、代表的な `scenes-src/*.html` を読みます。より近い最新の完成済みプロジェクトがあれば、それも見ます。
7. コンポジションを作る・変える前に、`/hyperframes` と `/hyperframes-cli` のスキルが使えるなら呼び出します。使えなければ、対象か参照プロジェクトの `AGENTS.md` に従います。
8. ブランチを用意します。`git fetch origin` のあと `git status --short` を見て、関係ないローカル変更を上書きしないようにします。指定ブランチがあれば切り替えます。作るのは、依頼で名前と基点を指定して作るよう言われたときだけです。ブランチがない、または安全に切り替えられないときは止まって報告します。
9. 対象の動画フォルダに実装します。
   - プロジェクトの構造（ツール、`build.py`）は参照プロジェクトの `project/` をコピーまたは手直しして使い、画面は手順5の `design.json` のとおりに組む。共通 CSS と矢印のマーカーは参照プロジェクトからではなく、`assets/design/` の `common.css` と `defs.svg.txt` をコピーし、部品は `catalog.html` の見本から選ぶ（置き場所の決まりは `assets/design/README.md`）。HyperFrames のバージョンは、依頼で指定がなければ参照プロジェクトのピンを保つ。
   - 必要に応じて `tools/make_config.py`、`tools/make_provisional_meta.py`、シーン生成スクリプト、`scenes-src/*.html`、共通 CSS、`timeline.config.json` を作る・手直しする。
   - `index.html` と `compositions/*.html` は `tools/build.py` で生成し、生成物を手で直さない。
   - ナレーションに合わせる時刻は `{{line-id}}`、`{{line-id.end}}`、`{{@dur}}` を使った式で書き、秒数を直書きしない。式にはかっこ・掛け算・割り算も使える（例：`{{line-id}} + ({{line-id.end}} - {{line-id}}) * 0.18`）。外部のチェッカーが式を読めないと言っても、式を加減算だけに弱めたり秒数を直書きしたりしない。先に `python3 .agents/skills/ryo-hyperframes/scripts/time_expr_check.py videos/<video-slug>/project/scenes-src` で構文を確かめ、exit 0 ならチェッカー側の問題として報告する。
   - draw.io の図をナレーションに合わせて出し分けるときは、シーン生成スクリプトで `ryo/design.json` の `figure_cues` を読み、行ごとに図・カメラ矩形・`.v-hl` 矩形を切り替える。
   - 仮の `audio_meta.json` は指示されたときだけ作り、仮であることをビルドノートに書く。
   - 図と画面は `references/diagram-rules.md` に従う。動画で使う図は `.drawio.svg` を `<img src="assets/diagrams/NAME.drawio.svg" width=… height=…>` で直接使い、PNG に書き出して使わない（`content_check.py` の `diagram_format` が video05 以降で確かめる）。座標は手順5のとおり draw.io のデータから計算した `figure_cues` を使い、手で測った座標表（`targets.json` など）は作らない。
10. `project/` でビルドして確かめます。コマンドはプロジェクトのツールによりますが、通常は次のうち必要なものです。

   ```bash
   python3 tools/make_config.py
   python3 tools/make_provisional_meta.py
   python3 tools/scenes_v4.py
   python3 tools/build.py
   npm run check
   ```

   `npm run check` はエラー 0 件にします。警告は読んで、意図したものはビルドノートで説明し、意図しないものはできるかぎり直します。シーン数、シーン順、行数、総尺、カウントダウン、正解表示フラグ、問題文と選択肢の一字一句の一致を、依頼か設計データと照らし合わせます。
11. 下の「レビュー」をすべて行います。
12. 依頼で求められた実装報告（通常は `ryo/build-notes-ryo.md`）を書きます。台本精査で確かめた観点（問題があれば報告した内容）、画面と図の設計で決めたこと（HTML と draw.io の使い分け、自分で描いた図とその理由）、実装した内容、再生成コマンド、`audio_meta.json` が仮かどうか、シーン・行・尺の照合結果、`npm run check` の結果と残った警告を許せる理由、スナップショットとコンタクトシートの枚数、逸脱・懸念・残した作業を入れます。
13. `videos/<video-slug>/retrospective.md` の初版を書きます。すでにあれば、既存の記録を消さずに実装担当の気づきを足します。書き方は `videos/README.md` の「振り返り」に従います。
14. コミットの前に `git status` と diff を見ます。ファイルを壊すような削除はしません。生成された不要なファイルはコミットせずに残して報告します。コミットするのは対象の動画フォルダ内の関係するソースだけです。
15. 指定ブランチだけを、通常の `git push` で push します。拒否されたら force-push せずに止まって報告します。

## レビュー（実装のあと、push の前に行う）

時間はいくらかけてもかまいません。項目を省かず順に行い、「問題なさそう」で済ませず、見たものだけを OK にします。

チェックスクリプトは、このスキルの `scripts/` にあるものをリポジトリのルートから使います。動画フォルダに写しがあっても使いません。スクリプトは書き換えません（誤検出だと思ったら直さずに報告します）。

1. **A. スクリプトを全部通す**: 次の4つを実行し、1つでもエラーが出たら直して4つとも最初からやり直します。エラー 0 件になるまで push しません。
   - `project/` で `npx hyperframes check`
   - `node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/<video-slug>/project`（文字のはみ出し、同じ種類の箱の重なり、画面外）
   - `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/<video-slug> --review`（仮文、BGM 設定、クレジット、字幕と台本の一致、尺、図が `.drawio.svg` か、レビュー記録の形式）
   - `python3 .agents/skills/ryo-hyperframes/scripts/layout_check.py videos/<video-slug>/project`（draw.io 図の大きさ、線の向き、カメラ矩形と `.v-hl` が画像の内側にあるか。タイムラインから、ズーム 2 倍まで、1.2 倍を超えている間の `.v-hl`、カメラ移動 0.8 秒以上、パネルが消える前の 1 倍、23px、図の横の要約カード）
2. **B. 全シーンを見る**: `project/` で `npx hyperframes@<package.json のバージョン> snapshot --review`（各シーンの頭+0.3秒と中間、カット前後）を撮り、さらにシーンごとに `snapshot --composition <シーンid> --frames 5` を撮ります。コンタクトシートは**全シーン分**見ます。
3. **C. 怪しいコマは個別に開く**: 文字が小さい・近い・切れていそう、図が欠けている、枠の位置、シーンのつなぎ目、空白の大きい画面などは、個別のコマを開いて拡大します（`snapshot --at <秒> --zoom <セレクタ>`）。
4. **D. 画面を見る**: `references/diagram-rules.md` の「見て確かめるチェックリスト」を全シーンに使います。
5. **E. 文章を読む**: 画面の文字が `ryo/design.json` の on_screen_text と `script.md` の表現に合っている。字幕が台本のナレーションと同じ。誤字・脱字・用語のゆれ・数字や CIDR の食い違い・書きかけの言い回し（「依頼予定」「作成中」など）がない。セット番号と個人名が画面・字幕・概要欄用の文章に出ていない。
6. **F. クレジット・メタデータ・BGM**: `crd` に `bgm_playlist.json` の曲、VOICEVOX:ずんだもん、Regu『START!!』がすべて出ている。`timeline.config.json` の bgm と `index.html` の `<audio id="bgm">` が合っている。`meta.json`・`timeline.config.json` の題名・topbar・chapters が台本のタイトルと章立てに合っている。仮文がない。
7. **G. 尺と音声**: 各シーンの尺がナレーションより短くない。音声に合わせて出る要素が、その行の発話の範囲に出ている。音声の実尺が分からないときは、そのこと自体を報告に書く。
8. **H. 直したら見直す**: 直したシーンは A を最初からやり直し、B・C もそのシーンで撮り直します。見直していない修正を OK にしません。
9. **I. レビュー記録を書く**: `videos/<video-slug>/ryo/review.md` を書いてコミットします。形式は `content_check.py --review` が確かめます。
   - 先頭に、コンタクトシートの枚数と、個別に開いたコマの枚数。
   - 全シーンの表（1シーン1行）: `| シーンid | OK または 直した | メモ（見たこと、直した内容） |`。2列目は **OK** か **直した** のどちらか1語。
   - 表の下に、直せなかったこと・迷ったこと・勘太さんに伝えたい懸念（なければ「なし」）。
   - 最後に、実際に実行した結果で次の4行: `content_check: exit 0` / `overflow_check: exit 0` / `layout_check: exit 0` / `hyperframes check: エラー 0 件`。
   - 書いたら `content_check.py --review` をもう一度実行し、エラー 0 件を確かめます。

## フルレンダー前・アップロード前のチェック

フルレンダー前とアップロード前のチェックは、上の A と同じスクリプトに `content_check.py --stage pre-render|pre-upload` を足したものです。手順は `videos/README.md` の「box でのチェック」にあります。

## レンダリング後のレビュー（MP4 を作ったとき）

MP4（全体または試作範囲）をレンダリングしたときは、スナップショットとは別に MP4 自体を確かめます。push のあとでも、最終報告の前に行います。

長編を始める前に、リポジトリルートで `python3 videos/tools/preflight_video_env.py` を実行します（VOICEVOX を使うなら `--require-voicevox`、BGM 音源を使うなら `--require-bgm-dir`）。CPU 使用や load average の警告が出たら、不要な合成・レンダー・スナップショットを止めてから始めます。

1. `ffprobe` で尺・解像度・fps・映像と音声のストリームを確かめ、タイムラインと大きくずれていないことを見ます。`ffmpeg -v error -i <mp4> -f null -` などでデコードエラーがないことを確かめます。
2. 映像は、含まれる範囲のうち、タイトル、事前学習、問題、カウントダウン、正解、深掘り、まとめ・クレジット、長いシーンの中間、シーンの切り替わりを抜き出して見ます。全編を通せるなら 30 秒ごとなどのコンタクトシートも作り、真っ黒・真っ白・前のシーンの残り・字幕帯との重なりがないかを見ます。
3. 音声があれば音量（例：ffmpeg の ebur128）を測り、ナレーション・BGM・START!! が無音でないこと、全体の LUFS とピークが大きく崩れていないことを記録します。START!! は音量の変化だけで判断せず、参照音源との相関か、ミックス前の `bed.wav` での配置で確かめます。確かめられなければ「未確認」、耳で聴いていなければ「耳では未確認」と書きます。
4. 問題があれば直して再レンダリングし、少なくとも直した箇所を見直します。確かめた MP4 のパス・尺・容量、映像と音声の確かめ方、未確認の範囲を最終報告かビルドノートに書きます。

## 最終報告

依頼元に必要な事実だけを報告します。ブランチ、コミットと push の状態、ビルドとチェックの結果、重要な警告、見た画像の枚数、分かっている欠け、残っている作業です。音声の同期、BGM、START!!、全体のレンダリング、アップロードの確認は、実際にやっていなければ完了と書きません。
