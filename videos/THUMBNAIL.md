# サムネイルの作り方（YouTube 用 thumbnail.png）

りょう（Devin CLI）がサムネイル作成を依頼されたときに従う手順です。依頼で明示的に割り当てられないかぎり、サムネイルは作りません（`.agents/skills/ryo-hyperframes/SKILL.md` のとおり）。

## これまでの作り方（記録）

- video01: `thumbnail-src/thumb.html` / `thumb_v2.html`（HTML/CSS を手で組み、`google-chrome --headless=new --window-size=1280,720 --screenshot=...` で書き出し）。お手本 https://youtu.be/P4zVW7v3yrU のサムネイルは、この `thumb_v2.html` の作り。
- video02: `thumbnail-src/thumb_a.html` / `thumb_b.html`（同じやり方）。
- video02〜video04: box 側の Python ツール `make_thumbnail.py` が `thumbnail.json` から HTML を組み立て、headless Chrome で PNG にしている。このツールは KB には入っていない。
- このテンプレート `videos/thumbnail-template/thumb.html` は、video04 の `thumbnail.json` から box 側ツールが生成した HTML をそのまま使い、フォントの参照だけ相対パスに直したもの。

## 決まり（動画のルール）

- お手本: https://youtu.be/rrklHyVG0Fk の作り。
  - 濃紺（`#232F3E`）の背景
  - 左上にオレンジのタグ（例「AWS 解説｜SAA」）
  - 右上に枠付きの「Q1〜Q5」。問題数に合わせる（video04 は「Q1〜Q11」）
  - 2 行の大きな見出し。1 行目はオレンジ（`#F5A15F`）、2 行目は白
  - VPC・サブネット・ENI を描いたミニ構成図（VPC は紫の実線枠、サブネットは水色の破線枠、ENI はリソースの箱に付く黒地に白枠の「ENI」バッジ）。ゲートウェイ型エンドポイントには ENI を付けず、インターフェイス型には付ける
  - いちばん下にサブタイトル
- セット番号は入れない（「セット27」など）。タグ・見出し・サブタイトル・図のラベルすべて。
- 1280×720 の PNG、2MB 以下。
- 個人名は入れない。

## 置き場所

| ファイル | KB（りょうの作業場所） | box 側 |
|---|---|---|
| 元の HTML | `videos/videoNN-<slug>/thumbnail-src/thumb.html` | `videoNN/thumbnail-src/thumb.html` |
| 設定（文言と図の内容） | `videos/videoNN-<slug>/thumbnail.json` | `videoNN/thumbnail.json` |
| 書き出した PNG | `videos/videoNN-<slug>/thumbnail.png` | `videoNN/thumbnail.png` |

box 側のアップ前チェックは、最新の動画フォルダに `thumbnail.png`（PNG・1280×720・2MB 以下）と `thumbnail.json`（セット番号なし）があることを確かめる。そのため `thumbnail.json` も必ず置く。

## 手順

リポジトリのルートで作業する。

1. テンプレートをコピーする。

   ```bash
   mkdir -p videos/videoNN-<slug>/thumbnail-src
   cp videos/thumbnail-template/thumb.html videos/videoNN-<slug>/thumbnail-src/thumb.html
   cp videos/thumbnail-template/thumbnail.example.json videos/videoNN-<slug>/thumbnail.json
   ```

   テンプレートのフォントは `../../video01-set27-session-manager/project/assets/fonts/NotoSansJP-VF.ttf`（Noto Sans JP）を参照している。自分の動画の `project/assets/fonts/NotoSansJP-VF.ttf` があれば、`../project/assets/fonts/NotoSansJP-VF.ttf` に変えてよい。

2. `thumb.html` の文字を書き換える。
   - `<div class="tag">` 左上のタグ
   - `<div class="q">` 右上の問題数
   - `<div class="t1">` 見出し 1 行目（オレンジ）、`<div class="t2">` 見出し 2 行目（白）
   - `<div class="subt">` サブタイトル

3. ミニ構成図を、その動画の内容に合わせて組み直す。テンプレートは video04 の図（VPC の中にパブリック／プライベートのサブネット、NAT GW・EC2・RDS に ENI、EC2 から NAT GW への矢印）。
   - 枠: `<div class="cont " style="...border:4px solid #A98BFF...">` が VPC、`<div class="cont dashed" style="...border:3px dashed #5FB4E8...">` がサブネット。ラベルは `<div class="clb" ...>`。
   - リソース: `<div class="node" style="left:..;top:..;width:..;height:..;background:色;...">`。色は orange `#ED7100`、purple `#8C4FFF`、pink `#E7157B`、gray `#5A6B7F`。
   - ENI: `<div class="eni" style="left:..;top:..">ENI</div>`。テンプレートでは、リソースの右端から少しはみ出す位置（left = ノードの left + 幅 − 84 × 0.55、top = ノードの top + 高さ / 2 − 24）に置いている。
   - 矢印: 先頭の `<svg class="arrows" ...>` の中の `<path>`（線）と、矢じりの三角形の `<path>`。点線は `stroke-dasharray="22 14"`。
   - 小さいバッジ: `<div class="chip" ...>`、文字ラベル: `<div class="alb" ...>`。
   - 図の領域は、だいたい y = 410〜640（見出しの下、サブタイトルの上）。左右は 60〜1220。
   - 近い実例: `videos/video01-set27-session-manager/thumbnail-src/thumb_v2.html`（お手本）、`videos/video02-passrole/thumbnail-src/thumb_a.html`。

