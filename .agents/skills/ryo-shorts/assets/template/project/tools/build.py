#!/usr/bin/env python3
"""Build index.html + compositions/*.html of a vertical short (1080x1920) from timeline.config.json and audio_meta.json.

Each cut's length comes from the real voice durations (lead + lines + gaps + tail), frame-aligned.
Scene sources (scenes-src/<cut>.html) use placeholders, written the same way as the script's 効果音 cues:
  {{c02-01}}               cut-local start (s) of that voice line
  {{c02-01.end}}           cut-local end (s) of that line
  {{c02-01「デキマセン」}}   cut-local start of the first word of that line whose kana starts with デキマセン
  {{@dur}} / {{@id}}       cut duration (s) / cut id
  /*@shorts*/ /*@shorts-js*/  replaced by scenes-src/_shorts.css / _shorts.js (shared parts and motion helpers)
So an animation written at {{c02-01「デキマセン」}} starts exactly where plan_sfx.py puts `buzz` @c02-01「デキマセン」.
Also writes timeline.built.json (read by plan_sfx.py and shorts_check.py).
"""
import html
import json
import pathlib
import re
import unicodedata

P = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((P / "timeline.config.json").read_text())
meta = json.loads((P / "audio_meta.json").read_text())
voices = {v["id"]: v for v in meta["voices"]}
W, H, FPS, GAP = cfg.get("width", 1080), cfg.get("height", 1920), cfg["fps"], cfg["gap"]
r3 = lambda x: round(x + 1e-9, 3)

t = 0.0
scenes, lines_abs = [], {}
for sc in cfg["scenes"]:
    start, local, cur = t, {}, sc.get("lead", 0.15)
    for i, lid in enumerate(sc["lines"]):
        if i > 0:
            cur += sc.get("gaps", {}).get(lid, GAP)
        local[lid] = r3(cur)
        lines_abs[lid] = (r3(start + cur), voices[lid]["duration_s"], sc["id"])
        cur += voices[lid]["duration_s"]
    dur = round((cur + sc.get("tail", 0.25) + sc.get("extra", 0)) * FPS) / FPS
    scenes.append({**sc, "start": r3(start), "dur": r3(dur), "local": local})
    t = start + dur
TOTAL = r3(t)
shorts_css = (P / "scenes-src/_shorts.css").read_text()
# markers let shorts_check skip the helper definitions when it reads motion times
shorts_js = "/*shorts-js:start*/\n" + (P / "scenes-src/_shorts.js").read_text() + "    /*shorts-js:end*/"


def cue(sc, key):
    if key == "@dur":
        return sc["dur"]
    if key == "@id":
        return sc["id"]
    m = re.fullmatch(r"([a-z0-9]+-\d+)(\.end)?(?:「(.+)」)?", key)
    if not m or m.group(1) not in sc["local"]:
        raise SystemExit(f"{sc['id']}: unknown cue {{{{{key}}}}} (lines of this cut: {' '.join(sc['local'])})")
    lid = m.group(1)
    if m.group(2):
        return r3(sc["local"][lid] + voices[lid]["duration_s"])
    if m.group(3):
        hit = next((w for w in voices[lid]["words"] if w["text"].startswith(m.group(3))), None)
        if hit is None:
            raise SystemExit(f"{sc['id']}: {lid} has no word starting with 「{m.group(3)}」: {' '.join(w['text'] for w in voices[lid]['words'])}")
        return r3(sc["local"][lid] + hit["start"])
    return sc["local"][lid]


(P / "compositions").mkdir(exist_ok=True)
for sc in scenes:
    src = (P / sc["src"]).read_text().replace("/*@shorts*/", shorts_css).replace("/*@shorts-js*/", shorts_js)
    out = re.sub(r"\{\{([^{}]+)\}\}", lambda m: str(cue(sc, m.group(1))), src)
    (P / "compositions" / f"{sc['id']}.html").write_text(out)

CAP_MAX = 28  # 56px で 1 行 14 字前後、2 行まで


def split_caption(text):
    if len(text) <= CAP_MAX:
        return [text]
    parts, cur = [], ""
    for piece in re.split(r"(?<=[、。！？])", text):
        if cur and len(cur) + len(piece) > CAP_MAX:
            parts.append(cur)
            cur = ""
        cur += piece
    if cur:
        parts.append(cur)
    return parts


