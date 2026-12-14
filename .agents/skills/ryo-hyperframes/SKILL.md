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

`$1` は依頼ファイルへのリポジトリ相対パスで、通常は `videos/<video-slug>/ryo_request.md` です。そこに書かれた HyperFrames コンポジションプロジェクトを実装します。

このスキルは、通常りょうに割り当てられる実装担当のためのものです。対象はシーン HTML、タイムライン生成、プロジェクトのツール、ビルド検証、見た目のレビューです。依頼で明示的に作業を割り当てられないかぎり、音声合成、BGM のミックス、START!! の配置、MP4 全体のレンダリング、サムネイル作成、YouTube へのアップロードは行いません。

## 絶対に守るルール

- 編集前に、リポジトリルートの `AGENTS.md`、`videos/README.md`、依頼ファイルを読みます。
- 依頼ファイルは成果物の仕様書です。そこに書かれたブランチ、範囲、入力、受け入れ条件、報告方法に厳密に従います。
- 依頼ファイルでは、このスキルに動画ごとの条件（たとえばその動画の図のルール）を追加できますが、このスキルを弱めることはできません。依頼が下の「レビュー」セクションと矛盾する場合は厳しいほうに従います。どちらが厳しいか分からない場合は、このスキルに従い、矛盾していることを報告します。
- マシン固有のパス `/Users/user/aws-saa-kb` を前提にしないでください。現在のマシン上にある実際のリポジトリルートで作業し、リポジトリ相対パスを使います。
- `/home/box/study/kb_push.sh` のような box 専用のパスやスクリプトは、依頼でこのマシンに存在すると明示されないかぎり使いません。
- `ryo_request.md`、`script.md`、`plan.md`、`ryo/design.json` は記録として扱います。書き換えたり削除したりしません。
- 依頼で別のパスが明示的に許可されないかぎり、対象の動画ディレクトリ（通常は `videos/<video-slug>/`）の中だけに書き込みます。
- mp4、wav、mp3、BGM の音源、フォント、`node_modules`、キャッシュ、ログ、その他依頼で禁止されているバイナリはコミットしません。
- force-push、`--no-verify`、履歴の書き換え、破壊的な git コマンドは絶対に実行しません。依頼で指定されたブランチだけを push します。

## 手順

1. `$1` を検証します。空である、`ryo_request.md` へのパスではない、またはファイルが存在しない場合は、推測せずに止まって問題を報告します。
2. 対象の動画ディレクトリは `$1` の親ディレクトリとします（例：`videos/video05-example/`）。
3. 最初に依頼を読みます。台本や設計の写しが付録にあり、ファイルの複製だと書かれている場合は、運用に関係する部分だけを流し読みし、実際のファイルを読みます。
4. 依頼で指定された入力を読みます。通常は次のものを含みます。
   - `script.md`
   - `plan.md`
   - `ryo/design.json`
   - `script_gen/`
   - 存在する場合は `voice/scenes_meta.json`、`voice/dur_all.json`、`voice/new_lines.json`、`voice/lines_order.json`
5. 依頼で別の参照先が指定されないかぎり、基準となる参照プロジェクトとして `videos/video03-cloudfront/project/` を使います。その `AGENTS.md` または `CLAUDE.md`、`tools/build.py`、`tools/make_config.py`、`timeline.config.json`、代表的な `scenes-src/*.html` を読みます。また、より近い参考になる場合は、最新の完成済み動画プロジェクトも確認します。
6. HyperFrames コンポジションを作成または変更する前に、`/hyperframes` と `/hyperframes-cli` のスキルが利用できる場合は呼び出します。利用できない場合は、対象または参照プロジェクトの `AGENTS.md` のルールに直接従います。
7. 依頼で指定されたブランチを正確に用意します。
   - `git fetch origin` を実行する
   - `git status --short` を確認し、関係ないローカル変更を上書きしない
   - 指定されたブランチが存在する場合はそのブランチに切り替える
   - 依頼で明示的に作成するよう指示された場合だけ、指定された正確な名前と基点でブランチを作成する
   - ブランチが存在しない、またはワークツリーの状態で安全に切り替えられない場合は、止まって報告する
