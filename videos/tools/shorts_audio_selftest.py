#!/usr/bin/env python3
"""Self-test for the shorts audio tools: per-line voices in synth_voice.py, plan_sfx.py, make_sfx_bed.py and
the sfx steps of run_audio_pipeline.py. Uses a fake VOICEVOX engine and generated tones; needs ffmpeg.
Usage: python3 videos/tools/shorts_audio_selftest.py     Exit: 0 = all as expected, 1 = a case failed.
"""
import array
import http.server
import io
import json
import math
import pathlib
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import wave

TOOLS = pathlib.Path(__file__).resolve().parent
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'ok' if ok else 'NG'}  {name}" + (f": {detail}" if detail and not ok else ""))


def tone_wav(seconds, rate=44100, freq=440.0, amp=0.3):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        n = int(seconds * rate)
        w.writeframes(array.array("h", (int(amp * 32767 * math.sin(2 * math.pi * freq * i / rate)) for i in range(n))).tobytes())
    return buf.getvalue()


class FakeEngine(http.server.BaseHTTPRequestHandler):
    calls = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path != "/speakers":
            self.send_response(404)
            self.end_headers()
            return
        out = json.dumps([{"name": "四国めたん", "styles": [{"name": "ノーマル", "id": 2}]},
                          {"name": "ずんだもん", "styles": [{"name": "ノーマル", "id": 3}, {"name": "ささやき", "id": 22}]}],
                         ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(url.query))
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if url.path == "/audio_query":
            mora = lambda t: {"text": t, "consonant_length": 0.05, "vowel_length": 0.1}
            doc = {"accent_phrases": [{"moras": [mora("デ"), mora("キ")], "accent": 1, "pause_mora": None},
                                      {"moras": [mora("マ"), mora("セ"), mora("ン")], "accent": 1, "pause_mora": None}],
                   "kana": "デキ/マセン"}
            out = json.dumps(doc).encode()
        elif url.path == "/synthesis":
            query = json.loads(body)
            FakeEngine.calls.append((q.get("speaker"), query.get("speedScale")))
            out = tone_wav(1.0, query.get("outputSamplingRate", 44100))
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


def run(*cmd):
    return subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True)


def read_wav(path):
    with wave.open(str(path)) as w:
        ch, rate, n = w.getnchannels(), w.getframerate(), w.getnframes()
        data = array.array("h", w.readframes(n))
    return [abs(data[i]) for i in range(0, len(data), ch)], rate


def onset_after(samples, rate, t, thresh=1000):
    for i in range(int(t * rate), len(samples)):
        if samples[i] > thresh:
            return i / rate
    return None


