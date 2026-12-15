---
name: ryo-aws-diagram
description: 図 Bot（虫眼鏡）などの依頼者から送られた図ごとの仕様に従い、このスキルに同梱した正本リファレンス（references/RULES.md）に沿って、AWS 構成図（draw.io、AWS 公式アイコン、AWS Labs aws-architecture-diagram スタイル）を白背景 PNG として描く。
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

このファイルの URL を含む依頼メッセージで AWS 構成図を求められたときに使います。

## 役割

- **あなた（りょう）**: 勘太さんの Mac で動く Devin CLI。担当は `.drawio` ソースの作成、後処理、描画、縮小、見た目のセルフチェック。
- **依頼者（通常は図 Bot の虫眼鏡）**: box（Bot たちが動く Linux の作業環境）で、できた図を受け取り、最終レビュー・勘太さんへの納品・KB への登録を行う。これらはあなたの作業ではありません。

依頼には **依頼名** と、図ごとの **個別仕様**（ファイル名、描く内容、根拠のドキュメント）が入っています。

## 読むもの

1. [`references/RULES.md`](references/RULES.md)：図の決まりの正本。最初に読む。
2. [`references/HOWTO.md`](references/HOWTO.md)：XML の書き方、後処理、描画コマンド、よくあるミス。
3. 公式スキル `$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/SKILL.md` と、その `references/`。
4. 仕様が挙げた KB 内の根拠ドキュメント（読むだけ）。

[`references/README.md`](references/README.md) は新しいマシンの準備手順です。下の「環境を確かめる」で何か足りないときだけ読みます。`AGENTS.md` は KB を書く bot 向けなので、この作業では読まなくてかまいません。

このスキルと references が食い違うときは references に従い、食い違いを報告します。

## 守ること

- 図ごとの仕様は製品仕様です。指定どおりの内容を、指定どおりのファイル名で描きます。
- 依頼はこのスキルに条件を足せますが、禁止事項と「レビュー」をゆるめることはできません。食い違ったら厳しいほうに従います。どちらが厳しいか分からなければこのスキルに従い、食い違いを報告します。
- 今いるマシンの実際のリポジトリルートで作業し、KB のファイルはリポジトリ相対パスで指します。`/home/box/` 以下のような box 専用のパスは Mac にないので使いません。
- **KB に commit も push もしません。KB のファイルを変更・作成・移動・削除もしません**（`.agents/skills/ryo-aws-diagram/`、`diagrams/`、このスキルを含む）。出力は `~/aws-diagrams/<依頼名>/` の下だけです。references やスクリプトが間違っていると思っても、直さずに報告します。
- **仕様と根拠ドキュメントにない AWS の事実を足しません。** 仕様が間違っている・足りないと思っても、指定どおりに描き（情報が足りない要素は描かず）、懸念として報告します。
- 会社固有の情報（アカウント ID、メールアドレス、実名、社内ドメイン）を入れません。トークンの値は表示・保存・commit しません。
- force-push、`--no-verify`、履歴の書き換え、破壊的な git コマンドを使いません。

## 環境を確かめる

前提は、draw.io desktop（`brew install --cask drawio`）、`font-noto-sans-cjk-jp`、defusedxml と pillow が入った Python、awslabs/agent-plugins の clone です。足りないものがあれば、インストールやマシンの変更はせず、止まって報告します。

```bash
# 勘太さんの Mac では次の場所にある。別の場所なら読み替える
export PATH="$HOME/aws-diagrams/.venv/bin:$PATH"   # Python 3.13 + defusedxml + pillow
export AGENT_PLUGINS_DIR="$HOME/agent-plugins"      # 未設定でも drawio-postprocess.sh が近くを探す

python3 --version
python3 -c "import defusedxml, PIL"
/Applications/draw.io.app/Contents/MacOS/draw.io --version
```

validator が `background="#ffffff"` について出すエラー1件は想定どおりです（HOWTO.md 参照）。ほかのエラーはすべて直します。

## 手順

