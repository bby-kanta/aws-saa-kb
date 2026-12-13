# AWS 構成図（描き方の手順）

AWS 公式スタイルの構成図を draw.io XML（`mxgraph.aws4.*` アイコン）として作り、チャット用に PNG へ書き出します。
図の決まりは同じフォルダの [RULES.md](RULES.md)、環境の準備は [README.md](README.md) を見ます。

以下のパスは KB リポジトリルートからの相対パスです。補助スクリプトは `.agents/skills/ryo-aws-diagram/scripts/` にあります。
`AGENT_PLUGINS_DIR` は awslabs/agent-plugins の clone です（README.md 参照）。

## スキルと参照資料

[awslabs/agent-plugins](https://github.com/awslabs/agent-plugins)（`deploy-on-aws` プラグイン）から参照します。公式スキル自体はこのリポジトリにはコピーしていません。

- スキル: `$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/SKILL.md`
- 参照資料: `$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/references/`
  - `style-guide.md` — 色、フォント、タイトル・凡例・バッジ、カテゴリの色
  - `xml-rules.md` — resourceIcon と sub-resource、edge、入れ子
  - `xml-templates-structure.md` / `xml-templates-examples.md` — コピーして使う XML
  - `group-styles.md` — AWS Cloud、Region、VPC、subnet の style 文字列
  - `layout-guidelines.md` — 余白、edge の引き回し、バッジ
  - `aws4-shapes-services.md` / `aws4-shapes-resources.md` — 有効な shape 名
  - `cli-export.md`、`post-processing.md`
  - `example-*.drawio` — 公式サンプル（shape を捏造せず、レジストリを使う）
- スクリプト: `$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/`
  - `validate-drawio.sh`（hook。stdin に JSON を受け取る）
  - `lib/post_process_drawio.py`、`lib/validate_drawio.py`、`lib/fix_*.py`、`lib/drawio_url.py`

Python の依存: `python3 -m pip install 'defusedxml>=0.7.1'`（システム管理の Python で pip が拒否する場合は `--break-system-packages` を付ける）。

draw.io desktop CLI: macOS では `/Applications/draw.io.app/Contents/MacOS/draw.io`（`brew install --cask drawio`）、Linux では desktop AppImage。`render-drawio.sh` はどちらも自動で探します。見つからなければ `DRAWIO=/path/to/binary` を設定します。
日本語フォント: `Noto Sans CJK JP`（macOS では `brew install --cask font-noto-sans-cjk-jp`、Debian/Ubuntu では `fonts-noto-cjk`）。

Grok Bot box の例: agent-plugins は `/home/box/tools/agent-plugins`、draw.io desktop 32.7.4 AppImage は `/home/box/tools/drawio/drawio.AppImage` にあり、スクリプトは `/home/box/tools/render-drawio.sh` と `/home/box/tools/drawio-postprocess.sh` として使えます（このスキル内のファイルへのシンボリックリンク）。

## XML の書き方

公式スキルに従います。特に重要なルールは次のとおりです。

1. 非圧縮の wrapper にします。`<mxfile><diagram><mxGraphModel grid="0" background="#ffffff">` とし、セル `id="0"` と `id="1"` を置きます。圧縮や base64 は使いません。PNG と SVG が白いキャンバスで書き出されるよう、必ず `mxGraphModel` に `background="#ffffff"` を設定します（透明背景は GitHub、特にダークモードで見づらいため）。公式スキルはダークモードでのコントラストのため背景を固定しませんが、ここでは意図的に変えています。
2. サービスアイコンは、120×120 のカテゴリコンテナ（色は style guide のカテゴリ色）の中に、48×48 の `shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{name}` として置きます。コンテナの `value` はカテゴリ（Compute、ストレージ、…）、アイコンの `value` はサービス名と任意の italic サブラベルです。shape 名は shape レジストリにあるものだけを使います。
3. サブリソース（NAT、IAM ロール、ポリシードキュメント、IGW など）は `shape=mxgraph.aws4.{name}` です（`resourceIcon` ではありません）。
4. グループは `group-styles.md` から style 文字列をコピーします。Region は必ず `container=0`（装飾だけ）にします。VPC とサブネットは `container=1` にします。平たいレイアウトを優先し、実際の境界（VPC、サブネット、AZ）だけを入れ子にします。Region（AWS 側）の枠と VPC の枠が見た目に分かるようにします（RULES.md 参照）。
5. edge はコンテナではなく **アイコン** につなぎます（例外: Users コンテナ）。`orthogonalEdgeStyle` と `exitX`/`exitY`/`entryX`/`entryY` を使います。edge ラベルは `connectable="0"`、`relative="1"` の子セルにします。
6. すべての図にタイトルブロック（30px bold + 16px subtitle + オレンジ `#FF9900` の区切り線）を入れます。サービスが7つ以上の図では、teal `#007CBD` の手順バッジ（28×28）と右側の凡例（約650px）を使います。構造グループには `fillStyle=auto` の `light-dark()` fill を使います。
7. 属性内では `&amp;`、`&lt;`、`&gt;`、`&quot;` をエスケープします。XML コメントの中に `--` を入れません。
8. **日本語ラベル:** 公式スキルの既定は `fontFamily=Helvetica` ですが、Helvetica には CJK グリフがありません。日本語の教材用図では、テキストを持つすべての style（タイトル、グループ、コンテナ、アイコン、edge、凡例）に `fontFamily=Noto Sans CJK JP` を指定します。ラテン文字だけの図は Helvetica のままでよいです。

ソースは依頼で指定された出力フォルダ（Grok Bot box では `/workspace/diagrams/`）に、kebab-case の名前で保存します。例: `scp-vs-identity-vs-resource-policy.drawio`。

## 検証と後処理

hook 用の `scripts/validate-drawio.sh` は editor の PostToolUse 向けで、stdin に JSON を受け取ります。ここでは wrapper を使います。wrapper は defusedxml の import 問題も回避します（「制限事項」参照）。

```bash
.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh OUTDIR/NAME.drawio
```

同等の処理を個別に書くと次のとおりです。

```bash
PLUGIN_LIB="$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/lib"
# 後処理（バッジの重なり、凡例の高さ、アイコン色、入れ子）は上の wrapper を使う
python3 "$PLUGIN_LIB/validate_drawio.py" OUTDIR/NAME.drawio
```

検証エラーを直してから描画します。**1件だけ想定済みのエラーがあります。** validator は次を報告します。
`ERROR: mxGraphModel has background="#ffffff". Do not set a background attribute`
これは公式スキルが背景の固定を禁止しているためです。ここでは白いキャンバスにするため意図的に設定しているので、この1件だけは無視してよいです。それ以外のエラーはすべて直します。必要なら、検証後にプレビュー URL を作れます。

```bash
python3 "$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/lib/drawio_url.py" OUTDIR/NAME.drawio
```

## 実際の描画コマンド

wrapper を使うのが推奨です。ソースに `background="#ffffff"` がなくても白背景を強制します（draw.io に `--background` CLI フラグはなく、この属性がない SVG は透明になります）。`-t` / `--transparent` は絶対に付けません。

```bash
# PNG（2倍、10px border、白背景）
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh OUTDIR/NAME.drawio
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh OUTDIR/NAME.drawio OUTDIR/NAME.raw.png

# KB 用の編集できる SVG（diagram XML を埋め込み、白背景）
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh OUTDIR/NAME.drawio OUTDIR/NAME.drawio.svg
```

2倍 PNG はしばしば 1600px を超えます。RULES.md の幅（1600px 以下・1MB 以下、動画用は 1920px）に合わせて納品 PNG を縮小します。例:

```bash
python3 -c "from PIL import Image; im=Image.open('OUTDIR/NAME.raw.png').convert('RGB'); w,h=im.size; im.resize((1600, round(h*1600/w)), Image.LANCZOS).save('OUTDIR/NAME.png', optimize=True)"
```

draw.io を直接呼ぶ場合の同等の PNG コマンド（先に `mxGraphModel` に `background="#ffffff"` を設定すること）:

```bash
# Linux（headless）
xvfb-run -a "$DRAWIO" -x -f png -s 2 -b 10 --theme light --no-sandbox --disable-gpu \
  -o OUTDIR/NAME.png OUTDIR/NAME.drawio

# macOS
/Applications/draw.io.app/Contents/MacOS/draw.io -x -f png -s 2 -b 10 --theme light \
  -o OUTDIR/NAME.png OUTDIR/NAME.drawio
```

同等の SVG コマンド:

```bash
xvfb-run -a "$DRAWIO" -x -f svg --embed-diagram -b 10 --theme light --no-sandbox --disable-gpu \
  -o OUTDIR/NAME.drawio.svg OUTDIR/NAME.drawio
```

フラグ: `-x` は export、`-f png` または `-f svg`、`-s 2` は scale（PNG）、`-b 10` は border、`--embed-diagram` は SVG に diagram XML を残して draw.io で再編集できるようにする、`--theme light` は `light-dark()` fill を light 側に固定する。`-t` / `--transparent` は使いません。`--no-sandbox` と `--disable-gpu` は headless Linux で必要です（wrapper は Linux のときだけ自動で付けます）。stderr に出る D-Bus warning は無害です。

SVG を書き出したあとは、root の `style` に `background-color: #ffffff` があること、キャンバス全体を覆う `<rect fill="#ffffff" width="100%" height="100%" …>` があること、`content` 属性に `mxfile` XML が残っていることを確認します。

PNG は目視で確認します（アイコンが空白の四角になっていないか、日本語が豆腐になっていないか、ラベルが重なっていないか）。コンタクトシートを使います。RULES.md を見て、必要なら XML を直して繰り返します。

## 出力例

Grok Bot box の例（例示です）:

- 教材用図: `/workspace/diagrams/scp-vs-identity-vs-resource-policy.drawio` と `.png`
- 公式スキルサンプルの描画（アイコン確認）: `/workspace/diagrams/example-saas-backend.png`

完成した図はこのリポジトリでは `diagrams/` に `.drawio.svg` として置きます。

## 制限事項

- **後処理の import:** 公式 `fix_*.py` は `defusedxml.ElementTree.Element` / `ElementTree` という型注釈を使っています。defusedxml 0.7.1 はこれらの名前を export せず、Python 3.13 は import 時に注釈を評価するため、`python3 post_process_drawio.py` を直接実行すると落ちます。`.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh` を使ってください（型の alias を入れます）。この問題を回避するために clone した公式リポジトリを編集してはいけません。`validate_drawio.py` は影響を受けません。
- **validator と白背景:** `validate_drawio.py` は `background="#ffffff"` をエラーにします。これは想定どおりです（上記参照）。
- **日本語と Helvetica:** `Noto Sans CJK JP` を指定しないと CJK が欠けて豆腐になります。これは公式スキルの Helvetica ルールから意図的に外れている点です。
- **白背景:** 必ず `mxGraphModel background="#ffffff"` を設定し、`--transparent` は使いません。公式スキルはダークモードでのコントラストのため背景を固定しないよう言っていますが、GitHub（特にダークモード）では透明 SVG が読みにくいため、この運用では白いキャンバスにします。
- **headless Linux:** `xvfb-run -a` で包み、`--no-sandbox --disable-gpu` を付けます。DISPLAY がない、または実行ファイルが AppImage のとき、wrapper は Linux で自動的に付けます（`DRAWIO_USE_XVFB=always|never` で上書きできます）。macOS では draw.io CLI を直接実行します。
- **`.drawio` を残す:** 公式スキルの export ドキュメントでは `--embed-diagram`（`-e`）付き PNG を作ったあと XML を消す案内があります。反復しやすくするため、ここでは両方を残し、編集できる PNG が必要なとき以外 `-e` を付けません。
- `mxgraph.aws4.*` 名を捏造しません。validation が unknown shape を報告したら、レジストリを確認します。

## 注意（よくあるミス）

- IAMロールのアイコンは `mxgraph.aws4.role` です。`mxgraph.aws4.iam_role` は無効で、赤い四角になります。
- 番号バッジは枠や他の要素に重ねません。
