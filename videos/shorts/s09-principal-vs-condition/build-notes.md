# build notes: s09-principal-vs-condition

- 2026-12-16: video02-passrole-v2 の残り候補から制作。
- 画面: 文字カードに加えて、HTML の簡略な関係図を使った。テーマごとの主体と矢印を大きく残し、詳細はカットごとに絞った。
- 声: VOICEVOX ずんだもん。hook はささやき 1.32 倍、本文はノーマル 1.32 倍。総尺 58.667 秒。
- 効果音: 46 個。行の頭だけでなく、長い行や読み上げ後の待ちにも `sfx_extra.json` の `ding` を足した。
- チェック: `script_check.py` 0 errors、`shorts_check.py` 0 errors、`hyperframes check --safe-zone=shorts` 0 errors。Layout / Motion / Contrast / Craft / Audio の警告も 0。Lint には 10 カット構成の `timeline_track_too_dense` が残る。
- 見た目: `snapshot --review` の beat sheet と phone sheet で全カットを確認し、タイトルの主語、図の文字サイズ、カードの収まり、字幕の安全領域を確認した。
- レンダー: `~/aws-saa-kb-shorts/s09-principal-vs-condition.mp4`。58.7 秒、1080×1920、30fps、AAC、5,077,770 bytes。`review_rendered_mp4.py` は errors 0、integrated loudness -10.5 LUFS、true peak -1.0 dBFS。
- BGM: 「ちゅーとりある！」 / Make a field Music（OpenTracks）を -26 LUFS 目標でミックス。BGM の補正ゲインは -10.48 dB。出力は `~/aws-saa-kb-shorts/with-bgm/s09-principal-vs-condition-bgm.mp4`。`review_rendered_mp4.py` は errors 0、integrated loudness -11.4 LUFS、true peak -2.4 dBFS。
- YouTube: YouTube へのアップロード開始時にチャンネル側の `uploadLimitExceeded` が返り、まだ公開できていない。BGM 付き mp4 と投稿文は作成済み。上限が戻ったあとに同じファイルをアップロードし、AWSロゴ・Terraformコード・具体例を使った静止画をサムネイルに設定する。

## カットの確認

| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | 確認済み |
| c01 | 直した | 図内の注記を 32px 以上にそろえた |
| c02 | 直した | 図内の注記を 32px 以上にそろえた |
| c03 | 直した | 図内の注記を 32px 以上にそろえた |
| c04 | 直した | 図内の注記を 32px 以上にそろえた |
| c05 | 直した | 図内の注記を 32px 以上にそろえた。カードが読み切れるよう後半を延ばし、`ding` と強調を足した |
| c06 | 直した | 図内の注記を 32px 以上にそろえた |
| c07 | 直した | 図内の注記を 32px 以上にそろえた。カードが読み切れるよう後半を延ばし、`ding` と強調を足した |
| c08 | 直した | 図内の注記を 32px 以上にそろえた |
| end | OK | 確認済み |
