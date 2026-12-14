# video04 制作メモ（Mac 側）

## 何を入れたか

- `project/` に HyperFrames プロジェクトを作り、102 シーン分の `scenes-src/`、生成済み `compositions/`、`index.html`、`timeline.config.json`、`timeline.built.json` を入れた。
- 図は `project/assets/diagrams/*.png` を加工せずに使う。ハイライト座標だけを `assets/diagrams/targets.json` に持ち、`.v-hl` は画像内の `.cam` に入れている。
- フォントは video01/video02 と同じ `assets/fonts/NotoSansJP-VF.ttf` を使う（`@font-face` の 404 を消すため）。

## 再生成方法

```bash
cd videos/video04-vpc-network-basics/project
python3 tools/make_config.py
python3 tools/make_provisional_meta.py
python3 tools/scenes_v4.py
python3 tools/build.py
npm run check
```

`index.html` と `compositions/*.html` は手で編集せず `tools/build.py` で再生成する。

## 音声・BGM・レンダーの前提（重要）

- v1 作成時の `project/audio_meta.json` は仮でしたが、v2 では main にある本物の `audio_meta.json`（285行、word timing 入り）をそのまま使っています。ただし Mac 側の音声 wav は gitignore 対象で無音プレースホルダーなので、音声同期そのものは確認していません。
- 画面内の時刻は秒数直書きではなく `{{行id}}` / `{{行id.end}}` / `{{@dur}}` から生成しているので、実尺差し替え後は build し直せば追従します。
- BGM 配置、START!! の差し込み、音声合成、フルレンダーは Mac 側ではやっていません。box 側で行ってください。
- `crd` の曲名・作曲者名は `bgm_playlist.json` の実データから一意化したものに更新済みです。Regu『START!!』と VOICEVOX:ずんだもんも出ています。

## 尺と構成の確認

- シーン数: config / built / design とも 102、順序一致。
- 行数: 285、字幕は `script_gen` の表示用テキストと一致確認。
- v1 時点の総尺メモ: built 2789.4 秒、design 2789.7 秒。v2 の値は末尾のセクションを参照。
- `qNNa` は `extra: 2.5` を tail 側に入れ、`qNNt` に `extend_under` / `overlay` / `z:40` を付けた。
- `qNNt` は固定 5 秒、`qNNb` は 11 件とも `answer_reveal: true`、`ttl` / `crd` は `chrome: false`。
- 問題文と選択肢 A〜D は design.json の原文が生成 HTML に入っていることをスクリプトで確認した。

## 画面確認

- `npx hyperframes snapshot` を 3 回実行し、合計 33 フレームを出力した（各回に終端フレームが足される）。
  - 1回目: 13 フレーム（タイトル、事前学習、問題文、正解、表、Q11、まとめなど）
  - 2回目: 11 フレーム（カウントダウン、正解、q05d7/q06d3/q09d3/q10d3/q11d4、つまずき、深掘り）
  - 最終: 9 フレーム（カウントダウン、表の最終形、複数図の切り替わり、まとめ）
- 目視に使った画像数: スナップショットの contact sheet 5 枚（33 フレーム分）、代表フレーム個別 4 枚。
- 図版 PNG 20 件は前段の調査で目視し、今回はファイル寸法とシーン対応を再確認した。追加で作ったタイル確認画像は ffmpeg の tile 出力が黒くなる不具合があり、確認資料としては採用せず破棄した。

## check 結果

最終実行: `npm run check`（`hyperframes@0.10.15`）は終了コード 0。

- error: 0
- warning: 213（主な内訳: `dead_stretch` 116、`text_below_floor` 88、ほか少数）
- info: 5

warning について: 音声なしの仮タイムラインで長い説明行をそのまま保持しているため `dead_stretch` が多い。実音声差し替え後も、行単位ではカード・図・表が変わるが、1行が長い場面では意図的な静止時間が残る。`text_below_floor` は、問題文・選択肢・比較表で依頼文が許可していた 24〜26px 前後の密な文字を使っているために出ている。レイアウト error / runtime error / contrast error は 0。

## 図・ズームについて

