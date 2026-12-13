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

- いま入っている `project/audio_meta.json` は **仮** です。`voice/dur_all.json` の推定秒 285 行分をそのまま入れ、`path` はなく `words` も空です。
- そのため HyperFrames 上では音声は鳴りません。box 側で VOICEVOX 音声を作り、実測秒・`path`・`words` を持つ本物の `audio_meta.json` に差し替えてください。
- 画面内の時刻は秒数直書きではなく `{{行id}}` / `{{行id.end}}` / `{{@dur}}` から生成しているので、実尺差し替え後は build し直せば追従します。
- BGM 配置、START!! の差し込み、音声合成、フルレンダーは Mac 側ではやっていません。box 側で行ってください。
- `crd` の曲名・作曲者名は `scenes-src/crd.html` 内の `CREDIT_ITEMS` 配列を差し替える形にしてあります。現在は仮文です。

## 尺と構成の確認

- シーン数: config / built / design とも 102、順序一致。
- 行数: 285、字幕は `script_gen` の表示用テキストと一致確認。
- 総尺: built 2789.4 秒、design 2789.7 秒。差は -0.3 秒。シーンごとの差はフレーム丸めによる ±0.067 秒以内。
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

- すべての図は最初から全体表示で、カメラの pan/zoom は使わなかった。したがって 1.2 倍超のズーム中に `.v-hl` が見える条件、0.8 秒以上のカメラ移動、終了前に全体へ戻す条件には違反しない構成。
- 小さい文字は PNG 内の文字をズームで読ませるのではなく、右レールまたは表カードに台本の要点を出す方針。
- D14 は HyperFrames の表カード、q06d3/q09d3/q10d3/q11d4 も指定どおり表カード。
- D8/D16/D17 は PNG 内で Before/After が 1 枚に並んだものをそのまま表示。

## 残っている懸念

- 深掘りの多くは、台本行を右レールの要点カードにする共通レイアウトで作っている。全部件は design の画面指定を反映しているが、46分・102シーン全部を1シーンずつ同じ密度で手作り調整した video03 よりは定型度が高い。
- つまずきシーンは選択肢カードと図を出しているが、一部は下半分に余白が大きい。意味上の要件は満たしているが、box で時間があれば Q4/Q6 などのカード配置を詰めてよい。
- `npm run check` は error 0・終了コード 0 だが、上記 warning は残る。実音声入りで再チェックし、必要なら長い行の途中に補助カードや軽いハイライト遷移を足すと `dead_stretch` を減らせる。
- 現在は無音プロジェクトなので、音声同期・BGM ダッキング・START!! の確認は box 側の実尺差し替え後に必要。
