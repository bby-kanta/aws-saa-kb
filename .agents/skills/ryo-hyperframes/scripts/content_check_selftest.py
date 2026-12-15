#!/usr/bin/env python3
"""content_check.py の動作確認: 本物の動画フォルダを一時フォルダにコピー（assets は symlink）し、1つずつ壊して、期待したルールで落ちることを確かめる。
Usage: python3 content_check_selftest.py videoNN     （例 video04。project/assets がある動画なら --stage box も試す）
Exit 0 = すべて期待どおり、1 = 期待と違うものがある。元の動画フォルダは書き換えない。"""
import json, os, re, shutil, subprocess, sys, tempfile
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
has_assets = (src / "project" / "assets" / "bgm").exists()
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
    (d / "ryo" / "review.md").write_text("# review\n\n| シーン | 結果 | メモ |\n|---|---|---|\n" + rows + "\n\ncontent_check: exit 0\noverflow_check: exit 0\nlayout_check: exit 0\nrule_check: exit 0\nhyperframes check: エラー 0 件\n", encoding="utf-8")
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
if has_assets:
    cases.append(("box stage, untouched", lambda d: None, ["--stage", "box"], set(), 0))
    cases.append(("box stage, BGM bed deleted", lambda d: os.unlink(d / "project" / "assets" / "bgm" / "bed.wav"), ["--stage", "box"], {"bgm_file"}, 1))
    cases.append(("box stage, a voice wav deleted", lambda d: os.unlink(d / "project" / "assets" / "voice" / (lid + ".wav")), ["--stage", "box"], {"voice_file"}, 1))
    cases.append(("box stage, playlist missing", lambda d: os.unlink(d / "bgm_playlist.json"), ["--stage", "box"], {"credits"}, 1))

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
