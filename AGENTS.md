# AGENTS.md — AI 向けの読み方・書き方

このリポジトリは、勘太さんの AWS SAA 学習の知識ベース（KB）です。KB を読み書きする bot は、**作業の前に必ずこのファイルを読みます。**

## 登場人物

| 呼び方 | 主な作業 | 動く場所 |
|---|---|---|
| 勘太さん | 学習者。KB の持ち主。依頼と最終 OK | — |
| 勉強 Bot | 出題・採点・レッスン、KB の更新 | box |
| 質問窓口 Bot | AWS の質問への回答、draw.io の構成図、KB の更新 | box |
| 動画 Bot | 最新の台本スキルの確認、Grok Bot 側の知見集め、企画・台本（実務パートの指定と読み方を含む）・依頼文を書いてりょうに渡すまで。以降は台本についての質問と直し依頼に応じる | box |
| りょう | 依頼された構成図の作図、動画の画面と図の設計・実装・レビュー、音声合成・BGM・START!!、チェックスクリプト、MP4 のレンダー、サムネイル、ショート動画の制作（Devin CLI）。KB の運用ルールは使わない | 勘太さんの Mac |

box は Bot たちが動く Linux の作業環境です（`/home/box/`、`/workspace/`）。過去の制作記録では、box の Bot を個別の名前で呼んでいます（勉強 Bot＝てつや、質問窓口 Bot＝虫眼鏡、動画 Bot＝としみつ）。

## 役割ごとに読むもの

| 役割 | 読むもの |
|---|---|
| KB を読み書きする（勉強 Bot、質問窓口 Bot） | このファイル全部 |
| 構成図を描く（りょう、質問窓口 Bot） | `.agents/skills/ryo-aws-diagram/references/RULES.md`（りょうはスキル `ryo-aws-diagram`） |
| 動画を実装する（りょう） | スキル `ryo-hyperframes` |
| ショート動画を作る（りょう） | スキル `ryo-shorts` |
| 動画を企画し、台本と依頼文を書く（動画 Bot） | スキル `video-script`、`videos/README.md`、`videos/REQUEST_GUIDE.md` |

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
| `.agents/skills/` | 作業スキル（AWS構成図、HyperFrames動画実装、ショート動画、動画の企画・台本） | AI（変更は勘太さんと合意したときだけ） |

## スキル

作業スキルが `.agents/skills/` にあります（`ryo-*` はりょう向け、`video-script` は動画 Bot 向け）。該当する作業では、作業前に `SKILL.md` を読み、そこに書かれた範囲・禁止事項・レビュー手順に従います。

| スキル | 使うとき | 要点 |
|---|---|---|
| `.agents/skills/ryo-aws-diagram/SKILL.md` | AWS 構成図の作成を依頼されたとき | 出力は `~/aws-diagrams/<依頼名>/` に限定し、KB の変更・コミット・push はしない。描き方の正本は `references/RULES.md` |
| `.agents/skills/ryo-hyperframes/SKILL.md` | `videos/<video-slug>/ryo_request.md` で HyperFrames 実装を依頼されたとき | 指定ブランチで対象動画フォルダ内だけを編集し、5つのチェックと全シーンの見た目レビューを済ませてから指定ブランチだけを push する。画面と図のルールは `references/diagram-rules.md` |
| `.agents/skills/ryo-shorts/SKILL.md` | `videos/shorts/sNN-<topic>/script.md` からショート動画を作るとき | 勘太さんの Mac で声・縦の画面・効果音を作り、`shorts_check.py` と `hyperframes check --safe-zone=shorts` をエラー 0 にして、BGM なしの mp4 を `~/aws-saa-kb-shorts/` に保存する。mp4 と効果音の音源はコミットしない。割り付けと動きは `references/layout.md`・`references/motion.md` |
| `.agents/skills/video-script/SKILL.md` | 動画の企画書（`plan.md`）と台本（`script.md`）を書くとき、直すとき。ショート動画の候補と台本を書くとき | 形は `references/plan-format.md` と `references/script-format.md`（ショートは `references/short-format.md`）。台本は `scripts/script_check.py` でエラー 0 にしてから依頼する。画面の設計（図の種類・配置・ズーム）は書かない |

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
- 描き方の正本は `.agents/skills/ryo-aws-diagram/references/RULES.md` です（白背景、VPC・サブネット・ENI、リージョン枠と VPC 枠など）。ここには KB への置き方だけを書きます。
- 形式は `.drawio.svg`（PNG などのラスター画像だけの納品は禁止。動画用の図も同じで、`python3 .agents/skills/ryo-aws-diagram/scripts/diagram_check.py` が確かめる）、ファイル名は「サービス名-何の図か」、1枚1テーマです。
- 図を置いたら、(1) `diagrams/` に置く、(2) 関連トピックの「図」の欄に埋め込む、(3) `diagrams/index.md` の表に1行追記する、の3つをセットにします。修正は上書きし、Git の履歴で追います。
- `diagrams/index.md` などの大きいファイルは全文を読まず、追記する箇所だけを `rg` や `tail` で見ます。

### 解説動画のルール
- 置き方・トピックとの相互リンク・振り返り・BGM と START!! は `videos/README.md` に従います。
- `sets/` は手で書かず、`data/videos.json` に追記します。

### 苦手の判定
`rules/weak-topic-detection.md` に従います。数字の判定は export_kb.py が行い、混同の確定と自己申告は AI が `data/weak_notes.json` に書きます。

## push の方法
- `bash /home/box/study/kb_push.sh "メッセージ"` が、export_kb.py の実行、`tools/export_kb.py` へのコピー、コミット、push までを行います。
- 反映と push は、質問のひとまとまり（またはほかの bot からの1依頼）ごとに1回です。push が拒否されたら `git pull --rebase` してからやり直します。`--no-verify` は使いません。
- 認証は環境変数 `GITHUB_AWS_SAA_KB_TOKEN`（このリポジトリの Contents 読み書きだけのトークン）を一時的なヘッダーとして渡します。トークンを remote URL・`.git/config`・ログ・コミットに残しません。
- ブランチは `main`、作者は `AWS SAA勉強Bot <bot@localhost>` です。

## 注意
- このリポジトリは公開です。トークンやパスワードなどの秘密情報は絶対に書きません。
