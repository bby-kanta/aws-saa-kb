#!/usr/bin/env python3
"""Render the sound-effect track of a short (one WAV as long as the video) from sfx_plan.json and the sfx kit.

The kit maps each kind (whoosh pop hit ding buzz zoom) to one or more files. Files of a kind are used in turn,
so repeated cues do not sound identical. Each file is scaled so its peak sits at kit "peak_db" + the file's
"gain_db" (sound effects are short, so peak is steadier than LUFS). The files themselves are not in the repo.
Optional per file: "trim_start_s" cuts silence or a slow attack at the head so the sound starts on its cue,
"max_s" cuts a long tail (with a short fade-out).

Kit (e.g. videos/shorts/sfx_kit.json):
  {"peak_db": -6.0,
   "kinds": {"whoosh": [{"path": "<under --audio-root>", "url": "<where it was downloaded>",
                         "gain_db": 0, "trim_start_s": 0.03, "max_s": 1.0}], ...}}

Output: project/assets/sfx/bed.wav (stereo, 44.1 kHz) and a one-line summary per kind.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys


def load_json(path: pathlib.Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


FADE_S = 0.15


def shape(entry: dict, sr: int) -> str:
    """Filters applied to a kit file before its gain: stereo, head trim, tail cut."""
    chain = f"aformat=sample_rates={sr}:channel_layouts=stereo"
    trim = float(entry.get("trim_start_s", 0))
    if trim:
        chain += f",atrim=start={trim:.3f},asetpts=PTS-STARTPTS"
    if entry.get("max_s"):
        mx = float(entry["max_s"])
        chain += f",atrim=0:{mx:.3f},afade=t=out:st={max(0.0, mx - FADE_S):.3f}:d={min(FADE_S, mx):.3f}"
    return chain


def max_volume_db(path: pathlib.Path, chain: str) -> float:
    # Measured after the same shaping as the mix (mono -> stereo alone lowers the level by 3 dB).
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", f"{chain},volumedetect", "-f", "null", "-"],
                          capture_output=True, text=True, check=False)
    m = re.findall(r"max_volume:\s*(-?[\d.]+) dB", proc.stderr)
    if not m:
        raise RuntimeError(f"could not measure the peak of {path}")
    return float(m[-1])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("--plan", default="sfx_plan.json")
    ap.add_argument("--kit", type=pathlib.Path, required=True)
    ap.add_argument("--audio-root", type=pathlib.Path, help="folder the kit paths are relative to")
    ap.add_argument("--out", default="project/assets/sfx/bed.wav")
    ap.add_argument("--total-s", type=float, help="output length; default: the plan's total_s")
    ap.add_argument("--sample-rate", type=int, default=44100)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    d = args.video_dir.resolve()
    plan = load_json(d / args.plan)
    kit = load_json(args.kit)
    total = float(args.total_s or plan["total_s"])
    peak_db = float(kit.get("peak_db", -6.0))
    root = args.audio_root.resolve() if args.audio_root else args.kit.resolve().parent

    files, missing = {}, []
    for kind, entries in kit["kinds"].items():
        for e in entries:
            p = pathlib.Path(e["path"])
            p = p if p.is_absolute() else root / p
            if not p.is_file():
                missing.append(str(p))
            files.setdefault(kind, []).append((p, json.dumps(e, sort_keys=True)))
    placements = plan["placements"]
    unknown = sorted({p["kind"] for p in placements} - set(files))
    if unknown:
        print(f"make_sfx_bed: the kit has no files for {unknown}", file=sys.stderr)
        return 1
    if missing:
        print("make_sfx_bed: missing sound files:\n  " + "\n  ".join(missing), file=sys.stderr)
        return 1
    out = d / args.out
    if not placements:
        print("make_sfx_bed: the plan has no placements", file=sys.stderr)
        return 1

    turn, uses = {}, {}
    for p in placements:
        i = turn.get(p["kind"], 0)
        turn[p["kind"]] = i + 1
        path, entry = files[p["kind"]][i % len(files[p["kind"]])]
        uses.setdefault((path, entry), []).append(float(p["t"]))

    sr = args.sample_rate
    inputs, filters, mix = [], [], []
    for idx, ((path, entry), times) in enumerate(uses.items()):
        entry = json.loads(entry)
        chain = shape(entry, sr)
        inputs += ["-i", str(path)]
        vol = peak_db + float(entry.get("gain_db", 0)) - (0.0 if args.dry_run else max_volume_db(path, chain))
        labels = "".join(f"[u{idx}_{k}]" for k in range(len(times)))
        filters.append(f"[{idx}:a]{chain},volume={vol:.2f}dB,asplit={len(times)}{labels}")
        for k, t in enumerate(times):
            ms = max(0, round(t * 1000))
            filters.append(f"[u{idx}_{k}]adelay={ms}|{ms}[d{idx}_{k}]")
            mix.append(f"[d{idx}_{k}]")
    filters.append(f"anullsrc=r={sr}:cl=stereo:d={total:.3f}[silence]")
    mix.append("[silence]")
    filters.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.3f},alimiter=limit=0.89:latency=1:level=0[out]")
    filter_text = ";\n".join(filters)

    counts = {}
    for p in placements:
        counts[p["kind"]] = counts.get(p["kind"], 0) + 1
    if args.dry_run:
        print(filter_text)
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filter_text, "-map", "[out]",
                        "-ar", str(sr), "-ac", "2", str(out)], check=True)
        print(f"wrote {out} ({total:.3f}s)")
    print("make_sfx_bed: " + ", ".join(f"{k} x{n}" for k, n in sorted(counts.items())) + f" (peak {peak_db:g} dB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
