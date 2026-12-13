# AGENTS.md — AI 向けの読み方・書き方

このリポジトリは、勘太さんの AWS SAA 学習の知識ベースです。勉強 bot と「AWSの質問窓口」bot が読み書きします。**作業の前に必ずこのファイルを読みます。**

## フォルダ構成

| パス | 内容 | 誰が書くか |
|---|---|---|
| `index.md` | 目次と現状サマリー（正答率、苦手トピック、復習予定、分野ごとのトピック一覧） | `<!-- AUTO:... -->` の中は export_kb.py、外は AI |
| `rules/` | 出題ルール（`question-style.md`）と苦手判定ルール（`weak-topic-detection.md`） | AI（勘太さんと合意した変更だけ） |
| `topics/` | サービス・論点ごとの知識ページ | AI が手で育てる（出題履歴の欄だけ自動） |
| `sets/` | 出題セットの記録（1セット1ファイル） | export_kb.py |
| `log/` | 月ごとの学習ログ。`log/manual/YYYY-MM-DD.md` は手書きメモ | export_kb.py ／ メモは AI |
| `data/due.json` | 復習予定（期日順） | export_kb.py |
| `data/stats.json` | 分野別・トピック別の正答率、出題数、直近の誤答日、苦手判定 | export_kb.py |
| `data/question_topics.json` | 問題 ID → トピックのスラッグ | AI（新しい問題を作るたびに追記） |
| `data/weak_notes.json` | 自己申告の苦手、混同で確定した苦手 | AI |
| `diagrams/` | `.drawio.svg` の図と `index.md`（図の一覧） | AI（主に AWSの質問窓口 bot） |
| `videos/` | 解説動画の HyperFrames ソースと YouTube URL。一覧は `videos/README.md` | AI（主に動画作成 bot）。新しい動画のたびに追加 |
| `data/videos.json` | セット ID → 解説動画（`export_kb.py` が `sets/` の「解説動画」欄に出す） | AI |
| `tools/export_kb.py` | 再生成スクリプトの控え（正本は box の `/home/box/study/export_kb.py`） | 自動コピー |
| `.agents/skills/` | りょう向けの作業スキル（AWS構成図、HyperFrames動画実装） | AI（変更は勘太さんと合意したときだけ） |

## スキル

りょう向けのスキルが `.agents/skills/` にあります。該当する作業を依頼されたら、作業前に必ず該当する `SKILL.md` を読み、そこに書かれた範囲・禁止事項・レビュー手順に従います。

| スキル | 使うとき | 要点 |
|---|---|---|
| `.agents/skills/ryo-aws-diagram/SKILL.md` | AWS 構成図の作成を依頼されたとき | 出力は `~/aws-diagrams/<依頼名>/` に限定し、KB の変更・コミット・push はしない。描き方の正本は `references/` |
| `.agents/skills/ryo-hyperframes/SKILL.md` | `videos/<video-slug>/ryo_request.md` で HyperFrames 実装を依頼されたとき | 指定ブランチで対象動画ディレクトリ内だけを編集し、3つのチェックと全シーンの見た目レビューを済ませてから指定ブランチだけを push する |

## 読む順番
1. `index.md`：全体の状況、苦手トピック一覧、次の復習。
2. `data/due.json` と `data/stats.json`：今日が期日の復習、トピックごとの正答率と直近の誤答日。
3. 必要な `topics/`：対象トピックを読み、末尾の「関連トピック」を **2段階までたどって** 読みます（A → B → C まで）。勘太さんの誤答傾向は「よく混同する点・勘太さんの誤答傾向」にあります。
4. 必要なら `sets/`：過去の問題文・選択肢・解説を確認するときだけ開きます。
5. 解説動画があるトピックでは `videos/` も参照します（一覧は `videos/README.md`）。

出題やレッスンの前、深掘りの質問に答える前は、必ず 1〜3 を読みます。文体と出題形式は `rules/question-style.md` に従います。

## 書き方

### 採点・セット作成・レッスンのたび（1セット1コミット）
1. DB（`/home/box/study/aws-saa.db`）を `quizdb.py` で更新します（new-set、set-replies、grade など）。
2. 新しい問題を作ったら、`data/question_topics.json` に「問題 ID → トピックのスラッグ」を追記します。該当するトピックがなければ、新しいトピックページを作ります（下のテンプレート）。
3. 採点したら、誤答した問題のトピックの「よく混同する点・勘太さんの誤答傾向」に、日付・選んだ選択肢・何と混同したかを書き足します。同じ混同が2回以上なら `data/weak_notes.json` の `confirmed` に追加します（`rules/weak-topic-detection.md`）。
4. 深掘りの質問や自己申告があれば、該当トピックに書き足し、`log/manual/YYYY-MM-DD.md` にも1行メモします。
5. `python3 /home/box/study/export_kb.py` を実行し、出力の `unmapped_questions`・`one_way_links`・`links_to_missing_topics` が空であることを確認します。
6. `bash /home/box/study/kb_push.sh "コミットメッセージ"` でコミットして push します。1セット（出題1回、または採点1回）につき1コミットにまとめます。

### export_kb.py の使い方
```
python3 /home/box/study/export_kb.py           # 再生成（sets/、log/、data/due.json、data/stats.json、index.md の AUTO 部分、topics の出題履歴）
python3 /home/box/study/export_kb.py --check   # 書き込まずに、未分類の問題・片方向リンク・存在しないリンク先を報告
```
- DB は読み取り専用で開くので、DB は変わりません。
- `topics/` は `<!-- AUTO:history:start -->` 〜 `<!-- AUTO:history:end -->` の中（出題履歴）だけを書き換えます。それ以外の手書き部分は上書きしません。
- `index.md` も `<!-- AUTO:summary/weak/due/topics -->` の中だけを書き換えます。

