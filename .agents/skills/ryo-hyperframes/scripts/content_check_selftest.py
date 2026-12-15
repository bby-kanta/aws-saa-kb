#!/usr/bin/env python3
"""content_check.py の動作確認: 本物の動画フォルダを一時フォルダにコピー（assets は symlink）し、1つずつ壊して、期待したルールで落ちることを確かめる。
Usage: python3 content_check_selftest.py videoNN     （例 video04。bgm_playlist.json・sting_plan.json・voice/synth.py がある動画なら、
       一時フォルダに box の作業フォルダ（共有 BGM・音声 wav・参照ファイル）を作って --stage pre-render / pre-upload も試す）
Exit 0 = すべて期待どおり、1 = 期待と違うものがある。元の動画フォルダは書き換えない。"""
import json, os, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
CC = HERE / "content_check.py"
src = Path(sys.argv[1]).resolve()

def copy(dst):
    def ign(d, names):
        return ["assets"] if Path(d).name == "project" else [n for n in names if n in ("renders", "snap-review", "snap-seams", "frames-final", "stt", "thumbnail-src")]
    shutil.copytree(src, dst, ignore=ign)
    if (src / "project" / "assets").exists():
        shutil.copytree(src / "project" / "assets", dst / "project" / "assets", copy_function=lambda s, d: os.symlink(os.path.realpath(s), d))

def run(d, *args):
    r = subprocess.run([sys.executable, str(CC), str(d), *args], capture_output=True, text=True)
    return r.returncode, [l.split()[1] for l in r.stdout.splitlines() if l.startswith("ERROR ")], r.stdout

def edit(d, rel, fn):
    p = d / rel; p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")

def jedit(d, rel, fn):
    p = d / rel; j = json.loads(p.read_text(encoding="utf-8")); fn(j); p.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")

cfg = json.loads((src / "project" / "timeline.config.json").read_text(encoding="utf-8"))
sid = cfg["scenes"][1]["id"]; lid = cfg["scenes"][1]["lines"][0]
cases = []   # (name, mutate(d), args, expected rule set (subset must appear), must_exit)
cases.append(("untouched", lambda d: None, [], set(), 0))
cases.append(("credits placeholder (video04's real wording)", lambda d: edit(d, "project/compositions/crd.html", lambda t: t.replace("</template>", "<div>BGM: （曲名・作曲者名は box が確定後に差し替え）</div></template>")), [], {"placeholder"}, 1))
cases.append(("TODO in a scene", lambda d: edit(d, f"project/compositions/{sid}.html", lambda t: t.replace("<div", "<div data-x='TODO'>TODO 文言", 1)), [], {"placeholder"}, 1))
cases.append(("set number in a scene", lambda d: edit(d, f"project/compositions/{sid}.html", lambda t: t.replace("</template>", "<div>セット27</div></template>")), [], {"set_number"}, 1))

def thumbnail_set_number(d):
    (d / "thumbnail-src").mkdir(exist_ok=True)
    (d / "thumbnail-src" / "thumb.html").write_text("<html><body>セット27</body></html>", encoding="utf-8")
