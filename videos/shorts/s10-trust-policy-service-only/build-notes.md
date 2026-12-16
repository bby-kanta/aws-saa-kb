# build notes: s10-trust-policy-service-only

- 2026-12-16: video02-passrole-v2 の残り候補から制作。
- 画面: 文字カードに加えて、HTML の簡略な関係図を使った。テーマごとの主体と矢印を大きく残し、詳細はカットごとに絞った。
- 声: VOICEVOX ずんだもん。hook はささやき 1.32 倍、本文はノーマル 1.32 倍。総尺 57.033 秒。
- 効果音: 43 個。行の頭だけでなく、長い行や読み上げ後の待ちにも `sfx_extra.json` の `ding` を足した。
- チェック: `script_check.py` 0 errors、`shorts_check.py` 0 errors、`hyperframes check --safe-zone=shorts` 0 errors。Layout / Motion / Contrast / Craft / Audio の警告も 0。Lint には 10 カット構成の `timeline_track_too_dense` が残る。
- 見た目: `snapshot --review` の beat sheet と phone sheet で全カットを確認し、タイトルの主語、図の文字サイズ、カードの収まり、字幕の安全領域を確認した。
- レンダー: `~/aws-saa-kb-shorts/s10-trust-policy-service-only.mp4`。57.033 秒、1080×1920、30fps、AAC、4,602,117 bytes。`review_rendered_mp4.py` は errors 0、integrated loudness -9.8 LUFS、true peak -1.6 dBFS。
- BGM: 「追いかけっこキャッハー」 / 今川彰人オーケストラ（OpenTracks）を -26 LUFS 目標でミックス。BGM の補正ゲインは -17.08 dB。出力は `~/aws-saa-kb-shorts/with-bgm/s10-trust-policy-service-only-bgm.mp4`。`review_rendered_mp4.py` は errors 0、integrated loudness -10.7 LUFS、true peak -1.9 dBFS。
- YouTube: YouTube へのアップロード開始時にチャンネル側の `uploadLimitExceeded` が返り、まだ公開できていない。BGM 付き mp4 と投稿文は作成済み。上限が戻ったあとに同じファイルをアップロードし、AWSロゴ・Terraformコード・具体例を使った静止画をサムネイルに設定する。

## カットの確認

| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | 確認済み |
| c01 | 直した | カードが読み切れるよう後半を延ばし、`ding` と強調を足した |
| c02 | OK | 確認済み |
| c03 | OK | 確認済み |
| c04 | 直した | 長いサービス名を読む行を短くした |
| c05 | OK | 確認済み |
| c06 | OK | 確認済み |
| c07 | OK | 確認済み |
| c08 | OK | 確認済み |
| end | OK | 確認済み |