### topics/ のテンプレート
ファイル名は英小文字とハイフンのスラッグ（例：`vpc-flow-logs.md`）。先頭に front matter を置きます（`domain` は index の分野見出しに使います）。

```
---
slug: vpc-flow-logs
title: VPC フローログ
domain: ネットワークセキュリティ
---

# VPC フローログ

## 仕組みの要点
（IaC 名を併記。例：AWS::EC2::FlowLog / aws_flow_log（VPC フローログ））

## よく混同する点・勘太さんの誤答傾向
（実際の誤答から、日付・選んだ選択肢・何と混同したか）

## 実際の会社だと
（Okta → 入口ロール → スイッチロールで dev / 本番、の前提での具体例）

## 出題履歴
<!-- AUTO:history:start -->
<!-- AUTO:history:end -->

## 図
（diagrams/ の図を埋め込む。なければ「作るなら：…」と図の案を書く）

## 解説動画
（該当する動画があれば `videos/<slug>/README.md` と YouTube URL を書く。詳細は「解説動画のルール」）

## 関連トピック
- [Traffic Mirroring](traffic-mirroring.md)：メタデータだけか、ペイロードまでかの対比
```

### 関連トピックのルール
- 各ページの末尾に「関連トピック」を置き、`- [タイトル](slug.md)：関係の一言` の形で並べます。
- **リンクは双方向** にします。A から B へリンクを張ったら、B にも A へのリンクを必ず追記します（`--check` の `one_way_links` が空になること）。
- 新しい論点が出たら、関連しそうな既存トピックを探してリンクを張ります。なければ新しいトピックページを作ります。

### 図のルール
- 詳細な描き方の正本は `.agents/skills/ryo-aws-diagram/references/`（`RULES.md` → `HOWTO.md`）にあります。
- 形式は `.drawio.svg`、ファイル名は「サービス名-何の図か」、1枚1テーマです。
- 背景は白にします。ソースの `mxGraphModel` に `background="#ffffff"` を付け、`/home/box/tools/render-drawio.sh` で書き出します。透明背景は GitHub（特にダークモード）で見づらいので使いません。`-t` / `--transparent` は付けません。
- 図を置いたら、(1) `diagrams/` に置く、(2) 関連トピックの「図」の欄に埋め込む、(3) `diagrams/index.md` の表に1行追記する、の3つをセットにします。修正は上書きし、Git の履歴で追います。

### 解説動画のルール
- 新しい解説動画ができたら `videos/<slug>/` を作り、再ビルドに必要なソース（企画・台本・シーンコード・ツール・音声行 JSON・ユーザー辞書・制作ノート）と、その動画の `README.md` を置きます。
- README にはタイトル、YouTube の URL（まだ公開前ならその旨を添える）、尺、構成、チャプター、クレジット、再ビルド手順を書きます。
- 関連する `topics/` には「解説動画」欄を足し、動画 README からもトピックへリンクします（相互リンク）。「関連トピック」欄には動画へのリンクを書かないでください（片方向リンク検査の対象はトピック同士だけです）。
- `sets/` は `export_kb.py` が再生成するので手で書かず、`data/videos.json` に `set_id` とパスを追記します。
- `videos/README.md` の一覧と、`index.md` の案内も更新します。
- 実装後に `videos/<slug>/retrospective.md` を作り、時間がかかった作業・台本や設計への改善・不要なルール・box 側の気づきを残します。次回の企画・台本では過去の `retrospective.md` を読みます。書き方は `videos/README.md` の「振り返り」に従います。
- レンダー済みの mp4、生成した音声 wav、OpenTracks の音源ファイルは置きません（音源の再配布は規約でできないため、入手先だけを記します）。公開リポジトリなので、トークンやアカウント ID も書きません。
- BGM は OpenTracks の候補プールからプレイリストを組む（1 曲ループしない。各曲を最後まで流し、2.5 秒クロスフェードで次へ。プールを使い切るまで繰り返さない）。並びと開始時刻は動画フォルダの `bgm_playlist.json` に記録し、説明欄には実際に使った曲をすべて書く。候補の一覧と入手先は `videos/README.md` の「BGM 候補」。音源は公式の詳細ページからダウンロードし、YouTube からは取らない。
- 各問の正解発表の先頭で、Regu『START!!』（OpenTracks 2355）を正解パートの BGM としてフル再生する（約 16 秒を切らない）。通常のプレイリスト BGM はフェードアウトして一時停止し、START!! 終了後に停止位置から再開する。START!! も −16 LUFS で、ナレーション下のダッキングは通常 BGM と同じ。ナレーションの追加遅延はしない。詳細は `videos/README.md` の「正解パートの BGM（START!!）」。

### 苦手の判定
`rules/weak-topic-detection.md` に従います。数字の判定は export_kb.py が行い、混同の確定と自己申告は AI が `data/weak_notes.json` に書きます。

## push の方法
- `bash /home/box/study/kb_push.sh "メッセージ"` が、export_kb.py の実行、`tools/export_kb.py` へのコピー、コミット、push までを行います。
- 認証は環境変数 `GITHUB_AWS_SAA_KB_TOKEN`（このリポジトリの Contents 読み書きだけのトークン）を一時的なヘッダーとして渡します。トークンを remote URL・`.git/config`・ログ・コミットに残しません。
- ブランチは `main`、作者は `AWS SAA勉強Bot <bot@localhost>` です。

## 注意
- このリポジトリは公開です。トークンやパスワードなどの秘密情報は絶対に書きません。
