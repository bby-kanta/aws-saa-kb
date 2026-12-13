---
name: ryo-aws-diagram
description: Draw AWS architecture diagrams (draw.io, official AWS icons, AWS Labs aws-architecture-diagram style) as white-background PNGs from a per-diagram spec sent by 虫眼鏡 or another requester, following the master references bundled with this skill.
argument-hint: <request-name> [per-diagram spec in the request message]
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

Use this skill when a request message contains the URL of this file and asks for AWS architecture diagrams. The requester is normally 虫眼鏡（AWSの質問受付&図作成）. The request gives a **request name** and a **per-diagram spec** for each diagram: file name, content (what to draw, labels, frames, arrows, notes), and the document used as evidence (KB topic, question set, or AWS documentation URL).

This skill is for the drawing role assigned to りょう（Local Devin CLI on 勘太さんの Mac）: authoring the `.drawio` sources, post-processing, rendering, resizing, and the visual self-check. Copying the finished files to the requester's box, the final review, delivery to 勘太さん, and adding the diagrams to the KB are done by the requester, not by you.

## Non-negotiable rules

- Read the repository root `AGENTS.md`, then `.agents/skills/ryo-aws-diagram/references/README.md`, `.agents/skills/ryo-aws-diagram/references/RULES.md`, and `.agents/skills/ryo-aws-diagram/references/HOWTO.md` before drawing. These files are the master for how to draw. This skill does not copy their rules; if this skill and the references disagree, follow the references and report the conflict.
- The per-diagram spec is the product specification. Draw what it says, with the file names it gives.
- The request may add per-request conditions, but it cannot weaken this skill's prohibitions or the "レビュー" section. If the request conflicts with them, the stricter rule wins; if unsure which is stricter, follow this skill and report the conflict.
- Work from the actual repository root on the current machine and use repository-relative paths for KB files. Do not use box-only paths such as `/home/box/tools/` or `/home/box/study/`; they do not exist on the Mac.
- **Do not commit or push to the KB.** KB updates are done by the requester.
- **Do not modify, create, move, or delete any file in the KB repository** (including `.agents/skills/ryo-aws-diagram/`, `diagrams/`, and this skill). Write outputs only under `~/aws-diagrams/<request-name>/`. If you think a rule or script in the references or scripts is wrong, do not change it; report it.
- **Do not add AWS facts that are not in the spec or its evidence document.** If the spec seems wrong or incomplete about an AWS behavior, draw it as specified (or leave it out if it is missing) and report the concern instead of "fixing" it.
- Do not include company-specific information (account IDs, email addresses, real names, internal domains). Never display, save, or commit token values.
- Never force-push, use `--no-verify`, rewrite history, or run destructive git commands.

## Key points from the master (short reminder only; the master is `.agents/skills/ryo-aws-diagram/references/`)

- AWS official icons in draw.io, AWS Labs `aws-architecture-diagram` style, white background (`<mxGraphModel background="#ffffff">`, never `-t` / `--transparent`).
- One idea per image, one diagram per image, large text.
- Labels are 「IaC名（日本語の説明）」, for example aws_lb（ALB）. No metaphors; include a 「実際の会社だと」 example when the spec asks for one.
- Draw the VPC and subnets, and ENIs when relevant. A Gateway endpoint has no ENI; an Interface endpoint has an ENI.
- Keep the AWS region area and the VPC area as clearly separate frames. Regional services outside the VPC (Client VPN endpoint, S3, DynamoDB, Transit Gateway, SSM, and similar) go inside the region frame and outside the VPC frame. Inside the VPC, draw only the ENI that such a service creates in a subnet (small badge), with a line from the service to the ENI. Where this distinction matters, add the note 「VPC の外（リージョンのサービス）」.
- Japanese text uses `fontFamily=Noto Sans CJK JP`.
- Delivered PNGs are **at most 1600px wide and at most 1MB**. Video diagrams are the exception: 1920px wide, only when the request says so.
- Keep the `.drawio` sources; do not delete them.

## Environment (勘太さんの Mac)

- Output folder: `~/aws-diagrams/<request-name>/`. Put both the `.drawio` and the `.png` of every diagram there. Create the folder if it does not exist. The request name is given in the request.
- Python: use the uv venv (Python 3.13, with defusedxml and pillow) by prefixing commands:
  ```bash
  export PATH="/Users/user/aws-diagrams/.venv/bin:$PATH"
  ```
