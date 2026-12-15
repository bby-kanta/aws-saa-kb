#!/usr/bin/env python3
"""VOICEVOX synthesis compatibility wrapper.

The implementation is videos/tools/synth_voice.py. This file keeps the per-video
entry point and records the voice settings used for this render.
SPEAKER=3 means VOICEVOX ずんだもん ノーマル; the speed scale is 1.32.
Usage: python3 voice/synth.py [scene prefixes...]
"""
import pathlib
import subprocess
import sys

SPEAKER = 3
SPEED = 1.32

root = pathlib.Path(__file__).resolve().parent.parent
tool = root.parent / "tools" / "synth_voice.py"
cmd = [sys.executable, str(tool), str(root), "--lines", "voice/all_lines.json", "--settings", "voice/synth_settings.json"]
if len(sys.argv) > 1:
    cmd.extend(sys.argv[1:])
raise SystemExit(subprocess.run(cmd).returncode)
