#!/usr/bin/env python3
"""Render a deterministic BGM bed WAV from bgm_playlist.json and sting_plan.json.

The playlist is first rendered as one continuous stream with crossfades. If a
sting plan is present, the playlist is paused at each placement and resumed from
the same playlist position after the sting. Placement start/end times are output
timeline times.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
import tempfile


def load_json(path: pathlib.Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def measure_lufs(path: pathlib.Path) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    matches = re.findall(r"I:\s+(-?[\d.]+) LUFS", proc.stderr)
    if not matches:
        raise RuntimeError(f"could not measure LUFS for {path}")
    return float(matches[-1])


def resolve_file(row: dict, audio_root: pathlib.Path | None) -> pathlib.Path:
    local = row.get("local_path")
    if local and pathlib.Path(local).exists():
        return pathlib.Path(local)
    rel = row.get("pool_relative") or row.get("path")
    if rel and audio_root:
        return audio_root / rel
    if local:
        return pathlib.Path(local)
    raise ValueError(f"no audio path for {row!r}")


def fmt_ms(seconds: float) -> int:
    return max(0, int(round(seconds * 1000)))


def used_duration(row: dict) -> float:
    if row.get("used_s") is not None:
        return float(row["used_s"])
    if row.get("start_s") is not None and row.get("end_s") is not None:
        return float(row["end_s"]) - float(row["start_s"])
    return float(row["trimmed_s"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("--playlist", default="bgm_playlist.json")
    ap.add_argument("--stings", default="sting_plan.json")
    ap.add_argument("--audio-root", type=pathlib.Path)
    ap.add_argument("--sting-path", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path)
    ap.add_argument("--output-total-s", type=float, help="final output seconds; overrides playlist output_total_s")
    ap.add_argument("--sample-rate", type=int, default=44100)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    video_dir = args.video_dir.resolve()
    playlist_path = video_dir / args.playlist
    playlist = load_json(playlist_path)
    sting_path = video_dir / args.stings
    stings = load_json(sting_path) if sting_path.exists() else None
    items = sorted(playlist.get("items", []), key=lambda row: row.get("order", 0))
    if not items:
        raise ValueError(f"no playlist items in {playlist_path}")

    resolved = []
    missing = []
    for row in items:
        path = resolve_file(row, args.audio_root)
        if not path.exists():
            missing.append(str(path))
        resolved.append(path)
    if missing:
        raise FileNotFoundError("missing playlist audio:\n" + "\n".join(missing))

    placements = []
    sting_file = None
    if stings and stings.get("placements"):
        if not args.sting_path:
            raise ValueError("--sting-path is required when sting_plan.json has placements")
        sting_file = args.sting_path.resolve()
        if not sting_file.exists():
            raise FileNotFoundError(sting_file)
        placements = sorted(stings["placements"], key=lambda row: row["start_s"])

    out = args.out or video_dir / "project/assets/bgm/bed.wav"
    if not out.is_absolute():
        out = video_dir / out
    out.parent.mkdir(parents=True, exist_ok=True)

    xfade = float(playlist.get("crossfade_s", 2.5))
    target_lufs = float(playlist.get("target_lufs", -16.0))
    playlist_stream_s = float(playlist.get("total_s", 0))
    if playlist_stream_s <= 0:
        playlist_stream_s = max(float(row["end_s"]) for row in items)

    # `total_s` in a generated playlist is continuous playlist time. Stings pause
    # that stream, so final output time is playlist time plus total sting time.
    # Older videos can pass --output-total-s explicitly because their playlist
    # total_s was already the final video duration.
    sting_total = sum(float(p.get("play_s", p["end_s"] - p["start_s"])) for p in placements)
    total_s = args.output_total_s or playlist.get("output_total_s") or (playlist_stream_s + sting_total if placements else playlist_stream_s)
    total_s = float(total_s)
    needed_playlist_s = max(0.0, total_s - sting_total)
    continuous_len = sum(used_duration(row) for row in items) - xfade * max(0, len(items) - 1)
    if continuous_len + 0.05 < needed_playlist_s:
        raise ValueError(f"playlist is too short: continuous={continuous_len:.3f}s needed={needed_playlist_s:.3f}s")
    if continuous_len - needed_playlist_s > 1.0:
        print(f"warning: playlist is {continuous_len - needed_playlist_s:.3f}s longer than the used range; later credits may be unused", file=sys.stderr)

    inputs = [str(p) for p in resolved]
    if sting_file:
        inputs.append(str(sting_file))

    filters = []
    sr = args.sample_rate
    base_labels = []
    for index, (row, path) in enumerate(zip(items, resolved)):
        gain = target_lufs - measure_lufs(path)
        duration = used_duration(row)
        label = f"p{index}"
        filters.append(
            f"[{index}:a]aformat=sample_rates={sr}:channel_layouts=stereo,"
            f"volume={gain:.2f}dB,atrim=0:{duration:.3f},asetpts=PTS-STARTPTS[{label}]"
        )
        base_labels.append(label)

    if len(base_labels) == 1:
        filters.append(f"[{base_labels[0]}]acopy[bedbase]")
    else:
        current = base_labels[0]
        for index, label in enumerate(base_labels[1:], start=1):
            new_label = "bedbase" if index == len(base_labels) - 1 else f"x{index}"
            filters.append(f"[{current}][{label}]acrossfade=d={xfade:.3f}:c1=tri:c2=tri[{new_label}]")
            current = new_label

    mix_inputs = []
    if not placements:
        filters.append(f"[bedbase]atrim=0:{total_s:.3f},apad,atrim=0:{total_s:.3f}[mixout]")
        mix_inputs.append("mixout")
    else:
        positions = []
        cumulative_pause = 0.0
        previous_end = 0.0
        for placement in placements:
            start = float(placement["start_s"])
            end = float(placement["end_s"])
            play = float(placement.get("play_s", end - start))
            if start < previous_end:
                raise ValueError("sting placements overlap or are out of order")
            playlist_pos = start - cumulative_pause
            if playlist_pos < 0:
                raise ValueError("sting placement maps before playlist start")
            positions.append((playlist_pos, start, end, play))
            cumulative_pause += play
            previous_end = end

        split_count = len(positions) + 1
        split_labels = "".join(f"[sp{i}]" for i in range(split_count))
        filters.append(f"[bedbase]asplit={split_count}{split_labels}")
        fade = float(stings.get("mix", {}).get("playlist_fade_s", 0.4))
        bounds = [0.0] + [row[0] for row in positions] + [needed_playlist_s]
        for i in range(split_count):
            seg_start = bounds[i]
            seg_end = bounds[i + 1]
            if seg_end < seg_start:
                raise ValueError("sting positions move backwards in playlist time")
            dur = max(0.0, seg_end - seg_start)
            out_start = seg_start + sum(row[3] for row in positions[:i])
            chain = f"[sp{i}]atrim={seg_start:.3f}:{seg_end:.3f},asetpts=PTS-STARTPTS"
            if dur > 0 and i > 0:
                chain += f",afade=t=in:st=0:d={min(fade, dur):.3f}"
            if dur > 0 and i < split_count - 1:
                fade_start = max(0.0, dur - fade)
                chain += f",afade=t=out:st={fade_start:.3f}:d={min(fade, dur):.3f}"
            chain += f",adelay={fmt_ms(out_start)}|{fmt_ms(out_start)}[seg{i}]"
            filters.append(chain)
            mix_inputs.append(f"seg{i}")

        sting_index = len(resolved)
        sting_gain = target_lufs - measure_lufs(sting_file)
        split_stings = "".join(f"[st{i}]" for i in range(len(positions)))
        filters.append(
            f"[{sting_index}:a]aformat=sample_rates={sr}:channel_layouts=stereo,"
            f"volume={sting_gain:.2f}dB,asplit={len(positions)}{split_stings}"
        )
        for i, (_, start, _, play) in enumerate(positions):
            filters.append(
                f"[st{i}]atrim=0:{play:.3f},asetpts=PTS-STARTPTS,"
                f"adelay={fmt_ms(start)}|{fmt_ms(start)}[sting{i}]"
            )
            mix_inputs.append(f"sting{i}")

        filters.append(f"anullsrc=r={sr}:cl=stereo:d={total_s:.3f}[silence]")
        mix_inputs.append("silence")

    if placements:
        mix_spec = "".join(f"[{label}]" for label in mix_inputs)
        filters.append(f"{mix_spec}amix=inputs={len(mix_inputs)}:normalize=0,atrim=0:{total_s:.3f},alimiter=limit=0.89[out]")
    else:
        filters.append(f"[mixout]alimiter=limit=0.89[out]")

    filter_text = ";\n".join(filters) + "\n"
    if args.dry_run:
        print(filter_text)
        print(f"inputs={len(inputs)} total={total_s:.3f}s playlist_needed={needed_playlist_s:.3f}s")
        return 0

    with tempfile.NamedTemporaryFile("w", suffix=".ffmpegraph", delete=False, encoding="utf-8") as fp:
        fp.write(filter_text)
        filter_file = pathlib.Path(fp.name)
    try:
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for path in inputs:
            cmd += ["-i", path]
        cmd += [
            "-filter_complex_script",
            str(filter_file),
            "-map",
            "[out]",
            "-ar",
            str(sr),
            "-ac",
            "2",
            str(out),
        ]
        subprocess.run(cmd, check=True)
    finally:
        filter_file.unlink(missing_ok=True)

    print(f"wrote {out} ({total_s:.3f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
