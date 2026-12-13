# AWS architecture diagrams（描き方の手順）

Generate official-style AWS diagrams as draw.io XML (\`mxgraph.aws4.*\` icons), then export PNG for chat.
図の決まりは同じフォルダの [RULES.md](RULES.md)、環境の準備は [README.md](README.md) を見ます。

Paths below are relative to the KB repository root. \`.agents/skills/ryo-aws-diagram/scripts/\` holds the helper scripts.
\`AGENT_PLUGINS_DIR\` is the clone of awslabs/agent-plugins (see README.md).

## Skill and references

Cloned from [awslabs/agent-plugins](https://github.com/awslabs/agent-plugins) (\`deploy-on-aws\` plugin). The skill is **not** copied into this repository.

- Skill: \`$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/SKILL.md\`
- References: \`$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/skills/aws-architecture-diagram/references/\`
  - \`style-guide.md\` — colors, fonts, title/legend/badges, category tints
  - \`xml-rules.md\` — resourceIcon vs sub-resource, edges, nesting
  - \`xml-templates-structure.md\` / \`xml-templates-examples.md\` — copy-paste XML
  - \`group-styles.md\` — AWS Cloud, Region, VPC, subnet style strings
  - \`layout-guidelines.md\` — spacing, edge routing, badges
  - \`aws4-shapes-services.md\` / \`aws4-shapes-resources.md\` — valid shape names
  - \`cli-export.md\`, \`post-processing.md\`
  - \`example-*.drawio\` — official samples (do not invent shapes; use the registries)
- Scripts: \`$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/\`
  - \`validate-drawio.sh\` (hook; expects JSON on stdin)
  - \`lib/post_process_drawio.py\`, \`lib/validate_drawio.py\`, \`lib/fix_*.py\`, \`lib/drawio_url.py\`

Python dep: \`python3 -m pip install 'defusedxml>=0.7.1'\` (add \`--break-system-packages\` if pip refuses on a system-managed Python).

draw.io desktop CLI: macOS \`/Applications/draw.io.app/Contents/MacOS/draw.io\` (\`brew install --cask drawio\`); Linux: the desktop AppImage. \`render-drawio.sh\` finds either automatically, or uses \`DRAWIO=/path/to/binary\`.
Japanese fonts: \`Noto Sans CJK JP\` (macOS \`brew install --cask font-noto-sans-cjk-jp\`, Debian/Ubuntu \`fonts-noto-cjk\`).

On the Grok Bot box (example only): agent-plugins is at \`/home/box/tools/agent-plugins\`, draw.io desktop 32.7.4 AppImage at \`/home/box/tools/drawio/drawio.AppImage\`, and the scripts are reachable as \`/home/box/tools/render-drawio.sh\` and \`/home/box/tools/drawio-postprocess.sh\` (symlinks to the files in this skill).

## How to author the XML

Follow the skill. Critical rules:

1. Uncompressed wrapper: \`<mxfile><diagram><mxGraphModel grid="0" background="#ffffff">\` with cells \`id="0"\` and \`id="1"\`. Never compress/base64. Always set \`background="#ffffff"\` on \`mxGraphModel\` so PNG and SVG export with a white canvas (transparent backgrounds look bad on GitHub, especially dark mode). This is a deliberate deviation from the official skill, which omits a hardcoded background for dark-mode contrast.
2. Service icons: 48×48 \`shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{name}\` inside a 120×120 category container (tint colors from the style guide). Container \`value\` = category (Compute, ストレージ, …), icon \`value\` = service name + optional italic sub-label. Only names from the shape registries.
3. Sub-resources (NAT, IAM role, policy document, IGW, …): \`shape=mxgraph.aws4.{name}\` (not \`resourceIcon\`).
4. Groups: copy style strings from \`group-styles.md\`. Region MUST use \`container=0\` (decoration only). VPC/subnets use \`container=1\`. Prefer flat layouts; nest only real boundaries (VPC, subnets, AZs). Keep the Region (AWS side) box and the VPC box visually distinct (see RULES.md).
5. Edges connect to **icons**, not containers (exception: the Users container). Use \`orthogonalEdgeStyle\` and \`exitX\`/\`exitY\`/\`entryX\`/\`entryY\`. Edge labels are child cells with \`connectable="0"\` and \`relative="1"\`.
6. Every diagram needs a title block (30px bold + 16px subtitle + orange \`#FF9900\` separator). 7+ services: teal \`#007CBD\` step badges (28×28) and a right-side legend (~650px). Use \`light-dark()\` fills with \`fillStyle=auto\` on structural groups.
7. Escape \`&amp;\`, \`&lt;\`, \`&gt;\`, \`&quot;\` in attributes. Never put \`--\` inside XML comments.
8. **Japanese labels:** the skill defaults to \`fontFamily=Helvetica\`, which has no CJK glyphs. For Japanese teaching diagrams use \`fontFamily=Noto Sans CJK JP\` on every style that has text (title, groups, containers, icons, edges, legend). Latin-only diagrams can stay Helvetica.

Save sources in the requested output folder (on the Grok Bot box: \`/workspace/diagrams/\`) with a kebab-case name, e.g. \`scp-vs-identity-vs-resource-policy.drawio\`.

## Validate / post-process

The hook \`scripts/validate-drawio.sh\` is meant for editor PostToolUse (JSON on stdin). Use the wrapper, which also patches a defusedxml import issue (see Limitations):

\`\`\`bash
.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh OUTDIR/NAME.drawio
\`\`\`

Equivalent pieces:

\`\`\`bash
PLUGIN_LIB="$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/lib"
# post-process (badge overlap, legend height, icon colors, nesting) — use the wrapper above
python3 "$PLUGIN_LIB/validate_drawio.py" OUTDIR/NAME.drawio
\`\`\`

Fix validation failures, then render. **One expected error:** the validator reports
\`ERROR: mxGraphModel has background="#ffffff". Do not set a background attribute\` because the official skill forbids a hardcoded background. Our diagrams set it on purpose (white canvas), so this single error can be ignored; fix every other error. Preview URL (optional, after validation):

\`\`\`bash
python3 "$AGENT_PLUGINS_DIR/plugins/deploy-on-aws/scripts/lib/drawio_url.py" OUTDIR/NAME.drawio
\`\`\`

## Exact render command

Prefer the wrapper, which forces a white background even if the source omitted \`background="#ffffff"\` (draw.io has no \`--background\` CLI flag; SVG is transparent unless that attribute is set). Never pass \`-t\` / \`--transparent\`.

\`\`\`bash
# PNG (2x, 10px border, white background)
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh OUTDIR/NAME.drawio
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh OUTDIR/NAME.drawio OUTDIR/NAME.raw.png

# Editable SVG for the knowledge base (embedded diagram XML, white background)
.agents/skills/ryo-aws-diagram/scripts/render-drawio.sh OUTDIR/NAME.drawio OUTDIR/NAME.drawio.svg
\`\`\`

The 2x PNG is often wider than 1600px. Resize the delivered PNG to the width in RULES.md (≤1600px and ≤1MB; video diagrams 1920px), e.g.:

\`\`\`bash
python3 -c "from PIL import Image; im=Image.open('OUTDIR/NAME.raw.png').convert('RGB'); w,h=im.size; im.resize((1600, round(h*1600/w)), Image.LANCZOS).save('OUTDIR/NAME.png', optimize=True)"
\`\`\`

Equivalent PNG command if you invoke draw.io directly (still set \`background="#ffffff"\` on \`mxGraphModel\` first):

\`\`\`bash
# Linux, headless
xvfb-run -a "$DRAWIO" -x -f png -s 2 -b 10 --theme light --no-sandbox --disable-gpu \
  -o OUTDIR/NAME.png OUTDIR/NAME.drawio

# macOS
/Applications/draw.io.app/Contents/MacOS/draw.io -x -f png -s 2 -b 10 --theme light \
  -o OUTDIR/NAME.png OUTDIR/NAME.drawio
\`\`\`

Equivalent SVG command:

\`\`\`bash
xvfb-run -a "$DRAWIO" -x -f svg --embed-diagram -b 10 --theme light --no-sandbox --disable-gpu \
  -o OUTDIR/NAME.drawio.svg OUTDIR/NAME.drawio
\`\`\`

Flags: \`-x\` export, \`-f png\` or \`-f svg\`, \`-s 2\` scale (PNG), \`-b 10\` border, \`--embed-diagram\` (SVG, keeps the file editable in draw.io), \`--theme light\` so \`light-dark()\` fills bake for a light export. Do not use \`-t\` / \`--transparent\`. \`--no-sandbox\` and \`--disable-gpu\` are required in a headless Linux environment (the wrapper adds them on Linux only). D-Bus warnings on stderr are harmless.

After an SVG export, confirm the root has \`style\` with \`background-color: #ffffff\` and a full-canvas \`<rect fill="#ffffff" width="100%" height="100%" …>\`, and that the \`content\` attribute still embeds the \`mxfile\` XML.

Look at the PNG with a visual check (icons not blank boxes, Japanese not tofu, labels not overlapping) — use a contact sheet, see RULES.md — and iterate the XML if needed.

## Sample output

On the Grok Bot box (examples only):
- Teaching diagram: \`/workspace/diagrams/scp-vs-identity-vs-resource-policy.drawio\` and \`.png\`
- Official skill sample render (icon verification): \`/workspace/diagrams/example-saas-backend.png\`

Finished diagrams are kept in this repository under \`diagrams/\` (\`.drawio.svg\`).

## Limitations

- **Post-process import:** official \`fix_*.py\` type-hint \`defusedxml.ElementTree.Element\` / \`ElementTree\`. defusedxml 0.7.1 does not export those names, and Python 3.13 evaluates annotations at import, so a direct \`python3 post_process_drawio.py\` crashes. Use \`.agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh\` (it aliases those types). Do not edit the cloned repo to work around this. \`validate_drawio.py\` is unaffected.
- **Validator vs white background:** \`validate_drawio.py\` fails on \`background="#ffffff"\`. This is expected (see above).
- **Japanese vs Helvetica:** must set \`Noto Sans CJK JP\` or CJK will be missing/tofu. This is a deliberate deviation from the skill’s Helvetica rule.
- **White background:** always set \`mxGraphModel background="#ffffff"\` and never pass \`--transparent\`. The official skill says not to hardcode a background (dark-mode contrast), but GitHub (especially dark mode) makes a transparent SVG hard to read, so teaching diagrams in this setup use a white canvas.
- **Headless Linux:** wrap with \`xvfb-run -a\` and pass \`--no-sandbox --disable-gpu\`. The wrapper does this automatically on Linux when there is no DISPLAY or the binary is an AppImage (\`DRAWIO_USE_XVFB=always|never\` overrides). macOS runs the draw.io CLI directly.
- **Keep the \`.drawio\`:** the skill’s export docs say to delete the XML after a PNG with \`--embed-diagram\` (\`-e\`). For iteration, keep both files and omit \`-e\` unless you want an editable PNG.
- Never invent \`mxgraph.aws4.*\` names; if validation reports an unknown shape, check the registries.

## 注意（よくあるミス）
- IAMロールのアイコンは \`mxgraph.aws4.role\`。\`mxgraph.aws4.iam_role\` は無効で赤い四角になる。
- 番号バッジは枠や他の要素に重ねない。
