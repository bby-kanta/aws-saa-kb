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
    - Write(videos/**)
    - Exec(git)
    - Exec(python)
    - Exec(python3)
    - Exec(npm)
    - Exec(npx)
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

## Final response

Report only the operational facts the requester needs: branch, commit or push status, build/check result, important warnings, visual inspection counts, known gaps, and exactly what remains for the box side. Do not claim audio synchronization, BGM, START!!, full rendering, or upload verification unless you actually performed it.
