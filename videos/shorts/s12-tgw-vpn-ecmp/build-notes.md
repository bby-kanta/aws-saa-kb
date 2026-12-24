# build-notes — s12-tgw-vpn-ecmp

## 台本で確かめたこと
- script_check: エラー 0。事実確認: 標準トンネルは 1 本あたり最大約 1.25Gbps、VGW 終端では 1 トンネルしか使われず ECMP は使えない、TGW 終端なら ECMP で複数トンネルに分散（BGP の動的ルーティングが必要）、接続 2 本＝トンネル 4 本で計算上約 5Gbps、という内容は正しい。
- 「計算上は」が VOICEVOX で「ケイサンジョは」と読まれるため、voice/tts_fixes.json で「ケイサンジョオワ」に置換して再合成（効果音の合図「ケイサンジョオ」と一致させるため。本編と同じ種類の対処）

## カットごと
| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | |
| c01 | OK | 約1.25 Gbps の大数字 |
| c02 | 直した | 静止区間 3.05 秒を hl 追加で解消。支給図（VGW 終端）を zoomTo で使用 |
| c03 | OK | 支給図に通信中/予備チップと × を重ねた |
| c04 | OK | 束ねられない conceptual 図（HTML） |
| c05 | 直した | 支給図（TGW 終端）を使用。オーバーレイ文字を 44px に拡大 |
| c06 | 直した | 同上 |
| c07 | OK | トンネル 4 本 → countUp で 約5 Gbps |
| c08 | OK | ハブ構成（HTML） |
| end | OK | |

## 結果
- 尺: 65.3 秒（60 秒超えは承認済み）、10 カット
- 効果音: 65 個
- shorts_check: exit 0（0 errors）
- hyperframes check: エラー 0 件（警告は timeline_track_too_dense のみ）
- mp4: ~/aws-saa-kb-shorts/s12-tgw-vpn-ecmp.mp4（5.7 MB、65.3 秒）
- BGM 付き: ~/aws-saa-kb-shorts/with-bgm/s12-tgw-vpn-ecmp-bgm.mp4（-10.4 LUFS、無音区間なし、デコード OK）
- BGM: 「ちゅーとりある！」 / Make a field Music（OpenTracks 5560）
- アップロード: していない（今回の範囲外）
- 気になったこと: 支給図 2 枚は縦画面では帯状にズームして使用し、細かい図内文字は HTML のチップで補う構成にした。28 字超の字幕は 2 行分割で収まった

## 2026-12-24 の読みの再確認
- 耳では未確認。MLX Whisper large-v3-turbo で全 18 行を機械文字起こしし、VOICEVOX のカナと合わせて確認した。ECMP、BGP、1.25、Gbps、Transit Gateway、仮想プライベートゲートウェイに明確な誤読は見つからなかった。c05-02 の ECMP は ASR では頭の音が取れなかったが、同じカナの c06-01 と end-02 は ECMP と認識されている。hook はささやき声のため ASR の誤認が大きく、耳での確認はできていない。
- 2026-04-27 再レビュー: c01 の「標準のトンネル 1本あたり」の切れと c08 の注釈の重なりを直し、再ビルド・再チェック・再レンダー・BGM 再ミックス済み。review_rendered_mp4 は BGM なし/ありとも errors 0。
