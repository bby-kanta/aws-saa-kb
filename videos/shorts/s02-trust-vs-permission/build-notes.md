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

## 尺と効果音

- 総尺: 58.800 秒
- 効果音: 台本 29 件、実装追加 15 件、合計 44 件

## チェック

- shorts_check: exit 0
- hyperframes check: エラー 0 件
- review_rendered_mp4: エラー 0 件、警告 0 件

## mp4

- パス: `~/aws-saa-kb-shorts/s02-trust-vs-permission.mp4`
- 尺: 58.8 秒
- 容量: 4.3 MiB

## 気になったこと

- 今回は 5 本を一通り作る試作として、画面は図解ではなく大きな文字カード中心にした。内容確認後、山場のカットは AWS 構成図や関係図に置き換える余地がある。
- hyperframes check は timeline_track_too_dense と line_unread の警告が出る。line_unread は後半カードの表示時間が短いためで、次回は文字数をさらに減らすか、先に薄く出す構成に変えたい。