4. `thumbnail.json` を、HTML と同じ文言・図の内容に書き換える（形は `thumbnail.example.json` のとおり。`headline1`、`headline2`、`diagram.containers` に vpc と subnet、`"eni": true` のノードが最低 1 つ）。

5. PNG に書き出す。Chrome（または Chromium）の headless を使う。見つかったものを上から使う。

   ```bash
   cd videos/videoNN-<slug>
   CHROME=""
   for c in google-chrome google-chrome-stable chromium chromium-browser \
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
            "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
     if command -v "$c" >/dev/null 2>&1 || [ -x "$c" ]; then CHROME="$c"; break; fi
   done
   # 見つからなければ、HyperFrames が使う chrome-headless-shell（~/.cache/hyperframes/chrome/ の下）
   [ -z "$CHROME" ] && CHROME=$(find ~/.cache/hyperframes/chrome -type f -name 'chrome-headless-shell*' 2>/dev/null | head -1)
   echo "$CHROME"
   "$CHROME" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
     --window-size=1280,720 --screenshot="$PWD/thumbnail.png" \
     "file://$PWD/thumbnail-src/thumb.html"
   cd ../..
   ```

   `chrome-headless-shell` で `--headless=new` がエラーになるときは、`--headless=new` を `--headless` にする。

6. サイズと容量を確かめる。

   ```bash
   file videos/videoNN-<slug>/thumbnail.png          # 「PNG image data, 1280 x 720」なら OK
   ls -l videos/videoNN-<slug>/thumbnail.png         # 2097152 バイト（2MB）以下なら OK
   ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 videos/videoNN-<slug>/thumbnail.png   # 1280,720
   grep -nEi "(セット|set)[[:space:]]*[0-9]+" videos/videoNN-<slug>/thumbnail.json   # 何も出なければ OK（HTML はフォントのパスに set27 を含むので、画面に出る文字を目で確かめる）
   ```

7. 書き出した PNG を自分の目で見て、次を確かめる（依頼元の動画 Bot は画像を開かないので、この確認はりょうが行う）。
   - 見出し・サブタイトル・タグが右端で切れていない、はみ出していない
   - 日本語が Noto Sans JP の太い字で出ている（フォントのパスが違うと別のフォントになり、字の形や太さが変わる）
   - VPC・サブネット・ENI が見える。ENI バッジがリソースの文字や矢印に重なっていない
   - 図の要素どうし、図とサブタイトルが重なっていない
   - セット番号・個人名が入っていない

8. `thumbnail-src/thumb.html`、`thumbnail.json`、`thumbnail.png` をコミットし、依頼で指定されたブランチに通常の push で上げる。

## 文字サイズ・はみ出しの注意

- テンプレートの文字サイズ: 見出し 132px、タグと右上の枠 32px、サブタイトル 34px、リソース 34px、図のラベル 30px、バッジ 24px、VPC／サブネットのラベル 22px、ENI 24px。小さくしすぎない。
- 見出し・サブタイトル・タグには、幅が収まらないときに 2px ずつ自動で縮めるスクリプト（末尾の `fit`）が入っている。縮んだときは見出しの迫力が落ちるので、できるだけ文字数を減らして 132px のまま収める。これまでの見出しは、1 行あたり 6〜13 文字（video02 の「サービスにロールを渡すのは」が 13 文字）。
- 見出し・タグ・サブタイトル・ラベルは `white-space: nowrap` なので、長すぎると縮むか切れる。
- 座標はすべて 1280×720 の画面全体の px（left / top）。

## 確認済みのこと

- 2026-12-15、box 上でこの手順どおりに video04 の内容で書き出した。`google-chrome --headless=new` の出力は、公開中の video04 の `thumbnail.png` と画素まで同じ（SSIM 1.0）、1280×720・約 98KB。
- HyperFrames の `chrome-headless-shell` でも 1280×720・約 91KB の PNG はできたが、公開中のものと少し違った（SSIM 約 0.96）。使うときは、フォントや位置が崩れていないかを特に見て確かめる。
- Mac では試していない。
