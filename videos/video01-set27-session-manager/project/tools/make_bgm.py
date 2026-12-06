#!/usr/bin/env python3
"""OpenTracks の mp3 → assets/bgm/bed.wav（全尺ループ＋クロスフェード、最後フェードアウト、-16 LUFS）。
usage: python3 tools/make_bgm.py   （timeline.built.json の total_s を使う。build.py を先に一度実行）"""
import json, math, subprocess, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
SRC = P / "assets/bgm/opentracks/track2.mp3"
OUT = P / "assets/bgm/bed.wav"
total = json.loads((P / "timeline.built.json").read_text())["total_s"] + 1.0
XF = 3.0
# 前後の無音を切った 1 周分
one = P / "assets/bgm/opentracks/_one.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-af",
                "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                "-ar", "44100", "-ac", "2", str(one)], check=True)
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(one)], capture_output=True, text=True).stdout)
n = math.ceil((total - XF) / (d - XF)) + 1
inputs = sum([["-i", str(one)] for _ in range(n)], [])
chain, last = [], "[0:a]"
for i in range(1, n):
    lab = f"[x{i}]"
    chain.append(f"{last}[{i}:a]acrossfade=d={XF}:c1=tri:c2=tri{lab}")
    last = lab
chain.append(f"{last}atrim=0:{total:.3f},afade=t=out:st={total - 5:.3f}:d=5,loudnorm=I=-16:TP=-2:LRA=11[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", "[out]", "-ar", "44100", "-ac", "2", str(OUT)], check=True)
one.unlink()
print(f"one loop {d:.2f}s x{n} -> {OUT.name} {total:.2f}s")
