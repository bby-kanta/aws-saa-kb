#!/usr/bin/env python3
"""Mix one looping BGM file under an already rendered video's narration track."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess


def run_json_duration(path: pathlib.Path) -> float:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(proc.stdout.strip())


def measure_integrated_lufs(path: pathlib.Path) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    match = re.search(r'\{\s*"input_i".*?\}', proc.stderr, re.S)
    if not match:
        raise RuntimeError(f"could not measure loudness for {path}")
    return float(json.loads(match.group(0))["input_i"])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="レンダー済み mp4 に OpenTracks などの BGM をループでミックスする")
    parser.add_argument("video", type=pathlib.Path)
    parser.add_argument("bgm", type=pathlib.Path)
    parser.add_argument("-o", "--out", type=pathlib.Path, required=True)
    parser.add_argument("--target-lufs", type=float, default=-26.0, help="BGM 単体の目標ラウドネス")
    parser.add_argument("--final-trim-db", type=float, default=-2.0, help="ミックス後の全体ゲイン（クリップ回避）")
    parser.add_argument("--fade-in-s", type=float, default=0.6)
    parser.add_argument("--fade-out-s", type=float, default=1.5)
    parser.add_argument("--sample-rate", type=int, default=44100)
    args = parser.parse_args(argv)

    if not args.video.is_file():
        raise SystemExit(f"video not found: {args.video}")
    if not args.bgm.is_file():
        raise SystemExit(f"bgm not found: {args.bgm}")
    duration = run_json_duration(args.video)
    bgm_lufs = measure_integrated_lufs(args.bgm)
    gain = args.target_lufs - bgm_lufs
    fade_start = max(0.0, duration - args.fade_out_s)
    sr = args.sample_rate
    filters = (
        f"[0:a]aformat=sample_rates={sr}:channel_layouts=stereo[voice];"
        f"[1:a]aformat=sample_rates={sr}:channel_layouts=stereo,volume={gain:.2f}dB,"
        f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d={args.fade_in_s:.3f},"
        f"afade=t=out:st={fade_start:.3f}:d={args.fade_out_s:.3f}[bgm];"
        f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
        f"alimiter=limit=0.89,volume={args.final_trim_db:.2f}dB[a]"
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(args.video),
        "-stream_loop", "-1", "-i", str(args.bgm),
        "-filter_complex", filters,
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(args.out),
    ]
    subprocess.run(cmd, check=True)
    print(json.dumps({
        "video": str(args.video),
        "bgm": str(args.bgm),
        "out": str(args.out),
        "duration_s": round(duration, 3),
        "bgm_input_lufs": bgm_lufs,
        "bgm_gain_db": round(gain, 2),
        "bgm_target_lufs": args.target_lufs,
        "final_trim_db": args.final_trim_db,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
