# build notes: s06-interface-endpoint-eni

- 2026-12-16: video04-vpc-network-basics の q11 から、インターフェイス型 VPC エンドポイントの ENI を題材にしたパイロットを制作。
- 画面: VPC・private subnet・EC2・VPC endpoint・SSM・ENI・通信矢印の簡略アーキ図を HTML で実装。リソース名だけを大きく残し、SG・Private DNS・route table は該当カットで強調した。
- 声: VOICEVOX ずんだもん。hook はささやき 1.32 倍、本文はノーマル 1.32 倍。総尺 59.267 秒。
- 効果音: 40 個。行の頭だけでなく、長い行の中間にも `sfx_extra.json` の `ding` を足して 3 秒以上止まらないようにした。
- チェック: `script_check.py` 0 errors、`shorts_check.py` 0 errors、`hyperframes check --safe-zone=shorts` 0 errors。Layout / Motion / Contrast / Craft / Audio の警告も 0。Lint には 10 カット構成の `timeline_track_too_dense` が残る。
- レンダー: `~/aws-saa-kb-shorts/s06-interface-endpoint-eni.mp4`。59.3 秒、1080×1920、30fps、AAC。`review_rendered_mp4.py` は errors 0、integrated loudness -10.1 LUFS、true peak -1.8 dBFS。
- BGM: 「情動カタルシス」 / まんぼう二等兵（OpenTracks、トラック1）を -26 LUFS 目標でミックス。出力は `~/aws-saa-kb-shorts/with-bgm/s06-interface-endpoint-eni-bgm.mp4`。`review_rendered_mp4.py` は errors 0、integrated loudness -11.0 LUFS、true peak -2.3 dBFS。音声確認ではナレーションが BGM に負けていないことを確認した。
- YouTube: https://youtu.be/Yra_qYGyw2c（公開、主語入り修正版）。Studio: https://studio.youtube.com/video/Yra_qYGyw2c/edit 。https://youtu.be/qRzQHwJ1EUI は冒頭タイトルに主語がなく、https://youtu.be/WYj89qBOJdc は ENI をサブネットの外に描いていたため差し替えた。現在の OAuth スコープ（`youtube.readonly` と `youtube.upload`）では旧版を非公開にできないので、YouTube Studio で非公開にする。サムネイルは 1 秒時点のタイトル画面を切り出し、動画処理の完了後に API で設定した。API では `processingStatus=succeeded`、`privacyStatus=public`、`shortsAspectRatio` のサムネイルを確認した。

## カットの確認

| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | 「AWS 1分 解説」とタイトルが 1 秒時点に出る |
| c01 | 直した | タイトルを 2 行にし、ズームを浅くして SSM が欠けないようにした |
| c02 | OK | endpoint と ENI のラベルを分けた |
| c03 | 直した | 強いズームで枠の文字が欠けたため、浅いズームに変えた |
| c04 | OK | SG の枠と 443 を endpoint ENI に重ねすぎない位置へ置いた |
| c05 | 直した | `SSM の名前` と VPC ラベルの重なりを避けた |
| c06 | 直した | route table を 1 行で読める幅にし、赤い注記を右へ分けた |
| c07 | OK | Gateway型とInterface型を 2 枚のカードで対比した |
| c08 | 直した | `まず2か所` の重複表示をやめ、SG 443 と Private DNS を独立した位置へ置いた |
| end | OK | ENI・SG・プライベートDNSの 3 語で閉じる |