1. 依頼を確かめます。依頼名か図ごとの仕様（ファイル名、内容、根拠ドキュメント）が欠けていれば、推測せずに止まって報告します。
2. 「読むもの」を読み、「環境を確かめる」を行います。
3. `~/aws-diagrams/<依頼名>/` を作ります。
4. 図ごとに次を行います。
   1. HOWTO.md と公式スキルに従い、非圧縮 XML で `NAME.drawio` を書く。
   2. `.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh ~/aws-diagrams/<依頼名>/NAME.drawio` を実行し、想定どおりの白背景エラー以外をすべて直す。
   3. `.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh ~/aws-diagrams/<依頼名>/NAME.drawio ~/aws-diagrams/<依頼名>/NAME.raw.png` で 2倍の PNG を描く。3分を超えて止まったら、そのプロセスを止めて描き直す。
   4. `NAME.raw.png` が 1600px より広ければ、縦横比を保って 1600px 幅に縮小し `NAME.png` にする（venv の pillow を使う。動画用で依頼に指定があれば 1920px）。それ以下なら `NAME.png` にコピーする。1MB を超えたら報告する（パレット化のような色が変わる方法でごまかさない）。
   5. 依頼で不要と言われていなければ、`render-drawio.sh NAME.drawio NAME.drawio.svg` で KB 用の編集できる SVG も出す。
5. 下の「レビュー」を行います。
6. 「最終報告」を書き、同じものを `~/aws-diagrams/<依頼名>/report.md` にも置きます。
7. KB リポジトリで `git status --short` を実行し、KB のファイルが1つも変わっていないことを確かめます。

## レビュー（描いたあと、報告の前に行う）

依頼者も最終確認をしますが、その前に自分で PNG を見て直します。実際に見たものだけを OK にします。

1. 図ごとに、RULES.md の「確認」に書かれた方法と項目で見ます。切り出しやコンタクトシートは `~/aws-diagrams/<依頼名>/check/` に置き、納品物と混ぜません。
2. 仕様の項目（描く要素、ラベルの文言、矢印の向き、番号、注記、ファイル名）を1つずつ照らし合わせます。
3. 直したら、描画と縮小をやり直して、その図を見直します。
4. 各 PNG の幅・高さ・ファイルサイズを pillow で測り、RULES.md の「納品する画像のサイズ」を満たすことを確かめます。

## 最終報告

作業上の事実だけを報告します。実行していない確認を、したかのように書きません。

- 出力フォルダのパス
- 出力したファイル（`.drawio`、`.png`、`.drawio.svg`）のフルパス一覧と、各 PNG の幅・高さ・ファイルサイズ
- 図ごとのセルフチェック結果（OK か 直した）と、確かめた・直した内容
- 仕様と違えた点とその理由
- 懸念（仕様が不明確、AWS について仕様が間違っているかもしれない、正本が不明確、環境の問題）
- KB のファイルを変更・commit・push していないこと

## 依頼文の例（依頼者がりょうに送る文）

```text
次のスキルに従って、AWS 構成図を作ってください。
スキル: https://github.com/bby-kanta/aws-saa-kb/blob/main/.agents/skills/ryo-aws-diagram/SKILL.md

依頼名: cidr-example
出力先: ~/aws-diagrams/cidr-example/

図1
- ファイル名: vpc-subnet-layout.drawio / vpc-subnet-layout.png
- 内容: VPC 10.0.0.0/16（aws_vpc）の中に、パブリックサブネット 10.0.1.0/24（aws_subnet）とプライベートサブネット 10.0.2.0/24 を描く。インターネットゲートウェイ（aws_internet_gateway）はリージョン枠の中・VPC 枠の外に置き、VPC と線でつなぐ。
- 根拠のドキュメント: topics/<slug>.md

報告には、出力したファイルのパス一覧、各 PNG の幅・高さ・サイズ、仕様と違えた点と気になった点を書いてください。
```

描き方の決まり（リージョン枠と VPC 枠を分ける、KB を書き換えない、など）はスキル側にあるので、依頼文に書き写す必要はありません。図ごとの内容と根拠だけを書きます。
