# build-notes

## 台本で確かめたこと

- 元動画 `video02-passrole-v2` の該当シーンと `sources.md` を参照し、用語・権限の書き場所・条件キーの意味が元動画と食い違わないことを確認した。
- `script_check.py` でショート形式を確認し、55〜59.5秒の台本に調整した。

## カットごとの確認

| カットid | OK または 直した | メモ |
|---|---|---|
| hook | OK | レンダー済み |
| c01 | OK | レンダー済み |
| c02 | OK | レンダー済み |
| c03 | OK | レンダー済み |
| c04 | OK | レンダー済み |
| c05 | OK | レンダー済み |
| c06 | OK | レンダー済み |
| c07 | OK | レンダー済み |
| c08 | OK | レンダー済み |
| end | OK | レンダー済み |

## 画面と音

- 見出し・図・カードは画面中央に寄せた。
- 説明カードに加えて、HTML のノードと矢印で関係図を置いた。
- hook のささやきは本文と同じ 1.32 倍にした。
- BGM を後から足す前提で、声は `target_lufs` -10.0、効果音は `peak_db` 0.0 にした。

## 尺と効果音

- 総尺: 56.500 秒
- 効果音: 46 件

## チェック

- script_check: エラー 0 件
- shorts_check: エラー 0 件
- hyperframes check: エラー 0 件、レイアウト警告 0 件、コントラスト警告 0 件
- review_rendered_mp4: エラー 0 件、警告 0 件

## mp4

- パス: `~/aws-saa-kb-shorts/s01-assume-vs-passrole.mp4`
- 尺: 56.5 秒
- 音量: -9.7 LUFS
- 容量: 5.5 MiB

## 気になったこと

- hyperframes check は timeline_track_too_dense の警告が出る。これは 1 本を 10 カットで構成しているためで、レイアウト・コントラストの警告はない。
- line_unread: 「開発者は、ロールに切り替わりません。」の表示が 1.47 秒で、hyperframes の目安より短い。

## BGM と公開

- BGM: 「8-bit Aggressive1」 / もっぴーさうんど（OpenTracks） https://opentracks.com/bgm/detail/1978
- BGM 付き mp4: `~/aws-saa-kb-shorts/with-bgm/s01-assume-vs-passrole-bgm.mp4`
- BGM の音量: -26 LUFS に合わせ、ミックス後に 2 dB 下げた
- YouTube: https://youtu.be/WFTYEm_YL8A（公開）
- Studio: https://studio.youtube.com/video/WFTYEm_YL8A/edit
- サムネイル: 1秒時点の「AWS 1分 解説」とタイトルの画面を API で設定した