cases.append(("set number in thumbnail HTML", thumbnail_set_number, [], {"set_number"}, 1))
cases.append(("BGM config removed", lambda d: jedit(d, "project/timeline.config.json", lambda j: j.pop("bgm")), [], {"bgm_config"}, 1))
cases.append(("BGM volume out of range", lambda d: jedit(d, "project/timeline.config.json", lambda j: j["bgm"].update(speech_volume=0)), [], {"bgm_config"}, 1))
cases.append(("<audio id=bgm> removed from index.html", lambda d: edit(d, "project/index.html", lambda t: re.sub(r'<audio id="bgm"[^>]*>(</audio>)?', "", t)), [], {"bgm_config"}, 1))
cases.append(("credits lose a track", lambda d: edit(d, "project/compositions/crd.html", lambda t: t.replace("ハヤシユウ", "", 1)), [], {"credits"}, 1) if (src / "bgm_playlist.json").exists() else None)
cases.append(("caption differs from script.md", lambda d: jedit(d, "project/timeline.config.json", lambda j: j["captions"].__setitem__(lid, j["captions"][lid] + "追加")), [], {"narration"}, 1))
cases.append(("stale 依頼予定 in script.md", lambda d: edit(d, "script.md", lambda t: t + "\n- 構成図はdraw.ioに依頼予定\n"), [], {"stale_script"}, 1))
cases.append(("audio_meta duration changed", lambda d: jedit(d, "project/audio_meta.json", lambda j: j["voices"][0].update(duration_s=j["voices"][0]["duration_s"] + 1)), [], {"timeline"}, 1))
cases.append(("scene start in index.html shifted", lambda d: edit(d, "project/index.html", lambda t: re.sub(r'(data-composition-id="%s"[^>]*?data-start=")([\d.]+)' % sid, lambda m: m.group(1) + str(float(m.group(2)) + 1), t, count=1) if re.search(r'data-composition-id="%s"[^>]*?data-start="' % sid, t) else re.sub(r'(data-start=")([\d.]+)("[^>]*data-composition-id="%s")' % sid, lambda m: m.group(1) + str(float(m.group(2)) + 1) + m.group(3), t, count=1)), [], {"timeline"}, 1))
cases.append(("review log missing", lambda d: (d / "ryo" / "review.md").unlink(missing_ok=True), ["--review"], {"review"}, 1))  # 元の動画に review.md があっても消して確かめる
def good_review(d):
    (d / "ryo").mkdir(exist_ok=True)
    rows = "\n".join(f"| {s['id']} | OK | 見た |" for s in cfg["scenes"])
    (d / "ryo" / "review.md").write_text("# review\n\n| シーン | 結果 | メモ |\n|---|---|---|\n" + rows + "\n\ncontent_check: exit 0\noverflow_check: exit 0\nlayout_check: exit 0\nhyperframes check: エラー 0 件\n", encoding="utf-8")
    (d / "retrospective.md").write_text("# 振り返り\n\n## 時間がかかった作業\n- なし\n\n## 台本・設計へのフィードバック\n- なし\n\n## ルール・手順へのフィードバック\n- なし\n\n## 実装・レビューで詰まった点\n- なし\n\n## box 側の気づき（音声・BGM・レンダー・公開）\n- 未実施\n", encoding="utf-8")
cases.append(("review log complete", good_review, ["--review"], set(), 0))
def no_retrospective(d):
    good_review(d); os.unlink(d / "retrospective.md")
cases.append(("retrospective missing", no_retrospective, ["--review"], {"retrospective"}, 1))
def retrospective_missing_heading(d):
    good_review(d); edit(d, "retrospective.md", lambda t: t.replace("## 台本・設計へのフィードバック\n", ""))
cases.append(("retrospective lacks a heading", retrospective_missing_heading, ["--review"], {"retrospective"}, 1))
def short_review(d):
    good_review(d); edit(d, "ryo/review.md", lambda t: t.replace(f"| {sid} | OK | 見た |\n", ""))
cases.append(("review log lacks a scene", short_review, ["--review"], {"review"}, 1))
def no_summary(d):
    good_review(d); edit(d, "ryo/review.md", lambda t: t.replace("overflow_check: exit 0\n", ""))
cases.append(("review log lacks a script result", no_summary, ["--review"], {"review"}, 1))
def wav(p, seconds, rate=1000):
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.is_symlink(): p.unlink()
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(1); w.setframerate(rate); w.writeframes(b"\x80" * round(seconds * rate))

