#!/usr/bin/env python3
"""Synthesize per-line narration WAVs with a local VOICEVOX engine.

Input layout is video-local:
  videos/<slug>/voice/all_lines.json      [[line_id, text], ...]
  videos/<slug>/voice/tts_fixes.json      optional replacements
  videos/<slug>/voice/synth_settings.json optional engine/voice settings

Per-line voices: "voice_overrides" in synth_settings.json lists entries with "prefix", "speed_scale" and either
"speaker" (style id) or "character" + "style" (names, resolved through the engine's /speakers, since ids can
change between engine versions). The first entry whose prefix the line id starts with wins. Shorts use
{"prefix": "hook-", "character": "ずんだもん", "style": "ささやき", "speed_scale": 1.32}.

Output layout:
  videos/<slug>/project/assets/voice/src/<line_id>.wav
  videos/<slug>/voice/words/<line_id>.json
  videos/<slug>/voice/synth_manifest.json
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave

DEFAULTS = {
    "engine_url": "http://127.0.0.1:50021",
    "speaker": 3,
    "speed_scale": 1.32,
    "pre_phoneme_length": 0.12,
    "post_phoneme_length": 0.18,
    "sample_rate": 44100,
    "target_lufs": -16.0,
    "accent_merges": [],
    "voice_overrides": [],
}


def resolve_override_speakers(settings: dict, base: str, dry_run: bool):
    rules = [r for r in settings.get("voice_overrides") or [] if "speaker" not in r]
    if not rules or dry_run:
        return
    with urllib.request.urlopen(base + "/speakers") as res:
        speakers = json.loads(res.read())
    for rule in rules:
        chara = next((sp for sp in speakers if sp["name"] == rule["character"]), None)
        style = next((st for st in (chara or {}).get("styles", []) if st["name"] == rule["style"]), None)
        if style is None:
            known = [f"{st['name']}={st['id']}" for st in (chara or {}).get("styles", [])]
            raise SystemExit(f"voice_overrides: {rule['character']} / {rule['style']} not found in /speakers ({' '.join(known) or 'no such character'})")
        rule["speaker"] = int(style["id"])


def voice_for(line_id: str, settings: dict) -> tuple[int, float]:
    for rule in settings.get("voice_overrides") or []:
        if line_id.startswith(rule["prefix"]):
            if "speaker" not in rule:  # dry run: names not resolved
                return rule.get("style", "?"), float(rule.get("speed_scale", settings["speed_scale"]))
            return int(rule["speaker"]), float(rule.get("speed_scale", settings["speed_scale"]))
    return int(settings["speaker"]), float(settings["speed_scale"])


def load_json(path: pathlib.Path, default=None):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def line_iter(data):
    for row in data:
        if isinstance(row, (list, tuple)) and len(row) >= 2:
            yield str(row[0]), str(row[1])
        elif isinstance(row, dict) and "id" in row and "text" in row:
            yield str(row["id"]), str(row["text"])
        else:
            raise ValueError(f"unsupported line row: {row!r}")


def post_json(base: str, path: str, data=None, **params):
    url = base + path + "?" + urllib.parse.urlencode(params)
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as res:
        return res.read()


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


def normalize_loudness(raw: pathlib.Path, out: pathlib.Path, target_lufs: float):
    current = measure_lufs(raw)
    gain = target_lufs - current
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(raw),
            "-af",
            f"volume={gain:.2f}dB,alimiter=limit=0.89",
            str(out),
        ],
        check=True,
    )


def merge_accents(query: dict, merges: list[dict], base: str, speaker: int):
    phrases = query["accent_phrases"]
    changed = False
    for rule in merges:
        left = rule.get("left")
        right_prefix = rule.get("right_prefix", "")
        accent = int(rule.get("accent", 1))
        for i in range(len(phrases) - 1):
            left_text = "".join(m["text"] for m in phrases[i]["moras"])
            right_text = "".join(m["text"] for m in phrases[i + 1]["moras"])
            if left_text == left and right_text.startswith(right_prefix) and not phrases[i].get("pause_mora"):
                phrases[i]["moras"] += phrases[i + 1]["moras"]
                phrases[i]["accent"] = accent
                phrases[i]["pause_mora"] = phrases[i + 1].get("pause_mora")
                del phrases[i + 1]
                changed = True
                break
    if changed:
        payload = post_json(base, "/mora_data", phrases, speaker=speaker)
        query["accent_phrases"] = json.loads(payload)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("prefixes", nargs="*", help="line id prefixes or exact ids to synthesize")
    ap.add_argument("--lines", default="voice/all_lines.json")
    ap.add_argument("--settings", default="voice/synth_settings.json")
    ap.add_argument("--engine-url")
    ap.add_argument("--speaker", type=int)
    ap.add_argument("--speed", type=float)
    ap.add_argument("--target-lufs", type=float)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_intermixed_args(argv)

    video_dir = args.video_dir.resolve()
    settings = dict(DEFAULTS)
    settings.update(load_json(video_dir / args.settings, {}) or {})
    for key, value in {
        "engine_url": args.engine_url,
        "speaker": args.speaker,
        "speed_scale": args.speed,
        "target_lufs": args.target_lufs,
    }.items():
        if value is not None:
            settings[key] = value

    lines_path = video_dir / args.lines
    rows = load_json(lines_path)
    if rows is None:
        raise FileNotFoundError(lines_path)
    fixes = load_json(video_dir / "voice/tts_fixes.json", {}) or {}
    selected = set(args.prefixes or [])

    out_dir = video_dir / "project/assets/voice/src"
    words_dir = video_dir / "voice/words"
    if not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)
        words_dir.mkdir(parents=True, exist_ok=True)

    base = settings["engine_url"].rstrip("/")
    resolve_override_speakers(settings, base, args.dry_run)
    pre = float(settings["pre_phoneme_length"])
    post = float(settings["post_phoneme_length"])
    sample_rate = int(settings["sample_rate"])
    target_lufs = float(settings["target_lufs"])

    manifest = []
    for line_id, original_text in line_iter(rows):
        if selected and line_id not in selected and line_id[:3] not in selected:
            continue
        text = original_text
        for old, new in fixes.get(line_id, []) + fixes.get("*", []):
            text = text.replace(old, new)
        if args.dry_run:
            print(f"DRY {line_id} speaker={voice_for(line_id, settings)[0]} speed={voice_for(line_id, settings)[1]}: {text}")
            continue

        speaker, speed = voice_for(line_id, settings)
        query = json.loads(post_json(base, "/audio_query", speaker=speaker, text=text))
        merge_accents(query, settings.get("accent_merges", []), base, speaker)
        query.update(
            speedScale=speed,
            prePhonemeLength=pre,
            postPhonemeLength=post,
            outputSamplingRate=sample_rate,
            outputStereo=False,
        )
        wav_bytes = post_json(base, "/synthesis", query, speaker=speaker)
        raw = out_dir / f"{line_id}.raw.wav"
        final = out_dir / f"{line_id}.wav"
        raw.write_bytes(wav_bytes)
        normalize_loudness(raw, final, target_lufs)
        raw.unlink()

        cursor = pre / speed
        words = []
        for phrase in query["accent_phrases"]:
            start = cursor
            for mora in phrase["moras"]:
                cursor += ((mora.get("consonant_length") or 0) + mora["vowel_length"]) / speed
            words.append(
                {
                    "text": "".join(m["text"] for m in phrase["moras"]),
                    "start": round(start, 3),
                    "end": round(cursor, 3),
                }
            )
            if phrase.get("pause_mora"):
                cursor += phrase["pause_mora"]["vowel_length"] / speed

        with wave.open(str(final)) as wav:
            duration = wav.getnframes() / wav.getframerate()
        word_doc = {
            "id": line_id,
            "tts_text": text,
            "kana": query.get("kana", ""),
            "duration_s": round(duration, 3),
            "words": words,
        }
        (words_dir / f"{line_id}.json").write_text(json.dumps(word_doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        manifest.append({"id": line_id, "duration_s": round(duration, 3), "text": text, "speaker": speaker, "speed_scale": speed})
        print(f"{line_id} {duration:.2f}s speaker={speaker} speed={speed}")

    if not args.dry_run:
        doc = {
            "engine_url": base,
            "speaker": int(settings["speaker"]),
            "speed_scale": float(settings["speed_scale"]),
            "voice_overrides": settings.get("voice_overrides") or [],
            "target_lufs": target_lufs,
            "lines": manifest,
            "total_s": round(sum(row["duration_s"] for row in manifest), 3),
        }
        (video_dir / "voice/synth_manifest.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"TOTAL {doc['total_s']:.2f}s lines={len(manifest)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