- v1 ではカメラの pan/zoom を使わなかった。v2 では末尾のセクションに書いたシーンで camP を使う。
- 小さい文字は PNG 内の文字をズームで読ませるのではなく、右レールまたは表カードに台本の要点を出す方針。
- D14 は HyperFrames の表カード、q06d3/q09d3/q10d3/q11d4 も指定どおり表カード。
- D8/D16/D17 は PNG 内で Before/After が 1 枚に並んだものをそのまま表示。

## 残っている懸念

- 深掘りの多くは、台本行を右レールの要点カードにする共通レイアウトで作っている。全部件は design の画面指定を反映しているが、46分・102シーン全部を1シーンずつ同じ密度で手作り調整した video03 よりは定型度が高い。
- つまずきシーンは選択肢カードと図を出しているが、一部は下半分に余白が大きい。意味上の要件は満たしているが、box で時間があれば Q4/Q6 などのカード配置を詰めてよい。
- `npm run check` は error 0・終了コード 0 だが、上記 warning は残る。実音声入りで再チェックし、必要なら長い行の途中に補助カードや軽いハイライト遷移を足すと `dead_stretch` を減らせる。
- 現在は無音プロジェクトなので、音声同期・BGM ダッキング・START!! の確認は box 側の実尺差し替え後に必要。

## 2026-12-14 作り直し（v2）

### 実装した内容

- 台本・シーン id・順序・尺・`timeline.config.json`・`audio_meta.json` は変えず、画面側だけを作り直した。
- 要約スライド化対象 47 シーンすべてで、右レールの要約カードを廃止し、図を全幅（x=40, w=1840）で表示したあと、design.json の指定行・指定割合で図をフェードアウトして全面要約スライドに切り替えた。切り替え時刻は `{{行id}}+0.3` または `{{行id}}+({{行id.end}}-{{行id}})*0.60` の式で入っている。
- 要約スライドのカード文面は、v1 の右レールカードと同じ文字列を使う。47シーンについて v1 の `scenes-src/*.html` から抽出したカード文が、新しい生成物でもすべて残っていることをスクリプトで確認した。
- 要約カードは x=80, w=1760, 30px 以上で縦方向中央に積む。カード数は design の指定枚数と一致することを確認した。
- `.src`（図の出典ラベル）以外の 23px 未満の文字をなくした。生成済み compositions を走査し、`.src` を除く `font-size: 23px` 未満は 0 件。`.src` だけは依頼どおり 22px のまま。
- q05d7/q06d3/q09d3/q10d3/q11d4 の表カードは HyperFrames 表のまま維持し、要約スライド化対象外として図と併置した。
- Mac 側には `/workspace/tools/hyperframes-media-use/scripts/audio-duck.mjs` がないため、`tools/build.py` に同じ音量レーンを作る fallback を入れた。`index.html` の `<audio id="bgm">` は `timeline.config.json` の src / speech_volume / idle_volume / license と一致している。

### ズームを使ったシーンと倍率

倍率は「全体表示の scale」を 1 とした相対倍率。camP の移動はすべて 0.9 秒（0.8 秒以上）で、要約スライド切り替え前に `full` へ戻す。最大は 1.97 倍で 2 倍以内。

| シーン | 対象 | 倍率 |
|---|---|---:|
| p02 | cidr-fixed-digits row8 → row16 | 1.46 |
| q01d1 | cidr-fixed-digits row8 → row16 → row24 | 1.46 |
| q05d1 | cidr-fixed-digits row8 → row16 → row24 | 1.46 |
| q02d1 | vpc-network-map eni | 1.83 |
| q03d2 | eni-owners private | 1.97 |
| q04d4 | route-tables-per-subnet tables | 1.67 |
| q07d2 | client-vpn-two-az right | 1.49 |
| q08d1 | nat-per-az right → left | 1.48 |
| q10d1 | s3-gateway-endpoint-routes focus | 1.95 |
| q11d1 | interface-endpoint-ssm focus | 1.95 |

レビュー中に q04d4 のズーム順序（戻る時刻が寄る時刻より早い）を修正し、q06d2 は前半の図が切り替わるため無効なズームをやめた。cidr-fixed-digits の row ズームで左右の文字が欠けたため、row target を全幅に広げ、focus の枠線が `/16` や個数の文字に掛からないよう広げ直した。

