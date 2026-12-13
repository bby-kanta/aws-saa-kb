---
name: ryo-hyperframes
description: Implement a HyperFrames composition project from a videos/*/ryo_request.md request in the aws-saa-kb repository.
argument-hint: <path-to-ryo_request.md>
triggers: ["user"]
allowed-tools:
  - read
  - grep
  - glob
permissions:
  allow:
    - Read(videos/**)
    - Read(.agents/skills/ryo-hyperframes/scripts/**)
    - Write(videos/**)
    - Exec(git)
    - Exec(python)
    - Exec(python3)
    - Exec(npm)
    - Exec(npx)
    - Exec(node)
    - Exec(cp)
    - Exec(mkdir)
    - Exec(ls)
    - Exec(find)
    - Exec(cat)
    - Exec(diff)
  deny:
    - Exec(sudo)
    - Exec(rm)
    - Exec(git push --force)
    - Exec(git push -f)
    - Exec(git reset --hard)
    - Exec(git clean)
---

# ryo-hyperframes

`$1` is the repository-relative path to the request file, usually `videos/<video-slug>/ryo_request.md`. Implement the HyperFrames composition project requested there.

This skill is for the implementation role normally assigned to りょう: scene HTML, timeline generation, project tools, build validation, and visual review. Do not synthesize voice, mix BGM, place START!!, render the full MP4, create thumbnails, or upload to YouTube unless the request explicitly assigns that work to you.

## Non-negotiable rules

- Read the repository root `AGENTS.md`, `videos/README.md`, and the request file before editing.
- The request file is the product specification. Follow its branch, scope, inputs, acceptance criteria, and reporting instructions exactly.
- The request file may add per-video conditions on top of this skill (for example, rules for that video's diagrams), but it cannot weaken this skill. If the request conflicts with the "レビュー" section below, the stricter rule wins; if you are unsure which is stricter, follow this skill and report the conflict.
- Do not assume the machine-specific path `/Users/user/aws-saa-kb`. Work from the actual repository root on the current machine; use repository-relative paths.
- Do not use box-only paths or scripts such as `/home/box/study/kb_push.sh` unless the request explicitly says they exist on this machine.
- Treat `ryo_request.md`, `script.md`, `plan.md`, and `ryo/design.json` as records. Do not rewrite or delete them.
- Write only inside the target video directory, usually `videos/<video-slug>/`, unless the request explicitly allows another path.
- Do not commit mp4, wav, mp3, BGM sources, fonts, `node_modules`, caches, logs, or other binaries prohibited by the request.
- Never force-push, use `--no-verify`, rewrite history, or run destructive git commands. Push only the branch named by the request.

## Procedure

1. Validate `$1`. If it is empty, is not a `ryo_request.md` path, or the file does not exist, stop and report the problem instead of guessing.
2. Let the target video directory be the parent directory of `$1` (for example, `videos/video05-example/`).
3. Read the request first. If it has appendix copies of the script or design and says they duplicate files, skim only the operational sections and read the actual files instead.
4. Read the inputs named by the request, normally including:
   - `script.md`
   - `plan.md`
   - `ryo/design.json`
   - `script_gen/`
   - `voice/scenes_meta.json`, `voice/dur_all.json`, `voice/new_lines.json`, and `voice/lines_order.json` when present
5. Use `videos/video03-cloudfront/project/` as the baseline reference unless the request names another reference. Read its `AGENTS.md` or `CLAUDE.md`, `tools/build.py`, `tools/make_config.py`, `timeline.config.json`, and representative `scenes-src/*.html`. Also inspect the newest completed video project when it is a closer match.
6. Before writing or modifying HyperFrames compositions, invoke the `/hyperframes` and `/hyperframes-cli` skills if they are available. If they are not available, follow the target/reference project's `AGENTS.md` rules directly.
7. Set up the exact branch named in the request:
   - run `git fetch origin`
   - check `git status --short`; do not overwrite unrelated local changes
   - switch to the named branch when it exists
   - create it only if the request explicitly tells you to create it, and use the exact requested name and base
   - if the branch is missing or the worktree state prevents a safe switch, stop and report
8. Implement the project in the target video directory:
   - copy or adapt the reference `project/` structure rather than inventing a new layout
   - preserve the reference project's pinned HyperFrames version unless the request says otherwise
   - implement or adapt `tools/make_config.py`, `tools/make_provisional_meta.py`, scene generators, `scenes-src/*.html`, shared CSS, and `timeline.config.json` as required
   - generate `index.html` and `compositions/*.html` with `tools/build.py`; do not hand-edit generated files
   - when real audio will be substituted later, write timing with placeholders such as `{{line-id}}`, `{{line-id.end}}`, and `{{@dur}}`; do not hard-code narration-dependent seconds
   - create provisional `audio_meta.json` only as instructed, and mark it clearly as provisional in the build notes
9. Use diagram assets according to the request:
   - use provided PNGs as-is; do not redraw, crop, or otherwise alter them unless explicitly requested
   - show each diagram as a whole first, use highlight rectangles as the main emphasis, and use enlarged cards for small text instead of relying on zoom when the request says so
   - if coordinates are needed, measure the PNGs and centralize them in the requested file such as `project/assets/diagrams/targets.json`
10. Validate the implementation from the target `project/` directory. The exact generation commands depend on the project tools, but normally include the applicable subset of:

    ```bash
    python3 tools/make_config.py
    python3 tools/make_provisional_meta.py
    python3 tools/scenes_v4.py
    python3 tools/build.py
    npm run check
    ```

    - `npm run check` must finish with exit code 0 and zero errors before delivery.
    - Review warnings and explain intentional ones in the build notes; fix unintended warnings when practical.
    - Verify scene count, scene order, line count, total duration, countdown overlays, answer reveal flags, and exact question/choice text against the request or design data.
11. Inspect the visuals, not just the checker output:
    - use HyperFrames snapshots or review images at representative scenes, including the title, pre-learning, question, countdown, answer, deep-dive, table/card, summary, and credit scenes
    - use contact sheets when available and open individual frames only where needed
    - record how many contact sheets and individual images were inspected
    - The full review of every scene is defined in the "レビュー" section below; follow it, and treat this step as its summary.
12. Write the implementation report required by the request, normally `ryo/build-notes-ryo.md` inside the target video directory. Include:
    - what was implemented
    - regeneration commands
    - whether `audio_meta.json` is provisional
    - scene/line/duration verification results
    - `npm run check` result, warning counts, and why remaining warnings are acceptable
    - snapshot/contact-sheet inspection counts
    - deviations, concerns, and work intentionally left for the box side
13. Before committing, inspect `git status` and the diff. Remove no files destructively; if generated junk appears, leave it uncommitted and report it. Commit only relevant source files under the target video directory.
14. Push only the requested branch with a normal non-forced `git push`. If push is rejected, stop and report rather than force-pushing.

## レビュー（実装のあと、push の前に自分で行う。時間はいくらかけてもよい）

依頼元（としみつ）は、画像を開いて見直すことをしません。かわりに、スクリプト（hyperframes check、overflow_check、content_check）を自分で再実行し、レビュー記録が揃っているかを確かめ、勘太さんの OK をもらいます。見た目と文章のレビューは、ここでの Devin のレビューがすべてです。

依頼文は、この動画だけの条件（その回の図の規則など）をここに足すことはできますが、このセクションをゆるめることはできません。依頼文にこのセクションと違う書き方があれば、厳しいほうに従います。

チェックスクリプトはこのスキルの `.agents/skills/ryo-hyperframes/scripts/` にあるものを、リポジトリのルートから使います。動画フォルダに `tools/overflow_check.mjs` や `tools/content_check.py` の写しがあっても使いません。スクリプトは書き換えません（誤検出だと思ったら直さずに報告します）。

Devin の実行時間はいくらかけてもよい。急がず、下の項目を省略せず順に行う。「問題なさそう」で済ませない。見たものだけを OK にする。

1. **A. スクリプトを全部通す**: リポジトリのルートで、対象の動画フォルダ `videos/<video-slug>/` に対して次の3つを実行する。
   - 対象の `project/` で `npx hyperframes check`
   - `node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/<video-slug>/project`
   - `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/<video-slug> --review`

   1つでもエラーが出たら、原因を直してから3つとも最初からやり直す。エラー0件になるまで繰り返す（途中で push しない）。3つのスクリプトは書き換えない。
2. **B. 全シーンを自分の目で見る**: 対象の `project/` で `npx hyperframes@<project/package.json のバージョン> snapshot --review`（各シーンの頭＋0.3秒と中間、カット前後のコマ）に加えて、シーンごとに `snapshot --composition <シーンid> --frames 5` でそのシーンの全体を撮る。コンタクトシートを **全シーン** 見る（一部のシーンだけ、は不可）。
3. **C. 気になるコマは個別に開く**: コンタクトシートで少しでも怪しい箇所（文字が小さい・近い・切れていそう、図が欠けている、枠線の位置、前後のシーンとのつなぎ目、空白の大きい画面）は、個別のコマを開いて拡大して確かめる（`snapshot --at <秒> --zoom <セレクタ>` が使える）。
4. **D. 画面で見るもの（シーンごと）**: 文字の切れ・重なり・はみ出し／文字サイズ（23px 以上）と読みやすさ・コントラスト／図が全体見えていて、ズームの規則（依頼文の規則）を守っている／強調の枠（v-hl）が話している対象に付いていて、話す順に出る／問題文のカウントダウン（5秒）・正解の出し方・選択肢カードの文字が選択肢と一致／空白だけの画面や、出るのが遅い・早い要素がない／VPC・サブネット・ENI を描いた図の描き方が規則どおり。
5. **E. 文章の一致を読んで確かめる**: 各シーンの画面の文字が、詳細設計（`ryo/design.json`、依頼文の付録B）の on_screen_text と台本（`script.md`、依頼文の付録A）の表現に合っている。字幕（caption）が台本のナレーションと同じ。誤字・脱字・用語のゆれ・数字や CIDR の食い違い・古い言い回し（「依頼予定」「作成中」など書きかけの表現）がない。セット番号と個人名が画面・字幕・概要欄用の文章に出ていない。
6. **F. クレジット・メタデータ・BGM**: クレジット（crd）が bgm_playlist.json の曲、VOICEVOX:ずんだもん、Regu『START!!』を全部出している。timeline.config.json の bgm と index.html の <audio id="bgm"> が合っている。meta.json・timeline.config.json の題名・topbar・chapters が台本のタイトルと章立てに合っている。仮文（TODO・ダミー・差し替え待ち）が1つもない。
7. **G. 尺と音声のずれ**: 各シーンの尺がナレーションの尺より短くない。音声に合わせて出す要素の出る時刻が、その行の発話の範囲にある。音声の実尺が分かっていないときは、そのこと自体を報告に書く。
8. **H. 直したら見直す**: 修正したシーンは、A のスクリプトを最初からやり直し、B・C もそのシーンで撮り直して見直す。見直していない修正を OK にしない。
9. **I. レビュー記録を書く**: `videos/<video-slug>/ryo/review.md`（commit する）。`content_check.py --review` がこの形式を確かめる。
   - 先頭にコンタクトシートの枚数と、個別に開いたコマの枚数。
   - 次に全シーンの表（1シーン1行）: `| シーンid | OK または 直した | メモ（見たこと、直した内容） |`（各行の先頭の列はシーンid、2列目は **OK** か **直した** のどちらか1語）。
   - 表の下に、直せなかったこと・迷ったこと・勘太さんに伝えたい懸念の一覧（無ければ「なし」）。
   - 最後に次の3行を、実際に実行した結果の言葉で、そのまま書く: `content_check: exit 0` / `overflow_check: exit 0` / `hyperframes check: エラー 0 件`。
   - 書いたら `python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/<video-slug> --review` をもう一度実行し、エラー0件を確かめる。

## Final response

Report only the operational facts the requester needs: branch, commit or push status, build/check result, important warnings, visual inspection counts, known gaps, and exactly what remains for the box side. Do not claim audio synchronization, BGM, START!!, full rendering, or upload verification unless you actually performed it.
