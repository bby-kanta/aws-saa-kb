#!/usr/bin/env python3
"""HyperFrames content check: leftover placeholders, BGM config, credits, narration/caption consistency, timeline, review log.
Why: video04's review found a placeholder in the credits text, a missing BGM config and stale script text, none of which
hyperframes check or overflow_check can see. Everything that can be judged mechanically is judged here, so nobody has to open an image for it.
Also validates the optional per-line figure cues in ryo/design.json (scenes[].figure_cues, summary_switch_line): see videos/REQUEST_GUIDE.md.
Usage: python3 content_check.py [videoDir] [--stage devin|box] [--review]     (videoDir = folder holding project/; default: cwd)
  --stage devin (default): checks that need only what Devin delivers (project/, script.md, optional bgm_playlist.json).
  --stage box   : also requires bgm_playlist.json, credits that match it, the BGM bed and every voice wav on disk with the right durations.
  --review      : also requires ryo/review.md (Devin's review log) in the format the request asks for, plus retrospective.md.
Exit: 0 = no errors, 1 = errors, 2 = could not run. Read-only. stdlib only (ffprobe is optional; used for non-PCM audio).
Output: one line per finding "ERROR <rule> <where>: <message>", last line "content_check: ...".
"""
import argparse, json, re, subprocess, sys, wave
from pathlib import Path

errors = []
def err(rule, where, msg):
    errors.append(f"ERROR {rule} {where}: {msg}")

# R-PH: text that only a placeholder or an unfinished draft contains. Bare 仮 / あとで / 差し替え / xxx are NOT here: video04 says 「仮の住所」
# (VPN client range), video02 says 「あとで」, video01 has a code comment 「下段の差し替え」, video03 has dxxx.cloudfront.net.
# video04's real placeholder was 「BGM: （曲名・作曲者名は box が確定後に差し替え）」 in the credits scene.
PLACEHOLDER = re.compile(
    r"TODO|TBD|FIXME|XXX|lorem ipsum|(?i:placeholder|dummy)|ダミー|プレースホルダ|サンプルテキスト|(?:あと|後)で差し替|差し替え(?:待ち|予定)|確定後|"
    r"[（(\[【]仮[）)\]】]|仮文|仮テキスト|仮タイトル|仮の(?:曲|文|テキスト|タイトル)|[○〇□■]{2,}|\?\?\?|ここに.{0,12}(?:入れる|入る|書く)|依頼予定|作成予定|未作成")
STALE_SCRIPT = re.compile(r"依頼予定|作成予定|未作成|作成中")  # script.md only: a work-in-progress status left in the script (video04: 「draw.io に依頼予定」)
SET_NUMBER = re.compile(r"セット\s*[0-9０-９]+|\bset\s*[0-9０-９]+\b", re.IGNORECASE)  # rendered/published text only: quiz-set ids are internal bookkeeping

def jload(p, rule="load"):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"content_check: cannot read {p}: {e}", file=sys.stderr); sys.exit(2)

def squash(s):
    return re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", s))

def wav_seconds(p):
    try:
        with wave.open(str(p)) as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        pass
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip())
    except Exception:
        return None

