# 図の決まり（図を描く作業役向け・これだけ読めばよい）

このファイルが図の決まりの正本です（KB の `.agents/skills/ryo-aws-diagram/references/RULES.md`）。

## 何を描くか

- AWS 公式アイコン入りの draw.io 構成図（AWS Labs aws-architecture-diagram スタイル）。白背景の PNG にする。
- 1枚に1つの考え方。文字は大きく。1画像に1図。
- ラベルは「IaC名（日本語の説明）」。例：aws_lb（ALB）。
- たとえ話は使わない。「実際の会社だと」の例やルールの説明が必要なときは、図の中の独立した説明ブロックにせず、KB本文・依頼文・動画側の解説カードに書く。
- draw.io の図には構成要素とその関係を描く。要約・説明・まとめだけを目的にした独立ブロックは作らない。リソース名、IaC名、CIDR、通信方向、番号、VPC内外など構造を読むために必要な短い注記は入れてよい。
- 説明専用ブロックの混入は `videos/tools/check_drawio_blocks.py` で候補を検出できる。error は取り除き、warning は構造要素か説明文かを確認する。このチェッカーは推測ベースなので、warning だけでは違反と決めない。
  - 入れてよい例：`aws_lb（ALB）`、`10.0.1.0/24`、`VPC の外（リージョンのサービス）`、矢印の `443` や `HTTPS`
  - 入れない例：「実際の会社だと」「公式の決まり」「要点」「まとめ」だけを囲った説明カード
  - 説明が必要なときの例：draw.io では必要な構成要素と線だけを描き、会社の例や例外ルールは KB 本文や HyperFrames の注釈カードに出す
- VPC とサブネットを描く（関係するときは ENI も）。動画用の図は VPC・サブネット・ENI を必ず描き、ENI はリソースの横に小さなバッジで付ける。
- Gateway エンドポイントには ENI がなく、Interface エンドポイントには ENI がある。
- 「AWS 側（リージョン）の領域」と「VPC の領域」を枠ではっきり分けて描く。VPC の外にあるリージョン単位のサービス（Client VPN エンドポイント、S3、DynamoDB、Transit Gateway、SSM、VPC エンドポイントサービスの提供側など）は、リージョン枠の中・VPC 枠の外に置く。VPC の中に置くのは、そのサービスがサブネットに作る ENI（小さなバッジ）だけで、サービス本体から ENI へ線を引く。特にこの区別が大事な図では、VPC 枠の外であることを小さな注記（例：「VPC の外（リージョンのサービス）」）でも示す。
- 会社固有の情報（アカウント ID、メール、実名、社内ドメイン）は入れない。トークンは表示・保存・commit しない。
- 勉強Bot向けの事前学習の図には、クイズの答えが分かる要素を入れない。答えが分かる図はファイル名に explain- を付ける。

## 描き方（詳しくは必要な所だけ同じフォルダの [HOWTO.md](HOWTO.md) を見る）

- `<mxGraphModel background="#ffffff">`、非圧縮の XML。日本語のテキストには `fontFamily=Noto Sans CJK JP` を指定する。
- アイコン名はレジストリにあるものだけ使う（IAM ロールは `mxgraph.aws4.role`）。
- Region は `container=0`、VPC とサブネットは `container=1`。矢印はアイコンにつなぐ。番号バッジは何にも重ねない。
- 後処理：`.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh FILE.drawio`（Grok Bot の box では `/home/box/tools/drawio-postprocess.sh FILE.drawio` でも同じ）
- 描画：`.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh FILE.drawio [OUT.png|OUT.drawio.svg]`（box では `/home/box/tools/render-drawio.sh ...`）。3分以上止まったら、その自分のプロセスを止めて描き直す。
- 置き場所：依頼で指定された保存先。指定がなければ作業フォルダ。Grok Bot の box では `/workspace/diagrams/`（引き継ぎに使うファイルもここに置く）。
- `.drawio` のソースは消さずに残す。

## 納品する画像のサイズ

- 納品する PNG は **横 1600px 以下**（2026-12-07 からの基準）、**1MB 以下**。描画した 2 倍の PNG（`.raw.png`）がそれより大きければ、1600px 幅に縮小して納品する。
- 動画用の図は例外で、**横 1920px** で作る。
- 動画でズームする図では見出しや短い注記を説明対象から離さず、その図の一部として配置する。動画側のズーム target は本文だけでなく見出し・枠線・余白まで含め、ハイライト枠が先頭文字やアイコンに重ならないようにする。
- 確認用の切り出し画像（crop-*、zoom-*、cN.png、t-*.png）と一覧画像（コンタクトシート）は納品物ではない。チェックを回す前に、*-src フォルダなど図の作業フォルダの外へ移す。

## 確認（数は減らさない）

- 確認したい箇所を切り出し、一覧画像（コンタクトシート）1枚にまとめて見る。切り出し画像を1枚ずつ開かない。
- 文字が小さいところや重なりが怪しいところだけ、個別に拡大して確かめる（切り出しは 2 枚まで）。
- 見るのは：文字の重なり、はみ出し、矢印がラベルを横切っていないか、単語の途中で改行していないか、アイコンが白い四角になっていないか、日本語が豆腐（□）になっていないか。リージョン枠と VPC 枠が分かれているか、ENI の位置も見る。

## ナレッジ（KB：このリポジトリ aws-saa-kb）

- まず [AGENTS.md](../../../../AGENTS.md) の決まりに従う。sets/、自動生成の log/、data/due.json、data/stats.json、AUTO セクションは手で直さない。
- 反映と push は、質問のひとまとまり（またはほかの Bot からの1依頼）ごとに1回。Grok Bot の box では `bash /home/box/study/kb_push.sh "msg"`。push が拒否されたら pull --rebase してからやり直す。`--no-verify` は使わない。
- diagrams/index.md などの大きいファイルは全文を読まない。追記する箇所だけを rg や tail で見て、そこに追記する。
- 図は KB では `diagrams/` に `.drawio.svg`（編集できる SVG）で置き、`diagrams/index.md` に追記する。
