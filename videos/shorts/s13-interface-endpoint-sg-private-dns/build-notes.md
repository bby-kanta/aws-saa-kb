# build-notes — s13-interface-endpoint-sg-private-dns

## 台本で確かめたこと
- script_check: エラー 0。事実確認: インターフェイス型エンドポイントはサブネットに ENI を作り、ENI は VPC 内なので local ルートで届きルートテーブルへの行追加は不要。行を足すのはゲートウェイ型（S3・DynamoDB）。プライベート DNS 有効でサービス名が ENI のプライベート IP に解決される。SG の 443 許可が必要、という内容は正しい。

## カットごと
| カットid | OK または 直した | メモ |
|---|---|---|
| hook | 直した | chip を 40px に、pop を早めに |
| c01 | OK | |
| c02 | OK | |
| c03 | OK | |
| c04 | 直した | arch-sg 内の見出しを 36px に |
| c05 | OK | |
| c06 | 直した | サービス名チップを 32px・幅拡大。ding の合図に合わせ pop 時刻を調整 |
| c07 | 直した | arch-rt クラスが定位しなかったため s-card ベースに作り直し。zoom は punch による強調に変更 |
| c08 | OK | |
| c09 | 直した | note の pop を早めに（line_unread 解消） |
| c10 | 直した | 同上 |
| end | 直した | 静止区間に punch を追加 |

## 結果
- 尺: 67.033 秒（60 秒超えは承認済み）、12 カット
- 効果音: 71 個
- shorts_check: exit 0（0 errors）
- hyperframes check: エラー 0 件（警告は timeline_track_too_dense のみ）
- mp4: ~/aws-saa-kb-shorts/s13-interface-endpoint-sg-private-dns.mp4（4.7 MB、67.033 秒）
- BGM 付き: ~/aws-saa-kb-shorts/with-bgm/s13-interface-endpoint-sg-private-dns-bgm.mp4（-10.3 LUFS、無音区間なし、デコード OK）
- BGM: 「かんがえごと」 / ゆうり（Yuli Audio Craft）（OpenTracks 8794）
- アップロード: していない（今回の範囲外）
- 気になったこと: c07 の `zoom` の合図はカメラズームではなく punch の強調で表現した（arch-rt 問題の回避のため）。28 字超の字幕は 2 行分割で収まった

## 2026-12-24 の読みの再確認
- 耳では未確認。MLX Whisper large-v3-turbo で全 19 行を機械文字起こしし、VOICEVOX のカナと合わせて確認した。SSM、443、ENI、インターフェイス型、プライベート DNS、Session Manager に明確な誤読は見つからなかった。c08-01 の「ぎょうを」はカナでは ギョウオ になっているが、ASR は「今日を」と誤認した。耳での確認はできていない。
- 2026-04-27 再レビュー: hook の「インターフェイス型 VPC エンドポイント」の不自然な折り返しを 2 行に整え、再ビルド・再チェック・再レンダー・BGM 再ミックス済み。review_rendered_mp4 は BGM なし/ありとも errors 0。