### 尺・構成の再確認

- シーン数: config / built / design とも 102、順序一致。
- 行数: 285。
- 総尺: `timeline.built.json` で 2812.467 秒。design 合計との差は浮動小数点表示だけで 0、シーンごとの差も 0。
- `qNNt` は 11 件とも 5.0 秒、`qNNb` は 11 件とも `answer_reveal: true`。
- 問題文・選択肢・字幕・クレジット・BGM メタは `content_check.py` で 0 error。

### チェックと画面確認

- `npm run check`（hyperframes@0.10.15）: exit 0、error 0。report 内訳は lint warning 4、runtime warning 286、craft warning 215、audio warning 286、layout info 5。runtime/audio warning は Mac 側で 0.25 秒の無音プレースホルダー wav を使っているためで、実音声ではない。craft warning は先頭フレーム、長い静止区間、`.src` の 22px、既存の密な構成に伴うもの。layout error / contrast error / runtime error は 0。
- `node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/video04-vpc-network-basics/project`: `overflow_check: 102 scenes, 204 samples, 0 errors (hyperframes@0.10.15)`。
- `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/video04-vpc-network-basics`: `content_check: 0 error(s)`。`--review` は review.md 作成後に再実行する。
- 依頼文の `tools/hyperframes-checks/` はこのリポジトリに存在しないため、スキル本文どおり `.agents/skills/ryo-hyperframes/scripts/` の写しではない正本を使った。
- 全 102 シーンについて `snapshot --composition <id> --frames 5` のコンタクトシートを確認し、修正した p02/q01d1/q05d1 は再撮影して確認した。詳細は `ryo/review.md`。

### box 側に残す作業

- 実音声 wav の配置、音声同期、BGM ミックス、START!!、全体レンダリング、サムネイル、YouTube アップロード。Mac 側では未確認。
- `project/assets/fonts/NotoSansJP-VF.ttf` はローカル確認用にコピーしたが、ルールどおりコミットしない。`assets/voice/*.wav` と `assets/bgm/bed.wav` もローカルの無音プレースホルダーで、コミットしない。


## R13修正（ズーム中の v-hl）

- 対象は q02d1・q08d1・q10d1・q11d1 のみ。ほかのシーン、台本、字幕、尺、`timeline.config.json`、`audio_meta.json` は変更していない。
- `tools/scenes_v4.py` に `zoom_aligned_hls()` を追加し、この4シーンでは要約スライド化の切り替え時刻（`spec["at"]`）まで v-hl を残すようにした。`project/scenes-src/` を再生成したあと `python3 tools/build.py` で `project/compositions/` も再生成した。
- q02d1: ENI の枠を `{{q02d1-01}}+0.45` から表示し、ズームイン開始（シーン内 1.777秒）より前に完全不透明、ズームアウト終了（4.688秒）より後の図切替時刻（4.988秒）まで残るようにした。
- q08d1: 右側の緑枠を `{{q08d1-01}}` から、左側の枠を `{{q08d1-02}}+0.1` から表示し、左右の切り替え時は両方の枠を重ねて途切れをなくした。最後の左枠はズームアウト終了（16.171秒）より後の図切替時刻（16.471秒）まで残る。
- q10d1/q11d1: focus 枠をそれぞれ `{{q10d1-02}}` / `{{q11d1-02}}` から表示し、ズームイン開始（5.088秒）より前に完全不透明、ズームアウト終了（q10d1: 20.043秒、q11d1: 17.547秒）より後の図切替時刻まで残るようにした。
- `timeline.built.json` は 102 シーン・合計 2812.467 秒のまま。シーン尺と順序は変わっていない。
- 確認: `npm run check` exit 0 / error 0（warning は lint 4、runtime 286、craft 215、audio 286、layout info 5。無音プレースホルダーと既知の構成警告）、`overflow_check` 0 errors、`content_check --review` 0 errors。
- 目視: R13修正後の4シーンの contact sheet 4枚と、ズーム中・ズームアウト中の個別コマ9枚（645.5, 647.5, 2030.5, 2034.2, 2044.2, 2436.5, 2449.8, 2623.0, 2633.8秒）を確認し、各コマで v-hl と図が残っていることを見た。

