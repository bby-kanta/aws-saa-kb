#!/usr/bin/env python3
"""Create sting_plan.json by placing START!! at every answer_reveal scene."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys


def load_json(path: pathlib.Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("--config", default="project/timeline.config.json")
    ap.add_argument("--built", default="project/timeline.built.json")
    ap.add_argument("--out", type=pathlib.Path)
    ap.add_argument("--play-s", type=float, default=16.118)
    ap.add_argument("--playlist-fade-s", type=float, default=0.4)
    ap.add_argument("--sfx-id", default="2355")
    ap.add_argument("--title", default="START!!")
    ap.add_argument("--composer", default="Regu")
    ap.add_argument("--opentracks-url", default="https://opentracks.com/bgm/detail/2355")
    ap.add_argument("--created-at", help="fixed timestamp metadata; omit for fully reproducible output")
    args = ap.parse_args(argv)

    video_dir = args.video_dir.resolve()
    config = load_json(video_dir / args.config)
    built = load_json(video_dir / args.built)
    scene_config = {row["id"]: row for row in config.get("scenes", []) if isinstance(row, dict) and "id" in row}
    captions = config.get("captions", {})
    placements = []

    answer_scenes = [row for row in built.get("scenes", []) if scene_config.get(row.get("id"), {}).get("answer_reveal")]
    for index, scene in enumerate(answer_scenes):
        start = float(scene["start"])
        play = args.play_s
        next_start = float(answer_scenes[index + 1]["start"]) if index + 1 < len(answer_scenes) else None
        clipped = False
        if next_start is not None and start + play > next_start:
            play = max(0.0, next_start - start)
            clipped = True
        scene_id = scene["id"]
        lines = scene_config.get(scene_id, {}).get("lines", [])
        first_line = lines[0] if lines else None
        placements.append(
            {
                "scene_id": scene_id,
                "start_s": round(start, 3),
                "end_s": round(start + play, 3),
                "play_s": round(play, 3),
                "clipped_for_next": clipped,
                "playlist_pause_at_s": round(start, 3),
                "playlist_resume_at_s": round(start + play, 3),
                "first_line": first_line,
                "first_caption": captions.get(first_line) if first_line else None,
                "narration_delay_s": 0,
            }
        )

    credit = f"BGM（正解パート）：{args.composer}『{args.title}』（OpenTracks） {args.opentracks_url}"
    doc = {
        "sfx_id": args.sfx_id,
        "title": args.title,
        "composer": args.composer,
        "credit": credit,
        "opentracks_url": args.opentracks_url,
        "mix": {
            "play_s": args.play_s,
            "target_lufs": -16,
            "narration_delay_s": 0,
            "playlist_fade_s": args.playlist_fade_s,
            "speech_volume": config.get("bgm", {}).get("speech_volume", 0.125),
            "idle_volume": config.get("bgm", {}).get("idle_volume", 0.2),
        },
        "placements": placements,
        "note": "各正解パートの先頭で START!! をフル再生する（切らない）。プレイリスト BGM はフェードアウトして一時停止し、START!! 終了後に停止位置から再開する。ナレーションは追加遅延しない。",
    }
    if args.created_at:
        doc["created_at"] = args.created_at
    out = args.out or video_dir / "sting_plan.json"
    if not out.is_absolute():
        out = video_dir / out
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: placements={len(placements)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
