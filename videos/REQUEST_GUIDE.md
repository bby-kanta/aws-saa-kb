# 実装依頼（ryo_request.md）の書き方

動画 Bot がりょうに HyperFrames の実装を頼むときの依頼文の書き方です。りょうはスキル `.agents/skills/ryo-hyperframes/` に従って作業するので、依頼文にはその動画だけのことを書きます。

## 書かないこと

- **台本と設計の写し。** `script.md` と `ryo/design.json` はパスだけを書きます。りょうは実ファイルを読むので、付録に写すと同じ内容を2回読むことになります（video04 では依頼文 4,699 行のうち約 3 分の 2 が写しでした）。
- **スキルにある共通の条件。** 文字 23px 以上、要約カードを図の横に置かない、ズームと `.v-hl` の規則、draw.io 図の大きさ、線の向き、VPC・サブネット・ENI、セット番号を出さない、バイナリをコミットしない、force push しない、5つのチェックとレビュー記録など。これらは `SKILL.md` と `references/diagram-rules.md` にあります。書き写すと、スキルを直したときに古い写しと食い違います。
- **チェックスクリプトのパス。** スキルが `.agents/skills/ryo-hyperframes/scripts/` を指しています。
- **経緯。** 「前回は〜だった」は、今回の作業に必要な分だけにします。

## 書くこと

```markdown
# HyperFrames 実装の依頼（<video-slug>）

## 1. 作業場所とブランチ
- ブランチ: `ryo/<video-slug>`（ある / 作る。作るなら基点のコミット）
- 書き込んでよい場所: `videos/<video-slug>/`（ほかにあれば明記）
- main へはマージしない（依頼元がレビューしてマージする）

## 2. 入力
- 台本: `videos/<video-slug>/script.md`
- 詳細設計: `videos/<video-slug>/ryo/design.json`
- 図: `videos/<video-slug>/project/assets/diagrams/`（枚数。`.drawio.svg` で納品する。PNG だけは不可）
- 音声: `voice/…`（実音か推定か）
- 参照プロジェクト: 既定の `videos/video03-cloudfront/project/` 以外を使うなら、そのパス

## 3. この動画だけの条件
- シーン構成と総尺（設計と違うところだけ）
- この動画だけの画面・図の条件（スキルより厳しいものだけ）
- 修正依頼なら、直すところ（シーン id・症状・チェッカーの出力）と、変えないもの

## 4. 範囲外
- 音声合成・BGM・レンダー・サムネイル・アップロードのうち、今回やらないもの

## 5. 報告してほしいこと
- スキルの「最終報告」に足したいものがあれば
```

## 台本と設計の書き方

- 画面の指定は、配置（「左に選択肢、右に図」）ではなく、見せたい対象と順序で書きます。配置で書くと、画面のルールが変わったときに食い違います。
- 図をナレーションに合わせて出し分ける場面は、`notes` の文章ではなく、シーンの `figure_cues` に行ごとに書きます。1枚の図に説明対象が複数あるときに、同じ矩形を全行で使い回すのを防げます。座標は今の図の実寸（.drawio.svg は <img> の width/height で描かれる大きさ）で測ります（`targets.json` が古い画像の寸法のまま残っていることがあるため）。
- 図から要約スライドへ切り替える行は `summary_switch_line` に書きます。
- どちらも `content_check.py` が、行 ID がそのシーンにあるか、図のファイルがあるか、矩形が画像の内側か、`.v-hl` がカメラの内側かを検査します。

```json
{
  "id": "q02d1",
  "summary_switch_line": "q02d1-02",
  "figure_cues": [
    { "lines": ["q02d1-01"], "figure": "vpc-network-map.drawio.svg", "camera": [70, 465, 1360, 300], "highlight": [70, 465, 1360, 300] },
    { "lines": ["q02d1-02"], "figure": "vpc-network-map.drawio.svg", "camera": null, "highlight": [900, 120, 600, 260] }
  ]
}
```

`camera` が `null` なら全体（1倍）のまま、`highlight` が `null` なら強調枠なしです。ズームが 1.2 倍を超えるなら `highlight` を必ず書きます。
- `script.md` の秒数欄は数字だけにします（`5.4（実測）` のような注記があると content_check が読めません）。
- 問題番号とシーン id をそろえます（Q3 なら `q03…`）。
