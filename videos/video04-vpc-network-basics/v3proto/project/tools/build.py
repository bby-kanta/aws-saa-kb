#!/usr/bin/env python3
"""Build index.html + compositions/*.html from timeline.config.json and audio_meta.json.

Each scene's length comes from the real voice durations (lead + lines + gaps + tail),
so editing narration only needs: re-synth voice -> run audio engine -> run this.
Scene sources (scenes-src/*.html) use placeholders:
  {{s02-03}}      scene-local start (s) of that voice line
  {{s02-03.end}}  scene-local end (s) of that voice line
  {{@dur}}        scene duration (s)
  {{@id}}         scene id
  /*@common*/     replaced by scenes-src/_common.css
"""
import json, re, subprocess, pathlib, html
P = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((P / "timeline.config.json").read_text())
meta = json.loads((P / "audio_meta.json").read_text())
voices = {v["id"]: v for v in meta["voices"]}
GAP = cfg["gap"]
r3 = lambda x: round(x + 1e-9, 3)

t = 0.0
scenes, lines_abs = [], {}
for sc in cfg["scenes"]:
    start = t
    local = {}
    if sc.get("fixed"):
        dur = sc["fixed"]
    else:
        cur = sc.get("lead", 0.5)
        for i, lid in enumerate(sc["lines"]):
            if i > 0:
                cur += sc.get("gaps", {}).get(lid, GAP)
            local[lid] = r3(cur)
            lines_abs[lid] = (r3(start + cur), voices[lid]["duration_s"], sc["id"])
            cur += voices[lid]["duration_s"]
        dur = cur + sc.get("tail", 1.0) + sc.get("extra", 0)
    dur = round(dur * cfg["fps"]) / cfg["fps"]  # frame-align
    scenes.append({**sc, "start": r3(start), "dur": r3(dur), "local": local})
    t = start + dur
TOTAL = r3(t)

# host durations: a scene may extend underneath the following overlay scene
for i, sc in enumerate(scenes):
    sc["host_dur"] = sc["dur"]
    if sc.get("extend_under"):
        nxt = next(s for s in scenes if s["id"] == sc["extend_under"])
        sc["host_dur"] = r3(nxt["start"] + nxt["dur"] - sc["start"])

# compositions
(P / "compositions").mkdir(exist_ok=True)
for sc in scenes:
    src = (P / sc["src"]).read_text().replace("/*@common*/", (P / "scenes-src/_common.css").read_text()).replace("{{>defs}}", (P / "scenes-src/_defs.svg.txt").read_text())
    def rep(m):
        k = m.group(1)
        if k == "@dur":
            return str(sc["host_dur"])
        if k == "@id":
            return sc["id"]
        if k.endswith(".end"):
            lid = k[:-4]
            return str(r3(sc["local"][lid] + voices[lid]["duration_s"]))
        if k not in sc["local"]:
            raise SystemExit(f"{sc['id']}: unknown cue {k}")
        return str(sc["local"][k])
    out = re.sub(r"\{\{([@\w.-]+)\}\}", rep, src)
    (P / "compositions" / f"{sc['id']}.html").write_text(out)

CAP_MAX = 56  # 1920px 幅・36px で 2 行に収まる目安（全角）
def split_caption(t):
    if len(t) <= CAP_MAX: return [t]
    sents = [x + "。" for x in t.split("。") if x] if "。" in t[:-1] else [t]
    out = []
    for x in sents:
        if out and len(out[-1]) + len(x) <= CAP_MAX: out[-1] += x
        else: out.append(x)
    res = []
    for x in out:
        while len(x) > CAP_MAX:
            cands = [i for i, ch in enumerate(x) if ch == "、" and 8 <= i < len(x) - 6]
            if not cands: break
            mid = len(x) / 2 if len(x) <= 2 * CAP_MAX else CAP_MAX * 0.9
            i = min(cands, key=lambda i: abs(i - mid)) + 1
            res.append(x[:i]); x = x[i:]
        res.append(x)
    return res

# captions: show from line start until the next line in the scene starts (if close), else end + 0.4
caps = []
ids = list(lines_abs.keys())
for i, lid in enumerate(ids):
    st, d, sid = lines_abs[lid]
    end = st + d + 0.4
    if i + 1 < len(ids) and lines_abs[ids[i + 1]][2] == sid:
        nst = lines_abs[ids[i + 1]][0]
        if nst - (st + d) < 1.2:
            end = nst
    parts = split_caption(cfg["captions"][lid])
    if len(parts) == 1:
        caps.append((lid, r3(st), r3(end - st), parts[0]))
    else:
        tot = sum(len(x) for x in parts); cur = st
        for k, x in enumerate(parts):
            seg = d * len(x) / tot
            e2 = (end if k == len(parts) - 1 else cur + seg)
            caps.append((f"{lid}-{k}", r3(cur), r3(e2 - cur), x)); cur += seg