def caption_width(text):
    """Approximate caption width in full-width characters; Latin letters are narrower."""
    return sum(1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.55 for ch in text)


def cap_markup(text):
    """Escape, and break a long caption at the 、 nearest its middle so a word is not split across lines."""
    if len(text) <= 14:
        return html.escape(text)
    cands = [i + 1 for i, ch in enumerate(text) if ch in "、。" and 4 <= i < len(text) - 3]
    if not cands:
        runs = [m for m in re.finditer(r"[A-Za-z0-9:_-]+", text) if caption_width(m.group(0)) > 14]
        if not runs:
            return html.escape(text)
        run = max(runs, key=lambda m: caption_width(m.group(0)))
        camel = [i for i in range(run.start() + 1, run.end()) if text[i].isupper() and text[i - 1].islower()]
        camel = [i for i in camel if caption_width(text[run.start():i]) <= 14 and caption_width(text[i:run.end()]) <= 14]
        if not camel:
            return html.escape(text)
        middle = caption_width(run.group(0)) / 2
        i = min(camel, key=lambda i: abs(caption_width(text[run.start():i]) - middle))
        return html.escape(text[:i]) + "<br>" + html.escape(text[i:])
    i = min(cands, key=lambda i: abs(i - len(text) / 2))
    return html.escape(text[:i]) + "<br>" + html.escape(text[i:])


caps = []
ids = list(lines_abs)
for i, lid in enumerate(ids):
    st, d, sid = lines_abs[lid]
    end = st + d + 0.3  # hold briefly after the line; if the next line starts within 1 s, hand over at its start
    if i + 1 < len(ids) and lines_abs[ids[i + 1]][0] - (st + d) < 1.0:
        end = max(st + d, lines_abs[ids[i + 1]][0])
    parts = split_caption(cfg["captions"][lid])
    tot, cur = sum(len(x) for x in parts), st
    for k, x in enumerate(parts):
        seg_end = end if k == len(parts) - 1 else cur + d * len(x) / tot
        caps.append((f"{lid}-{k}", r3(cur), r3(seg_end - cur), x))
        cur = seg_end

hosts = "\n".join(
    f'      <div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" '
    f'data-start="{sc["start"]}" data-duration="{sc["dur"]}" data-track-index="1" data-width="{W}" data-height="{H}" style="z-index:10"></div>'
    for sc in scenes)
cap_html = "\n".join(
    f'      <div id="cap-{lid}" class="clip cap" data-start="{st}" data-duration="{d}" data-track-index="4" data-track-kind="captions"><span><em>{cap_markup(x)}</em></span></div>'
    for lid, st, d, x in caps)
vo_html = "\n".join(
    f'      <audio id="vo-{lid}" src="{voices[lid]["path"]}" data-start="{lines_abs[lid][0]}" data-duration="{voices[lid]["duration_s"]}" data-track-index="6" data-volume="1"></audio>'
    for lid in ids)
sfx_html = f'      <audio id="sfx" src="assets/sfx/bed.wav" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-volume="1"></audio>'

index = f'''<!doctype html>
<html lang="ja" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Noto Sans JP"; src: url("assets/fonts/NotoSansJP-VF.ttf") format("truetype"); font-weight: 100 900; font-style: normal; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #F5F7FA; }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: "Noto Sans JP", sans-serif; }}
      #bg {{ position: absolute; inset: 0; background: #F5F7FA; z-index: 0; }}
      .cap {{ z-index: 31; }}
      .cap span {{ position: absolute; left: 192px; right: 192px; top: 1040px; height: 200px; display: flex; align-items: center; justify-content: center; text-align: center; }}
      .cap em {{ font-style: normal; font-size: 48px; font-weight: 900; color: #fff; line-height: 1.32; background: rgba(35,47,62,.92); border-radius: 18px;
                padding: 8px 12px; text-wrap: balance; -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <div id="bg"></div>
{hosts}
{cap_html}
{vo_html}
{sfx_html}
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
summary = {"total_s": TOTAL, "chapters": [], "scenes": [{"id": s["id"], "start": s["start"], "dur": s["dur"]} for s in scenes],
           "lines": {k: {"start": v[0], "dur": v[1]} for k, v in lines_abs.items()}}
(P / "timeline.built.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
print(" ".join(f"{s['id']}={s['dur']:g}s" for s in scenes), f"TOTAL {TOTAL}s")
