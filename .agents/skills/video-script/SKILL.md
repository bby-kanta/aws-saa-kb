---
name: video-script
description: aws-saa-kb の解説動画の企画書（plan.md）と台本（script.md）を決まったフォーマットで書く。動画 Bot が新しい動画の企画・台本を作るとき、既存の台本を直すとき、りょうへ実装を依頼する前に台本の形を確かめるときに使う。
---

# 動画の企画・台本

動画 Bot が `videos/<slug>/plan.md`（企画書）と `videos/<slug>/script.md`（台本）を書くときの手順です。台本はりょう（`ryo-hyperframes`）と box のチェックが機械的に読むので、形をそろえます。中身は企画と台本の段階で勘太さんと詰め、実装の段階では揉みません。

## 範囲

- 書くのは企画書・台本・根拠（`sources.md`）・依頼文（`ryo_request.md`）です。
- 画面の設計はしません。図の種類・配置・ズーム、`ryo/design.json` は、りょうが台本から決めます。台本で決めるのは、何を話し、何を見せたいか、どこを実務パート（AWS 構成図で見せる場面）にするかです。
- 実務パートの構成図は、質問窓口 Bot に `.drawio.svg` で描いてもらうか、描いてほしい構成を台本に書いておきます（届かなければりょうが描きます）。PNG は渡しません。

## 手順

1. **材料を読む**
   - `AGENTS.md`、`videos/README.md`、`.agents/skills/ryo-hyperframes/references/pitfalls.md`（過去の詰まりどころ）
   - 出す問題（勉強DB の問題、または新しく作る問題）と、関係する `topics/` とレッスン
   - 形の手本: `videos/video04-vpc-network-basics/plan.md` と `script.md`（ただし video04 の「使う図」「画面」の行は今は書きません）
2. **企画書を書く**: `references/plan-format.md` の見出しで `plan.md` を書き、勘太さんに見てもらいます。タイトル、並びと尺、各問で話すこと、実務パートの場所と見せたい構成を、ここで決めます。
3. **台本を書く**: 企画の OK をもらってから、`references/script-format.md` の形で `script.md` を書き、勘太さんの OK をもらいます。直しが入ったら台本を直します（実装に入ってから中身を変えないためです）。
4. **形を確かめる**: `python3 .agents/skills/video-script/scripts/script_check.py videos/<slug>` を実行し、エラーを 0 にします。
5. **依頼する**: `videos/REQUEST_GUIDE.md` に沿って `ryo_request.md` を書きます。渡すのは台本・依頼文・（あれば）実務パートの `.drawio.svg` だけです。

## 中身の決まり

- **構成**: タイトル → 事前学習 → 橋渡し → Q1〜QN（問題文と 5 秒のカウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット。問題は 5 問以上です。
- **語り**: 第三者の語り（一人称にしない）、です・ます調。比喩は使いません。声は VOICEVOX のずんだもん（speaker 3）、話速 約 1.32。
- **問題文**: 勉強DB の問題は、問題文・選択肢を一字一句そのまま使います。正解のシーンの最初の字幕は「正解は、Xです。」です。
- **タイトル**: 「主題｜副題」の形にします。
- **書かないもの**: セット番号（学習記録の内部情報）と個人名（勘太さん、bot の名前）は、タイトル・字幕・ナレーション・見せたいことに書きません。「TODO」「依頼予定」などの書きかけの言葉も残しません。
- **事実**: 台本の主張は §5 に根拠（公式ドキュメント、勉強DB、KB のトピック）を書き、`sources.md` にまとめます。

## 読むもの

- `references/plan-format.md`: 企画書の見出しとひな形
- `references/script-format.md`: 台本の形（シーン一覧、シーンの節、実務パートの印、ナレーションの表）
- `scripts/script_check.py`: 台本の形のチェック。`scripts/script_check_selftest.py` はチェック自体のテストです（チェックを直したときに実行します）
