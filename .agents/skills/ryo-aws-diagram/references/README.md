# AWS 構成図の描き方のマスタ（ryo-aws-diagram references）

AWS 公式アイコン入りの draw.io 構成図（AWS Labs \`aws-architecture-diagram\` スタイル）を、白背景の画像にして作るための決まり・手順・スクリプトをまとめた **唯一の正本（マスタ）** です。
別のマシン（例：macOS の Devin CLI）でも、このリポジトリを clone すれば同じやり方で図を描けます。

このディレクトリは `ryo-aws-diagram` スキルの参照知識（references）です。実行用スクリプトは兄弟ディレクトリの `../scripts/` にあります。

公式スキル本体（awslabs/agent-plugins）はここには入れていません。下の手順で clone して参照します。

## 中身

| ファイル | 内容 |
|---|---|
| [RULES.md](RULES.md) | 勘太さんの図の決まり（何を描くか、リージョン枠と VPC 枠、確認、納品サイズ、KB への反映）。**最初に読む。** |
| [HOWTO.md](HOWTO.md) | 公式スキルとの違い（白背景、日本語フォント）、XML の書き方、後処理、描画コマンド、よくあるミス |
| [scripts/render-drawio.sh](../scripts/render-drawio.sh) | \`.drawio\` を白背景の PNG / 編集できる \`.drawio.svg\` にする |
| [scripts/drawio-postprocess.sh](../scripts/drawio-postprocess.sh) | 公式スキルの後処理（post_process_drawio.py）と検証（validate_drawio.py）を続けて実行する |

## 読む順番
1. [RULES.md](RULES.md)
2. [HOWTO.md](HOWTO.md)
3. 公式スキル \`SKILL.md\` と references（場所は下の「準備」）

## 新しいマシンでの準備

### 1. このリポジトリを clone
\`\`\`bash
git clone https://github.com/bby-kanta/aws-saa-kb.git
cd aws-saa-kb
\`\`\`
（private リポジトリなので、clone には読み取り権限のある認証が必要です。トークンの値は表示・保存・commit しないでください。）

### 2. 公式スキル（awslabs/agent-plugins）を clone
\`\`\`bash
git clone https://github.com/awslabs/agent-plugins.git ../agent-plugins
export AGENT_PLUGINS_DIR="$(cd ../agent-plugins && pwd)"
\`\`\`
- スキル: \`$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/SKILL.md\`
- 参照資料: \`$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/references/\`
  （style-guide.md、xml-rules.md、xml-templates-*.md、group-styles.md、layout-guidelines.md、aws4-shapes-*.md、cli-export.md、post-processing.md、example-*.drawio）
- スクリプト: \`$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/lib/\`（post_process_drawio.py、validate_drawio.py、fix_*.py、drawio_url.py）
- \`AGENT_PLUGINS_DIR\` を設定しなくても、\`drawio-postprocess.sh\` は KB の隣（\`../agent-plugins\`）などを自動で探します（探す場所はスクリプト冒頭のコメント）。見つからなければエラーで止まるので、そのときは \`AGENT_PLUGINS_DIR\` を設定します。

### 3. python3 と defusedxml
\`\`\`bash
python3 --version                       # python3 が入っていること
python3 -m pip install 'defusedxml>=0.7.1'
\`\`\`
（システム管理の Python で pip が拒否する場合は \`--break-system-packages\` を付けるか、venv を使います。）

### 4. draw.io デスクトップ（CLI で書き出す）
- **macOS**:
  \`\`\`bash
  brew install --cask drawio
  /Applications/draw.io.app/Contents/MacOS/draw.io --version
  \`\`\`
  \`render-drawio.sh\` は \`/Applications/draw.io.app/Contents/MacOS/draw.io\`（と \`~/Applications/...\`）を自動で見つけます。別の場所なら \`DRAWIO=/path/to/draw.io\` を設定します。
- **Linux**: draw.io の AppImage を [drawio-desktop の Releases](https://github.com/jgraph/drawio-desktop/releases) から取り、実行権限を付けて置きます。\`render-drawio.sh\` は、スクリプトを呼んだ場所の \`drawio/*.AppImage\`、KB の隣などを探します。画面のない環境では \`xvfb-run\`（Debian/Ubuntu なら \`xvfb\` パッケージ）も必要です。
  \`\`\`bash
  mkdir -p ../drawio && mv ~/Downloads/drawio-*.AppImage ../drawio/ && chmod +x ../drawio/*.AppImage
  sudo apt-get install -y xvfb     # 画面のない環境のとき
  \`\`\`

### 5. 日本語フォント Noto Sans CJK JP
- **macOS**: \`brew install --cask font-noto-sans-cjk-jp\`
- **Linux（Debian/Ubuntu）**: \`sudo apt-get install -y fonts-noto-cjk\`
- 確認: \`fc-list | grep -i "Noto Sans CJK JP"\`（macOS に fc-list がなければ Font Book で確認）

### 6. 動作確認
\`\`\`bash
cp "$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/references/"example-*.drawio /tmp/
.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh /tmp/example-*.drawio || true   # 白背景の ERROR だけなら想定どおり（HOWTO 参照）
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh /tmp/example-*.drawio /tmp/example-check.png
\`\`\`
PNG を開いて、アイコンが白い四角になっていないか、文字が読めるかを見ます。

## Grok Bot の box での使い方（参考）
Grok Bot の box では、\`/home/box/tools/\` の次のファイルを、このリポジトリ内の対応ファイルへのシンボリックリンクにします。以前からの呼び出し方（\`/home/box/tools/render-drawio.sh\` など）はそのまま使えます。`diagram-guide/` から移動したあとは、リンク先を次のパスに張り直してください。
- \`/home/box/tools/DIAGRAM_RULES.md\` → \`.agents/skills/ryo-aws-diagram/references/RULES.md\`
- \`/home/box/tools/aws-diagram-HOWTO.md\` → \`.agents/skills/ryo-aws-diagram/references/HOWTO.md\`
- \`/home/box/tools/render-drawio.sh\` → \`.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh\`
- \`/home/box/tools/drawio-postprocess.sh\` → \`.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh\`

決まり（この `references/`）やスクリプト（`../scripts/`）を直すときは、このリポジトリ側のファイルを直して KB に push します。
