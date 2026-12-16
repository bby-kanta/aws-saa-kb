#!/usr/bin/env python3
"""Self-test for the ryo-shorts template and shorts_check.py, without VOICEVOX or a browser.
Builds a 3-cut demo short from assets/template with generated voice lines and tones (make_config -> build_audio_meta
-> build.py -> plan_sfx -> make_sfx_bed -> shorts_check), then breaks one thing at a time.
Usage: python3 .agents/skills/ryo-shorts/scripts/shorts_selftest.py     Exit: 0 = all as expected, 1 = a case failed.
Needs ffmpeg. Run from anywhere inside the repository.
"""
import array
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
TOOLS = REPO / "videos" / "tools"
CHECK = SKILL / "scripts" / "shorts_check.py"
SCRIPT = """# ショート台本 v1：デモ

- タイトル（承認済み）: **VPC の CIDR は重ねたら戻せない**
- 元動画: video04-vpc-network-basics（q01c）

## 2. カット一覧

| id | カット | 推定秒 | 見せたいこと | 効果音 |
|---|---|---:|---|---|
| hook | テーマ | 3 | テーマ | `hit` 頭 |
| c01 | 重なり | 6 | 重なる 2 つの VPC | `whoosh` 頭、`pop` @c01-01、`zoom` @c01-02、`buzz` @c01-02.end |
| end | まとめ | 4 | 要点 | `hit` 頭 |

## 3. ナレーション

### HOOK テーマ（推定 3秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| hook-01 | 2.0 | VPC の CIDR、重ねたら終わりです。 | ぶいぴーしー |

### C01 重なり（推定 6秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| c01-01 | 2.0 | 2つの VPC が、同じ範囲を使っています。 | ふたつ |
| c01-02 | 2.0 | これでは、ピアリングでつなげません。 | これでは |

### END まとめ（推定 4秒）

| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |
|---|---:|---|---|
| end-01 | 2.0 | CIDR は、最初に重ならないよう決めます。 | さいだーは |
"""
results = []


def tone(path, seconds, freq=220, amp=0.2):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes(array.array("h", (int(amp * 32767 * math.sin(2 * math.pi * freq * i / 44100)) for i in range(int(seconds * 44100)))).tobytes())


def run(*cmd, cwd=None):
    return subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True, cwd=cwd)


def make_short(root, mutate=None):
    d = root / "s99-demo"
    shutil.copytree(SKILL / "assets" / "template", d)
    (d / "script.md").write_text(SCRIPT, encoding="utf-8")
    steps = [run(d / "project/tools/make_config.py")]
    src, words = d / "project/assets/voice/src", d / "voice/words"
    src.mkdir(parents=True); words.mkdir(parents=True)
    for lid, _ in json.loads((d / "voice/all_lines.json").read_text()):
        tone(src / f"{lid}.wav", 2.0)
        (words / f"{lid}.json").write_text(json.dumps({"id": lid, "duration_s": 2.0, "words": [{"text": "コレデワ", "start": 0.12, "end": 0.8}]}))
    if mutate:
        mutate(d)
    kit = root / "kit"
    kit.mkdir(exist_ok=True)
    kinds = {}
    for k, kind in enumerate(("whoosh", "pop", "hit", "ding", "buzz", "zoom")):
        tone(kit / f"{kind}.wav", 0.2, 400 + 60 * k, 0.8)
        kinds[kind] = [{"path": f"{kind}.wav", "url": "https://example.invalid/"}]
    (kit / "kit.json").write_text(json.dumps({"peak_db": -6, "kinds": kinds}))
    steps += [run(TOOLS / "build_audio_meta.py", d), run(d / "project/tools/build.py"), run(TOOLS / "plan_sfx.py", d),
              run(TOOLS / "make_sfx_bed.py", d, "--kit", kit / "kit.json")]
    bad = [s for s in steps if s.returncode != 0]
    return d, (bad[0].stdout + bad[0].stderr if bad else "")


def case(name, expect, mutate=None, length="--length=5:60", after=None):
    with tempfile.TemporaryDirectory() as tmp:
        d, fail = make_short(Path(tmp), mutate)
        if fail:
            results.append(False)
            print(f"NG  {name}: pipeline failed: {fail[-300:]}")
            return
        if after:
            after(d)
        r = run(CHECK, d, *( [length] if length else [] ))
        rules = {l.split()[1] for l in r.stdout.splitlines() if l.startswith("ERROR ")}
        if expect is None:
            ok = r.returncode == 0 and not rules
        elif expect == "exit2":
            ok = r.returncode == 2
        else:
            ok = r.returncode == 1 and expect in rules
        results.append(ok)
        print(f"{'ok' if ok else 'NG'}  {name}: exit {r.returncode}, rules {sorted(rules) or '-'}")
        if not ok:
            print("    " + (r.stdout + r.stderr).strip().replace("\n", "\n    "))


def edit(rel, old, new):
    def f(d):
        p = d / rel
        s = p.read_text()
        assert old in s, (rel, old)
        p.write_text(s.replace(old, new))
    return f


def main():
    case("template demo passes (length range opened for the 10 s demo)", None)
    case("10 s demo fails the real length range", "length", length=None)
    case("a sound effect without a motion", "sfx_sync", edit("project/scenes-src/c01.html", '    pop("#c01-a", {{c01-01}});                    // pop @c01-01\n', ""))
    case("a motion time that is not a number", "motion_time", edit("project/scenes-src/c01.html", 'pop("#c01-b", {{c01-01}} + 0.4);', 'pop("#c01-b", later);'))
    case("text under 40px", "font_size", edit("project/scenes-src/end.html", "font-size:64px", "font-size:30px"))
    case("theme voice starts late", "hook", edit("project/timeline.config.json", '"lead": 0.1', '"lead": 0.5'))
    case("picture still for over 3 s", "still", edit("project/timeline.config.json", '"tail": 1.5', '"tail": 4.5'))
    case("sound-effect track missing", "exit2", after=lambda d: (d / "project/assets/sfx/bed.wav").unlink())
    print(f"shorts_selftest: {sum(results)}/{len(results)} as expected")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