8. 対象の動画ディレクトリでプロジェクトを実装します。
   - 新しいレイアウトを考案するのではなく、参照プロジェクトの `project/` 構造をコピーまたは適応させる
   - 依頼で指定されないかぎり、参照プロジェクトで固定されている HyperFrames のバージョンを維持する
   - 必要に応じて `tools/make_config.py`、`tools/make_provisional_meta.py`、シーンジェネレータ、`scenes-src/*.html`、共通 CSS、`timeline.config.json` を実装または適応させる
   - `index.html` と `compositions/*.html` は `tools/build.py` で生成し、生成物を手で編集しない
   - 実際の音声を後で差し替える場合は、`{{line-id}}`、`{{line-id.end}}`、`{{@dur}}` のようなプレースホルダーでタイミングを書き、ナレーションに依存する秒数をハードコードしない
   - タイミング式には足し算・引き算だけでなく、かっこ・掛け算・割り算も使ってよい。行の途中に合わせる `{{line-id}} + ({{line-id.end}} - {{line-id}}) * 0.18` のような式も有効なので、チェッカーが加減算だけしか読めないことを理由に、比例計算をやめたり秒数をハードコードしたりしない
   - 仮の `audio_meta.json` は指示された場合だけ作成し、ビルドノートで仮のものであることを明確に記す
9. 図のアセットは依頼に従って使います。
   - 提供された PNG はそのまま使い、明示的に求められないかぎり描き直し、切り抜き、その他の変更をしない
   - 各図は最初に全体を表示し、強調には矩形のハイライトを主として使い、依頼で指示されている場合は小さい文字をズームに頼らず拡大カードで見せる
   - 座標が必要な場合は PNG を計測し、`project/assets/diagrams/targets.json` など依頼で指定されたファイルに集約する
10. 対象の `project/` ディレクトリで実装を検証します。実際の生成コマンドはプロジェクトのツールによって変わりますが、通常は該当するもののうち必要な部分を実行します。

    ```bash
    python3 tools/make_config.py
    python3 tools/make_provisional_meta.py
    python3 tools/scenes_v4.py
    python3 tools/build.py
    npm run check
    ```

    - 引き渡し前に `npm run check` が終了コード 0、エラー 0 件で完了しなければなりません。
    - 警告を確認し、意図したものはビルドノートで説明します。意図しない警告は、実現可能な場合は修正します。
    - シーン数、シーン順、行数、総尺、カウントダウンのオーバーレイ、正解表示フラグ、問題文と選択肢の完全一致を、依頼または設計データと照合します。
11. チェッカーの出力だけでなく、見た目を確認します。
    - タイトル、事前学習、問題、カウントダウン、正解、深掘り、表やカード、まとめ、クレジットのシーンを含む代表的なシーンで、HyperFrames のスナップショットまたはレビュー画像を使う
    - コンタクトシートが利用できる場合は使い、必要な箇所だけ個別のコマを開く
    - 確認したコンタクトシートと個別画像の枚数を記録する
    - 全シーンの完全なレビューは下の「レビュー」セクションで定義します。それに従い、この手順はその要約として扱います。
12. 依頼で求められた実装報告（通常は対象の動画ディレクトリ内の `ryo/build-notes-ryo.md`）を書きます。次を含めます。
    - 実装した内容
    - 再生成コマンド
    - `audio_meta.json` が仮のものかどうか
    - シーン、行、尺の検証結果
    - `npm run check` の結果、警告件数、残っている警告を許容できる理由
    - スナップショットとコンタクトシートの確認枚数
    - 逸脱、懸念、box 側に意図的に残した作業
13. `videos/<video-slug>/retrospective.md` の初版を書きます。既にある場合は、box 側など既存の記録を消さずに実装担当の気づきを足します。`videos/README.md` の「振り返り」に従い、時間・トークンがかかった作業、台本や設計の問題、不要または不足していたルール、次回の改善を書きます。
14. コミット前に `git status` と diff を確認します。破壊的にファイルを削除しません。生成された不要なファイルがあればコミットせずに残し、報告します。対象の動画ディレクトリ内の関連するソースファイルだけをコミットします。
15. 依頼で指定されたブランチだけを、通常の非強制 `git push` で push します。push が拒否された場合は、force-push せずに止まって報告します。

## レビュー（実装のあと、push の前に自分で行う。時間はいくらかけてもよい）

依頼元（としみつ）は、画像を開いて見直すことをしません。かわりに、スクリプト（hyperframes check、overflow_check、content_check）を自分で再実行し、レビュー記録が揃っているかを確かめ、勘太さんの OK をもらいます。見た目と文章のレビューは、ここでの Devin のレビューがすべてです。

依頼文は、この動画だけの条件（その回の図の規則など）をここに足すことはできますが、このセクションをゆるめることはできません。依頼文にこのセクションと違う書き方があれば、厳しいほうに従います。

チェックスクリプトはこのスキルの `.agents/skills/ryo-hyperframes/scripts/` にあるものを、リポジトリのルートから使います。動画フォルダに `tools/overflow_check.mjs` や `tools/content_check.py` の写しがあっても使いません。スクリプトは書き換えません（誤検出だと思ったら直さずに報告します）。

外部のチェッカーがタイミング式を「解釈できない」と報告した場合は、先に `python3 .agents/skills/ryo-hyperframes/scripts/time_expr_check.py videos/<video-slug>/project/scenes-src` で構文を確認します。これが exit 0 なら式は有効なので、実装を加減算だけに弱めたり秒数をハードコードしたりせず、チェッカー側の修正が必要な問題として報告します。