def png_size(p):
    try:
        with open(p, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    except OSError:
        pass
    return None

def rect4(v):
    return isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v) and v[2] > 0 and v[3] > 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?", default=".")
    ap.add_argument("--stage", choices=["devin", "box"], default="devin")
    ap.add_argument("--review", action="store_true")
    a = ap.parse_args()
    V = Path(a.video).resolve(); P = V / "project"
    for n in ("index.html", "timeline.config.json", "timeline.built.json", "audio_meta.json"):
        if not (P / n).exists():
            print(f"content_check: {P / n} not found", file=sys.stderr); return 2
    cfg, built, meta = jload(P / "timeline.config.json"), jload(P / "timeline.built.json"), jload(P / "audio_meta.json")
    index = (P / "index.html").read_text(encoding="utf-8")
    checks = []

    # R-PH placeholders / unfinished text in everything that is rendered or published
    files = [P / "index.html", P / "timeline.config.json", P / "timeline.built.json", P / "meta.json", V / "youtube.md", V / "thumbnail.json", V / "bgm_playlist.json"]
    files += sorted((P / "compositions").glob("*.html")) + sorted((P / "scenes-src").glob("*.html")) + sorted(V.glob("youtube_description*.txt")) + sorted((V / "thumbnail-src").glob("*.html"))
    n = 0
    for f in files:
        if not f.exists(): continue
        n += 1
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in PLACEHOLDER.finditer(line):
                err("placeholder", f"{f.relative_to(V)}:{i}", f"「{m.group(0)}」 … {line.strip()[max(0, m.start() - 20):m.end() + 20]}")
            for m in SET_NUMBER.finditer(line):
                err("set_number", f"{f.relative_to(V)}:{i}", f"「{m.group(0)}」 … quiz-set numbers are internal and must not appear in rendered or published text")
    if (V / "script.md").exists():
        for i, line in enumerate((V / "script.md").read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in STALE_SCRIPT.finditer(line):
                err("stale_script", f"script.md:{i}", f"「{m.group(0)}」 … {line.strip()[:80]}")
    checks.append(f"placeholder({n} files)")

    # R-BGM config: timeline.config.json "bgm" and the <audio id="bgm"> in index.html agree and are playable-looking
    bgm = cfg.get("bgm")
    if not isinstance(bgm, dict):
        err("bgm_config", "project/timeline.config.json", "no \"bgm\" object")
    else:
        src = bgm.get("src")
        if not isinstance(src, str) or not src.endswith((".wav", ".mp3")):
            err("bgm_config", "project/timeline.config.json", f"bgm.src missing or not an audio path: {src!r}")
        for k in ("speech_volume", "idle_volume"):
            v = bgm.get(k)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 < v <= 1:
                err("bgm_config", "project/timeline.config.json", f"bgm.{k} must be a number in (0, 1]: {v!r}")
        if not str(bgm.get("license", "")).strip():
            err("bgm_config", "project/timeline.config.json", "bgm.license is empty")
        m = re.search(r"<audio\b[^>]*\bid=\"bgm\"[^>]*>", index)
        if not m:
            err("bgm_config", "project/index.html", "no <audio id=\"bgm\"> (config has bgm but the composition does not play it)")
        else:
            tag = m.group(0)
            s = re.search(r'\bsrc="([^"]*)"', tag); d = re.search(r'\bdata-duration="([\d.]+)"', tag)
            if not s or s.group(1) != src:
                err("bgm_config", "project/index.html", f"<audio id=\"bgm\"> src {s and s.group(1)!r} != config bgm.src {src!r}")
            if not d or abs(float(d.group(1)) - built["total_s"]) > 0.05:
                err("bgm_config", "project/index.html", f"<audio id=\"bgm\"> data-duration {d and d.group(1)} != timeline total {built['total_s']}")
        if a.stage == "box" and isinstance(src, str):
            f = P / src
            if not f.is_file() or f.stat().st_size == 0:
                err("bgm_file", f"project/{src}", "BGM file missing or empty")
            else:
                s = wav_seconds(f)
                if s is None: err("bgm_file", f"project/{src}", "could not read the BGM duration")
                elif s < built["total_s"] - 0.5: err("bgm_file", f"project/{src}", f"BGM is {s:.1f}s but the video is {built['total_s']:.1f}s")
    checks.append("bgm")

    # R-CRED credits scene shows every track in bgm_playlist.json, the START!! jingle and VOICEVOX (box stage requires the playlist)
    pl = V / "bgm_playlist.json"
    crd = P / "compositions" / "crd.html"
    if not pl.exists():
        if a.stage == "box": err("credits", "bgm_playlist.json", "missing (the credits cannot be checked)")
    elif not crd.exists():
        err("credits", "project/compositions/crd.html", "credits scene missing")
    else:
        text = squash(crd.read_text(encoding="utf-8"))
        want = ["VOICEVOX:ずんだもん"]
        for c in jload(pl).get("credits", []):
            m = re.match(r"BGM：(.+?)（OpenTracks）", c.get("credit", ""))
            want.append(squash(m.group(1)) if m else squash(f"{c.get('composer', '')}『{c.get('title', '')}』"))
        want.append(squash("Regu『START!!』"))  # the answer-part jingle is fixed by RULES.md
        for w in want:
            if w not in text: err("credits", "project/compositions/crd.html", f"credits scene does not show 「{w}」")
    checks.append("credits")

    # R-TL timeline: scene/line timing is internally consistent, matches index.html and audio_meta (and the wav files at box stage)
    bs = {s["id"]: s for s in built["scenes"]}
    cfg_ids = [s["id"] for s in cfg["scenes"]]
    if cfg_ids != [s["id"] for s in built["scenes"]]:
        err("timeline", "project/timeline.built.json", "scene ids differ from timeline.config.json (rebuild with tools/build.py)")
    prev_end = 0.0
    for s in built["scenes"]:
        if s["start"] < prev_end - 0.01: err("timeline", s["id"], f"scene starts at {s['start']} before the previous one ends ({prev_end})")
        prev_end = s["start"] + s["dur"]
    if abs(prev_end - built["total_s"]) > 0.05: err("timeline", "project/timeline.built.json", f"total_s {built['total_s']} != last scene end {prev_end:.3f}")
    voices = {v["id"]: v for v in meta.get("voices", [])}
    for sc in cfg["scenes"]:
        b = bs.get(sc["id"])
        if not b: continue
        for lid in sc.get("lines", []):
            ln = built["lines"].get(lid)
            if not ln: err("timeline", sc["id"], f"line {lid} not in timeline.built.json"); continue
            if ln["start"] < b["start"] - 0.01 or ln["start"] + ln["dur"] > b["start"] + b["dur"] + 0.01:
                err("timeline", sc["id"], f"line {lid} ({ln['start']}–{ln['start'] + ln['dur']:.3f}s) runs outside its scene ({b['start']}–{b['start'] + b['dur']:.3f}s)")
            v = voices.get(lid)
            if not v: err("timeline", lid, "no entry in audio_meta.json voices")
            elif abs(v["duration_s"] - ln["dur"]) > 0.01: err("timeline", lid, f"audio_meta duration {v['duration_s']} != built line duration {ln['dur']}")
            if lid not in cfg.get("captions", {}): err("narration", lid, "line has no caption in timeline.config.json")
    used = {l for sc in cfg["scenes"] for l in sc.get("lines", [])}
    for lid in sorted(set(voices) - used): err("timeline", lid, "voice in audio_meta.json but not used by any scene (stale)")
    for lid in sorted(set(cfg.get("captions", {})) - used): err("narration", lid, "caption in timeline.config.json but not used by any scene (stale)")
    ext = {s["id"]: s.get("extend_under") for s in cfg["scenes"]}  # build.py: a scene may extend underneath the following overlay scene
    for m in re.finditer(r"<div\b[^>]*\bdata-composition-src=[^>]*>", index):
        t = m.group(0); i = re.search(r'data-composition-id="([^"]*)"', t); st = re.search(r'data-start="([\d.]+)"', t); du = re.search(r'data-duration="([\d.]+)"', t)
        b = bs.get(i.group(1)) if i else None
        if not (b and st and du): continue
        u = bs.get(ext.get(b["id"]) or "")
        want = (u["start"] + u["dur"] - b["start"]) if u else b["dur"]
        if abs(float(st.group(1)) - b["start"]) > 0.01 or abs(float(du.group(1)) - want) > 0.01:
            err("timeline", b["id"], f"index.html start/duration {st.group(1)}/{du.group(1)} != timeline.built.json {b['start']}/{round(want, 3)}")
    if a.stage == "box":
        bad = 0
        for lid, v in voices.items():
            f = P / v.get("path", "")
            if not f.is_file(): err("voice_file", f"project/{v.get('path')}", "voice wav missing"); bad += 1; continue
            s = wav_seconds(f)
            if s is None or abs(s - v["duration_s"]) > 0.05:
                err("voice_file", f"project/{v['path']}", f"wav is {s and round(s, 3)}s but audio_meta.json says {v['duration_s']}s")
    checks.append("timeline")

    # R-NAR narration: script.md text == caption config == captions in index.html (what is read is what is shown)
    caps = cfg.get("captions", {})
    divs = [(m.group(1), squash(m.group(2))) for m in re.finditer(r'<div id="cap-([^"]+)"[^>]*data-track-kind="captions"[^>]*><span>(.*?)</span></div>', index)]
    for lid, text in caps.items():
        chunks = [s for i, s in divs if i == lid or re.fullmatch(re.escape(lid) + r"-\d+", i)]
        if not chunks: err("narration", lid, "caption not in index.html")
        elif "".join(chunks) != squash(text):
            err("narration", lid, f"index.html caption 「{''.join(chunks)[:30]}…」 != timeline.config.json caption 「{squash(text)[:30]}…」")
    sm = V / "script.md"
    if sm.exists():
        rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| ([a-z]+\d*[a-z0-9]*-\d+) \| [\d.]+ \| (.*?) \|", sm.read_text(encoding="utf-8"), re.M)}
        if not rows: err("narration", "script.md", "no narration table rows (| id | sec | text | ...) found")
        for lid, text in caps.items():
            if lid not in rows: err("narration", lid, "line is not in script.md")
            elif squash(rows[lid]) != squash(text): err("narration", lid, f"script.md 「{squash(rows[lid])[:30]}…」 != caption 「{squash(text)[:30]}…」")
        for lid in sorted(set(rows) - set(caps)): err("narration", lid, "line is in script.md but not in timeline.config.json captions")
    else:
        err("narration", "script.md", "missing")
    checks.append("narration")

    # R-CUE ryo/design.json の行ごとの図の指定（任意）。figure_cues: [{"lines": [行id…], "figure": "x.png", "camera": [x,y,w,h]|null, "highlight": [x,y,w,h]|null}]
    # Why: video04 は1つのズーム対象を全行で使い回し、別の対象を話している間も同じ場所へ寄った。target も古い画像の高さのまま画像外にはみ出していた。
    dp = V / "ryo" / "design.json"
    if dp.is_file():
        design = jload(dp)
        lines_of = {s.get("id"): s.get("lines", []) for s in cfg.get("scenes", [])}
        for sc in design.get("scenes", []) if isinstance(design, dict) else []:
            sid = sc.get("id")
            sw = sc.get("summary_switch_line")
            if sw is not None and sw not in lines_of.get(sid, []):
                err("figure_cue", f"ryo/design.json {sid}", f"summary_switch_line {sw!r} is not a line of this scene in timeline.config.json")
            seen_lines = {}
            for i, cue in enumerate(sc.get("figure_cues") or []):
                where = f"ryo/design.json {sid} figure_cues[{i}]"
                lines = cue.get("lines") if isinstance(cue, dict) else None
                if not lines:
                    err("figure_cue", where, "lines is empty"); continue
                for lid in lines:
                    if lid not in lines_of.get(sid, []): err("figure_cue", where, f"line {lid!r} is not a line of this scene in timeline.config.json")
                    if lid in seen_lines: err("figure_cue", where, f"line {lid!r} is also in figure_cues[{seen_lines[lid]}]")
                    seen_lines[lid] = i
                fig = P / "assets" / "diagrams" / str(cue.get("figure", ""))
                if not cue.get("figure") or not fig.is_file():
                    err("figure_cue", where, f"figure {cue.get('figure')!r} not found in project/assets/diagrams/"); continue
                size = png_size(fig)
                for k in ("camera", "highlight"):
                    r = cue.get(k)
                    if r is None: continue
                    if not rect4(r): err("figure_cue", where, f"{k} must be [x, y, w, h] with w, h > 0: {r!r}"); continue
                    if size and (r[0] < -2 or r[1] < -2 or r[0] + r[2] > size[0] + 2 or r[1] + r[3] > size[1] + 2):
                        err("figure_cue", where, f"{k} {r} runs past {cue['figure']} ({size[0]}x{size[1]}); re-measure it on the current PNG")
                c, h = cue.get("camera"), cue.get("highlight")
                if rect4(c) and rect4(h) and (h[0] < c[0] - 2 or h[1] < c[1] - 2 or h[0] + h[2] > c[0] + c[2] + 2 or h[1] + h[3] > c[1] + c[3] + 2):
                    err("figure_cue", where, f"highlight {h} is not inside camera {c}")
        checks.append("figure_cue")

    # R-REV Devin's review log: ryo/review.md has a row per scene (| id | OK or 直した | note |) and the script results
    if a.review:
        rv = V / "ryo" / "review.md"
        if not rv.is_file() or not rv.read_text(encoding="utf-8").strip():
            err("review", "ryo/review.md", "review log missing or empty")
        else:
            t = rv.read_text(encoding="utf-8")
            rows = {m.group(1): m.group(2) for m in re.finditer(r"^\|\s*([A-Za-z0-9_-]+)\s*\|\s*(OK|直した)\s*\|(.*)$", t, re.M)}
            miss = [i for i in cfg_ids if i not in rows]
            if miss: err("review", "ryo/review.md", f"{len(miss)} scene(s) without a row ( | id | OK または 直した | メモ | ): {', '.join(miss[:8])}{' …' if len(miss) > 8 else ''}")
            for key in ("content_check: exit 0", "overflow_check: exit 0", "layout_check: exit 0", "rule_check: exit 0", "hyperframes check: エラー 0 件"):
                if key not in t: err("review", "ryo/review.md", f"line 「{key}」 missing")
        checks.append("review")

        rt = V / "retrospective.md"
        if not rt.is_file() or not rt.read_text(encoding="utf-8").strip():
            err("retrospective", "retrospective.md", "retrospective missing or empty")
        else:
            t = rt.read_text(encoding="utf-8")
            for key in ("## 時間がかかった作業", "## 台本・設計へのフィードバック", "## ルール・手順へのフィードバック", "## 実装・レビューで詰まった点", "## box 側の気づき"):
                if key not in t: err("retrospective", "retrospective.md", f"heading 「{key}」 missing")
        checks.append("retrospective")

    for e in errors: print(e)
    print(f"content_check: {len(errors)} error(s) [{', '.join(checks)}] stage={a.stage}")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