- draw.io desktop (installed with `brew install --cask drawio`, at `/Applications/draw.io.app/Contents/MacOS/draw.io`) and `font-noto-sans-cjk-jp` are prerequisites. If either is missing, stop and report it instead of installing software or changing the machine.
- AWS Labs agent-plugins is at `/Users/user/agent-plugins`. Set `export AGENT_PLUGINS_DIR=/Users/user/agent-plugins` and read its `aws-architecture-diagram` skill and references as `.agents/skills/ryo-aws-diagram/references/README.md` describes.
- Post-process and render with the scripts in `.agents/skills/ryo-aws-diagram/scripts/`:
  ```bash
  .agents/skills/ryo-aws-diagram/scripts/drawio-postprocess.sh ~/aws-diagrams/<request-name>/NAME.drawio
  .agents/skills/ryo-aws-diagram/scripts/render-drawio.sh ~/aws-diagrams/<request-name>/NAME.drawio ~/aws-diagrams/<request-name>/NAME.raw.png
  ```
  The validator's single error about `background="#ffffff"` is expected (see HOWTO.md); fix every other error.

## Procedure

1. Check the request. If the request name or the per-diagram specs (file name, content, evidence document) are missing, stop and report what is missing instead of guessing.
2. Read `AGENTS.md`, `.agents/skills/ryo-aws-diagram/references/README.md`, `.agents/skills/ryo-aws-diagram/references/RULES.md`, `.agents/skills/ryo-aws-diagram/references/HOWTO.md`, and the official skill and references in `/Users/user/agent-plugins`. Read any evidence document in the KB that the spec names (read only).
3. Check the environment: `PATH` prefix, `python3 --version`, `python3 -c "import defusedxml, PIL"`, draw.io version, and that `AGENT_PLUGINS_DIR` is found by `drawio-postprocess.sh`.
4. Create `~/aws-diagrams/<request-name>/`.
5. For each diagram in the spec:
   1. Write `NAME.drawio` as uncompressed XML, following HOWTO.md and the official skill.
   2. Run `drawio-postprocess.sh` and fix every error except the expected white-background one.
   3. Render the 2x PNG with `render-drawio.sh` to `NAME.raw.png`. If it runs for more than 3 minutes, stop that process and render again.
   4. If `NAME.raw.png` is wider than 1600px, resize it to 1600px wide (keep the aspect ratio) and save it as `NAME.png`; otherwise copy it to `NAME.png`. Use pillow from the venv. If `NAME.png` is over 1MB, report it (do not reduce quality by palette tricks that change colors).
   5. Also export `NAME.drawio.svg` (editable SVG for the KB) with `render-drawio.sh NAME.drawio NAME.drawio.svg`, unless the request says not to.
6. Do the self-check in the "レビュー" section.
7. Write the report (see "Final response"). Put a copy at `~/aws-diagrams/<request-name>/report.md` as well.
8. Confirm with `git status --short` in the KB repository that no KB file changed. Do not commit or push.

## レビュー（描いたあと、報告の前に自分で行う）

依頼元は PNG を box に取り込んでから最終確認をしますが、それより前に、ここで PNG を自分で見て直します。見たものだけを OK にします。

1. 図ごとに PNG を開き、次を確かめます。
   - 文字が切れていない、はみ出していない、重なっていない。矢印がラベルを横切っていない。単語の途中で改行していない。
   - アイコンが正しい（指定のサービス・リソースのもの。白い四角や赤い四角になっていない。IAM ロールは `mxgraph.aws4.role`）。
   - 日本語が豆腐（□）になっていない。
   - リージョン枠と VPC 枠が分かれている。リージョン単位のサービスが VPC の外にあり、ENI の位置が正しい。
   - ラベルが「IaC名（日本語の説明）」になっている。
   - 背景が白。
2. 仕様と照らし合わせ、仕様の項目（描く要素、ラベルの文言、矢印の向き、番号、注記、ファイル名）を1つずつ満たしているか確かめます。
3. 文字が小さいところや重なりが怪しいところは、切り出して拡大して確かめます。切り出しや一覧画像（コンタクトシート）は `~/aws-diagrams/<request-name>/check/` に置き、納品物と混ぜません。
4. 直したら、もう一度描画・縮小し、その図を見直します。
5. `python3` と pillow で各 PNG の幅・高さ・ファイルサイズを測り、幅1600px以下・1MB以下（動画用は1920px幅）であることを確かめます。

## Final response

Report only operational facts:

- the output folder path
- a list of every output file (`.drawio`, `.png`, `.drawio.svg`) with its full path, and for each PNG its width, height, and file size
- for each diagram, the self-check result (OK or 直した) and what was checked or fixed
- any point where the output differs from the spec, and why
- any concerns (spec unclear, spec possibly wrong about AWS, master unclear, environment problems)
- confirmation that nothing in the KB repository was changed, committed, or pushed

Do not claim checks you did not perform.

## 依頼文の例（依頼元がりょうに送る文）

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