## 2026-12-14 全編再構築（最終）

### 実装と生成

- 事前学習と Q1 は v3 系の HTML/CSS ネイティブ図、Q2 以降は既存実装の PNG 図を参照する構成で、102シーンを再生成した。
- VOICEVOX で285行を合成し、`project/audio_meta.json` を実尺で再生成した。音声合計は2497.564秒、タイムライン総尺は2812.5秒。
- START!! は11か所の正解シーンに配置し、BGM bed は `bgm_catalog.json` と seed `video04-v3-2026-12-14` から2812.5秒ちょうどで生成した。
- `rebuild.sh` は音声合成、audio_meta、シーン/タイムライン、START!!/BGM計画、bed生成、build、check までを通す。`RENDER=1 ./rebuild.sh` では `HF_SEGMENTED_CAPTURE=true` で MP4 を作り、続けて rendered MP4 review を実行する。
- 生成した MP4 は `videos/video04-vpc-network-basics/renders/video04_full.mp4`。ルールどおり mp4/wav/bed.wav/フォントはコミットしていない。

### 最終チェック

- `npx hyperframes@0.10.15 check`: exit 0、error 0。
- `node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/video04-vpc-network-basics/project`: 102 scenes、204 samples、0 errors。
- `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/video04-vpc-network-basics --review`: exit 0、0 errors。
- 見た目レビュー: `snapshot --review` の contact sheet 127枚と全102シーンの contact sheet 102枚、計229枚を確認し、個別コマ11枚を開いた。詳細は `ryo/review.md`。

### rendered MP4 review

- 対象: `renders/video04_full.mp4`（183,188,677 bytes）。
- コンテナ/映像/音声: 2812.500秒、h264 1920×1080 30fps、AAC 48kHz stereo。`ffmpeg -v error -i ... -f null -` のデコードエラーは0件。
- 音量: integrated -13.0 LUFS、LRA 3.7 LU、true peak -1.1 dBFS。-45dB基準では1610.547〜1611.557秒に1.01秒の低音量区間が1か所あったが、全編無音ではない。
- 映像抽出: 30秒間隔など96コマを抽出して4枚の contact sheet で確認し、タイトル・事前学習・問題・カウントダウン・正解・深掘り・まとめ・クレジット・切り替わりを別途5コマで確認した。真っ暗なまま残る箇所、前シーンの残り、字幕帯との重なりは見つからなかった。切り替え地点の一コマが白/黒に近いのはフェード中の見た目だった。
- START!!: 参照音源との相関で11/11か所を確認した。ナレーションにかき消されるため全長相関は0.0826〜0.1336だが、0.5秒窓では0.8907〜0.9988だった。後半ナレーションも sum-08/sum-09/q11d5-01 で参照wavとの相関0.9876〜0.9902を確認した。
- 耳での最終試聴はしていない。聴感の自然さ、BGMの好み、読みの微妙な違和感は人間側の確認に残す。

## 2026-12-15 台本監査と draw.io ルール適合

### 台本監査

- `script.md` は記録として変更していない。`ryo_request.md`、`plan.md`、`ryo/design.json` も変更していない。
- ナレーション285行にセット番号・個人名・TODOはなかった。
- 現行スキルとの主な差分は3つだった。Q2以降の正解/陥りやすいポイントが図の右側小パネル前提であること、表比較5シーンが表と図の横並びであること、video04用 draw.io 16件のうち15件に説明専用ブロックまたは説明だけの独立注記が残っていたこと。
- CIDR概念図4件は draw.io ソースがない既存PNGのため、今回は承認済み資産として維持した。

### draw.io 図の修正

