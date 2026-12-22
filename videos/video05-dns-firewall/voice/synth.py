#!/usr/bin/env python3
"""Compatibility wrapper for the shared VOICEVOX synthesis tool."""
import pathlib
import subprocess
import sys

SPEAKER = 3
SPEED = 1.32
ENGINE_URL = "http://127.0.0.1:50021"

root = pathlib.Path(__file__).resolve().parent.parent
repo = root.parent.parent
tool = repo / "videos" / "tools" / "synth_voice.py"
cmd = [
    sys.executable,
    str(tool),
    str(root),
    *sys.argv[1:],
    "--engine-url",
    ENGINE_URL,
    "--speaker",
    str(SPEAKER),
    "--speed",
    str(SPEED),
]
raise SystemExit(subprocess.run(cmd).returncode)
