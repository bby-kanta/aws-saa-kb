# 図の決まり

AWS 構成図の決まりの正本です。図を描く役（りょう、質問窓口 Bot）は、まずこのファイルを読みます。描き方の細部は [HOWTO.md](HOWTO.md)、環境の準備は [README.md](README.md) にあります。

## 何を描くか

- AWS 公式アイコン入りの draw.io 構成図（AWS Labs aws-architecture-diagram スタイル）を、白背景の画像にする。
- 1枚に1つの考え方、1画像に1図。文字は大きく。
- ラベルは「IaC名（日本語の説明）」。例：`aws_lb（ALB）`。
- たとえ話は使わない。
- 会社固有の情報（アカウント ID、メール、実名、社内ドメイン）は入れない。トークンは表示・保存・commit しない。
- 勉強 Bot の事前学習に使う図には、クイズの答えが分かる要素を入れない。答えが分かる図はファイル名に `explain-` を付ける。

### 説明ブロックを入れない

- 図には構成要素とその関係だけを描く。要約・説明・まとめだけの独立ブロックは作らない。「実際の会社だと」の例やルールの説明は、KB の本文、依頼文、動画の注釈カードに書く。
- 構造を読むのに要る短い注記は入れてよい。
  - 入れてよい例：`aws_lb（ALB）`、`10.0.1.0/24`、`VPC の外（リージョンのサービス）`、矢印の `443` や `HTTPS`
  - 入れない例：「実際の会社だと」「公式の決まり」「要点」「まとめ」だけを囲ったカード
- `python3 videos/tools/check_drawio_blocks.py <drawio.svg>` で、説明専用ブロックとオレンジ線のずれの候補を探せる（何を warning にするかは `videos/README.md` の「draw.io 説明ブロックとオレンジ線の検査」）。error は取り除く。warning は推測による検出なので、PNG を見て自分で判断する（warning だけで違反とは決めない）。
- 動画でズームする図では、見出しや短い注記を説明する対象のそばに置き、その図の一部として配置する。

### VPC・サブネット・ENI

- VPC とサブネットを描く。関係するときは ENI も描く。
- 動画用の図は VPC・サブネット・ENI を必ず描く。ENI はリソースの横に小さなバッジで付ける。
- Gateway エンドポイントには ENI がなく、Interface エンドポイントには ENI がある。

### リージョン枠と VPC 枠

- 「AWS 側（リージョン）の領域」と「VPC の領域」を、はっきり分かれた枠にする。
- VPC の外にあるリージョン単位のサービス（Client VPN エンドポイント、S3、DynamoDB、Transit Gateway、SSM、VPC エンドポイントサービスの提供側など）は、リージョン枠の中・VPC 枠の外に置く。
- VPC の中には、そのサービスがサブネットに作る ENI（小さなバッジ）だけを描き、サービス本体から ENI へ線を引く。
- この区別が大事な図では、「VPC の外（リージョンのサービス）」のような小さな注記も入れる。

## 描き方

詳しくは、必要なところだけ [HOWTO.md](HOWTO.md) を見ます。

- 非圧縮の XML で、`<mxGraphModel background="#ffffff">` にする。透明背景は GitHub（特にダークモード）で見づらいので、`-t` / `--transparent` は使わない。
- 日本語のテキストには `fontFamily=Noto Sans CJK JP` を指定する。
- アイコン名はレジストリにあるものだけ使う（IAM ロールは `mxgraph.aws4.role`）。
- Region は `container=0`、VPC とサブネットは `container=1`。矢印はアイコンにつなぐ。番号バッジは何にも重ねない。
- 後処理は `.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh FILE.drawio`、描画は `.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh FILE.drawio [OUT.png|OUT.drawio.svg]`。3分以上止まったら、自分のプロセスを止めて描き直す。
- 置き場所は依頼で指定された場所。指定がなければ作業フォルダ。
- `.drawio` のソースは消さずに残す。

## 納品する図の形式

- 納品する図は `.drawio.svg`（`render-drawio.sh NAME.drawio NAME.drawio.svg` で描く。draw.io のデータが埋め込まれ、draw.io で開き直して編集できる）と、ソースの `.drawio`。
- PNG・JPG などのラスター画像だけの納品は禁止。PNG は目視確認用の派生物で、納品に含めるときは同名の `.drawio.svg` を並べる。
- 動画（HyperFrames）にも `.drawio.svg` を `<img src="assets/diagrams/NAME.drawio.svg">` で直接使える（headless Chrome の描画と HyperFrames のレンダーで、文字・アイコンまで正しく出ることを確かめ済み）。
- `python3 .agents/skills/ryo-aws-diagram/scripts/diagram_check.py <フォルダ>` で確かめる（読み取り専用、エラーがあれば終了コード 1）。KB の `diagrams/` と、video05 以降の `videos/*/project/assets/diagrams/` が対象。video01〜04 はルール制定前なので対象外。

## 納品する画像のサイズ（PNG を納品に含める場合）

- PNG は横 1600px 以下、1MB 以下。2倍で描いた `.raw.png` がそれより大きければ、1600px 幅に縮小する。
- 動画用の図は例外で、横 1920px にする。
- 確認用の切り出し画像（`crop-*`、`zoom-*`、`cN.png`、`t-*.png`）とコンタクトシートは納品物ではない。チェックを回す前に、図の作業フォルダの外へ移す。

## 確認（数は減らさない）

確認したい箇所を切り出してコンタクトシート1枚にまとめて見ます。切り出し画像を1枚ずつ開くことはしません。文字が小さいところと重なりが怪しいところだけ、個別に拡大して確かめます（切り出しは 2 枚まで）。

見るもの：

- 文字が切れていない・はみ出していない・重なっていない。矢印がラベルを横切っていない。単語の途中で改行していない。
- アイコンが指定のサービス・リソースのもの。白い四角や赤い四角になっていない。
- 日本語が豆腐（□）になっていない。
- リージョン枠と VPC 枠が分かれていて、リージョン単位のサービスが VPC の外、ENI の位置が正しい。
- ラベルが「IaC名（日本語の説明）」になっている。
- 説明・要約だけの独立ブロックがない（タイトル、凡例、リソースラベル、構造を読むための短い注記は対象外）。
- 背景が白い。