- `project/tools/clean_drawio_assets.py` を追加し、canonical な `diagrams/video04-*.drawio.svg` の埋め込み draw.io XML を編集してから、draw.io desktop で SVG/PNG を再書き出しするようにした。
- 15件の図から「実際の会社だと」「公式の決まり」などの説明専用カードを取り除いた。後半の監査では、Transit Gateway のルート伝播説明、ルート優先順位の説明、`IP を持つのは ENI` だけの独立カードも取り除いた。
- CIDR、リソース名、ENI、ルート、通信方向、OK/NG、結果など、構造を読むために必要な短い注記は残した。`subnet-rules-q2` は説明専用ブロックがなかったため canonical ソースを変更していない。
- 書き出した SVG は白背景を保持し、埋め込み draw.io XML も残る。プロジェクト側 PNG も同じ内容で更新した。

### HyperFrames 実装の修正

- Q2〜Q11の正解/陥りやすいポイント18シーンについて、最初に選択肢カードを全幅で見せ、理由の行で draw.io 図を 1840×730 の全幅パネルに切り替える構成へ変えた。
- 図は全体表示から対象へ0.9秒で寄り、シーン終了前に全体へ戻す。最終的な最大ズームは q03b の 1.910倍で、2倍以内。Q2 は個別選択肢へ寄ると2倍を超えるため、カメラは行全体、ハイライトは選択肢に分けた。
- q05d7/q06d3/q09d3/q10d3/q11d4 の表比較は、小さい参照図を横に置かず HTML 表を全幅にした。
- Devin Review で指摘された q03b の対象ずれは、ゲートウェイ型の説明中は `gateway-vs-interface-endpoint` の左側、ENIを持つ側の説明では `eni-owners` のENI一覧へ切り替える形へ修正した。さらに比較図の左右 target に見出しと枠線の余白を含め、拡大時に「ルートテーブルに行を足す」が欠けないようにした。
- p02/p04/p05/p06/q01c/q01d3/sum の主要UIを y=890 のセーフエリア内へ移した。p06 の斜線矢印は水平/垂直の elbow 線へ変えた。
- draw.io PNG の高さが短くなったことで古くなった `targets.json` を修正し、削除した説明カード用の `notes` / `company` / `note` target と、使っていない `tgw` target を取り除いた。最終生成物ではカメラ矩形131件と v-hl 矩形83件のうち、画像外へ出るものは0件。最大ズームが2倍を超えるシーンも0件。

### チェック

- `npm run check`（hyperframes@0.10.15）: exit 0、error 0、warning 210。
- `node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/video04-vpc-network-basics/project`: 102 scenes、204 samples、0 errors。
- `python3 .agents/skills/ryo-hyperframes/scripts/layout_check.py videos/video04-vpc-network-basics/project`: 103 scenes、69 diagram panels、4 connectors、0 errors。
- `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/video04-vpc-network-basics --review`: exit 0、0 errors。
- 見た目レビュー: `snapshot --review` の beats/phone/seam と、修正確認用シーンシートを合わせて contact sheet 145枚を確認した。個別コマ7枚と拡大crop3枚も確認した。詳細は `ryo/review.md`。

### 再レンダリング後レビュー（2026-12-15）

- MP4: `videos/video04-vpc-network-basics/renders/video04_full.mp4`、2812.500秒、219,988,476 bytes（209.8 MiB）、h264 1920×1080 30fps、AAC 48kHz stereo。
- `ffmpeg -v error -i ... -f null -` 相当の decode 確認でエラー0件。
- 音量: integrated -13.0 LUFS、LRA 3.7 LU、true peak -1.1 dBFS。-45dB・1秒以上の無音は1610.55〜1611.56秒の1か所（1.01秒）。
- START!!: 11/11か所で `windowed_coverage_ok=true`。0.5秒窓の最大相関は0.8907〜0.9988、窓の符号付き平均は0.1551〜0.2451、後半平均は0.0599〜0.1375、正相関窓の割合は0.8667〜1.0。bed との参照相関は0.9387〜1.0。warnings/errorsはともに0件。
- 映像: 30秒間隔の96コマを4枚のコンタクトシートで確認し、真っ暗・真っ白・前シーン残り・字幕帯との重なりはなかった。追加で q03b の 790.2秒・798.7秒・806.9秒の3コマを開き、ゲートウェイ型比較図からENI一覧図への切り替え、ズーム、ハイライトがMP4上でも意図どおりであることを確認した。
- 耳での最終試聴は未実施。
