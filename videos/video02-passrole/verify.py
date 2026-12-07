"""完成動画の検証: 整合性・音量・START!! のフル再生・字幕の長さ。"""
import json, subprocess, re, sys, numpy as np
V = "/workspace/hyperframes-aws/video02"
MP4 = f"{V}/renders/video02_full.mp4"
STING = "/workspace/hyperframes-aws/bgm/sfx/opentracks/2355/track1.mp3"
def run(c): return subprocess.run(c, capture_output=True, text=True)
pr = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,duration", "-of", "json", MP4]).stdout)
print(json.dumps(pr, ensure_ascii=False))
built = json.load(open(f"{V}/project/timeline.built.json"))
print("timeline total", built["total_s"], "file", pr["format"]["duration"])
# decode errors
e = run(["ffmpeg", "-v", "error", "-i", MP4, "-f", "null", "-"]).stderr.strip()
print("decode errors:", e[:500] or "none")
# loudness whole
m = run(["ffmpeg", "-hide_banner", "-i", MP4, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
summ = m[m.rfind("Summary:"):]
print(re.sub(r"\s+", " ", summ)[:400])
def pcm(src, ss=None, t=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", src] + (["-t", str(t)] if t else []) + ["-ac", "1", "-ar", "8000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, dtype=np.float32)
st = pcm(STING)
env = lambda x: np.convolve(np.abs(x), np.ones(400) / 400, mode="same")[::80]
plan = json.load(open(f"{V}/sting_plan.json"))["placements"]
for p in plan:
    for name, src in (("bed", f"{V}/project/assets/bgm/bed.wav"), ("mp4", MP4)):
        seg = pcm(src, p["start_s"] - 1.0, p["play_s"] + 2.0)
        # 相関で START!! の位置と一致度（波形）を確認
        n = len(st)
        best = (-1, 0)
        for off in range(0, 2 * 8000, 40):
            s2 = seg[off:off + n]
            if len(s2) < n: break
            c = float(np.dot(s2, st) / (np.linalg.norm(s2) * np.linalg.norm(st) + 1e-9))
            if c > best[0]: best = (c, off)
        off = best[1]
        tail = seg[off + n - 8000: off + n]  # 最後の1秒
        tail_ref = st[-8000:]
        ct = float(np.dot(tail, tail_ref) / (np.linalg.norm(tail) * np.linalg.norm(tail_ref) + 1e-9))
        print(f"{p['scene_id']} {name}: START!! corr={best[0]:.3f} at {p['start_s'] - 1.0 + off / 8000:.2f}s (plan {p['start_s']:.2f}) last-1s corr={ct:.3f}")
# 字幕: 分割後の最大長
html = open(f"{V}/project/index.html").read()
caps = re.findall(r'class="clip cap"[^>]*><span>([^<]*)</span>', html)
L = sorted((len(c), c) for c in caps)[-3:]
print("captions", len(caps), "max len", [x[0] for x in L])
print("set-number check:", "NG" if re.search(r"セット\s*[0-9０-９]|[Ss]et\s*[0-9]", html + "".join(open(f).read() for f in __import__("glob").glob(f"{V}/project/compositions/*.html"))) else "ok")