# BGM ducking lane via HyperFrames media-use audio-duck.mjs (speech spans from audio_meta words)
bgm = cfg.get("bgm")
lane_attr = ""
if bgm and (P / bgm["src"]).exists():
    duck = bgm["speech_volume"] / bgm["idle_volume"]
    duck_tool = pathlib.Path("/workspace/tools/hyperframes-media-use/scripts/audio-duck.mjs")
    if duck_tool.exists():
        offsets = ",".join(f"{lid}={lines_abs[lid][0]}" for lid in ids)
        r = subprocess.run(["node", str(duck_tool),
                            "--meta", str(P / "audio_meta.json"), "--target", "#bgm",
                            "--offsets", offsets, "--duck", f"{duck:.4f}", "--json"],
                           capture_output=True, text=True, env={"PATH": "/usr/bin:/usr/local/bin:/bin", "DO_NOT_TRACK": "1", "CI": "1"})
        if r.returncode != 0:
            raise SystemExit("audio-duck failed: " + r.stderr + r.stdout)
        lane = json.loads(r.stdout)["lane"]
    else:
        points = [{"t": 0, "v": 1}]
        for lid in ids:
            st, d, _sid = lines_abs[lid]
            points.extend([
                {"t": r3(st), "v": 1},
                {"t": r3(st + 0.15), "v": round(duck, 4)},
                {"t": r3(st + d + 0.35), "v": round(duck, 4)},
                {"t": r3(st + d + 0.75), "v": 1},
            ])
        points.sort(key=lambda x: x["t"])
        lane = {"version": 1, "lanes": [{"target": "volume", "points": points}]}
    lane_attr = html.escape(json.dumps(lane, separators=(",", ":")), quote=True)

chrome_sc = [s for s in scenes if s.get("chrome")]
chrome_start = chrome_sc[0]["start"]
chrome_end = r3(chrome_sc[-1]["start"] + chrome_sc[-1]["dur"])
cap_end = r3(max(s["start"] + s["dur"] for s in scenes if s["lines"]))
hosts = []
for sc in scenes:
    z = sc.get("z", 20 if sc.get("overlay") else 10)
    hosts.append(f'''      <div id="{sc['id']}" data-composition-id="{sc['id']}" data-composition-src="compositions/{sc['id']}.html"
        data-start="{sc['start']}" data-duration="{sc['host_dur']}" data-track-index="{2 if sc.get('overlay') else 1}"
        data-width="1920" data-height="1080" style="z-index:{z}"></div>''')
cap_html = "\n".join(
    f'      <div id="cap-{lid}" class="clip cap" data-start="{st}" data-duration="{d}" data-track-index="4" data-track-kind="captions"><span>{html.escape(txt)}</span></div>'
    for lid, st, d, txt in caps)
vo_html = "\n".join(
    f'      <audio id="vo-{lid}" src="{voices[lid]["path"]}" data-start="{lines_abs[lid][0]}" data-duration="{voices[lid]["duration_s"]}" data-track-index="6" data-volume="1"></audio>'
    for lid in ids if voices[lid].get("path"))
bgm_html = ""
if bgm and (P / bgm["src"]).exists():
    bgm_html = (f'      <audio id="bgm" src="{bgm["src"]}" data-start="0" data-duration="{TOTAL}" data-track-index="7" '
                f'data-volume="{bgm["idle_volume"]}" data-fade-in="1.5" data-fade-out="2.5" data-automation="{lane_attr}"></audio>')

index = f'''<!doctype html>
<html lang="ja" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Noto Sans JP"; src: url("assets/fonts/NotoSansJP-VF.ttf") format("truetype"); font-weight: 100 900; font-style: normal; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #F5F7FA; }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: "Noto Sans JP", sans-serif; }}
      #bg {{ position: absolute; inset: 0; background: #F5F7FA; z-index: 0; }}
      #topbar {{ z-index: 30; }}
      #topbar .bar {{ position: absolute; left: 0; right: 0; top: 0; height: 72px; background: #232F3E; color: #fff; display: flex; align-items: center; padding: 0 40px; font-size: 28px; font-weight: 700; letter-spacing: 0.02em; }}
      #topbar .bar b {{ color: #F5A15F; font-weight: 800; margin-right: 18px; }}
      #capband {{ z-index: 30; }}
      #capband .band {{ position: absolute; left: 0; right: 0; bottom: 0; height: 120px; background: rgba(255,255,255,0.97); border-top: 2px solid #232F3E; }}
      .cap {{ z-index: 31; text-wrap: balance; }}
      .cap span {{ position: absolute; left: 80px; right: 80px; bottom: 0; height: 120px; display: flex; align-items: center; justify-content: center; text-align: center; font-size: 36px; font-weight: 700; color: #232F3E; line-height: 1.35; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div id="bg"></div>
{chr(10).join(hosts)}
      <div id="topbar" class="clip" data-start="{chrome_start}" data-duration="{r3(chrome_end - chrome_start)}" data-track-index="3"><div class="bar"><b>AWS解説</b>{cfg.get("topbar","")}</div></div>
      <div id="capband" class="clip" data-start="0" data-duration="{cap_end}" data-track-index="5"><div class="band"></div></div>
{cap_html}
{vo_html}
{bgm_html}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: {TOTAL} }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
(P / "index.html").write_text(index)
def mmss(x):
    x = int(x); return f"{x // 60}:{x % 60:02d}"
chapters = []
for ch in cfg.get("chapters", []):
    at = ch["at"]
    if at in lines_abs:
        tt = lines_abs[at][0] - ch.get("before", 0.6)
    else:
        tt = next(s["start"] for s in scenes if s["id"] == at)
    chapters.append({"title": ch["title"], "script": ch.get("script", ""), "t": r3(max(0, tt)), "mmss": mmss(max(0, tt))})
summary = {"total_s": TOTAL, "chapters": chapters, "scenes": [{"id": s["id"], "start": s["start"], "dur": s["dur"]} for s in scenes],
           "lines": {k: {"start": v[0], "dur": v[1]} for k, v in lines_abs.items()}}
(P / "timeline.built.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
print(json.dumps(summary["scenes"], ensure_ascii=False), "TOTAL", TOTAL)
