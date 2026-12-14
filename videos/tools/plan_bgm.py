#!/usr/bin/env python3
"""Create a deterministic no-loop BGM playlist for a video.

Catalog input is a JSON list. Each item needs id/title/composer/opentracks_url,
a path (`pool_relative` or `path`), and duration (`duration_s` or `trimmed_s`).
The generated schema matches the existing videos' bgm_playlist.json files.
For compatibility, `trimmed_s` is the source track duration; `used_s` plus
`start_s`/`end_s` describe the portion actually present in the playlist.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import random
import subprocess
import sys


def load_json(path: pathlib.Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def probe_duration(path: pathlib.Path) -> float:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(proc.stdout.strip())


def item_duration(item: dict, audio_root: pathlib.Path | None) -> float:
    for key in ("duration_s", "trimmed_s"):
        if item.get(key) is not None:
            return float(item[key])
    rel = item.get("pool_relative") or item.get("path")
    if rel and audio_root:
        return probe_duration(audio_root / rel)
    raise ValueError(f"duration is missing for catalog item {item.get('id')!r}")


def shuffled_pool(catalog: list[dict], rng: random.Random, previous_last_id=None):
    pool = list(catalog)
    rng.shuffle(pool)
    if previous_last_id is not None and len(pool) > 1 and str(pool[0].get("id")) == str(previous_last_id):
        pool.append(pool.pop(0))
    return pool


def sting_positions_in_playlist_time(placements: list[dict]) -> list[tuple[float, float]]:
    positions = []
    cumulative_pause = 0.0
    for placement in sorted(placements, key=lambda row: row["start_s"]):
        start = float(placement["start_s"])
        end = float(placement["end_s"])
        play = float(placement.get("play_s", end - start))
        positions.append((start - cumulative_pause, play))
        cumulative_pause += play
    return positions


def playlist_time_to_output(t: float, positions: list[tuple[float, float]], boundary: str) -> float:
    shift = 0.0
    for playlist_pos, play in positions:
        before = playlist_pos <= t if boundary == "start" else playlist_pos < t
        if before:
            shift += play
    return t + shift


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=pathlib.Path, required=True)
    ap.add_argument("--total-s", type=float, required=True, help="continuous playlist seconds before sting pauses")
    ap.add_argument("--output-total-s", type=float, help="final output video/bed seconds including sting time")
    ap.add_argument("--stings", type=pathlib.Path, help="optional sting plan used to annotate rendered output times")
    ap.add_argument("--out", type=pathlib.Path, required=True)
    ap.add_argument("--seed", default="0", help="any string/int; the same seed reproduces the same order")
    ap.add_argument("--crossfade-s", type=float, default=2.5)
    ap.add_argument("--target-lufs", type=float, default=-16.0)
    ap.add_argument("--speech-volume", type=float, default=0.125)
    ap.add_argument("--idle-volume", type=float, default=0.2)
    ap.add_argument("--audio-root", type=pathlib.Path, help="used only to probe durations missing from the catalog")
    ap.add_argument("--picked-at", help="fixed timestamp metadata; omit for fully reproducible output")
    args = ap.parse_args(argv)

    catalog = load_json(args.catalog)
    if not isinstance(catalog, list) or not catalog:
        raise ValueError("catalog must be a non-empty JSON list")
    rng = random.Random(str(args.seed))

    pool = shuffled_pool(catalog, rng)
    items = []
    order = 0
    end = 0.0
    last_id = None
    reshuffle = False

    while end < args.total_s:
        if not pool:
            pool = shuffled_pool(catalog, rng, last_id)
            reshuffle = True
        src = pool.pop(0)
        duration = item_duration(src, args.audio_root)
        order += 1
        start = 0.0 if order == 1 else max(0.0, end - args.crossfade_s)
        use_duration = duration
        trimmed_to_fit = False
        if start + use_duration >= args.total_s:
            use_duration = max(0.0, args.total_s - start)
            trimmed_to_fit = True
        end = start + use_duration

        rel = src.get("pool_relative") or src.get("path")
        credit = src.get("credit") or f"BGM：{src['composer']}『{src['title']}』（OpenTracks） {src['opentracks_url']}"
        row = {
            "order": order,
            "id": str(src["id"]),
            "title": src["title"],
            "composer": src["composer"],
            "opentracks_url": src["opentracks_url"],
            "credit": credit,
            "pool_relative": rel,
            "track": src.get("track", 1),
            "trimmed_s": round(duration, 3),
            "used_s": round(use_duration, 3),
            "start_s": round(start, 3),
            "end_s": round(end, 3),
            "reshuffle": reshuffle,
        }
        if src.get("local_path"):
            row["local_path"] = src["local_path"]
        if trimmed_to_fit:
            row["trimmed_to_fit"] = True
        items.append(row)
        last_id = row["id"]
        if trimmed_to_fit:
            break

    sting_positions = []
    if args.stings and args.stings.exists():
        sting_doc = load_json(args.stings)
        placements = sting_doc.get("placements", [])
        sting_positions = sting_positions_in_playlist_time(placements)
        if sting_positions:
            for row in items:
                row["output_start_s"] = round(playlist_time_to_output(row["start_s"], sting_positions, "start"), 3)
                row["output_end_s"] = round(playlist_time_to_output(row["end_s"], sting_positions, "end"), 3)

    credits = []
    seen = set()
    for row in items:
        if row["id"] in seen:
            continue
        seen.add(row["id"])
        credits.append(
            {
                "id": row["id"],
                "credit": row["credit"],
                "title": row["title"],
                "composer": row["composer"],
                "opentracks_url": row["opentracks_url"],
            }
        )

    doc = {
        "seed": str(args.seed),
        "mode": "play-through-no-loop",
        "crossfade_s": args.crossfade_s,
        "total_s": round(args.total_s, 3),
        "target_lufs": args.target_lufs,
        "speech_volume": args.speech_volume,
        "idle_volume": args.idle_volume,
        "items": items,
        "credits": credits,
        "credits_text": "\n".join(row["credit"] for row in credits),
    }
    if sting_positions:
        doc["timebase"] = "start_s/end_s are continuous playlist seconds before sting pauses; output_start_s/output_end_s are rendered output seconds"
        doc["sting_pause_total_s"] = round(sum(play for _, play in sting_positions), 3)
    if args.picked_at:
        doc["picked_at"] = args.picked_at
    if args.output_total_s is not None:
        doc["output_total_s"] = round(args.output_total_s, 3)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: items={len(items)} credits={len(credits)} total={args.total_s:.3f}s seed={args.seed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