def box_workspace(d):
    """d の親を box の作業フォルダに見立てる: 共有 BGM、index.html が参照するファイル、正しい長さの音声・BGM wav。概要欄の章は timeline に合わせる。"""
    root, P = d.parent, d / "project"
    for rel in ("bgm/opentracks/9386/track2.mp3", "bgm/sfx/opentracks/2355/track1.mp3"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True); (root / rel).write_bytes(b"\0")
    built = json.loads((P / "timeline.built.json").read_text(encoding="utf-8"))
    meta = json.loads((P / "audio_meta.json").read_text(encoding="utf-8"))
    for v in meta["voices"]: wav(P / v["path"], v["duration_s"])
    wav(P / cfg["bgm"]["src"], built["total_s"])
    t = (P / "index.html").read_text(encoding="utf-8")
    for r in set(re.findall(r'(?:src|href)=["\']([^"\']+)["\']', t)) | set(re.findall(r'url\(["\']?([^"\')]+)', t)):
        f = P / r.split("?")[0].split("#")[0]
        if r.startswith(("http", "data:")) or f.exists(): continue
        f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b"\0")
    if not (d / "thumbnail.png").is_file():  # 古い動画にはサムネイルが無い。PNG の先頭（IHDR の幅・高さ）だけ作る
        (d / "thumbnail.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (1280).to_bytes(4, "big") + (720).to_bytes(4, "big"))
    if not (d / "thumbnail.json").is_file(): (d / "thumbnail.json").write_text("{}", encoding="utf-8")
    desc = d / "youtube_description.txt"
    if desc.is_file():
        want = iter(f'{c["mmss"]} {c["title"]}' for c in built["chapters"])
        desc.write_text("\n".join(next(want, l) if re.match(r"\d+:\d\d ", l) else l for l in desc.read_text(encoding="utf-8").splitlines()) + "\n", encoding="utf-8")

def box(mut=None):
    def m(d):
        box_workspace(d)
        if mut: mut(d)
    return m

def older_video_with_leftovers(d):
    o = d.parent / "video01-old"
    (o / "project" / "assets" / "diagrams").mkdir(parents=True)
    (o / "project" / "assets" / "diagrams" / "x.png").write_bytes(b"\0")
    for n in ("script.md", "build-notes.md", "youtube_description.txt"): (o / n).write_text("x", encoding="utf-8")

def full_render(d):
    (d / "renders").mkdir(exist_ok=True); (d / "renders" / "full.mp4").write_bytes(b"\0")

if all((src / n).is_file() for n in ("bgm_playlist.json", "sting_plan.json", "voice/synth.py")):
    PR, PU = ["--stage", "pre-render"], ["--stage", "pre-upload"]
    cases.append(("pre-render, untouched", box(), PR, set(), 0))
    cases.append(("pre-upload, untouched", box(), PU, set(), 0))
    cases.append(("old stage name box = pre-render", box(), ["--stage", "box"], set(), 0))
    cases.append(("pre-render, BGM bed deleted", box(lambda d: os.unlink(d / "project" / cfg["bgm"]["src"])), PR, {"bgm_file"}, 1))
    cases.append(("pre-render, a voice wav deleted", box(lambda d: os.unlink(d / "project" / "assets" / "voice" / (lid + ".wav"))), PR, {"voice_file"}, 1))
    cases.append(("pre-render, playlist missing", box(lambda d: os.unlink(d / "bgm_playlist.json")), PR, {"credits"}, 1))
    cases.append(("pre-render, a full render already exists", box(full_render), PR, {"render_count"}, 1))
    cases.append(("pre-render, re-render approved", box(lambda d: (full_render(d), (d / "rerender_ok.txt").write_text("2026-12-15 字幕の誤字\n", encoding="utf-8"))), PR, set(), 0))
    cases.append(("pre-render, sample left in bgm/samples", box(lambda d: ((d.parent / "bgm" / "samples").mkdir(), (d.parent / "bgm" / "samples" / "a.mp3").write_bytes(b"\0"))), PR, {"shared_files"}, 1))
    cases.append(("pre-render, START!! jingle missing", box(lambda d: os.unlink(d.parent / "bgm" / "sfx" / "opentracks" / "2355" / "track1.mp3")), PR, {"shared_files"}, 1))
    cases.append(("pre-render, older video keeps assets", box(older_video_with_leftovers), PR, {"leftovers"}, 1))
    cases.append(("pre-render, set number in script.md", box(lambda d: edit(d, "script.md", lambda t: t + "\nセット27\n")), PR, {"set_number"}, 1))
    cases.append(("pre-render, voice speed changed", box(lambda d: edit(d, "voice/synth.py", lambda t: re.sub(r"SPEED\s*=\s*[\d.]+", "SPEED = 1.0", t))), PR, {"voice_settings"}, 1))
    cases.append(("pre-render, a START!! placement dropped", box(lambda d: jedit(d, "sting_plan.json", lambda j: j["placements"].pop())), PR, {"sting"}, 1))
    cases.append(("pre-render, まとめ chapter renamed", box(lambda d: jedit(d, "project/timeline.built.json", lambda j: j["chapters"][-1].update(title="おわり"))), PR, {"structure"}, 1))
    cases.append(("pre-upload, description chapter shifted", box(lambda d: edit(d, "youtube_description.txt", lambda t: t.replace("0:00 ", "0:01 ", 1))), PU, {"structure"}, 1))
    cases.append(("pre-upload, description loses a BGM credit", box(lambda d: edit(d, "youtube_description.txt", lambda t: t.replace(json.loads((d / "bgm_playlist.json").read_text(encoding="utf-8"))["items"][0]["credit"], ""))), PU, {"description_credits"}, 1))
    cases.append(("pre-upload, thumbnail missing", box(lambda d: os.unlink(d / "thumbnail.png")), PU, {"thumbnail"}, 1))
    cases.append(("pre-upload, description missing", box(lambda d: os.unlink(d / "youtube_description.txt")), PU, {"structure", "shared_files"}, 1))

# ryo/design.json の行ごとの図の指定（R-CUE）
diag_dir = src / "project" / "assets" / "diagrams"
diagrams = sorted(diag_dir.glob("*.png")) if diag_dir.is_dir() else []
cue_scene = next((sc for sc in cfg["scenes"] if sc.get("lines")), None)
if diagrams and cue_scene and (src / "ryo" / "design.json").is_file():
    def with_cue(**cue):
        def mut(d):
            p = d / "ryo" / "design.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            base = {"lines": cue_scene["lines"][:1], "figure": diagrams[0].name, "camera": [0, 0, 100, 100], "highlight": [10, 10, 50, 50]}
            base.update(cue)
            for sc in data["scenes"]:
                if sc.get("id") == cue_scene["id"]: sc["figure_cues"] = [base]
            p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return mut
    cases.append(("figure cue, valid", with_cue(), [], set(), 0))
    cases.append(("figure cue, unknown line", with_cue(lines=["no-such-line"]), [], {"figure_cue"}, 1))
    cases.append(("figure cue, missing figure", with_cue(figure="no-such.png"), [], {"figure_cue"}, 1))
    cases.append(("figure cue, camera past the image", with_cue(camera=[0, 0, 100000, 100]), [], {"figure_cue"}, 1))
    cases.append(("figure cue, highlight outside camera", with_cue(highlight=[500, 500, 50, 50]), [], {"figure_cue"}, 1))

bad = 0
for c in filter(None, cases):
    name, mut, args, want, code = c
    with tempfile.TemporaryDirectory(prefix="cc-selftest-") as td:
        d = Path(td) / src.name; copy(d); mut(d)
        rc, rules, out = run(d, *args)
    ok = rc == code and want <= set(rules)
    bad += not ok
    print(("OK  " if ok else "NG  ") + f"{name}: exit {rc} (want {code}), rules {sorted(set(rules))}" + ("" if ok else "\n" + out[-600:]))
print(f"selftest: {'all as expected' if not bad else str(bad) + ' unexpected'}")
sys.exit(1 if bad else 0)
