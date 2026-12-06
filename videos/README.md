# 解説動画

AWS SAA 学習の解説動画（HyperFrames のソースと YouTube の URL）を置く場所です。勉強 Bot のセットと事前学習、図 Bot の図を材料に作ります。

新しい動画ができたら、このディレクトリにソースを追加し、関連する `topics/` とセット記録へ相互リンクします。セット記録（`sets/`）は `export_kb.py` が再生成するので、手で書かず `data/videos.json` に追記します。

## 一覧

| 動画 | セット | 尺 | YouTube |
|---|---|---|---|
| [踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限](video01-set27-session-manager/README.md) | [Set 27](../sets/2026-12-05-set27.md) | 23:52 | [youtu.be/P4zVW7v3yrU](https://youtu.be/P4zVW7v3yrU)（公開前） |

## 置き方（今後の動画でも同じ）

1. `videos/<slug>/` を作り、再ビルドに必要なソース（企画・台本・シーンコード・ツール・音声行 JSON・ユーザー辞書・制作ノート）と、この動画用の `README.md` を置く。
2. README にはタイトル、YouTube の URL（公開前ならその旨）、尺、構成、チャプター、クレジット、再ビルド手順を書く。
3. 関連する `topics/` に「解説動画」欄を足し、こちらからもトピックへリンクする。
4. `data/videos.json` に `set_id` とパスを追記する（`export_kb.py` が `sets/` の「解説動画」欄に出す）。
5. `index.md` の案内と、この一覧表を更新する。

レンダー済みの mp4、生成した音声 wav、OpenTracks の音源ファイルは置きません（音源の再配布は規約でできないため、入手先だけを記します）。

## BGM 候補

音源は OpenTracks（旧 DOVA-SYNDROME）から公式ダウンロードする。試聴用の YouTube からは取らない。音源ファイル自体はこのリポジトリに置かない（再配布は規約でできないため、入手先だけを記す）。

今後の動画では、制作に入る前に候補からランダムに 1 曲を選び、その動画フォルダの `bgm_choice.json` に記録する（同じ動画の再ビルドは同じ曲になる）。説明欄のクレジットはその記録を使う。加工は 3 秒のクロスフェードで全尺までループし、発話中は約 −18 dB にダッキングする。ループ素材でない曲も同じ手順でつなぐ。

| 曲 | 作曲 | OpenTracks | 備考 |
|---|---|---|---|
| ちょっと忘れ物をしちゃった的なBGM | 鷹尾まさき | [2591](https://opentracks.com/bgm/detail/2591) | 非ループ。セット27（video01）で使用 |
| たんさくにっき | Tenkichi | [5705](https://opentracks.com/bgm/detail/5705) | 非ループ、5:57。2017-01-11 公開。公式 YouTube（参考）: [youtu.be/Ts6UPHClqYM](https://youtu.be/Ts6UPHClqYM) |
