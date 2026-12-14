#!/usr/bin/env python3
"""Build project/audio_meta.json from synthesized VOICEVOX line files.

The composition convention expects flattened audio at project/assets/voice/<id>.wav,
while synthesis writes project/assets/voice/src/<id>.wav. This script copies the
synthesized files into place and records their word timings in audio_meta.json.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys


def load_json(path: pathlib.Path, default=None):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def ordered_line_ids(config: dict) -> list[str]:
    ids = []
    for scene in config.get("scenes", []):
        for line in scene.get("lines", []):
            line_id = line[0] if isinstance(line, (list, tuple)) else line
            if line_id not in ids:
                ids.append(str(line_id))
    return ids


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("--config", default="project/timeline.config.json")
    ap.add_argument("--words-dir", default="voice/words")
    ap.add_argument("--voice-src", default="project/assets/voice/src")
    ap.add_argument("--voice-out", default="project/assets/voice")
    ap.add_argument("--out", default="project/audio_meta.json")
    ap.add_argument("--voice-id", default="zundamon (VOICEVOX speaker 3, speedScale 1.32)")
    ap.add_argument("--voice-credit", default="VOICEVOX:ずんだもん")
    ap.add_argument("--tts-provider", default="recording")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    video_dir = args.video_dir.resolve()
    config = load_json(video_dir / args.config)
    if config is None:
        raise FileNotFoundError(video_dir / args.config)
    ids = ordered_line_ids(config)
    if not ids:
        raise ValueError(f"no line ids in {video_dir / args.config}")

    words_dir = video_dir / args.words_dir
    voice_src = video_dir / args.voice_src
    voice_out = video_dir / args.voice_out
    out_path = video_dir / args.out
    missing = []
    voices = []

    for line_id in ids:
        word_path = words_dir / f"{line_id}.json"
        wav_path = voice_src / f"{line_id}.wav"
        if not word_path.exists():
            missing.append(str(word_path))
            continue
        if not wav_path.exists():
            missing.append(str(wav_path))
            continue
        row = load_json(word_path)
        words = []
        for index, word in enumerate(row.get("words", [])):
            words.append(
                {
                    "id": f"w{index}",
                    "text": word["text"],
                    "start": round(float(word["start"]), 3),
                    "end": round(float(word["end"]), 3),
                }
            )
        voices.append(
            {
                "id": line_id,
                "path": f"assets/voice/{line_id}.wav",
                "duration_s": round(float(row["duration_s"]), 3),
                "words": words,
                "source": args.tts_provider,
            }
        )

    if missing:
        raise FileNotFoundError("missing synthesized voice inputs:\n" + "\n".join(missing[:30]))

    existing = load_json(out_path, {}) or {}
    meta = {
        "tts_provider": args.tts_provider,
        "voice_id": args.voice_id,
        "voice_credit": args.voice_credit,
        "bgm": existing.get("bgm"),
        "bgm_pending": existing.get("bgm_pending", False),
        "bgm_provider": existing.get("bgm_provider"),
        "bgm_pid": existing.get("bgm_pid"),
        "bgm_log": existing.get("bgm_log"),
        "bgm_mode": existing.get("bgm_mode"),
        "bgm_target_duration_s": existing.get("bgm_target_duration_s"),
        "bgm_seed_duration_s": existing.get("bgm_seed_duration_s"),
        "bgm_loop_count": existing.get("bgm_loop_count"),
        "bgm_replaces": existing.get("bgm_replaces"),
        "voices": voices,
        "sfx": existing.get("sfx", []),
        "total_duration_s": round(sum(row["duration_s"] for row in voices), 3),
    }

    if args.dry_run:
        print(f"DRY voices={len(voices)} total={meta['total_duration_s']:.3f}s out={out_path}")
        return 0

    voice_out.mkdir(parents=True, exist_ok=True)
    for line_id in ids:
        shutil.copy2(voice_src / f"{line_id}.wav", voice_out / f"{line_id}.wav")
    out_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out_path}: voices={len(voices)} total={meta['total_duration_s']:.3f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