def main():
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp, "s01-test")
        (d / "voice").mkdir(parents=True)
        (d / "voice/all_lines.json").write_text(json.dumps([["hook-01", "テーマ"], ["c01-01", "説明"], ["c01-02", "続き"]], ensure_ascii=False))

        # 1. synth_voice: hook-* lines in ささやき at 1.0x, the rest in the default voice
        srv = http.server.HTTPServer(("127.0.0.1", 0), FakeEngine)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        (d / "voice/synth_settings.json").write_text(json.dumps({
            "engine_url": f"http://127.0.0.1:{srv.server_port}", "voice_overrides": [{"prefix": "hook-", "character": "ずんだもん", "style": "ささやき", "speed_scale": 1.0}]}, ensure_ascii=False))
        r = run(TOOLS / "synth_voice.py", d)
        settings_path = d / "voice/synth_settings.json"
        good_settings = settings_path.read_text()
        settings_path.write_text(good_settings.replace("ささやき", "ないしょ"))
        r_bad = run(TOOLS / "synth_voice.py", d, "--dry-run")
        r_bad2 = run(TOOLS / "synth_voice.py", d, "c01-01")
        settings_path.write_text(good_settings)
        srv.shutdown()
        check("synth_voice runs", r.returncode == 0, r.stderr[-400:])
        check("an unknown style stops before synthesizing", r_bad2.returncode != 0 and "ないしょ" in r_bad2.stderr and "ささやき=22" in r_bad2.stderr, r_bad2.stderr[-300:])
        check("dry run does not need the engine's /speakers", r_bad.returncode == 0, r_bad.stderr[-300:])
        check("hook line resolves to ささやき (22) at 1.0x, others speaker 3 at 1.32x",
              FakeEngine.calls == [("22", 1.0), ("3", 1.32), ("3", 1.32)], str(FakeEngine.calls))
        man = json.loads((d / "voice/synth_manifest.json").read_text()) if r.returncode == 0 else {"lines": []}
        check("manifest records the voice of each line",
              [(l["id"], l["speaker"], l["speed_scale"]) for l in man["lines"]] == [("hook-01", 22, 1.0), ("c01-01", 3, 1.32), ("c01-02", 3, 1.32)])
        words = json.loads((d / "voice/words/hook-01.json").read_text()) if r.returncode == 0 else {"words": [{}, {}]}
        check("word timings use the line's own speed", abs(words["words"][1]["start"] - (0.12 + 0.3) / 1.0) < 0.002, str(words["words"]))

        # 2. plan_sfx
        (d / "project").mkdir(exist_ok=True)
        (d / "project/timeline.built.json").write_text(json.dumps({
            "total_s": 12.0, "chapters": [],
            "scenes": [{"id": "hook", "start": 0.0, "dur": 3.0}, {"id": "c01", "start": 3.0, "dur": 6.0}, {"id": "end", "start": 9.0, "dur": 3.0}],
            "lines": {"hook-01": {"start": 0.3, "dur": 1.0}, "c01-01": {"start": 3.5, "dur": 1.0}, "c01-02": {"start": 5.0, "dur": 1.0}}}))
        for name in ("c01-01", "c01-02"):
            (d / f"voice/words/{name}.json").write_text((d / "voice/words/hook-01.json").read_text())
        script = """# ショート台本 v1：テスト

## 2. カット一覧

| id | カット | 推定秒 | 見せたいこと | 効果音 |
|---|---|---:|---|---|
| hook | テーマ | 3 | テーマ | `hit` 頭 |
| c01 | 説明 | 6 | 図 | `whoosh` 頭、`pop` @c01-01、`buzz` @c01-02「マセン」、`ding` @c01-02.end+0.2 |
| end | まとめ | 3 | 要点 | `hit` 頭、`pop` 尾-0.5 |

## 3. ナレーション
"""
        (d / "script.md").write_text(script, encoding="utf-8")
        r = run(TOOLS / "plan_sfx.py", d)
        check("plan_sfx runs", r.returncode == 0, r.stdout + r.stderr)
        plan = json.loads((d / "sfx_plan.json").read_text()) if r.returncode == 0 else {"placements": []}
        got = [(p["t"], p["kind"]) for p in plan["placements"]]
        mword = 5.0 + 0.12 + 0.3  # c01-02's words are copied from hook-01 (1.0x)
        want = [(0.0, "hit"), (3.0, "whoosh"), (3.5, "pop"), (round(mword, 3), "buzz"), (6.2, "ding"), (9.0, "hit"), (11.5, "pop")]
        check("plan_sfx times (頭 / @line / 「カナ」 / .end+0.2 / 尾-0.5)", got == want, f"got {got}")

        (d / "sfx_extra.json").write_text(json.dumps({"c01": "`ding` @c01-01+0.5, `zoom` 頭+1"}), encoding="utf-8")
        r = run(TOOLS / "plan_sfx.py", d, "--out", "extra.json")
        ex = json.loads((d / "extra.json").read_text()) if r.returncode == 0 else {"placements": []}
        check("plan_sfx adds the cues in sfx_extra.json", (4.0, "ding") in [(p["t"], p["kind"]) for p in ex["placements"]]
              and (4.0, "zoom") in [(p["t"], p["kind"]) for p in ex["placements"]] and len(ex["placements"]) == len(want) + 2, r.stdout)
        (d / "sfx_extra.json").write_text(json.dumps({"c09": "`pop` 頭"}), encoding="utf-8")
        r = run(TOOLS / "plan_sfx.py", d, "--out", "bad.json")
        check("plan_sfx reports a bad sfx_extra.json entry with its key", r.returncode == 1 and "sfx_extra.json:c09" in r.stdout, r.stdout)
        (d / "sfx_extra.json").unlink()
        for bad, label in (("`boom` 頭", "unknown kind"), ("`pop` @c09-01", "unknown line"), ("`pop` @c01-01「ナイ」", "word not in the line"),
                           ("`pop` 尾+20", "outside the video"), ("pop at start", "unreadable cue")):
            (d / "script.md").write_text(script.replace("`hit` 頭 |\n| c01", f"{bad} |\n| c01", 1), encoding="utf-8")
            (d / "bad.json").unlink(missing_ok=True)
            r = run(TOOLS / "plan_sfx.py", d, "--out", "bad.json")
            check(f"plan_sfx rejects {label}", r.returncode == 1 and not (d / "bad.json").exists() and "ERROR" in r.stdout, r.stdout)
        (d / "script.md").write_text(script, encoding="utf-8")

        # 3. make_sfx_bed
        kit_dir = pathlib.Path(tmp, "kit")
        kit_dir.mkdir()
        kinds = {}
        for k, kind in enumerate(("whoosh", "pop", "hit", "ding", "buzz", "zoom")):
            entries = []
            for v in range(2 if kind == "pop" else 1):
                f = kit_dir / f"{kind}{v}.wav"
                f.write_bytes(tone_wav(0.15, freq=300 + 100 * k + 50 * v, amp=0.9))
                entries.append({"path": f.name, "url": "https://example.invalid/test", "gain_db": -3 if kind == "buzz" else 0})
            kinds[kind] = entries
        (kit_dir / "sfx_kit.json").write_text(json.dumps({"peak_db": -6.0, "kinds": kinds}))
        r = run(TOOLS / "make_sfx_bed.py", d, "--kit", kit_dir / "sfx_kit.json")
        check("make_sfx_bed runs", r.returncode == 0, r.stdout + r.stderr)
        bed = d / "project/assets/sfx/bed.wav"
        if bed.exists():
            samples, rate = read_wav(bed)
            check("bed is as long as the video", abs(len(samples) / rate - 12.0) < 0.01, f"{len(samples) / rate:.3f}s")
            onsets = [onset_after(samples, rate, t - 0.005) for t, _ in want]
            check("each sound effect starts at its planned time", all(o is not None and abs(o - t) < 0.01 for o, (t, _) in zip(onsets, want)),
                  f"{list(zip([t for t, _ in want], onsets))}")
            peak = max(samples[int(0 * rate):int(0.15 * rate)]) / 32767
            check("peak is scaled to the kit's peak_db (-6 dB)", abs(20 * math.log10(peak) + 6.0) < 0.5, f"{20 * math.log10(peak):.2f} dB")
        else:
            check("bed written", False)
        # head trim: a tone with 0.2 s of silence first, trimmed by 0.2 s, still starts on its cue
        with wave.open(str(kit_dir / "late.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
            w.writeframes(b"\0\0" * 8820 + wave.open(io.BytesIO(tone_wav(0.6, amp=0.9))).readframes(10 ** 6))
        kit2 = json.loads((kit_dir / "sfx_kit.json").read_text())
        kit2["kinds"]["hit"] = [{"path": "late.wav", "url": "https://example.invalid/test", "trim_start_s": 0.2, "max_s": 0.3}]
        (kit_dir / "kit2.json").write_text(json.dumps(kit2))
        r = run(TOOLS / "make_sfx_bed.py", d, "--kit", kit_dir / "kit2.json", "--out", "trim.wav")
        if r.returncode == 0:
            samples, rate = read_wav(d / "trim.wav")
            o = onset_after(samples, rate, 9.0 - 0.005)
            tail = max(samples[int(9.32 * rate):int(9.45 * rate)])
            check("trim_start_s puts the sound on its cue, max_s cuts the tail", o is not None and abs(o - 9.0) < 0.01 and tail < 200, f"onset {o}, tail {tail}")
        else:
            check("make_sfx_bed with trim and max", False, r.stderr)
        (kit_dir / "zoom0.wav").unlink()
        r = run(TOOLS / "make_sfx_bed.py", d, "--kit", kit_dir / "sfx_kit.json", "--out", "x.wav")
        check("make_sfx_bed stops when a kit file is missing", r.returncode == 1 and "zoom0.wav" in r.stderr, r.stderr)

        # 4. run_audio_pipeline wires the sfx steps
        (d / "audio_pipeline.json").write_text(json.dumps({"sfx": {"enabled": True, "kit": str(kit_dir / "sfx_kit.json"), "audio_root": str(kit_dir)}}))
        r = run(TOOLS / "run_audio_pipeline.py", d, "--only", "sfx", "--dry-run")
        check("run_audio_pipeline --only sfx runs plan-sfx then make-sfx-bed",
              r.returncode == 0 and r.stdout.find("[plan-sfx]") < r.stdout.find("[make-sfx-bed]") and "[plan-sfx]" in r.stdout, r.stdout + r.stderr)

    print(f"shorts_audio_selftest: {sum(results)}/{len(results)} as expected")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
