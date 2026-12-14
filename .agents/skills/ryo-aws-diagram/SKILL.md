---
name: ryo-aws-diagram
description: 虫眼鏡または別の依頼者から送られた図ごとの仕様に従い、このスキルに同梱された正本リファレンスに沿って、AWS 構成図（draw.io、AWS 公式アイコン、AWS Labs aws-architecture-diagram スタイル）を白背景 PNG として描く。
argument-hint: <依頼名> [依頼メッセージ内の図ごとの仕様]
triggers: ["user"]
allowed-tools:
  - read
  - grep
  - glob
permissions:
  allow:
    - Read(.agents/skills/ryo-aws-diagram/references/**)
    - Read(.agents/skills/ryo-aws-diagram/scripts/**)
    - Read(diagrams/**)
    - Read(AGENTS.md)
    - Exec(git)
    - Exec(python)
    - Exec(python3)
    - Exec(bash)
    - Exec(cp)
    - Exec(mkdir)
    - Exec(ls)
    - Exec(find)
    - Exec(cat)
    - Exec(sips)
    - Exec(file)
  deny:
    - Write(.agents/skills/ryo-aws-diagram/**)
    - Write(diagrams/**)
    - Exec(sudo)
    - Exec(rm)
    - Exec(git commit)
    - Exec(git push)
    - Exec(git push --force)
    - Exec(git push -f)
    - Exec(git reset --hard)
    - Exec(git clean)
---

# ryo-aws-diagram

このスキルは、このファイルの URL を含む依頼メッセージで AWS 構成図を求められたときに使います。通常の依頼者は虫眼鏡（AWSの質問受付&図作成）です。依頼には **依頼名** と、図ごとの **個別仕様** が含まれます。個別仕様には、ファイル名、描く内容（対象、ラベル、枠、矢印、注記）、根拠に使うドキュメント（KB のトピック、問題セット、AWS ドキュメント URL）が書かれています。

このスキルは、りょう（勘太さんの Mac 上の Local Devin CLI）に割り当てられた作図役のためのものです。対象は `.drawio` ソースの作成、後処理、描画、縮小、見た目のセルフチェックです。完成ファイルを依頼者の box にコピーすること、最終レビュー、勘太さんへの納品、KB への登録は依頼者が行います。あなたの作業ではありません。

## 絶対に守るルール

- 描く前に、リポジトリルートの `AGENTS.md`、次に `.agents/skills/ryo-aws-diagram/references/README.md`、`.agents/skills/ryo-aws-diagram/references/RULES.md`、`.agents/skills/ryo-aws-diagram/references/HOWTO.md` を読みます。これらが作図方法の正本です。このスキルは正本のルールを複写したものではありません。このスキルと references が矛盾するときは references に従い、その矛盾を報告します。
- 図ごとの仕様は製品仕様です。指定どおりの内容を、指定どおりのファイル名で描きます。
- 依頼には個別条件を追加できますが、このスキルの禁止事項や「レビュー」セクションを弱めることはできません。依頼がそれらと矛盾するときは厳しいほうに従います。どちらが厳しいか判断できなければ、このスキルに従い、その矛盾を報告します。
- 現在のマシン上にある実際のリポジトリルートから作業し、KB のファイルにはリポジトリ相対パスを使います。`/home/box/tools/` や `/home/box/study/` のような box 専用パスは Mac に存在しないので使いません。
- **KB に commit も push もしません。** KB の更新は依頼者が行います。
- **KB リポジトリ内のファイルを変更、作成、移動、削除しません**（`.agents/skills/ryo-aws-diagram/`、`diagrams/`、このスキルを含みます）。出力は `~/aws-diagrams/<依頼名>/` の下だけに書きます。references や scripts のルール・スクリプトが誤っていると思っても変更せず、報告します。
- **仕様または根拠ドキュメントにない AWS の事実を追加しません。** AWS の挙動について仕様が誤っている、または不足しているように見えても、指定どおりに描き（情報が足りない要素は描かず）、自分で「修正」せずに懸念として報告します。
- 会社固有の情報（アカウント ID、メールアドレス、実名、社内ドメイン）を入れません。トークンの値は表示、保存、commit しません。
- force-push、`--no-verify`、履歴の書き換え、破壊的な git コマンドを使いません。

## 正本の要点（簡単な確認用。正本は `.agents/skills/ryo-aws-diagram/references/`）

- draw.io の AWS 公式アイコン、AWS Labs `aws-architecture-diagram` スタイル、白背景（`<mxGraphModel background="#ffffff">`。`-t` / `--transparent` は使わない）。
- 1枚に1つの考え方。1画像に1図。文字は大きく。
- ラベルは「IaC名（日本語の説明）」。例：aws_lb（ALB）。たとえ話は使わず、draw.io の図の中に要約・説明・まとめだけの独立ブロックは作りません。「実際の会社だと」の例やルールの説明は、KB本文・依頼文・動画側の解説カードに書きます。構造を読むために必要な短い注記（CIDR、VPC内外、通信方向、番号など）は図に入れてよいです。
- VPC とサブネットを描き、関係するときは ENI も描きます。動画用の図では VPC・サブネット・ENI を必ず描きます。Gateway エンドポイントには ENI がなく、Interface エンドポイントには ENI があります。
- 動画では、解説（事前学習・深掘り）は HyperFrames を活かした図（HTML/CSS で組んだ図やアニメーション）が基本です。このスキルで描く drawio の構成図（虫眼鏡の図）は、解説の都合でそれがないと難しいところで使います。どの図を描くかは依頼の仕様に従います。動画に載せる図でも、ズーム（最大2倍、強調は枠線が主）と文字サイズ（画面で23px以上）の規則は同じように守られます。
- AWS リージョンの領域と VPC の領域は、はっきり分かれた枠にします。VPC の外にあるリージョン単位のサービス（Client VPN エンドポイント、S3、DynamoDB、Transit Gateway、SSM など）は、リージョン枠の中・VPC 枠の外に置きます。VPC の中には、そのサービスがサブネットに作る ENI（小さなバッジ）だけを描き、サービスから ENI へ線を引きます。この区別が重要な図では「VPC の外（リージョンのサービス）」という注記を入れます。
- 日本語テキストには `fontFamily=Noto Sans CJK JP` を使います。
- 納品する PNG は **幅 1600px 以下、1MB 以下** です。動画用の図だけ例外で、依頼に指定があるときは幅 1920px にします。
- `.drawio` ソースは残します。削除しません。

## 環境（勘太さんの Mac）

- 出力フォルダは `~/aws-diagrams/<依頼名>/` です。すべての図について `.drawio` と `.png` の両方をここに置きます。フォルダがなければ作成します。依頼名は依頼に書かれています。
- Python は uv venv（Python 3.13、defusedxml と pillow 入り）を使うため、コマンドの前に次を設定します。
  ```bash
  export PATH="/Users/user/aws-diagrams/.venv/bin:$PATH"
  ```
- draw.io desktop（`brew install --cask drawio` でインストールされ、`/Applications/draw.io.app/Contents/MacOS/draw.io` にあるもの）と `font-noto-sans-cjk-jp` が前提です。どちらかがなければ、ソフトウェアをインストールしたりマシンを変更したりせず、停止して報告します。
- AWS Labs agent-plugins は `/Users/user/agent-plugins` にあります。`export AGENT_PLUGINS_DIR=/Users/user/agent-plugins` を設定し、`.agents/skills/ryo-aws-diagram/references/README.md` の説明どおりに `aws-architecture-diagram` スキルと references を読みます。
- 後処理と描画には `.agents/skills/ryo-aws-diagram/scripts/` のスクリプトを使います。
  ```bash
  .agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh ~/aws-diagrams/<依頼名>/NAME.drawio
  .agents/skills/ryo-aws-diagram/scripts/render-drawio.sh ~/aws-diagrams/<依頼名>/NAME.drawio ~/aws-diagrams/<依頼名>/NAME.raw.png
  ```
  validator が `background="#ffffff"` について出す1件のエラーは想定どおりです（HOWTO.md 参照）。それ以外のエラーはすべて直します。

## 手順

1. 依頼を確認します。依頼名または図ごとの仕様（ファイル名、内容、根拠ドキュメント）が欠けていれば、推測せず停止して不足しているものを報告します。
2. `AGENTS.md`、`.agents/skills/ryo-aws-diagram/references/README.md`、`.agents/skills/ryo-aws-diagram/references/RULES.md`、`.agents/skills/ryo-aws-diagram/references/HOWTO.md`、`/Users/user/agent-plugins` の公式スキルと references を読みます。仕様が名前を挙げた KB 内の根拠ドキュメントも読みます（読み取りだけ）。
3. 環境を確認します。`PATH` prefix、`python3 --version`、`python3 -c "import defusedxml, PIL"`、draw.io のバージョン、`drawio-postprocess.sh` から `AGENT_PLUGINS_DIR` が見つかることを確かめます。
4. `~/aws-diagrams/<依頼名>/` を作成します。
5. 仕様内の各図について次を行います。
   1. HOWTO.md と公式スキルに従い、非圧縮 XML で `NAME.drawio` を書きます。
   2. `drawio-postprocess.sh` を実行し、想定されている白背景のエラー以外をすべて直します。
   3. `render-drawio.sh` で 2倍 PNG を `NAME.raw.png` として描画します。3分を超えて止まったら、そのプロセスを停止して描き直します。
   4. `NAME.raw.png` が 1600px より広ければ、1600px 幅に縮小し（アスペクト比は維持）、`NAME.png` として保存します。それ以下なら `NAME.png` にコピーします。venv の pillow を使います。`NAME.png` が 1MB を超える場合は報告します（色が変わるパレット化のような品質低下でごまかしません）。
   5. 依頼で不要と言われていない限り、`render-drawio.sh NAME.drawio NAME.drawio.svg` で `NAME.drawio.svg`（KB 用の編集できる SVG）も出力します。
6. 「レビュー」セクションのセルフチェックを行います。
7. レポートを書きます（「最終応答」参照）。同じものを `~/aws-diagrams/<依頼名>/report.md` にも置きます。
8. KB リポジトリで `git status --short` を実行し、KB のファイルが1つも変わっていないことを確かめます。commit も push もしません。

## レビュー（描いたあと、報告の前に自分で行う）

依頼者は PNG を box に取り込んでから最終確認をしますが、その前に、ここで PNG を自分で見て直します。実際に見たものだけを OK にします。

1. 図ごとに PNG を開き、次を確かめます。
   - 文字が切れていない、はみ出していない、重なっていない。矢印がラベルを横切っていない。単語の途中で改行していない。
   - アイコンが正しい（指定のサービス・リソースのもの。白い四角や赤い四角になっていない。IAM ロールは `mxgraph.aws4.role`）。
   - 日本語が豆腐（□）になっていない。
   - リージョン枠と VPC 枠が分かれている。リージョン単位のサービスが VPC の外にあり、ENI の位置が正しい。
   - ラベルが「IaC名（日本語の説明）」になっている。
   - 要約・説明・まとめだけの独立ブロックが図の中にない。タイトル、凡例、リソースラベル、構造を読むための短い注記は対象外。
   - 背景が白。
2. 仕様と照らし合わせ、仕様の項目（描く要素、ラベルの文言、矢印の向き、番号、注記、ファイル名）を1つずつ満たしているか確かめます。
3. 文字が小さいところや重なりが怪しいところは、切り出して拡大して確かめます。切り出しや一覧画像（コンタクトシート）は `~/aws-diagrams/<依頼名>/check/` に置き、納品物と混ぜません。
4. 直したら、もう一度描画・縮小し、その図を見直します。
5. `python3` と pillow で各 PNG の幅・高さ・ファイルサイズを測り、幅1600px以下・1MB以下（動画用は1920px幅）であることを確かめます。

## 最終応答

作業上の事実だけを報告します。

- 出力フォルダのパス
- すべての出力ファイル（`.drawio`、`.png`、`.drawio.svg`）のフルパス一覧。各 PNG について幅、高さ、ファイルサイズも書く
- 図ごとのセルフチェック結果（OK または 直した）と、確認・修正した内容
- 仕様と違えた点があれば、その内容と理由
- 懸念点（仕様が不明確、AWS について仕様が誤っている可能性、正本が不明確、環境の問題）
- KB リポジトリ内のファイルを変更・commit・pushしていないことの確認

実行していない確認を、実行したかのように書きません。

## 依頼文の例（依頼者がりょうに送る文）

```text
次のスキルに従って、AWS 構成図を作ってください。
スキル: https://github.com/bby-kanta/aws-saa-kb/blob/main/.agents/skills/ryo-aws-diagram/SKILL.md
描き方のマスタ: KB の .agents/skills/ryo-aws-diagram/references/（README.md、RULES.md、HOWTO.md）

依頼名: cidr-example
出力先: ~/aws-diagrams/cidr-example/

図1
- ファイル名: vpc-subnet-layout.drawio / vpc-subnet-layout.png
- 内容: VPC 10.0.0.0/16（aws_vpc）の中に、パブリックサブネット 10.0.1.0/24（aws_subnet）とプライベートサブネット 10.0.2.0/24 を描く。インターネットゲートウェイ（aws_internet_gateway）はリージョン枠の中・VPC 枠の外に置き、VPC と線でつなぐ。リージョン枠と VPC 枠を分けて描く。
- 根拠のドキュメント: .agents/skills/ryo-aws-diagram/references/RULES.md、topics/<slug>.md

KB への commit・push はしないでください。KB のファイルも書き換えないでください。
報告には、出力したファイルのパス一覧、各 PNG の幅・高さ・サイズ、仕様と違えた点と気になった点を書いてください。
```
