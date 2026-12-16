#!/usr/bin/env python3
"""Make the voice lines and timeline.config.json of a short from its script.md (references/short-format.md).

Writes:
  ../voice/all_lines.json        [[line_id, VOICEVOX text], ...] for synth_voice.py
  ../voice/synth_settings.json   only if missing: ずんだもん 1.32x, hook-* lines in ささやき 1.32x
  timeline.config.json           cuts, their lines and captions. The top-level "gap" and per-cut "lead", "tail",
                                 "gaps" and "extra" already in the file are kept, so timing tweaks survive a re-run.
Usage: python3 tools/make_config.py      (run from anywhere; paths are relative to this project)
"""
import json
import pathlib
import re
import sys

P = pathlib.Path(__file__).resolve().parent.parent
SHORT = P.parent
ROW = re.compile(r"^\|\s*([a-z0-9]+-\d+)\s*\|\s*[\d.]+\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")
HEAD = re.compile(r"^###\s+(\S+)\s+(.+?)（推定")
DEFAULT_TIMING = {"hook": {"lead": 0.1, "tail": 0.25}, "end": {"lead": 0.15, "tail": 1.5}, "*": {"lead": 0.15, "tail": 0.25}}
SYNTH = {
    "speaker": 3, "speed_scale": 1.32, "pre_phoneme_length": 0.12, "post_phoneme_length": 0.18,
    "sample_rate": 44100, "target_lufs": -10.0, "accent_merges": [],
    "voice_overrides": [{"prefix": "hook-", "character": "ずんだもん", "style": "ささやき", "speed_scale": 1.32}],
}


def main():
    text = (SHORT / "script.md").read_text(encoding="utf-8")
    title = re.search(r"^- タイトル（承認済み）:\s*\*\*(.+?)\*\*", text, re.M)
    lines = text.splitlines()
    s3 = next(i for i, l in enumerate(lines) if l.startswith("## 3. ナレーション"))
    cuts, captions, voice = [], {}, []
    for l in lines[s3 + 1:]:
        if l.startswith("## "):
            break
        h = HEAD.match(l)
        if h:
            cuts.append({"id": h.group(1).lower(), "name": h.group(2).strip(), "lines": []})
            continue
        m = ROW.match(l)
        if m and cuts and m.group(1) != "id":
            cuts[-1]["lines"].append(m.group(1))
            captions[m.group(1)] = m.group(2)
            voice.append([m.group(1), m.group(3)])
    if not cuts:
        sys.exit("make_config: no cuts in script.md §3")

    cfg_path = P / "timeline.config.json"
    old_cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    old = {s["id"]: s for s in old_cfg.get("scenes", [])}
    scenes = []
    for c in cuts:
        sc = {"id": c["id"], "src": f"scenes-src/{c['id']}.html", "lines": c["lines"]}
        sc.update(DEFAULT_TIMING.get(c["id"], DEFAULT_TIMING["*"]))
        sc.update({k: v for k, v in old.get(c["id"], {}).items() if k in ("lead", "tail", "gaps", "extra")})
        scenes.append(sc)
    cfg = {"_note": "tools/make_config.py が script.md から作る。lead / tail / gaps / extra だけ手で直してよい",
           "fps": 30, "gap": old_cfg.get("gap", 0.2), "width": 1080, "height": 1920,
           "title": title.group(1) if title else "", "scenes": scenes, "captions": captions}
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    vdir = SHORT / "voice"
    vdir.mkdir(exist_ok=True)
    (vdir / "all_lines.json").write_text(json.dumps(voice, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not (vdir / "synth_settings.json").exists():
        (vdir / "synth_settings.json").write_text(json.dumps(SYNTH, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    missing = [c["id"] for c in cuts if not (P / "scenes-src" / f"{c['id']}.html").exists()]
    print(f"make_config: {len(cuts)} cuts, {len(voice)} lines" + (f"; scenes-src still missing: {' '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
