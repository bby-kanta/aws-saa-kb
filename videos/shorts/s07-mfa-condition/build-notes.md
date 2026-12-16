# build notes: s07-mfa-condition

- 2026-12-16: video02-passrole-v2 の残り候補から制作。
- 画面: 文字カードに加えて、HTML の簡略な関係図を使った。2026-12-16 の試作では、Terraform の `aws_iam_policy_document` をコードブロック風UIで見せ、MFAなしの本番S3削除を禁止する具体例を入れた。
- 声: VOICEVOX ずんだもん。hook はささやき 1.32 倍、本文はノーマル 1.32 倍。総尺 57.867 秒。
- 効果音: 45 個。行の頭だけでなく、長い行や読み上げ後の待ちにも `sfx_extra.json` の `ding` を足した。
- チェック: `script_check.py` 0 errors、`shorts_check.py` 0 errors、`hyperframes check --safe-zone=shorts` 0 errors。Layout / Motion / Contrast / Craft / Audio の警告も 0。Lint には 10 カット構成の `timeline_track_too_dense` が残る。
- 見た目: `snapshot --review` の beat sheet と phone sheet で全カットを確認し、タイトルの主語、図の文字サイズ、カードの収まり、字幕の安全領域を確認した。
- レンダー: `~/aws-saa-kb-shorts/s07-mfa-condition.mp4`。57.9 秒、1080×1920、30fps、AAC、5,325,525 bytes。`review_rendered_mp4.py` は errors 0、integrated loudness -9.5 LUFS、true peak -1.3 dBFS。
- BGM: 「かけっこ競争」 / ハヤシユウ（OpenTracks）を -26 LUFS 目標でミックス。BGM の補正ゲインは -11.37 dB。出力は `~/aws-saa-kb-shorts/with-bgm/s07-mfa-condition-bgm.mp4`、5,379,136 bytes。`review_rendered_mp4.py` は errors 0、integrated loudness -10.5 LUFS、true peak -1.2 dBFS。
- YouTube: 公開中の https://youtu.be/oTxW5upF34Q は Terraform 試作の反映前の映像。サムネイルは 1 秒時点のタイトル画面を切り出し、動画処理の完了後に API で設定した。API では `processingStatus=succeeded`、`privacyStatus=public`、`shortsAspectRatio` のサムネイルを確認した。Terraform 試作版は未公開。

## カットの確認

| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | 確認済み |
| c01 | 直した | Terraform のコードブロック風UIに替え、読む時間を確保した |
| c02 | 直した | MFAなしでは S3 を削除できない例を入れた |
| c03 | 直した | MFAなしの本番S3削除を Deny にする例を入れた |
| c04 | 直した | 図内の注記を 32px 以上にそろえた |
| c05 | 直した | 図内の注記を 32px 以上にそろえた |
| c06 | 直した | 図内の注記を 32px 以上にそろえた |
| c07 | 直した | 本番S3の削除を MFA 付きに絞る例を入れた |
| c08 | 直した | 図内の注記を 32px 以上にそろえた |
| end | 直した | 長い条件キーを 2 行にし、中間に `ding` と強調を足した |
