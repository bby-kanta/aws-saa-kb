# build notes: s08-terraform-passrole

- 2026-12-16: video02-passrole-v2 の残り候補から制作。
- 画面: 文字カードに加えて、HTML の簡略な関係図を使った。テーマごとの主体と矢印を大きく残し、詳細はカットごとに絞った。
- 声: VOICEVOX ずんだもん。hook はささやき 1.32 倍、本文はノーマル 1.32 倍。総尺 57.967 秒。
- 効果音: 45 個。行の頭だけでなく、長い行や読み上げ後の待ちにも `sfx_extra.json` の `ding` を足した。
- チェック: `script_check.py` 0 errors、`shorts_check.py` 0 errors、`hyperframes check --safe-zone=shorts` 0 errors。Layout / Motion / Contrast / Craft / Audio の警告も 0。Lint には 10 カット構成の `timeline_track_too_dense` が残る。
- 見た目: `snapshot --review` の beat sheet と phone sheet で全カットを確認し、タイトルの主語、図の文字サイズ、カードの収まり、字幕の安全領域を確認した。
- レンダー: `~/aws-saa-kb-shorts/s08-terraform-passrole.mp4`。58.0 秒、1080×1920、30fps、AAC、4,856,450 bytes。`review_rendered_mp4.py` は errors 0、integrated loudness -9.6 LUFS、true peak -1.2 dBFS。
- BGM: 「クッキング・ウォー」 / 稿屋 隆（OpenTracks）を -26 LUFS 目標でミックス。BGM の補正ゲインは -15.95 dB。出力は `~/aws-saa-kb-shorts/with-bgm/s08-terraform-passrole-bgm.mp4`。`review_rendered_mp4.py` は errors 0、integrated loudness -10.6 LUFS、true peak -1.7 dBFS。
- YouTube: サムネイルは AWSロゴ・Terraformコード・具体例を使った静止画を作成済みだが、設定時に YouTube の `uploadRateLimitExceeded` が返り、まだ設定できていない。動画自体は `processingStatus=succeeded`、`privacyStatus=public`。

## カットの確認

| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | 確認済み |
| c01 | OK | 確認済み |
| c02 | OK | 確認済み |
| c03 | OK | 確認済み |
| c04 | OK | 確認済み |
| c05 | 直した | カードが読み切れるよう、カット後半を延ばした |
| c06 | OK | 確認済み |
| c07 | OK | 確認済み |
| c08 | OK | 確認済み |
| end | OK | 確認済み |
