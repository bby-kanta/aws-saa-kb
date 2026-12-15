#!/usr/bin/env python3
"""Run the deterministic audio/render-review pipeline for one video.

Generic implementation lives in videos/tools/. Video-specific inputs live in
videos/<slug>/audio_pipeline.json plus that video's voice/*.json,
bgm_playlist.json, and sting_plan.json. Shorts have no BGM; their "sfx" section
plans the sound effects from script.md (plan_sfx.py) and renders them to one
track (make_sfx_bed.py) after the project is built.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shlex
import subprocess
import sys

TOOLS = pathlib.Path(__file__).resolve().parent


def expand(value, video_dir: pathlib.Path):
    if isinstance(value, str):
        return os.path.expandvars(value).replace("{video_dir}", str(video_dir))
    if isinstance(value, list):
        return [expand(v, video_dir) for v in value]
    if isinstance(value, dict):
        return {k: expand(v, video_dir) for k, v in value.items()}
    return value


def shell_join(cmd):
    return " ".join(shlex.quote(str(part)) for part in cmd)


def run_step(name: str, cmd: list[str], dry_run: bool):
    print(f"[{name}] {shell_join(cmd)}")
    if dry_run:
        return
    subprocess.run([str(part) for part in cmd], check=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("--config", default="audio_pipeline.json")
    ap.add_argument("--only", choices=["voice", "audio-meta", "build-project", "bgm", "plan-bgm", "plan-stings", "make-bed", "sfx", "plan-sfx", "make-sfx-bed", "review-mp4"], action="append")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    video_dir = args.video_dir.resolve()
    config_path = video_dir / args.config
    with config_path.open(encoding="utf-8") as f:
        config = expand(json.load(f), video_dir)
    wanted = set(args.only or ["voice", "audio-meta", "build-project", "plan-bgm", "plan-stings", "make-bed", "plan-sfx", "make-sfx-bed", "review-mp4"])
    if "bgm" in wanted:
        wanted.remove("bgm")
        wanted.update(["plan-stings", "plan-bgm", "make-bed"])
    if "sfx" in wanted:
        wanted.remove("sfx")
        wanted.update(["plan-sfx", "make-sfx-bed"])

    voice = config.get("voice", {})
    if voice.get("enabled") and "voice" in wanted:
        cmd = [sys.executable, TOOLS / "synth_voice.py", video_dir]
        for key, flag in [("lines", "--lines"), ("settings", "--settings"), ("engine_url", "--engine-url"), ("speaker", "--speaker"), ("speed", "--speed"), ("target_lufs", "--target-lufs")]:
            if key in voice:
                cmd += [flag, voice[key]]
        cmd += voice.get("prefixes", [])
        run_step("voice", cmd, args.dry_run)

    if voice.get("enabled") and "audio-meta" in wanted and voice.get("build_audio_meta", False):
        cmd = [sys.executable, TOOLS / "build_audio_meta.py", video_dir]
        for key, flag in [("voice_id", "--voice-id"), ("voice_credit", "--voice-credit"), ("tts_provider", "--tts-provider")]:
            if key in voice:
                cmd += [flag, voice[key]]
        run_step("audio-meta", cmd, args.dry_run)

    if config.get("build_project_after_audio_meta") and "build-project" in wanted:
        run_step("build-project", [sys.executable, video_dir / "project" / "tools" / "build.py"], args.dry_run)

    bgm = config.get("bgm", {})
    if bgm.get("enabled") and "plan-stings" in wanted and bgm.get("plan_stings", False):
        cmd = [sys.executable, TOOLS / "plan_stings.py", video_dir, "--out", video_dir / bgm.get("stings", "sting_plan.json")]
        for key, flag in [("sting_play_s", "--play-s"), ("playlist_fade_s", "--playlist-fade-s"), ("sting_created_at", "--created-at")]:
            if key in bgm:
                cmd += [flag, bgm[key]]
        run_step("plan-stings", cmd, args.dry_run)

    sting_total = 0.0
    sting_file = video_dir / bgm.get("stings", "sting_plan.json")
    if bgm.get("enabled") and sting_file.exists():
        with sting_file.open(encoding="utf-8") as f:
            sting_doc = json.load(f)
        sting_total = sum(float(p.get("play_s", p["end_s"] - p["start_s"])) for p in sting_doc.get("placements", []))

    output_total = bgm.get("output_total_s", bgm.get("video_total_s", bgm.get("total_s")))
    if bgm.get("output_total_from_timeline"):
        timeline_path = video_dir / bgm.get("timeline_built", "project/timeline.built.json")
        with timeline_path.open(encoding="utf-8") as f:
            output_total = json.load(f)["total_s"]
    elif output_total is None:
        built_path = video_dir / "project" / "timeline.built.json"
        if built_path.exists():
            with built_path.open(encoding="utf-8") as f:
                output_total = json.load(f).get("total_s")
    if bgm.get("enabled") and "plan-bgm" in wanted and bgm.get("catalog"):
        if output_total is None and not bgm.get("playlist_total_s"):
            raise ValueError("bgm.output_total_s or bgm.playlist_total_s is required when catalog is used")
        if bgm.get("playlist_total_s") is not None:
            playlist_total = float(bgm["playlist_total_s"])
        else:
            playlist_total = float(output_total) - sting_total
        catalog = pathlib.Path(bgm["catalog"])
        if not catalog.is_absolute():
            catalog = video_dir / catalog
        cmd = [
            sys.executable,
            TOOLS / "plan_bgm.py",
            "--catalog",
            catalog,
            "--total-s",
            playlist_total,
            "--out",
            video_dir / bgm.get("playlist", "bgm_playlist.json"),
            "--seed",
            bgm.get("seed", "0"),
            "--crossfade-s",
            bgm.get("crossfade_s", 2.5),
        ]
        if output_total is not None:
            cmd += ["--output-total-s", output_total]
        if sting_file.exists():
            cmd += ["--stings", sting_file]
        if bgm.get("picked_at"):
            cmd += ["--picked-at", bgm["picked_at"]]
        if bgm.get("audio_root"):
            cmd += ["--audio-root", bgm["audio_root"]]
        run_step("plan-bgm", cmd, args.dry_run)

    if bgm.get("enabled") and "make-bed" in wanted:
        cmd = [
            sys.executable,
            TOOLS / "make_bgm_bed.py",
            video_dir,
            "--playlist",
            bgm.get("playlist", "bgm_playlist.json"),
            "--stings",
            bgm.get("stings", "sting_plan.json"),
            "--out",
            video_dir / bgm.get("out", "project/assets/bgm/bed.wav"),
        ]
        if output_total is not None:
            cmd += ["--output-total-s", output_total]
        if bgm.get("audio_root"):
            cmd += ["--audio-root", bgm["audio_root"]]
        if bgm.get("sting_path"):
            cmd += ["--sting-path", bgm["sting_path"]]
        run_step("make-bed", cmd, args.dry_run)

    sfx = config.get("sfx", {})
    if sfx.get("enabled") and "plan-sfx" in wanted:
        cmd = [sys.executable, TOOLS / "plan_sfx.py", video_dir, "--out", sfx.get("plan", "sfx_plan.json")]
        if "script" in sfx:
            cmd += ["--script", sfx["script"]]
        run_step("plan-sfx", cmd, args.dry_run)
    if sfx.get("enabled") and "make-sfx-bed" in wanted:
        kit = pathlib.Path(sfx["kit"])
        cmd = [sys.executable, TOOLS / "make_sfx_bed.py", video_dir, "--plan", sfx.get("plan", "sfx_plan.json"),
               "--kit", kit if kit.is_absolute() else video_dir / kit, "--out", sfx.get("out", "project/assets/sfx/bed.wav")]
        if sfx.get("audio_root"):
            cmd += ["--audio-root", sfx["audio_root"]]
        run_step("make-sfx-bed", cmd, args.dry_run)

    review = config.get("review", {})
    if review.get("expected_duration_from_timeline"):
        timeline_path = video_dir / review.get("timeline_built", "project/timeline.built.json")
        with timeline_path.open(encoding="utf-8") as f:
            review["expected_duration"] = json.load(f)["total_s"]
    if review.get("enabled") and "review-mp4" in wanted:
        cmd = [sys.executable, TOOLS / "review_rendered_mp4.py", review["mp4"]]
        mapping = [
            ("expected_duration", "--expected-duration"),
            ("duration_tolerance", "--duration-tolerance"),
            ("frames_dir", "--frames-dir"),
            ("interval_s", "--interval-s"),
            ("frame_times", "--frame-times"),
            ("sting_plan", "--sting-plan"),
            ("sting_reference", "--sting-reference"),
            ("bed", "--bed"),
            ("timeline_built", "--timeline-built"),
            ("json_out", "--json-out"),
        ]
        for key, flag in mapping:
            if key in review:
                cmd += [flag, review[key]]
        if review.get("fail_on_warning"):
            cmd.append("--fail-on-warning")
        run_step("review-mp4", cmd, args.dry_run)

    return 0


if __name__ == "__main__":
    sys.exit(main())
