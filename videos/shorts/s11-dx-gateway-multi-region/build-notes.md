# build-notes — s11-dx-gateway-multi-region

## 台本で確かめたこと
- script_check: エラー 0。事実確認: Direct Connect ゲートウェイはグローバルリソースで、プライベート仮想インターフェイス経由で複数リージョン・複数アカウントの VPC の VGW と関連付ける。VPC ピアリングは VPC 同士専用でオンプレ接続には使えない、IGW 経由は専用線にならない、という台本の NG 例の構成は正しい。

## カットごと
| カットid | OK または 直した | メモ |
|---|---|---|
| hook | 直した | 92px だと 2 行目が折り返したので 76px に。chip 幅も拡大 |
| c01 | 直した | タイトルを「本社と複数リージョン」に短縮（画面側だけ。ナレーションは台本どおり） |
| c02 | 直した | 「専用線が増える」ラベルが本社ノードと重なったので位置を移動 |
| c03 | OK | |
| c04 | 直した | 赤ラベルの幅を広げた |
| c05 | OK | |
| c06 | OK | |
| c07 | 直した | タイトルを 56px に縮小 |
| c08 | 直した | レイアウトを作り直し（中央寄せ・拡大） |
| c09 | OK | |
| end | OK | |

## 結果
- 尺: 66.333 秒（60 秒超えは依頼で承認済み）、11 カット
- 効果音: 62 個（台本の分 + sfx_extra.json の分）
- shorts_check: exit 0（0 errors）
- hyperframes check: エラー 0 件（警告は timeline_track_too_dense のみ。ショートの構造上やむを得ない）
- mp4: ~/aws-saa-kb-shorts/s11-dx-gateway-multi-region.mp4（4.8 MB、66.333 秒）
- BGM 付き: ~/aws-saa-kb-shorts/with-bgm/s11-dx-gateway-multi-region-bgm.mp4（-10.6 LUFS、無音区間なし、デコード OK）
- BGM: 「たんさくにっき」 / Tenkichi（OpenTracks 5705）
- アップロード: していない（今回の範囲外）
- 気になったこと: end カットの JS に `hl2:` ラベル構文が残っているがビルド・レンダーは正常。28 字超の字幕は build.py の分割で 2 行に収まり、360px 幅のレビューでも読めた

## 2026-12-24 の再確認と修正
- c08 の「仮想プライベートゲートウェイ」が枠の中で 3 行に潰れていたため、枠を 260px から 300px に広げ、文字を 34px から 32px にし、強調枠も 280px から 320px に広げた。台本とナレーションは変えていない。
- 修正後に build.py、shorts_check（--length=55:70）、hyperframes check、c08 の 5 コマ確認、再レンダー、BGM の再ミックスを行った。mp4 は 4,965,725 bytes、BGM 付きは 5,042,686 bytes。どちらも 66.333 秒、1080×1920、無音区間なし、デコードエラーなし。
- 読みは耳では未確認。MLX Whisper large-v3-turbo で全 19 行を機械文字起こしし、VOICEVOX のカナと合わせて確認した。Direct Connect、Direct Connect ゲートウェイ、プライベート仮想インターフェイス、VPC ピアリングに明確な誤読は見つからなかった。hook はささやき声のため ASR の誤認が大きく、耳での確認はできていない。
- 2026-04-27 再レビュー: c04 の「インターネット経由」と c06 の「グローバルなリソース」が切れていたため帯を広げ、再ビルド・再チェック・再レンダー・BGM 再ミックス済み。review_rendered_mp4 は BGM なし/ありとも errors 0。
