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
