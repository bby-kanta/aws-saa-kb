# ショートの公開（BGM・YouTube）

`ryo-shorts` の公開手順です。mp4、mp3、OAuth のトークンはコミットしません。

## BGM を選ぶ

1. 勘太さんが候補の OpenTracks URL または曲 ID を指定したら、その中から本数ぶんをランダムに選びます。指定がなければ `videos/README.md` の BGM 候補から選びます。
2. 音源は OpenTracks の公式ダウンロードページから取ります。試聴プレーヤーや YouTube からは取りません。
3. 曲名・作曲者・OpenTracks URL・選んだトラック番号を記録します。説明文のクレジットに使います。
4. `videos/README.md` の候補表にトラック番号の指定があるときは、`9386:2` のように曲 ID のあとへ付けます。番号を付けないときはトラック1を使います。

```bash
python3 videos/tools/download_opentracks.py 6371 9386:2 \
  --out-dir ~/aws-saa-kb-shorts/bgm \
  --metadata-out ~/aws-saa-kb-shorts/bgm/selection.json
```

ダウンロードした mp3 は `~/aws-saa-kb-shorts/bgm/` に置き、リポジトリには入れません。

## BGM をミックスする

レンダー済みの BGM なし mp4 へ、1 曲をループして乗せます。ナレーションを優先するため、既定では BGM 単体を -26 LUFS に合わせ、ミックス後に 2 dB 下げてクリップを避けます。

```bash
python3 videos/tools/mix_bgm_into_video.py \
  ~/aws-saa-kb-shorts/sNN-<topic>.mp4 \
  ~/aws-saa-kb-shorts/bgm/<track>.mp3 \
  -o ~/aws-saa-kb-shorts/with-bgm/sNN-<topic>-bgm.mp4

python3 videos/tools/review_rendered_mp4.py \
  ~/aws-saa-kb-shorts/with-bgm/sNN-<topic>-bgm.mp4 \
  --expected-duration <総尺> --interval-s 5
```

尺が変わっていないこと、デコードエラーがないこと、最終音声が無音でないことを確かめます。可能なら冒頭 20 秒を耳または音声確認ツールで聴き、ナレーションが BGM に負けないことを確かめます。

## タイトルと説明文

- タイトルの末尾に `#AWS #SAA` を付けます。100 文字以内に収めます。
- 説明文には元の長尺動画へのリンクを「関連動画（元の解説動画）」として入れます。
- 説明文には `#Shorts #AWS #SAA` と、使ったフリー素材のクレジットを入れます。BGM は曲名・作曲者・OpenTracks URL を書き、効果音ラボと VOICEVOX も書きます。
- YouTube Data API v3 には Shorts の「関連動画」を設定する項目はありません。説明文のリンクは必ず入れます。Shorts プレーヤーに出るクリック可能な関連動画も必要なら、YouTube Studio で手動設定します。

説明文の例は次のとおりです。

```text
<IAM の一文説明>

関連動画（元の解説動画）
https://youtu.be/<元動画id>

#Shorts #AWS #SAA

---
使用したフリー素材

BGM: 「<曲名>」 / <作曲者>（OpenTracks）
https://opentracks.com/bgm/detail/<id>

効果音: 効果音ラボ
https://soundeffect-lab.info/

音声: VOICEVOX:ずんだもん
```

## YouTube へアップロードする

最初にチャンネルを確かめます。OAuth の 3 つ（`YOUTUBE_OAUTH_CLIENT_ID`、`YOUTUBE_OAUTH_CLIENT_SECRET`、`YOUTUBE_OAUTH_REFRESH_TOKEN`）は環境変数に入れ、コマンドやログに値を書きません。

```bash
python3 videos/tools/upload_youtube.py whoami
```

必ず `--dry-run` でタイトル・説明文・公開設定を確かめてから送ります。アップロード直後は動画処理が終わっていないことがあるので、この段階では `--no-thumbnail` を付けます。子ども向けではないので `--no-made-for-kids` を付けます。

```bash
python3 videos/tools/upload_youtube.py upload \
  --video ~/aws-saa-kb-shorts/with-bgm/sNN-<topic>-bgm.mp4 \
  --title '<タイトル> #AWS #SAA' \
  --description-file <説明文.txt> \
  --no-thumbnail \
  --privacy public \
  --no-made-for-kids \
  --language ja \
  --dry-run
```

エラーがなければ `--dry-run` を外して同じコマンドを実行します。返ってきた JSON の `privacy_status` が `public` であることも確かめ、`https://youtu.be/<id>` と Studio URL を `youtube.md` と最終報告に残します。OAuth アプリの審査状況によって `private` に固定される場合は、そのことを報告し、公開へ変えるには YouTube Studio での操作が要ることを伝えます。1 日に送れる本数には API クォータの上限があるため、複数本を送る前に残り本数を意識します。

## ショートのサムネイルを作って設定する

サムネイルは動画の 1 コマをそのまま使わず、1080×1920 の静止画として作ります。次の型を使います。

- 上部には AWS ロゴを置き、ロゴ画像の黒い背景は抜きます。右に「1分解説」をテキストで置き、ボタンや黒い帯にしません。ロゴの上端は y=220px に置き、画面上端には置きません。
- タイトルは `MFAなしの操作を許可しない方法` のように、何を防ぐか、どう設定するかが分かる文にします。`Terraformなら` のように手段だけを題名にしません。
- 中央には Terraform のコードを暗いコードパネルで見せます。完全な IaC ではなく、その動画で説明する設定が分かる行に絞ります。
- 下部には `例：MFAなしなら本番S3削除は Deny` のような具体例を入れ、そのカードの中に条件キーやリソース名の帯を入れます。カードの下端は y=1520px より上に置き、画面下端へ独立した帯を置きません。
- 白または薄い色を背景にし、AWS ロゴ・タイトル・コード・具体例を大きく使います。動画の安全領域ではなく、静止画としての読みやすさを優先します。
- Shorts のチャンネルページや検索では、9:16 のサムネイルが 2:3 のカードで表示されることがあります。このとき 1080×1920 の画像は中央の 1620px だけが見え、上下それぞれ約 150px が切れます。
- モバイルの UI に重なる部分も考え、AWS ロゴ・タイトル・コード・具体例・キーの文字は x=70〜1010px・y=220〜1520px の内側に入れます。背景の円やカードの枠はこの範囲を出ても構いませんが、ロゴと文字は出しません。

生成には `.agents/skills/ryo-shorts/scripts/make_thumbnail.py` を使います。JSON には `title1`、`title2`、`label`、`code`、`example1`、`example2`、`key` を書きます。`code` は行の配列か改行入りの文字列にします。AWS ロゴは `.agents/skills/ryo-shorts/assets/aws-logo-transparent.png` に入っています。

```bash
python3 .agents/skills/ryo-shorts/scripts/make_thumbnail.py \
  <spec.json> \
  -o ~/aws-saa-kb-shorts/thumbnails/sNN-<topic>-thumbnail.png
```

生成した画像を開き、上 150px と下 150px が見えなくなる想定で、AWS ロゴと文字が欠けないことを確かめます。

動画処理が `succeeded` になってから `set-shorts-thumbnail` で設定します。処理中で失敗したときは、数分置いて同じコマンドをもう一度実行します。

```bash
python3 videos/tools/upload_youtube.py set-shorts-thumbnail \
  --video-id <id> \
  --thumbnail ~/aws-saa-kb-shorts/thumbnails/sNN-<topic>-thumbnail.png
```
