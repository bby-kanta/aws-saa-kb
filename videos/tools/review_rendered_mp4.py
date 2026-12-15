#!/usr/bin/env python3
"""Technically review a rendered MP4: container, decode, frames, loudness, silence,
and optionally START!! placements by audio correlation.

This script does not judge visual quality. It produces evidence for the rendered
review required by the ryo-hyperframes skill.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

try:
    import numpy as np
except ImportError:  # START!! correlation is optional; the rest of the review still works.
    np = None


def run(cmd, check=False):
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def ffprobe(path: pathlib.Path) -> dict:
    proc = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        check=True,
    )
    return json.loads(proc.stdout)


def decode_check(path: pathlib.Path) -> dict:
    proc = run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"])
    return {"ok": proc.returncode == 0 and not proc.stderr.strip(), "errors": proc.stderr.strip()}


def loudness(path: pathlib.Path) -> dict:
    proc = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    text = proc.stderr
    def last(pattern):
        values = re.findall(pattern, text)
        if not values:
            return None
        value = values[-1]
        return None if value == "-inf" else float(value)
    return {
        "integrated_lufs": last(r"I:\s+(-?[\d.]+) LUFS"),
        "lra_lu": last(r"LRA:\s+(-?[\d.]+) LU"),
        "true_peak_dbfs": last(r"Peak:\s+(-inf|-?[\d.]+) dBFS"),
    }


def silence(path: pathlib.Path, noise_db=-45.0, min_duration=1.0) -> dict:
    proc = run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(path),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_duration}",
            "-f",
            "null",
            "-",
        ]
    )
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", proc.stderr)]
    durations = []
    for start, end in zip(starts, ends):
        durations.append(round(end - start, 3))
    return {
        "noise_db": noise_db,
        "min_duration_s": min_duration,
        "silent_intervals": len(starts),
        "measured_silent_s": round(sum(durations), 3),
        "intervals": [{"start": s, "end": e} for s, e in zip(starts, ends)],
    }


def extract_frames(path: pathlib.Path, duration: float, frames_dir: pathlib.Path, interval_s: float | None, extra_times: list[float]) -> list[dict]:
    frames_dir.mkdir(parents=True, exist_ok=True)
    times = {0.5, max(0.0, duration - 0.5), duration / 2}
    if interval_s and interval_s > 0:
        t = interval_s
        while t < duration:
            times.add(t)
            t += interval_s
    times.update(t for t in extra_times if 0 <= t < duration)
    rows = []
    for index, t in enumerate(sorted(times)):
        out = frames_dir / f"frame_{index:04d}_{t:.3f}s.jpg"
        proc = run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-q:v", "2", str(out)])
        rows.append({"time_s": round(t, 3), "path": str(out), "ok": proc.returncode == 0 and out.exists()})
    return rows


def decode_pcm_f32(path: pathlib.Path, sample_rate=8000, start=None, duration=None):
    if np is None:
        raise RuntimeError("numpy is required for START!! correlation")
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    if duration is not None:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-i", str(path), "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(sample_rate), "-"]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def normalized_xcorr(segment, reference) -> tuple[float, int]:
    if len(segment) < len(reference) or len(reference) == 0:
        return 0.0, 0
    n = len(segment) + len(reference) - 1
    nfft = 1 << (n - 1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(segment, nfft) * np.fft.rfft(reference[::-1], nfft), nfft)
    valid = corr[len(reference) - 1 : len(segment)]
    if len(valid) == 0:
        return 0.0, 0
    csum = np.concatenate([[0.0], np.cumsum(segment * segment)])
    energies = csum[len(reference) :] - csum[: len(segment) - len(reference) + 1]
    ref_energy = float(np.sum(reference * reference))
    denom = np.sqrt(np.maximum(energies, 1e-12) * max(ref_energy, 1e-12))
    normalized = valid[: len(denom)] / denom
    idx = int(np.argmax(np.abs(normalized)))
    return float(normalized[idx]), idx


def zero_lag_correlation(left, right) -> float:
    n = min(len(left), len(right))
    if n == 0:
        return 0.0
    left = left[:n]
    right = right[:n]
    denom = float(np.sqrt(np.dot(left, left) * np.dot(right, right)))
    if denom <= 1e-12:
        return 0.0
    return float(np.dot(left, right) / denom)


def aligned_chunk_correlations(segment, reference, lag: int, chunk_s: float = 1.0) -> list[dict]:
    chunk_len = int(chunk_s * 8000)
    rows = []
    for index, start in enumerate(range(0, len(reference), chunk_len)):
        end = min(start + chunk_len, len(reference))
        if end - start < 400:
            continue
        left = segment[lag + start : lag + end]
        right = reference[start:end]
        rows.append(
            {
                "chunk": index,
                "offset_s": round(start / 8000, 3),
                "duration_s": round((end - start) / 8000, 3),
                "correlation": round(zero_lag_correlation(left, right), 4),
            }
        )
    return rows


def windowed_xcorr_stats(segment, reference, play_s, segment_pad_s=0.35, sample_rate=8000, window_s=0.5):
    """Return short-window correlation and coverage statistics."""
    best = {"correlation": 0.0, "abs_correlation": 0.0, "offset_s": 0.0, "offset_ms": 0.0}
    correlations = []
    local_pad_s = 0.03
    window_count = int(play_s / window_s)
    for index in range(window_count):
        offset_s = index * window_s
        duration_s = min(window_s, play_s - offset_s)
        ref_part = reference[int(offset_s * sample_rate) : int((offset_s + duration_s) * sample_rate)]
        if len(ref_part) < sample_rate * 0.25 or float((ref_part * ref_part).mean()) < 1e-5:
            continue
        center = int((segment_pad_s + offset_s) * sample_rate)
        local_pad = int(local_pad_s * sample_rate)
        start = max(0, center - local_pad)
        end = min(len(segment), center + int(duration_s * sample_rate) + local_pad)
        candidate = segment[start:end]
        score, lag = normalized_xcorr(candidate, ref_part)
        correlations.append(score)
        if abs(score) > abs(best["correlation"]):
            best = {
                "correlation": score,
                "abs_correlation": abs(score),
                "offset_s": offset_s,
                "offset_ms": (lag / sample_rate - local_pad_s) * 1000,
            }
    if not correlations:
        return {
            **best,
            "mean_correlation": 0.0,
            "second_half_mean_correlation": 0.0,
            "positive_window_ratio": 0.0,
            "window_count": 0,
        }
    midpoint = len(correlations) // 2
    second_half = correlations[midpoint:] or correlations
    return {
        **best,
        "mean_correlation": sum(correlations) / len(correlations),
        "second_half_mean_correlation": sum(second_half) / len(second_half),
        "positive_window_ratio": sum(1 for score in correlations if score > 0) / len(correlations),
        "window_count": len(correlations),
    }


def speech_gap_bed_score(mp4: pathlib.Path, bed: pathlib.Path, timeline_built: pathlib.Path, start: float, end: float) -> tuple[float, list[dict]]:
    timeline = json.loads(timeline_built.read_text(encoding="utf-8"))
    lines = sorted((float(row["start"]), float(row["start"]) + float(row["dur"])) for row in timeline.get("lines", {}).values())
    verify_end = end + 5.0
    gaps = []
    cur = start
    for line_start, line_end in lines:
        if line_end <= start or line_start >= verify_end:
            continue
        line_start = max(line_start, start)
        line_end = min(line_end, verify_end)
        if line_start > cur:
            gaps.append((cur, line_start))
        cur = max(cur, line_end)
        if cur >= verify_end:
            break
    if cur < verify_end:
        gaps.append((cur, verify_end))

    duration = verify_end - start
    mp4_audio = decode_pcm_f32(mp4, start=start, duration=duration)
    bed_audio = decode_pcm_f32(bed, start=start, duration=duration)
    details = []
    for gap_start, gap_end in gaps:
        gap_start += 0.05
        gap_end -= 0.05
        if gap_end - gap_start < 0.18:
            continue
        a = int((gap_start - start) * 8000)
        b = int((gap_end - start) * 8000)
        score = zero_lag_correlation(mp4_audio[a:b], bed_audio[a:b])
        details.append({"offset_s": round(gap_start - start, 3), "duration_s": round(gap_end - gap_start, 3), "correlation": round(score, 4), "after_end": gap_start >= end})
    total = sum(row["duration_s"] for row in details)
    weighted = sum(row["duration_s"] * row["correlation"] for row in details) / total if total else 0.0
    return weighted, details


def verify_stings(mp4: pathlib.Path, plan_path: pathlib.Path, reference: pathlib.Path, threshold: float, bed: pathlib.Path | None = None, timeline_built: pathlib.Path | None = None) -> dict:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    ref = decode_pcm_f32(reference)
    rows = []
    for placement in sorted(plan.get("placements", []), key=lambda row: row["start_s"]):
        start = float(placement["start_s"])
        play = float(placement.get("play_s", float(placement["end_s"]) - start))
        end = start + play
        pad = 0.35
        segment = decode_pcm_f32(mp4, start=max(0.0, start - pad), duration=play + pad * 2)
        ref_part = ref[: int(play * 8000)]
        score, lag = normalized_xcorr(segment, ref_part)
        direct_chunks = aligned_chunk_correlations(segment, ref_part, lag)
        direct_chunk_passes = sum(1 for row in direct_chunks if row["correlation"] >= threshold)
        direct_coverage = direct_chunk_passes / len(direct_chunks) if direct_chunks else 0.0
        direct_ok = abs(score) >= threshold and direct_coverage >= 0.8
        windowed = windowed_xcorr_stats(segment, ref, play, segment_pad_s=pad)
        windowed_coverage_ok = (
            windowed["abs_correlation"] >= threshold
            and windowed["mean_correlation"] >= 0.025
            and windowed["second_half_mean_correlation"] >= 0.025
            and windowed["positive_window_ratio"] >= 0.75
        )
        bed_ref_score = None
        bed_chunk_min = None
        gap_score = None
        gap_min = None
        late_gap_coverage = False
        gap_details = []
        chain_ok = False
        if bed and timeline_built and bed.exists() and timeline_built.exists():
            bed_segment = decode_pcm_f32(bed, start=max(0.0, start - pad), duration=play + pad * 2)
            bed_ref_score, bed_lag = normalized_xcorr(bed_segment, ref_part)
            bed_chunks = aligned_chunk_correlations(bed_segment, ref_part, bed_lag)
            bed_chunk_min = min((row["correlation"] for row in bed_chunks), default=0.0)
            gap_score, gap_details = speech_gap_bed_score(mp4, bed, timeline_built, start, end)
            gap_min = min((row["correlation"] for row in gap_details), default=0.0)
            late_cutoff = play * 0.75
            late_gap_coverage = any(row["offset_s"] + row["duration_s"] / 2 >= late_cutoff and row["correlation"] >= threshold for row in gap_details)
            chain_ok = (
                abs(bed_ref_score) >= threshold
                and bed_chunk_min >= threshold
                and bool(gap_details)
                and gap_min >= threshold
                and (late_gap_coverage or windowed_coverage_ok)
            )
        rows.append(
            {
                "scene_id": placement.get("scene_id"),
                "start_s": start,
                "play_s": play,
                "correlation": round(score, 4),
                "abs_correlation": round(abs(score), 4),
                "offset_ms": round((lag / 8000 - pad) * 1000, 1),
                "direct_chunk_coverage": round(direct_coverage, 4),
                "windowed_correlation": round(windowed["correlation"], 4),
                "windowed_abs_correlation": round(windowed["abs_correlation"], 4),
                "windowed_mean_correlation": round(windowed["mean_correlation"], 4),
                "windowed_second_half_mean_correlation": round(windowed["second_half_mean_correlation"], 4),
                "windowed_positive_ratio": round(windowed["positive_window_ratio"], 4),
                "windowed_coverage_ok": windowed_coverage_ok,
                "bed_reference_correlation": None if bed_ref_score is None else round(bed_ref_score, 4),
                "bed_chunk_min_correlation": None if bed_chunk_min is None else round(bed_chunk_min, 4),
                "speech_gap_bed_correlation": None if gap_score is None else round(gap_score, 4),
                "speech_gap_min_correlation": None if gap_min is None else round(gap_min, 4),
                "late_gap_coverage": late_gap_coverage,
                "speech_gaps": gap_details,
                "ok": direct_ok or windowed_coverage_ok or chain_ok,
            }
        )
    return {
        "reference": str(reference),
        "threshold": threshold,
        "placements": rows,
        "ok": bool(rows) and all(row["ok"] for row in rows),
        "note": "direct correlation requires coverage across most one-second chunks; 0.5s windows can independently verify presence and coverage under narration; the bed chain also requires full-bed chunk coverage, every speech gap to match, and late/post-end or windowed continuity evidence; listenability still needs human review",
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4", type=pathlib.Path)
    ap.add_argument("--expected-duration", type=float)
    ap.add_argument("--duration-tolerance", type=float, default=0.5)
    ap.add_argument("--frames-dir", type=pathlib.Path)
    ap.add_argument("--interval-s", type=float, default=30.0)
    ap.add_argument("--frame-times", default="", help="comma-separated extra frame times in seconds")
    ap.add_argument("--sting-plan", type=pathlib.Path)
    ap.add_argument("--sting-reference", type=pathlib.Path)
    ap.add_argument("--bed", type=pathlib.Path)
    ap.add_argument("--timeline-built", type=pathlib.Path)
    ap.add_argument("--sting-threshold", type=float, default=0.35)
    ap.add_argument("--json-out", type=pathlib.Path)
    ap.add_argument("--fail-on-warning", action="store_true")
    args = ap.parse_args(argv)

    if not args.mp4.exists():
        raise FileNotFoundError(args.mp4)
    probe = ffprobe(args.mp4)
    fmt = probe.get("format", {})
    streams = probe.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(fmt.get("duration") or 0)

    warnings = []
    errors = []
    if not video:
        errors.append("missing video stream")
    if not audio:
        warnings.append("missing audio stream")
    if args.expected_duration is not None and abs(duration - args.expected_duration) > args.duration_tolerance:
        errors.append(f"duration mismatch: actual={duration:.3f} expected={args.expected_duration:.3f}")

    decoded = decode_check(args.mp4)
    if not decoded["ok"]:
        errors.append("decode errors: " + decoded["errors"][:500])

    extra_times = [float(x) for x in args.frame_times.split(",") if x.strip()]
    frames = []
    if args.frames_dir and duration:
        frames = extract_frames(args.mp4, duration, args.frames_dir, args.interval_s, extra_times)
        bad = [row for row in frames if not row["ok"]]
        if bad:
            warnings.append(f"failed frame extractions: {len(bad)}")

    audio_report = None
    if audio:
        audio_report = loudness(args.mp4)
        audio_report["silence"] = silence(args.mp4)
        if audio_report["silence"]["measured_silent_s"] >= max(1.0, duration * 0.95):
            warnings.append("audio is silent for almost the whole duration")

    sting_report = None
    if args.sting_plan or args.sting_reference:
        if not args.sting_plan or not args.sting_reference:
            errors.append("--sting-plan and --sting-reference must be used together")
        elif not audio:
            sting_report = {"ok": False, "error": "missing audio stream", "placements": []}
            errors.append("START!! verification impossible because the MP4 has no audio stream")
        else:
            try:
                sting_report = verify_stings(args.mp4, args.sting_plan, args.sting_reference, args.sting_threshold, bed=args.bed, timeline_built=args.timeline_built)
            except (subprocess.CalledProcessError, RuntimeError) as exc:
                sting_report = {"ok": False, "error": str(exc), "placements": []}
            if not sting_report["ok"]:
                errors.append("START!! verification failed or was inconclusive")

    report = {
        "mp4": str(args.mp4),
        "duration_s": round(duration, 3),
        "size_bytes": int(fmt.get("size") or 0),
        "video": None
        if not video
        else {
            "codec": video.get("codec_name"),
            "width": video.get("width"),
            "height": video.get("height"),
            "fps": video.get("avg_frame_rate"),
        },
        "audio": None
        if not audio
        else {
            "codec": audio.get("codec_name"),
            "sample_rate": audio.get("sample_rate"),
            "channels": audio.get("channels"),
        },
        "decode": decoded,
        "audio_analysis": audio_report,
        "start_verification": sting_report,
        "frames": frames,
        "warnings": warnings,
        "errors": errors,
    }
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text, encoding="utf-8")
    print(text)
    if errors or (args.fail_on_warning and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