Devin の実行時間はいくらかけてもよい。急がず、下の項目を省略せず順に行う。「問題なさそう」で済ませない。見たものだけを OK にする。

1. **A. スクリプトを全部通す**: リポジトリのルートで、対象の動画フォルダ `videos/<video-slug>/` に対して次の3つを実行する。
   - 対象の `project/` で `npx hyperframes check`
   - `node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/<video-slug>/project`
   - `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/<video-slug> --review`

   1つでもエラーが出たら、原因を直してから3つとも最初からやり直す。エラー0件になるまで繰り返す（途中で push しない）。3つのスクリプトは書き換えない。
2. **B. 全シーンを自分の目で見る**: 対象の `project/` で `npx hyperframes@<project/package.json のバージョン> snapshot --review`（各シーンの頭＋0.3秒と中間、カット前後のコマ）に加えて、シーンごとに `snapshot --composition <シーンid> --frames 5` でそのシーンの全体を撮る。コンタクトシートを **全シーン** 見る（一部のシーンだけ、は不可）。
3. **C. 気になるコマは個別に開く**: コンタクトシートで少しでも怪しい箇所（文字が小さい・近い・切れていそう、図が欠けている、枠線の位置、前後のシーンとのつなぎ目、空白の大きい画面）は、個別のコマを開いて拡大して確かめる（`snapshot --at <秒> --zoom <セレクタ>` が使える）。
4. **D. 画面で見るもの（シーンごと）**: 文字の切れ・重なり・はみ出し／文字サイズ（23px 以上）と読みやすさ・コントラスト／図が全体見えていて、ズームの規則（依頼文の規則）を守っている／強調の枠（v-hl）が話している対象に付いていて、話す順に出る／問題文のカウントダウン（5秒）・正解の出し方・選択肢カードの文字が選択肢と一致／空白だけの画面や、出るのが遅い・早い要素がない／VPC・サブネット・ENI を描いた図の描き方が規則どおり。
5. **E. 文章の一致を読んで確かめる**: 各シーンの画面の文字が、詳細設計（`ryo/design.json`、依頼文の付録B）の on_screen_text と台本（`script.md`、依頼文の付録A）の表現に合っている。字幕（caption）が台本のナレーションと同じ。誤字・脱字・用語のゆれ・数字や CIDR の食い違い・古い言い回し（「依頼予定」「作成中」など書きかけの表現）がない。セット番号と個人名が画面・字幕・概要欄用の文章に出ていない。
6. **F. クレジット・メタデータ・BGM**: クレジット（crd）が bgm_playlist.json の曲、VOICEVOX:ずんだもん、Regu『START!!』を全部出している。timeline.config.json の bgm と index.html の <audio id="bgm"> が合っている。meta.json・timeline.config.json の題名・topbar・chapters が台本のタイトルと章立てに合っている。仮文（TODO・ダミー・差し替え待ち）が1つもない。
7. **G. 尺と音声のずれ**: 各シーンの尺がナレーションの尺より短くない。音声に合わせて出す要素の出る時刻が、その行の発話の範囲にある。音声の実尺が分かっていないときは、そのこと自体を報告に書く。
8. **H. 直したら見直す**: 修正したシーンは、A のスクリプトを最初からやり直し、B・C もそのシーンで撮り直して見直す。見直していない修正を OK にしない。
9. **I. レビュー記録を書く**: `videos/<video-slug>/ryo/review.md`（コミットする）。`content_check.py --review` がこの形式と `retrospective.md` の必須見出しを確かめる。
   - 先頭にコンタクトシートの枚数と、個別に開いたコマの枚数。
   - 次に全シーンの表（1シーン1行）: `| シーンid | OK または 直した | メモ（見たこと、直した内容） |`（各行の先頭の列はシーンid、2列目は **OK** か **直した** のどちらか1語）。
   - 表の下に、直せなかったこと・迷ったこと・勘太さんに伝えたい懸念の一覧（無ければ「なし」）。
   - 最後に次の3行を、実際に実行した結果の言葉で、そのまま書く: `content_check: exit 0` / `overflow_check: exit 0` / `hyperframes check: エラー 0 件`。
   - 書いたら `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/<video-slug> --review` をもう一度実行し、エラー0件を確かめる。

## 最終レスポンス

依頼者が必要とする作業上の事実だけを報告します。対象はブランチ、コミットまたは push の状態、ビルドとチェックの結果、重要な警告、見た目を確認した枚数、既知の欠落、box 側に残っている作業の正確な内容です。音声同期、BGM、START!!、全体レンダリング、アップロード確認を実際に行っていない場合は、それらを完了したと主張しません。
