#!/usr/bin/env python3
"""video_check: rule check for HyperFrames explainer videos. READ-ONLY: never writes, moves or deletes.

Location: knowledge base .agents/skills/ryo-hyperframes/scripts/video_check.py (single file; the helper that runs
hyperframes check / overflow_check / content_check is included below, so it also works when piped to stdin).

Usage (from a checkout of the knowledge base):
  python3 .agents/skills/ryo-hyperframes/scripts/video_check.py --stage pre-render  [--root DIR] [--kb DIR] [--all]
  python3 .agents/skills/ryo-hyperframes/scripts/video_check.py --stage pre-upload  [--root DIR] [--kb DIR] [--all]
Usage (from the knowledge base clone, origin/main version, without checking out):
  git -C <kb> show origin/main:.agents/skills/ryo-hyperframes/scripts/video_check.py | python3 - --stage pre-render [--root DIR]
  git -C <kb> show origin/main:.agents/skills/ryo-hyperframes/scripts/video_check.py | python3 - --stage pre-upload [--root DIR]
  --root DIR : folder that holds videoNN/ (default: $VIDEO_CHECK_ROOT or /workspace/hyperframes-aws)
  --kb DIR   : knowledge base clone whose origin/main holds overflow_check.mjs / content_check.py
               (default: $VIDEO_CHECK_KB, else the repository this file is in, else /home/box/study/aws-saa-kb)
  --stage pre-upload (default, also for the 3-day watch): the newest video is finished; youtube_description.txt etc. must exist.
  --stage pre-render : run before the full render; post-render files (youtube_description.txt) may be missing, 0 full renders allowed.
  Re-render approved by the owner: append one line "YYYY-MM-DD reason" to videoNN/rerender_ok.txt; each line allows one more full render.
  Newest folder may hold at most 1 full mp4 + 1 trial mp4 (trial = "trial/preview/sample" in the name, or shorter than 5 min).
  default scope: video-specific checks run on the newest videoNN only
  --all  : run them on every videoNN (older videos predate some rules, so FAILs there are historical)
Exit 0 = no FAIL, 1 = at least one FAIL.
"""
import argparse, json, os, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv"}
AUDIO_EXT = {".wav", ".mp3", ".ogg", ".m4a", ".flac"}
SET_NO = re.compile(r"(?<![/A-Za-z0-9_])(セット|set)\s*[0-9０-９]+(?![A-Za-z0-9_])", re.I)
RESULTS = []

def rec(status, rule, video, msg):
    RESULTS.append((status, rule, video, msg))

def video_dirs(root):
    return sorted((p for p in root.glob("video[0-9]*") if p.is_dir()), key=lambda p: int(re.sub(r"\D", "", p.name)))

def jload(p):
    return json.loads(p.read_text(encoding="utf-8"))

def dur_s(text):
    m = re.search(r"(?:(\d+)m\s*)?([\d.]+)s video", text)
    return int(m.group(1) or 0) * 60 + float(m.group(2)) if m else None

TRIAL_NAME = re.compile(r"trial|preview|sample", re.I)
STAGE = "pre-upload"

def log_outputs(v):
    """{output filename: duration_s} from all render logs (survives deletion of the mp4)."""
    out = {}
    for log in sorted((v / "renders").glob("*.log")):
        t = log.read_text(errors="replace")
        for m in re.finditer(r"◇\s+(\S+\.(?:mp4|mov|webm))\n\s+[\d.]+ MB · ([^\n]*?video)", t):
            d = dur_s(m.group(2))
            if d: out[Path(m.group(1)).name] = d
    return out

def video_files(v):
    return [p for p in v.rglob("*") if p.suffix.lower() in VIDEO_EXT and "node_modules" not in p.parts]

def probe_s(p):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                           capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip())
    except Exception:
        return None

def is_trial(name, dur):
    return bool(TRIAL_NAME.search(name)) or (dur is not None and dur < 300)

# R1 full renders: pre-upload/watch <= 1 per video; pre-render = 0 in the newest (a full render would be the 2nd)
def check_renders(v, newest):
    outs = log_outputs(v)
    for p in video_files(v):                      # mp4 on disk without a log still counts
        outs.setdefault(p.name, probe_s(p))
    full = sorted(n for n, d in outs.items() if not is_trial(n, d))
    limit = 0 if (STAGE == "pre-render" and v == newest) else 1
    ok = v / "rerender_ok.txt"                    # one line per re-render the owner approved: "YYYY-MM-DD reason"
    extra = len([l for l in ok.read_text().splitlines() if l.strip()]) if ok.exists() else 0
    limit += extra
    msg = f"{len(full)} full render(s){': ' + ', '.join(full) if full else ''}; limit {limit} ({STAGE}{f', +{extra} approved in rerender_ok.txt' if extra else ''})"
    rec("FAIL" if len(full) > limit else "PASS", "R1 full-render limit", v.name, msg)

# R2 older videos hold no leftover videos/assets; newest holds at most 1 full + 1 trial
def check_leftovers(v, newest):
    vids = video_files(v)
    assets = [p for p in (v / "project" / "assets").rglob("*") if p.is_file()] if (v / "project" / "assets").exists() else []
    if v != newest:
        bad = [str(p.relative_to(v)) for p in vids + assets]
        (rec("FAIL", "R2 old-video leftovers", v.name, f"{len(bad)} leftover files, e.g. {bad[:2]}") if bad
         else rec("PASS", "R2 old-video leftovers", v.name, "no video files, project/assets empty"))
        return
    logs = log_outputs(v)
    trial = [p.name for p in vids if is_trial(p.name, logs.get(p.name) or probe_s(p))]
    full = [p.name for p in vids if p.name not in trial]
    ok = len(full) <= 1 and len(trial) <= 1
    rec("PASS" if ok else "FAIL", "R2 newest video files", v.name,
        f"full {full}, trial {trial} (max 1 each); assets {len(assets)} files (kept until next video)")

# R3 no BGM sample audio left in shared bgm/samples
def check_samples(root):
    s = root / "bgm" / "samples"
    left = [p.name for p in s.rglob("*") if p.suffix.lower() in AUDIO_EXT] if s.exists() else []
    (rec("FAIL", "R3 bgm sample audio", "-", f"{left}") if left else rec("PASS", "R3 bgm sample audio", "-", "none"))

# R4 set numbers never appear in title / narration / screen / description
def text_targets(v):
    fs = [v / "youtube_description.txt", v / "youtube.md", v / "script.md", v / "voice" / "all_lines.json",
          v / "project" / "timeline.built.json"]
    fs += sorted((v / "project" / "compositions").glob("*.html")) + sorted((v / "thumbnail-src").glob("*.html"))
    return [f for f in fs if f.exists()]

def check_setno(v):
    hits = []
    for f in text_targets(v):
        for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            m = SET_NO.search(line)
            if m:
                hits.append(f"{f.relative_to(v)}:{i} '{m.group(0)}'")
    (rec("FAIL", "R4 no set number", v.name, f"{len(hits)} hits, e.g. {hits[:3]}") if hits
     else rec("PASS", "R4 no set number", v.name, f"{len(text_targets(v))} files scanned, 0 hits"))

# R5 every used BGM (+ START!! + VOICEVOX) is credited in the description; no extra BGM credits
def check_credits(v):
    d = v / "youtube_description.txt"
    if not d.exists():
        return rec("SKIP", "R5 credits", v.name, "no youtube_description.txt")
    desc = d.read_text()
    if (v / "bgm_playlist.json").exists():
        want = [i["credit"] for i in jload(v / "bgm_playlist.json")["items"]]
    elif (v / "bgm_choice.json").exists():
        want = [jload(v / "bgm_choice.json")["credit"]]
    else:
        return rec("SKIP", "R5 credits", v.name, "no bgm_playlist.json / bgm_choice.json")
    if (v / "sting_plan.json").exists():
        want.append(jload(v / "sting_plan.json")["credit"])
    missing = [c[:40] for c in want if c not in desc]
    if "VOICEVOX:ずんだもん" not in desc:
        missing.append("VOICEVOX:ずんだもん")
    extra = [l[:40] for l in desc.splitlines() if l.startswith("BGM") and l not in want]
    (rec("FAIL", "R5 credits", v.name, f"missing {missing} extra {extra}") if missing or extra
     else rec("PASS", "R5 credits", v.name, f"{len(want)} BGM credits + VOICEVOX present, none extra"))

# R6 structure: Q1..QN (N >= 5; N may be more than 5, e.g. video04 has 11) each with 正解, consecutive numbers,
#   each Qn chapter before Q(n+1); title first, まとめ last; description chapters == timeline; title has ｜
def check_structure(v):
    b, d = v / "project" / "timeline.built.json", v / "youtube_description.txt"
    if not b.exists():
        return rec("SKIP", "R6 structure", v.name, "timeline.built.json missing")
    if not d.exists():
        d = None
    ch = jload(b)["chapters"]; titles = [c["title"] for c in ch]; errs = []
    if "タイトル" not in titles[0]: errs.append("first chapter not タイトル")
    if "まとめ" not in titles[-1]: errs.append("last chapter not まとめ")
    first_q = next((i for i, t in enumerate(titles) if t.startswith("Q1")), None)
    if first_q is None or not any("事前学習" in t for t in titles[:first_q + 1]): errs.append("事前学習 not before Q1")
    qnums = [int(m.group(1)) for t in titles for m in [re.match(r"Q(\d+)(?:[ ：]|$)", t)] if m]
    nq = max(qnums) if qnums else 0
    if nq < 5: errs.append(f"fewer than 5 questions (found Q{nq})" if nq else "no questions")
    for n in range(1, max(nq, 5) + 1):
        if not any(re.match(rf"Q{n}[ ：]", t) for t in titles): errs.append(f"Q{n} missing")
        if not any(re.match(rf"Q{n} 正解", t) for t in titles): errs.append(f"Q{n} 正解 missing")
    # question blocks must come in order Q1, Q2, ... (no going back to an earlier question)
    seq = [n for n in qnums]
    if any(b < a for a, b in zip(seq, seq[1:])): errs.append("question chapters out of order")
    if d is None:
        if not ch or ch[0]["mmss"] != "0:00": errs.append("first chapter not at 0:00")
    else:
        dl = [l for l in d.read_text().splitlines() if re.match(r"\d+:\d\d ", l)]
        if dl != [f'{c["mmss"]} {c["title"]}' for c in ch]: errs.append("description chapters != timeline chapters")
        if not dl or not dl[0].startswith("0:00"): errs.append("chapters do not start at 0:00")
    title = None
    if (v / "youtube.md").exists():
        m = re.search(r"## タイトル\s+(.+)", (v / "youtube.md").read_text()); title = m.group(1) if m else ""
    elif (v / "script.md").exists():
        m = re.search(r"タイトル（承認済み）:\s*\*\*(.+?)\*\*", (v / "script.md").read_text()); title = m.group(1) if m else ""
    if title is None or "｜" not in title: errs.append("title lacks ｜ (or title not found)")
    (rec("FAIL", "R6 structure", v.name, "; ".join(errs)) if errs
     else rec("PASS", "R6 structure", v.name, f"{len(ch)} chapters, Q1-Q{max(nq, 5)} + 正解, title/まとめ placement, ｜ title" + (", description==timeline" if d else "; description not written yet")))

# R7 START!! plays in full at every answer reveal (5 placements, 16s, none clipped)
def check_sting(v):
    p = v / "sting_plan.json"
    if not p.exists():
        return rec("SKIP", "R7 START!!", v.name, "no sting_plan.json")
    pl = jload(p)["placements"]; errs = []
    # 期待数 = 動画の問題数（timeline のチャプター「QN」の最大。5問未満は 5 とみなす）。2026-12-13 依頼者 OK（問題数5超でも通るよう修正、ほかはゆるめない）
    nq = 0
    b = v / "project" / "timeline.built.json"
    if b.exists():
        qs = [int(m.group(1)) for c in jload(b).get("chapters", []) for m in [re.match(r"Q(\d+)(?:[ ：]|$)", c.get("title", ""))] if m]
        nq = max(qs) if qs else 0
    exp = max(nq, 5)
    if len(pl) != exp: errs.append(f"{len(pl)} placements, expected {exp}")
    errs += [f'{x["scene_id"]} play_s={x["play_s"]}' for x in pl if x["play_s"] < 16.0]
    errs += [f'{x["scene_id"]} clipped' for x in pl if x["clipped_for_next"]]
    (rec("FAIL", "R7 START!!", v.name, "; ".join(errs)) if errs
     else rec("PASS", "R7 START!!", v.name, f"{len(pl)} placements, full 16.1s, none clipped"))

# R8 narration settings: ずんだもん (speaker 3), speed 1.32
def check_voice(v):
    s = v / "voice" / "synth.py"
    if not s.exists():
        return rec("SKIP", "R8 voice", v.name, "no voice/synth.py")
    t = s.read_text()
    sp = re.search(r"SPEAKER\s*=\s*(\d+)", t); sd = re.search(r"SPEED\s*=\s*([\d.]+)", t)
    ok = sp and sd and sp.group(1) == "3" and abs(float(sd.group(1)) - 1.32) < 0.01
    (rec("PASS", "R8 voice", v.name, "speaker 3, speed 1.32") if ok
     else rec("FAIL", "R8 voice", v.name, f"speaker={sp and sp.group(1)} speed={sd and sd.group(1)}"))

# R9 shared BGM pool and text sources are not deleted
def check_kept(root, vs):
    errs = []
    if not list((root / "bgm" / "opentracks").glob("*/track*.mp3")): errs.append("bgm/opentracks empty")
    if not (root / "bgm" / "sfx" / "opentracks" / "2355" / "track1.mp3").exists(): errs.append("START!! jingle missing")
    newest = vs[-1]
    for v in vs:
        names = ["script.md", "build-notes.md"]
        if not (STAGE == "pre-render" and v == newest): names.append("youtube_description.txt")  # written after render
        for n in names:
            if not (v / n).exists(): errs.append(f"{v.name}/{n} missing")
    (rec("FAIL", "R9 kept files", "-", "; ".join(errs)) if errs else rec("PASS", "R9 kept files", "-", "bgm pool, jingle, scripts/notes present"))

# R10 (pre-render only) inputs the render consumes must exist: composition, timeline, voice, BGM bed, referenced assets
def check_inputs(v, root):
    errs = []
    for n in ("script.md", "voice/synth.py", "voice/all_lines.json", "project/index.html", "project/timeline.built.json"):
        if not (v / n).exists(): errs.append(f"{n} missing")
    if not ((v / "bgm_playlist.json").exists() or (v / "bgm_choice.json").exists()): errs.append("no bgm_playlist.json / bgm_choice.json")
    if (v / "bgm_playlist.json").exists() and not (v / "sting_plan.json").exists(): errs.append("sting_plan.json missing (playlist videos use START!!)")
    idx = v / "project" / "index.html"
    if idx.exists():
        t = idx.read_text(errors="replace")
        refs = {r.split("?")[0].split("#")[0] for r in set(re.findall(r'(?:src|href)=["\']([^"\']+)["\']', t)) | set(re.findall(r'url\(["\']?([^"\')]+)', t))
                if not r.startswith(("http", "data:"))}
        miss = sorted(r for r in refs if not (idx.parent / r).exists())
        if miss: errs.append(f"{len(miss)} referenced assets missing, e.g. {miss[:3]}")
    rec("FAIL" if errs else "PASS", "R10 pre-render inputs", v.name, "; ".join(errs) or "composition, timeline, voice, BGM, referenced assets present")

# R11 (pre-upload) thumbnail: newest video has thumbnail.png (PNG, 1280x720, <= 2MB) and thumbnail.json without set numbers
def check_thumbnail(v):
    rule = "R11 thumbnail"
    if STAGE == "pre-render":
        return rec("SKIP", rule, v.name, "checked at pre-upload")
    png, js = v / "thumbnail.png", v / "thumbnail.json"
    errs, info = [], []
    if not png.exists():
        errs.append("thumbnail.png missing")
    else:
        b = png.read_bytes(); size = len(b)
        if b[:8] != b"\x89PNG\r\n\x1a\n" or b[12:16] != b"IHDR":
            errs.append("thumbnail.png is not a PNG")
        else:
            w, h = struct.unpack(">II", b[16:24]); info.append(f"PNG {w}x{h}")
            if (w, h) != (1280, 720): errs.append(f"thumbnail.png is {w}x{h}, expected 1280x720")
        info.append(f"{size / 1024:.0f}KB")
        if size > 2 * 1024 * 1024: errs.append(f"thumbnail.png is {size / 1024 / 1024:.2f}MB > 2MB")
    if not js.exists():
        errs.append("thumbnail.json missing")
    else:
        try:
            hits = [m.group(0) for m in SET_NO.finditer(js.read_text(encoding="utf-8", errors="replace"))]
        except Exception as e:
            hits = []; errs.append(f"thumbnail.json unreadable: {e}")
        if hits: errs.append(f"set number in thumbnail.json: {hits[:3]}")
        else: info.append("thumbnail.json present, no set number")
    (rec("FAIL", rule, v.name, "; ".join(errs) + (f" ({', '.join(info)})" if info else "")) if errs
     else rec("PASS", rule, v.name, ", ".join(info)))

# ---- R12-R14 shared: diagram camera (camP) analysis. Rule set after video03: video01-video03 predate it ----
from html.parser import HTMLParser
ZOOM_MAX = 2.0
HL_ZOOM = 1.2          # R13: above this zoom a highlight frame (v-hl) must be shown in the same panel
MIN_CAM_DUR = 0.8      # R14: tl.to camera moves last >= 0.8 s
FULL_TOL = 0.01        # R14: "whole diagram" = zoom <= 1.01
CAM_LEGACY_UPTO = 3
NUM = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
VOID_TAGS = {"img", "br", "hr", "input", "meta", "link", "path", "use", "source"}
HELPERS = {  # name: (opacity before, opacity after, fade duration) for the helper definitions used in scenes-src
    "fi": (0.0, 1.0, 0.35), "fa": (0.0, 1.0, 0.35), "pop": (0.0, 1.0, 0.3), "fo": (None, 0.0, 0.3),
}

def _balanced(t, i, op, cl):
    """content between t[i-1]==op and its matching cl; None if unbalanced."""
    d = 1; j = i
    while j < len(t):
        if t[j] == op: d += 1
        elif t[j] == cl:
            d -= 1
            if d == 0: return t[i:j]
        j += 1
    return None

def _split_top(s):
    parts, d, cur = [], 0, ""
    for ch in s:
        if ch in "([{": d += 1
        elif ch in ")]}": d -= 1
        if ch == "," and d == 0: parts.append(cur); cur = ""
        else: cur += ch
    if cur.strip() or parts: parts.append(cur)
    return [p.strip() for p in parts]

def _num(s):
    s = s.strip()
    return float(s) if NUM.match(s) else None

class _Tree(HTMLParser):
    def __init__(s):
        super().__init__(); s.stack = []; s.anc = {}; s.cls = {}; s.style = {}
    def handle_starttag(s, tag, attrs):
        a = dict(attrs); cls = a.get("class", "").split()
        if a.get("id"):
            s.anc[a["id"]] = [x[1] for x in s.stack if x[1]]
            s.cls[a["id"]] = cls; s.style[a["id"]] = a.get("style", "")
        if tag not in VOID_TAGS: s.stack.append((tag, a.get("id")))
    def handle_startendtag(s, tag, attrs):
        s.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS and s.stack: s.stack.pop()
    def handle_endtag(s, tag):
        if tag in VOID_TAGS: return
        for i in range(len(s.stack) - 1, -1, -1):
            if s.stack[i][0] == tag: del s.stack[i:]; break

class _Cues:
    """Resolve {{key}} placeholders to scene-local seconds using timeline.built.json."""
    def __init__(s, v):
        s.scenes, s.lines, s.err = {}, {}, None
        p = v / "project" / "timeline.built.json"
        if not p.exists(): s.err = "timeline.built.json missing"; return
        try:
            b = jload(p); s.scenes = {x["id"]: x for x in b["scenes"]}; s.lines = b["lines"]
        except Exception as e:
            s.err = f"timeline.built.json unreadable: {e}"

    def cue(s, k, sid):
        if k == "@dur":
            if sid in s.scenes: return float(s.scenes[sid]["dur"])
            raise ValueError(f"unknown scene {sid}")
        if k.endswith(".end"):
            lid = k[:-4]
            if lid in s.lines and sid in s.scenes:
                return round(s.lines[lid]["start"] + s.lines[lid]["dur"] - s.scenes[sid]["start"], 3)
            raise ValueError(f"unknown cue {k}")
        if k in s.lines and sid in s.scenes:
            return round(s.lines[k]["start"] - s.scenes[sid]["start"], 3)
        raise ValueError(f"unknown cue {k}")

    def time(s, expr, sid):
        e = expr.strip()
        unresolved = []
        def rep(m):
            try: return repr(s.cue(m.group(1), sid))
            except ValueError as ex: unresolved.append(str(ex)); return "nan"
        e2 = re.sub(r"\{\{([@\w.-]+)\}\}", rep, e)
        if unresolved: raise ValueError("; ".join(unresolved))
        if "{{" in e2: raise ValueError(f"cannot resolve time '{expr}'")
        try: return _safe_arith(e2)
        except (ValueError, SyntaxError, ZeroDivisionError, RecursionError): raise ValueError(f"cannot resolve time '{expr}'")

def _safe_arith(text):
    """Evaluate numbers with + - * / ( ) and unary +/- only (ast; no eval)."""
    import ast
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return float(n.value)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            v = ev(n.operand); return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(n.left), ev(n.right)
            return a + b if isinstance(n.op, ast.Add) else a - b if isinstance(n.op, ast.Sub) else a * b if isinstance(n.op, ast.Mult) else a / b
        raise ValueError("unsupported expression")
    v = ev(ast.parse(text.strip(), mode="eval"))
    if v != v or v in (float("inf"), float("-inf")): raise ValueError("not finite")
    return v

def _camp_zoom(inner):
    """zoom of camP(inner) or (None, reason)."""
    args = _split_top(inner)
    if len(args) != 5: return None, f"{len(args)} args, need 5 incl. iw,ih"
    r = args[0]
    if not (r.startswith("[") and r.endswith("]")): return None, "1st arg is not a numeric [x,y,w,h]"
    vals = [_num(p) for p in _split_top(r[1:-1])] + [_num(p) for p in args[1:]]
    if len(vals) != 8 or any(x is None for x in vals): return None, "non-numeric argument"
    x, y, w, h, W, H, iw, ih = vals
    if min(w, h, W, H, iw, ih) <= 0: return None, "zero/negative size"
    return min(W / w, H / h) / min(W / iw, H / ih), None

def _obj_props(obj):
    """{prop: value} from a JS object literal '{ a: 1, b: "x" }' (top-level only)."""
    o = obj.strip()
    if not (o.startswith("{") and o.endswith("}")): return None
    out = {}
    for p in _split_top(o[1:-1]):
        if not p: continue
        if ":" not in p: out[p] = None; continue
        k, val = p.split(":", 1); out[k.strip()] = val.strip()
    return out

def _opacity_css(style):
    m = re.search(r"(?:^|;)\s*opacity\s*:\s*([\d.]+)", style or "")
    return float(m.group(1)) if m else None

def _analyze_scene(f, v, cues):
    """Return dict with cams, panels, hls, events, problems for one scene html."""
    t = f.read_text(encoding="utf-8", errors="replace")
    rel = str(f.relative_to(v)); sid = f.stem
    res = {"rel": rel, "sid": sid, "cams": {}, "problems": [], "ncamp": 0}
    if "camP" not in t: return res
    k = t.find("<script")
    body, scr = (t[:k], t[k:]) if k >= 0 else (t, "")
    tree = _Tree(); tree.feed(body)
    cls = tree.cls
    cams = [i for i, c in cls.items() if "cam" in c]
    panels = [i for i, c in cls.items() if "v-panel" in c]
    hls = [i for i, c in cls.items() if "v-hl" in c]
    helpers = dict(HELPERS)
    for name in HELPERS:   # honour a redefined helper's fade duration if it is a literal
        m = re.search(rf"const {name} = \(s, t(?:, d = ([\d.]+))?\) =>", scr)
        if name == "fo" and m and m.group(1): helpers["fo"] = (None, 0.0, float(m.group(1)))
    # timeline statements
    events = []   # dicts: kind, target, t, dur, line, zoom
    for m in re.finditer(r"(?<![\w.$])(tl\.(?:to|set|fromTo)|fi|fo|fa|pop)\s*\(", scr):
        if re.search(r"\b(const|let|var|function)\s*$", scr[max(0, m.start() - 12):m.start()]): continue
        kind = m.group(1); inner = _balanced(scr, m.end(), "(", ")")
        ln = t.count("\n", 0, max(k, 0) + m.start()) + 1
        if inner is None: res["problems"].append(f"{rel}:{ln} unbalanced parentheses"); continue
        a = _split_top(inner)
        tg = re.fullmatch(r"""["']#([\w-]+)["']""", a[0].strip())
        if not tg: continue                                   # e.g. tl.to({}, ...) scene-length dummy
        tgt = tg.group(1)
        pos = a[-1]
        ev = {"kind": kind, "target": tgt, "line": ln, "where": f"{rel}:{ln}", "zoom": None, "dur": 0.0}
        try: ev["t"] = cues.time(pos, sid)
        except ValueError as e: ev["t"] = None; ev["terr"] = f"{e}"
        if "camP" in inner:
            ci = inner.find("camP", inner.find(a[0]) + len(a[0]))
            ci = inner.index("(", ci) + 1
            cz = _balanced(inner, ci, "(", ")")
            res["ncamp"] += 1
            if kind not in ("tl.to", "tl.set"):
                res["problems"].append(f"{rel}:{ln} camP used in {kind} (unsupported)")
            if cz is None: ev["zoom_err"] = "unbalanced camP"
            else:
                z, why = _camp_zoom(cz); ev["zoom"] = z
                if z is None: ev["zoom_err"] = why
            if kind == "tl.to":
                props = _obj_props(a[1]) if len(a) >= 3 else None
                d = _num(props.get("duration", "")) if props and props.get("duration") is not None else None
                ev["dur"] = d
                if d is None: ev["dur_err"] = "duration not a literal number"
        else:
            # opacity animation?
            if kind in helpers:
                b4, af, d = helpers[kind]
                if kind == "fo" and len(a) >= 3 and _num(a[2]) is not None: d = _num(a[2])
                ev["op"] = (b4, af, d)
            elif kind in ("tl.to", "tl.set", "tl.fromTo") and len(a) >= 3:
                to = _obj_props(a[1] if kind != "tl.fromTo" else a[2]); fr = _obj_props(a[1]) if kind == "tl.fromTo" else None
                if to and "opacity" in to:
                    af = _num(to["opacity"] or ""); b4 = _num(fr["opacity"]) if fr and fr.get("opacity") is not None else None
                    d = 0.0 if kind == "tl.set" else (_num(to["duration"]) if to.get("duration") is not None else None)
                    if af is None or d is None: ev["op_err"] = "opacity/duration not literal"
                    else: ev["op"] = (b4, af, d)
        events.append(ev)
    # map cams -> panel, hls
    for c in cams:
        anc = tree.anc.get(c, [])
        pan = [x for x in anc if x in panels]
        pan = pan[-1] if pan else (c if c in panels else None)
        cam_hls = [h for h in hls if c in tree.anc.get(h, []) or (pan and pan in tree.anc.get(h, []))]
        res["cams"][c] = {"panel": pan, "hls": cam_hls,
                          "cam_events": sorted([e for e in events if e["target"] == c and ("zoom" in e and (e["zoom"] is not None or "zoom_err" in e))], key=lambda e: (e["t"] is None, e["t"] or 0)),
                          "css_op": _opacity_css(tree.style.get(c))}
    res["events"] = events; res["tree"] = tree
    res["scene_dur"] = float(cues.scenes[sid]["dur"]) if sid in cues.scenes else None
    return res

def _steps(events, target_ids, css_initial):
    """opacity segments for one element: list of (start, end, opacity) ; returns None if unknown."""
    evs = []
    for e in events:
        if e["target"] in target_ids and "op" in e:
            if e["t"] is None: return None
            evs.append(e)
    evs.sort(key=lambda e: e["t"])
    # initial: if some fromTo/helper declares a 'from' opacity before its start -> immediateRender
    init = css_initial
    for e in evs:
        if e["op"][0] is not None: init = e["op"][0]; break
    if init is None: init = 1.0
    segs = []; cur_t = -1e18; cur = init
    for e in evs:
        b4, af, d = e["op"]; t0 = e["t"]
        if t0 > cur_t: segs.append((cur_t, t0, cur))
        if d and d > 0 and b4 is not None and b4 != af:
            segs.append((t0, t0 + d, ("ramp", b4, af)))
        elif d and d > 0 and b4 is None and cur != af:
            segs.append((t0, t0 + d, ("ramp", cur, af)))
        cur = af; cur_t = t0 + (d or 0)
    segs.append((cur_t, 1e18, cur))
    return segs

def _visible_intervals(segs, thr=0.5):
    out = []
    for a, b, o in segs:
        if isinstance(o, tuple):
            _, o1, o2 = o
            if o1 >= thr and o2 >= thr: out.append((a, b))
            elif o1 < thr and o2 >= thr:
                tc = a + (b - a) * (thr - o1) / (o2 - o1); out.append((tc, b))
            elif o1 >= thr and o2 < thr:
                tc = a + (b - a) * (o1 - thr) / (o1 - o2); out.append((a, tc))
        elif o >= thr: out.append((a, b))
    return _union(out)

def _union(iv):
    iv = sorted((a, b) for a, b in iv if b > a + 1e-9); out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 1e-6: out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out

def _intersect(x, y):
    out = []
    for a, b in x:
        for c, d in y:
            lo, hi = max(a, c), min(b, d)
            if hi > lo + 1e-9: out.append((lo, hi))
    return _union(out)

def _subtract(x, y):
    out = []
    for a, b in x:
        cur = a
        for c, d in sorted(y):
            if d <= cur or c >= b: continue
            if c > cur: out.append((cur, c))
            cur = max(cur, d)
        if cur < b: out.append((cur, b))
    return out

def _cam_states(cam_events):
    """list of (start, end, zoom_start, zoom_end) for the camera; None if a time is unresolved."""
    evs = []
    for e in cam_events:
        if e["t"] is None or e.get("zoom") is None: return None
        d = 0.0 if e["kind"] == "tl.set" else e.get("dur")
        if d is None: return None
        evs.append((e["t"], d, e["zoom"], e))
    evs.sort(key=lambda x: x[0])
    segs = []; cur_end = -1e18; cur_zoom = None
    for i, (t0, d, z, e) in enumerate(evs):
        prev = cur_zoom if cur_zoom is not None else z     # before the first event: its own state (tl.set at 0)
        if t0 > cur_end: segs.append((cur_end, t0, prev, prev, None))
        if d > 0: segs.append((t0, t0 + d, prev, z, e))
        cur_zoom = z; cur_end = t0 + d
    segs.append((cur_end, 1e18, cur_zoom, cur_zoom, None))
    return segs

def _zoom_above(segs, thr):
    """intervals where linear-interpolated zoom > thr."""
    out = []
    for a, b, z1, z2, e in segs:
        if z1 is None: continue
        if z1 > thr and z2 > thr: out.append((a, b))
        elif z1 <= thr < z2 or z2 <= thr < z1:
            tc = a + (b - a) * (thr - z1) / (z2 - z1)
            out.append((tc, b) if z2 > thr else (a, tc))
    return _union(out)

def _video_scenes(v):
    cues = _Cues(v)
    files = sorted((v / "project" / "scenes-src").glob("*.html")) + sorted((v / "project" / "compositions").glob("*.html"))
    out = []
    for f in files:
        s = _analyze_scene(f, v, cues)
        if s["ncamp"] or s["problems"]: out.append(s)
    return cues, out

def _legacy(v, rule):
    if int(re.sub(r"\D", "", v.name)) <= CAM_LEGACY_UPTO:
        rec("N/A", rule, v.name, f"{v.name} predates {rule.split()[0]} (rule set after video03)"); return True
    return False

# R12 diagram camera zoom <= 2x the whole-diagram fit
def check_zoom(v):
    rule = "R12 diagram zoom <= 2x"
    if _legacy(v, rule): return
    cues, scenes = _video_scenes(v)
    n = sum(s["ncamp"] for s in scenes); over, bad, ratios = [], [], []
    for s in scenes:
        bad += s["problems"]
        for e in s["events"]:
            if "zoom_err" in e: bad.append(f"{e['where']} {e['zoom_err']}"); continue
            if e["zoom"] is None: continue
            ratios.append(e["zoom"])
            if e["zoom"] > ZOOM_MAX + 1e-9: over.append(f"{e['where']} {e['zoom']:.2f}x")
    if n == 0 and not bad:
        return rec("SKIP", rule, v.name, "no camP calls in scenes-src/compositions")
    errs = []
    if over: errs.append(f"{len(over)} over 2x: " + "; ".join(over[:6]))
    if bad: errs.append(f"{len(bad)} unparseable: " + "; ".join(bad[:5]))
    mx = f"max {max(ratios):.2f}x" if ratios else "max n/a"
    (rec("FAIL", rule, v.name, f"{n} camP calls, {mx}; " + "; ".join(errs)) if errs
     else rec("PASS", rule, v.name, f"{n} camP calls, {mx}"))

def _element_visible(s, ids):
    tree = s["tree"]
    css = None
    for i in ids:
        c = _opacity_css(tree.style.get(i))
        if c is not None: css = c
    segs = _steps(s["events"], set(ids), css)
    return None if segs is None else _visible_intervals(segs)

# R13 when zoomed in (> 1.2x) a highlight frame (v-hl) in the same panel must be displayed
def check_highlight(v):
    rule = "R13 zoom>1.2x needs v-hl"
    if _legacy(v, rule): return
    cues, scenes = _video_scenes(v)
    n = sum(s["ncamp"] for s in scenes)
    if n == 0 and not any(s["problems"] for s in scenes):
        return rec("SKIP", rule, v.name, "no camP calls in scenes-src/compositions")
    bad, miss, checked = [], [], 0
    for s in scenes:
        bad += s["problems"]
        for c, info in s["cams"].items():
            ce = info["cam_events"]
            if any(e["t"] is None for e in ce):
                bad += [f"{e['where']} {e.get('terr')}" for e in ce if e["t"] is None]; continue
            if any(e.get("zoom") is None or e.get("dur") is None for e in ce):
                bad += [f"{e['where']} {e.get('zoom_err') or e.get('dur_err')}" for e in ce if e.get("zoom") is None or e.get("dur") is None]; continue
            states = _cam_states(ce)
            # "そのカメラ位置にいる時間帯": from the moment a move to a position starts (incl. the move) until the next move
            zoomed = _union([(a, b) for a, b, z1, z2, e in states if z2 is not None and z2 > HL_ZOOM + 1e-9])
            pan = info["panel"]
            pvis = _element_visible(s, [pan] if pan else [c])
            if pvis is None: bad.append(f"{s['rel']} #{pan}: panel visibility time unresolved"); continue
            if s["scene_dur"] is not None: pvis = _intersect(pvis, [(-1e18, s["scene_dur"])])
            zoomed = _intersect(zoomed, pvis)
            if not zoomed: continue
            checked += 1
            hl_iv = []
            unknown = False
            for h in info["hls"]:
                hv = _element_visible(s, [h])
                if hv is None: unknown = True; continue
                hl_iv += hv
            if unknown: bad.append(f"{s['rel']} #{c}: highlight time unresolved"); continue
            gaps = _subtract(zoomed, _union(hl_iv))
            gaps = [(a, b) for a, b in gaps if b - a > 0.05]
            if gaps:
                miss.append(f"{s['rel']} #{c}: zoom>{HL_ZOOM}x without v-hl at " + ", ".join(f"{a:.2f}-{b:.2f}s" for a, b in gaps[:3])
                            + ("" if info["hls"] else " (panel has no v-hl)"))
    errs = []
    if miss: errs.append(f"{len(miss)} camera(s): " + "; ".join(miss[:6]))
    if bad: errs.append(f"{len(bad)} unparseable/unresolved: " + "; ".join(bad[:5]))
    (rec("FAIL", rule, v.name, "; ".join(errs)) if errs
     else rec("PASS", rule, v.name, f"{checked} camera(s) zoom >{HL_ZOOM}x, v-hl shown throughout"))

# R14 camera moves (tl.to with camP) last >= 0.8s; each panel's last camera before it disappears is the whole diagram
def check_slow_return(v):
    rule = "R14 slow move + return full"
    if _legacy(v, rule): return
    cues, scenes = _video_scenes(v)
    n = sum(s["ncamp"] for s in scenes)
    if n == 0 and not any(s["problems"] for s in scenes):
        return rec("SKIP", rule, v.name, "no camP calls in scenes-src/compositions")
    bad, fast, noret, moves, cams_checked = [], [], [], 0, 0
    for s in scenes:
        bad += s["problems"]
        for c, info in s["cams"].items():
            ce = info["cam_events"]
            for e in ce:
                if e["kind"] == "tl.to":
                    moves += 1
                    if e.get("dur") is None: bad.append(f"{e['where']} {e.get('dur_err')}")
                    elif e["dur"] < MIN_CAM_DUR - 1e-9: fast.append(f"{e['where']} duration {e['dur']}s")
            if any(e["t"] is None for e in ce):
                bad += [f"{e['where']} {e.get('terr')}" for e in ce if e["t"] is None]; continue
            if any(e.get("zoom") is None or (e["kind"] == "tl.to" and e.get("dur") is None) for e in ce):
                bad += [f"{e['where']} {e.get('zoom_err')}" for e in ce if e.get("zoom") is None]; continue
            pan = info["panel"]
            # disappearances: fo on the panel/cam or on an ancestor
            tree = s["tree"]
            holders = set([c] + ([pan] if pan else []) + [a for a in tree.anc.get(c, []) if a])
            dis = []
            unresolved = False
            for e in s["events"]:
                if e["target"] in holders and "op" in e and e["op"][1] == 0.0 and e["kind"] != "tl.fromTo":
                    if e["t"] is None: unresolved = True
                    else: dis.append(e["t"])
            if unresolved: bad.append(f"{s['rel']} #{pan or c}: disappearance time unresolved"); continue
            pvis = _element_visible(s, [pan] if pan else [c])
            if pvis is None: bad.append(f"{s['rel']} #{pan or c}: panel visibility time unresolved"); continue
            ends = sorted(dis)
            if s["scene_dur"] is not None: ends.append(s["scene_dur"])
            states = _cam_states(ce)
            cams_checked += 1
            for td in ends:
                # only consider disappearances while/after the panel was shown
                # skip if the panel is not on screen just before td (already hidden by an earlier fo, or not shown yet)
                if not any(a <= td - 1e-3 < b for a, b in pvis): continue
                # last camera position commanded before the panel disappears = target of the last camP event starting <= td
                last = None
                for e in ce:
                    if e["t"] <= td + 1e-9: last = e
                if last is None: continue
                z = last["zoom"]
                if z > 1.0 + FULL_TOL:
                    noret.append(f"{s['rel']} #{pan or c}: last camera position {z:.2f}x (line {last['line']}) before it disappears at {td:.2f}s")
    errs = []
    if fast: errs.append(f"{len(fast)} move(s) < {MIN_CAM_DUR}s: " + "; ".join(fast[:5]))
    if noret: errs.append(f"{len(noret)} not back to full view: " + "; ".join(noret[:6]))
    if bad: errs.append(f"{len(bad)} unparseable/unresolved: " + "; ".join(bad[:5]))
    (rec("FAIL", rule, v.name, "; ".join(errs)) if errs
     else rec("PASS", rule, v.name, f"{moves} camera moves >= {MIN_CAM_DUR}s, {cams_checked} camera(s) back to full view before disappearing"))


# ---- helper: runs hyperframes check on a shadow copy,
# and overflow_check.mjs / content_check.py taken from the knowledge base origin/main ----
DEFAULT_VERSION = "0.10.15"
SECTIONS = ("lint", "runtime", "layout", "motion", "contrast", "craft", "audio")

def find_project(video_dir):
    video_dir = Path(video_dir)
    for cand in (video_dir / "project", video_dir):
        if (cand / "hyperframes.json").is_file() or (cand / "index.html").is_file():
            return cand
    return None

def cli_version(project):
    try:
        pkg = json.loads((Path(project) / "package.json").read_text(encoding="utf-8"))
        for v in (pkg.get("scripts") or {}).values():
            m = re.search(r"hyperframes@([\d.]+)", v)
            if m:
                return m.group(1)
    except Exception:
        pass
    return DEFAULT_VERSION

def make_shadow(project, shadow):
    project = Path(project)
    for f in sorted(project.iterdir()):
        if f.name == ".hyperframes":
            continue
        if f.name == "assets" and f.is_dir() and not f.is_symlink():
            (shadow / "assets").mkdir()
            for a in sorted(f.iterdir()):
                os.symlink(a.resolve(), shadow / "assets" / a.name)
        elif f.is_dir() and not f.is_symlink():
            shutil.copytree(f, shadow / f.name, symlinks=True)
        else:
            shutil.copy2(f, shadow / f.name, follow_symlinks=False)

def run_hf_check(project, timeout=900):
    project = Path(project)
    ver = cli_version(project)
    cmd = ["npx", "--yes", f"hyperframes@{ver}", "check", "--json", "--no-cache"]
    with tempfile.TemporaryDirectory(prefix="hf-check-") as td:
        shadow = Path(td) / "project"
        shadow.mkdir()
        try:
            make_shadow(project, shadow)
        except Exception as e:
            return {"status": "cli_failed", "errors": None, "findings": [], "exit": None,
                    "message": f"check 用の一時コピーを作れませんでした: {e}"}
        try:
            r = subprocess.run(cmd, cwd=shadow, capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError:
            return {"status": "cli_failed", "errors": None, "findings": [], "exit": None,
                    "message": "npx が見つからず hyperframes check を実行できませんでした"}
        except subprocess.TimeoutExpired:
            return {"status": "cli_failed", "errors": None, "findings": [], "exit": None,
                    "message": f"hyperframes check が {timeout}s 以内に終わりませんでした"}
    out = r.stdout
    try:
        d = json.loads(out[out.find("{"):])
    except Exception:
        tail = "\n".join((r.stderr or out).strip().splitlines()[-5:])
        return {"status": "cli_failed", "errors": None, "findings": [], "exit": r.returncode,
                "message": f"hyperframes check の結果（JSON）を読めませんでした（exit {r.returncode}）: {tail}"}
    errors, findings, runtime_fail = 0, [], []
    for sec in SECTIONS:
        s = d.get(sec)
        if not isinstance(s, dict):
            continue
        for f in s.get("findings", []):
            if f.get("severity") == "error":
                item = {"section": sec, "code": f.get("code"), "message": (f.get("message") or "").replace("\n", " "),
                        "selector": f.get("selector"), "time": f.get("time"), "text": f.get("text"),
                        "sourceFile": f.get("sourceFile")}
                if f.get("code") == "check_runtime_failure":
                    runtime_fail.append(item)
                findings.append(item)
        errors += int(s.get("errorCount") or 0)
    if runtime_fail:
        return {"status": "cli_failed", "errors": errors, "findings": findings, "exit": r.returncode,
                "message": "hyperframes check が最後まで動きませんでした: " + "; ".join(x["message"] for x in runtime_fail)[:300]}
    if errors == 0 and r.returncode != 0:
        return {"status": "cli_failed", "errors": 0, "findings": findings, "exit": r.returncode,
                "message": f"hyperframes check はエラー0件と報告しましたが、終了コードが {r.returncode} でした"}
    return {"status": "errors" if errors else "ok", "errors": errors, "findings": findings, "exit": r.returncode,
            "message": f"hyperframes check（{ver}）: エラー {errors} 件"}

# チェックスクリプトの正本は KB の origin/main:tools/hyperframes-checks/。作業ツリーは origin/main と違うことがあるので、
# git fetch origin のあと origin/main から一時フォルダに取り出して実行する（KB の作業ツリーとブランチは変えない）。
KB_REPO = Path("/home/box/study/aws-saa-kb")   # set in main() by resolve_kb()
KB_CHECKS = ".agents/skills/ryo-hyperframes/scripts"   # 2026-12-14 に tools/hyperframes-checks から移った
KB_CHECKS_DIRS = [KB_CHECKS, "tools/hyperframes-checks"]   # 新しい場所を先に探し、無ければ旧い場所
_KB_SCRIPTS = {}

def kb_check_script(name):
    """origin/main の tools/hyperframes-checks/<name> を取り出したパスを返す。取れなければ RuntimeError。"""
    if name not in _KB_SCRIPTS:
        subprocess.run(["git", "-C", str(KB_REPO), "fetch", "-q", "origin"], capture_output=True, timeout=120)
        for d in KB_CHECKS_DIRS:
            r = subprocess.run(["git", "-C", str(KB_REPO), "show", f"origin/main:{d}/{name}"], capture_output=True)
            if r.returncode == 0:
                break
        if r.returncode != 0:
            raise RuntimeError(f"KB の origin/main から {name} を取り出せませんでした（{', '.join(KB_CHECKS_DIRS)}）: {r.stderr.decode(errors='replace').strip()[-200:]}")
        p = Path(tempfile.mkdtemp(prefix="kb-checks-")) / name
        p.write_bytes(r.stdout)
        _KB_SCRIPTS[name] = p
    return _KB_SCRIPTS[name]

def run_overflow_check(project, timeout=1800):
    """KB の origin/main の tools/hyperframes-checks/overflow_check.mjs（文字の箱はみ出し・同じ種類の箱の重なり・画面外）を実行する。プロジェクトは書き換えない。
    戻り値 {"status": "ok"|"errors"|"cli_failed", "errors": int|None, "lines": ["ERROR ...", ...], "message": str}"""
    try:
        r = subprocess.run(["node", str(kb_check_script("overflow_check.mjs")), str(project)], capture_output=True, text=True, timeout=timeout)
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        if isinstance(e, RuntimeError):
            return {"status": "cli_failed", "errors": None, "lines": [], "message": str(e)}
        return {"status": "cli_failed", "errors": None, "lines": [], "message": f"overflow_check が {timeout}s 以内に終わりませんでした"}
    except FileNotFoundError:
        return {"status": "cli_failed", "errors": None, "lines": [], "message": "node が見つからず overflow_check を実行できませんでした"}
    out = r.stdout.splitlines()
    lines = [l for l in out if l.startswith("ERROR ")]
    summary = next((l for l in reversed(out) if l.startswith("overflow_check:")), "")
    if r.returncode == 0:
        return {"status": "ok", "errors": 0, "lines": [], "message": summary}
    if r.returncode == 1 and lines:
        return {"status": "errors", "errors": len(lines), "lines": lines, "message": summary}
    tail = " | ".join((r.stderr or r.stdout).strip().splitlines()[-3:])
    return {"status": "cli_failed", "errors": None, "lines": [], "message": f"overflow_check を実行できませんでした（exit {r.returncode}）: {tail}"}


def run_content_check(video_dir, stage="devin", review=False, timeout=900):
    """KB の origin/main の tools/hyperframes-checks/content_check.py（仮文・BGM設定・クレジット・字幕と台本の一致・タイムライン・レビュー記録）を実行する。video_dir は project/ を含むフォルダ。読み取り専用。
    戻り値は run_overflow_check と同じ形: {"status": "ok"|"errors"|"cli_failed", "errors": int|None, "lines": ["ERROR ...", ...], "message": str}"""
    try:
        cmd = [sys.executable, str(kb_check_script("content_check.py")), str(video_dir), "--stage", stage] + (["--review"] if review else [])
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except RuntimeError as e:
        return {"status": "cli_failed", "errors": None, "lines": [], "message": str(e)}
    except subprocess.TimeoutExpired:
        return {"status": "cli_failed", "errors": None, "lines": [], "message": f"content_check が {timeout}s 以内に終わりませんでした"}
    out = r.stdout.splitlines()
    lines = [l for l in out if l.startswith("ERROR ")]
    summary = next((l for l in reversed(out) if l.startswith("content_check:")), "")
    if r.returncode == 0:
        return {"status": "ok", "errors": 0, "lines": [], "message": summary}
    if r.returncode == 1 and lines:
        return {"status": "errors", "errors": len(lines), "lines": lines, "message": summary}
    tail = " | ".join((r.stderr or r.stdout).strip().splitlines()[-3:])
    return {"status": "cli_failed", "errors": None, "lines": [], "message": f"content_check を実行できませんでした（exit {r.returncode}）: {tail}"}

def format_findings(findings, limit=30):
    lines = []
    groups = {}
    for f in findings:
        key = (f["section"], f["code"], f["selector"], f.get("text"))
        groups.setdefault(key, []).append(f)
    for (sec, code, sel, text), fs in list(groups.items())[:limit]:
        f = fs[0]
        t = f" t={f['time']}s" if f.get("time") is not None else ""
        tx = f" 「{text[:40]}」" if text else ""
        rep = f"（{len(fs)}回）" if len(fs) > 1 else ""
        lines.append(f"  - [{sec}] {code} {sel or ''}{t}{tx}{rep}: {f['message'][:160]}")
    if len(groups) > limit:
        lines.append(f"  … ほか {len(groups) - limit} 種類")
    return lines

# ---- R15: `npx hyperframes check` (lint/layout) must report 0 errors. Rule set after video03. ----
# Runs the CLI on a temporary shadow copy (sources copied, assets/ symlinked) so the video folder is never written to.
HF_LEGACY_UPTO = 3

def check_hf_layout(v):
    rule = "R15 hyperframes check 0 errors"
    if int(re.sub(r"\D", "", v.name)) <= HF_LEGACY_UPTO:
        rec("N/A", rule, v.name, f"{v.name} predates R15 (rule set after video03)"); return
    proj = find_project(v)
    if proj is None:
        rec("SKIP", rule, v.name, "no HyperFrames project (project/hyperframes.json or index.html)"); return
    res = run_hf_check(proj)
    if res["status"] == "ok":
        rec("PASS", rule, v.name, res["message"]); return
    if res["status"] == "errors":
        detail = " | ".join(l.strip() for l in format_findings(res["findings"], limit=8))
        rec("FAIL", rule, v.name, f"{res['message']}: {detail}"); return
    rec("FAIL", rule, v.name, f"hyperframes check could not run: {res['message']}")

# ---- R16: KB origin/main tools/hyperframes-checks/overflow_check.mjs must report 0 errors (pre-render). Rule set after video04's right-rail card overflow. ----
# hyperframes check's layout audit at every scene's middle and end, plus a probe for text outside its box's inner edge
# and same-kind sibling boxes overlapping. Runs on a temp copy; the video folder is never written to.
def check_overflow(v):
    rule = "R16 overflow check 0 errors"
    if int("".join(ch for ch in v.name if ch.isdigit())) <= HF_LEGACY_UPTO:
        rec("N/A", rule, v.name, f"{v.name} predates R16 (rule set after video03)"); return
    proj = find_project(v)
    if proj is None:
        rec("SKIP", rule, v.name, "no HyperFrames project (project/hyperframes.json or index.html)"); return
    res = run_overflow_check(proj)
    if res["status"] == "ok":
        rec("PASS", rule, v.name, res["message"]); return
    if res["status"] == "errors":
        rec("FAIL", rule, v.name, f"{res['message']}: " + " | ".join(l[len("ERROR "):] for l in res["lines"][:8])); return
    rec("FAIL", rule, v.name, res["message"])

# ---- R19-R20: KB origin/main tools/hyperframes-checks/content_check.py (placeholders, BGM config/file, credits, caption=script, timeline, voice wavs) and the implementer's review log ----
# R19: every video with a HyperFrames project. The newest video also gets the box-stage checks (bgm_playlist.json, BGM bed and voice wavs on disk).
# R20: ryo/review.md exists and lists every scene as OK/直した plus the 3 script results. video01-video04 predate it (N/A).
def check_content(v, newest):
    r19, r20 = "R19 content check 0 errors", "R20 review log"
    if int("".join(ch for ch in v.name if ch.isdigit())) <= 1:
        rec("N/A", r19, v.name, f"{v.name} predates R19 (video01: script.md has no narration rows for s16-07..09)"); return
    if find_project(v) is None:
        rec("SKIP", r19, v.name, "no HyperFrames project (project/hyperframes.json or index.html)"); return
    review = int("".join(ch for ch in v.name if ch.isdigit())) > NEW_LEGACY_UPTO
    res = run_content_check(v, stage="box" if v == newest else "devin", review=review)
    if res["status"] == "cli_failed":
        rec("FAIL", r19, v.name, res["message"])
        if review: rec("FAIL", r20, v.name, "content_check could not run")
        return
    rev = [l for l in res["lines"] if l.startswith("ERROR review ")]
    other = [l for l in res["lines"] if l not in rev]
    rec("FAIL" if other else "PASS", r19, v.name, res["message"] + (": " + " | ".join(l[len("ERROR "):] for l in other[:6]) if other else ""))
    if not review:
        rec("N/A", r20, v.name, f"{v.name} predates R20 (rule set after video04)")
    else:
        rec("FAIL" if rev else "PASS", r20, v.name, " | ".join(l[len("ERROR "):] for l in rev[:6]) if rev else "ryo/review.md lists every scene and the 3 script results")

def _analyze_scene_any(f, v, cues):
    """_analyze_scene, but also for scenes without camP (it returns early when 'camP' is absent)."""
    t = f.read_text(encoding="utf-8", errors="replace")
    if "camP" in t: return _analyze_scene(f, v, cues)
    class _Shim:
        def __init__(s, path, text): s.path, s.text = path, text
        def read_text(s, *a, **k): return s.text + "\n<!-- camP -->"
        def relative_to(s, other): return s.path.relative_to(other)
        @property
        def stem(s): return s.path.stem
    return _analyze_scene(_Shim(f, t), v, cues)

# ---- R17-R18 (pre-render only). Rules set by the owner on 2026-12-13, after video04: video01-video04 predate them ----
# R18: on-screen text >= video04's smallest body text (21px) + 2px = 23px.
# R17: no framed summary card (video04: .k-card) beside a diagram (an element showing assets/diagrams/...) at the same time.
NEW_LEGACY_UPTO = 4
FONT_MIN_PX = 23.0
FONT_EXEMPT = [  # (selector regex, reason) - kept minimal
    (re.compile(r"\.src$"), "図の出典ラベル（.v-panel .src など）"),
]
_FONT_DECL = re.compile(r"font-size\s*:\s*([^;\"'}]+)|fontSize\s*[:=]\s*[\"']?([^,\"'};]+)")

def _new_legacy(v, rule):
    if int(re.sub(r"\D", "", v.name)) <= NEW_LEGACY_UPTO:
        rec("SKIP", rule, v.name, f"{v.name} predates {rule.split()[0]} (rule set 2026-12-13 after video04)"); return True
    return False

def _scene_sources(v):
    """built compositions (common CSS inlined) if present, else scenes-src. Returns list of files."""
    comp = sorted((v / "project" / "compositions").glob("*.html"))
    return comp if comp else sorted((v / "project" / "scenes-src").glob("*.html"))

def _css_rules(text):
    """[(selector, body)] from <style> blocks and css files (naive, good enough for flat rules)."""
    styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", text, re.S)) if "<style" in text else text
    styles = re.sub(r"/\*.*?\*/", "", styles, flags=re.S)
    return [(s.strip(), b) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", styles)]

def _font_px(val):
    val = val.strip()
    m = re.fullmatch(r"([\d.]+)px", val)
    return float(m.group(1)) if m else None

def check_font_size(v):
    rule = "R18 font size >= 23px"
    if _new_legacy(v, rule): return
    files = _scene_sources(v) + [p for p in [v / "project" / "index.html"] if p.exists()]
    files += sorted((v / "project" / "scenes-src").glob("*.css"))
    if not files:
        return rec("FAIL", rule, v.name, "no scene sources found")
    small, unknown, n, exempt, unused = [], [], 0, 0, 0
    used_cls = set()
    for f in files:
        for c in re.findall(r'class=["\']([^"\']*)', f.read_text(encoding="utf-8", errors="replace")): used_cls.update(c.split())
    for f in files:
        t = f.read_text(encoding="utf-8", errors="replace")
        rel = str(f.relative_to(v))
        body = re.sub(r"<style[^>]*>.*?</style>", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
        # CSS rules
        for sel, decl in _css_rules(t):
            for m in _FONT_DECL.finditer(decl):
                val = m.group(1) or m.group(2); px = _font_px(val)
                cls_in_sel = re.findall(r"\.([\w-]+)", sel)
                if cls_in_sel and not all(c in used_cls for c in cls_in_sel):
                    unused += 1; continue          # CSS rule whose class is never used in the markup
                n += 1
                if any(rx.search(s.strip()) for rx, _ in FONT_EXEMPT for s in sel.split(",")):
                    exempt += 1; continue
                if px is None: unknown.append(f"{rel} '{sel[:40]}' font-size {val.strip()}")
                elif px < FONT_MIN_PX - 1e-9: small.append(f"{rel} '{sel[:40]}' {px:g}px")
        # inline styles / JS in markup and scripts (style blocks removed)
        for ln, line in enumerate(body.splitlines(), 1):
            for m in _FONT_DECL.finditer(line):
                val = m.group(1) or m.group(2); px = _font_px(val); n += 1
                tag = line[line.rfind("<", 0, m.start()):m.start()]
                cls = re.search(r'class=["\']([^"\']*)', tag)
                if cls and any(rx.search("." + c) for rx, _ in FONT_EXEMPT for c in cls.group(1).split()):
                    exempt += 1; continue
                if px is None: unknown.append(f"{rel}:{ln} font-size {val.strip()}")
                elif px < FONT_MIN_PX - 1e-9: small.append(f"{rel}:{ln} {px:g}px" + (f" .{cls.group(1)}" if cls else ""))
    errs = []
    if small: errs.append(f"{len(small)} under {FONT_MIN_PX:g}px: " + "; ".join(small[:6]))
    if unknown: errs.append(f"{len(unknown)} not in px: " + "; ".join(unknown[:4]))
    (rec("FAIL", rule, v.name, f"{n} font-size declarations; " + "; ".join(errs)) if errs
     else rec("PASS", rule, v.name, f"{n} font-size declarations, all >= {FONT_MIN_PX:g}px ({exempt} exempt source labels, {unused} unused CSS rules ignored)"))

class _Layout(HTMLParser):
    """elements with id/class/style and their ancestors; diagram images -> nearest ancestor panel.
    Also: text of each element, CSS rules, and top-level framed elements (candidates for R17)."""
    def __init__(s):
        super().__init__(); s.stack = []; s.el = {}; s.anc = {}; s.diag = []; s.text = {}; s.top = []; s.css = {}
    def handle_starttag(s, tag, attrs):
        a = dict(attrs); cls = (a.get("class") or "").split(); st = a.get("style") or ""
        if a.get("id"):
            s.el[a["id"]] = (cls, st, tag); s.anc[a["id"]] = [x[1] for x in s.stack if x[1]]
            s.text[a["id"]] = ""
        if s.stack and s.stack[-1][1] == "root" and tag not in ("svg",):
            s.top.append((a.get("id"), cls, st, tag))
        if tag == "img" and "diagrams/" in (a.get("src") or ""):
            holder = None
            for x in reversed(s.stack):
                if x[1] and ({"v-panel", "k-dv"} & set(x[2])):
                    holder = x[1]; break
            if holder is None:
                holder = next((x[1] for x in reversed(s.stack) if x[1] and x[1] != "root"), None)
            s.diag.append((holder, a.get("src")))
        if tag not in VOID_TAGS: s.stack.append((tag, a.get("id"), cls))
    def handle_startendtag(s, tag, attrs):
        s.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS and s.stack: s.stack.pop()
    def handle_endtag(s, tag):
        if tag in VOID_TAGS: return
        for i in range(len(s.stack) - 1, -1, -1):
            if s.stack[i][0] == tag: del s.stack[i:]; break
    def handle_data(s, data):
        if s.stack and s.stack[-1][2] and "style" in s.stack[-1][2]: return
        for x in s.stack:
            if x[1] in s.text: s.text[x[1]] += data

def _rect(style):
    g = lambda k: (lambda m: float(m.group(1)) if m else None)(re.search(rf"(?:^|;)\s*{k}\s*:\s*(-?[\d.]+)px", style or ""))
    return g("left"), g("top"), g("width"), g("height")

def _beside(card, diag):
    """card is beside the diagram: vertical ranges overlap by > 30% of the smaller height and horizontal ranges
    overlap by < 50% of the smaller width. Unknown geometry -> treated as beside (conservative)."""
    cl, ct, cw, ch = card; dl, dt, dw, dh = diag
    if None in card[:3] or None in diag[:3]: return True
    if ch is None or dh is None: return True
    vo = min(ct + ch, dt + dh) - max(ct, dt)
    ho = min(cl + cw, dl + dw) - max(cl, dl)
    return vo > 0.3 * min(ch, dh) and ho < 0.5 * min(cw, dw)

def _vis(events, tree, eid):
    """visible intervals of an element, intersected with those of its ancestors; None if unresolved."""
    ids = [eid] + [a for a in tree.anc.get(eid, []) if a and a != "root"]
    out = [(-1e18, 1e18)]
    for i in ids:
        segs = _steps(events, {i}, _opacity_css(tree.el[i][1]) if i in tree.el else None)
        if segs is None: return None
        out = _intersect(out, _visible_intervals(segs))
    return out

# R17 candidates: framed text blocks beside a diagram.
#  - any element whose class contains "card" (video04 summary cards: .k-card)
#  - plus any top-level element with a visible border (class CSS or inline) that holds text, so a renamed summary card is caught
#  excluded by role: diagram panels, label chips / letter badges / marks, highlight frames,
#  choice options (.v-opt) and comparison tables (.v-tbl: 深掘りで図の横に置く比較表。要約カードではない),
#  and answer-reveal choice cards (see _answer_choice_cards).
R17_NOT_CARD_CLASSES = {"v-panel", "k-dv", "cam", "k-chip", "k-box", "k-x", "k-v", "v-hl", "v-opt", "v-tbl", "k-principle"}
_BORDER = re.compile(r"(?:^|;)\s*border(?:-(?:top|right|bottom|left))?\s*:\s*([^;]+)")

def _has_border(decls):
    for m in _BORDER.finditer(decls or ""):
        val = m.group(1).strip()
        if val.startswith(("none", "0 ", "0px")) or val in ("0", "none"): continue
        return True
    return False

def _css_map(text):
    out = {}
    for sel, b in _css_rules(text):
        for one in sel.split(","):
            out.setdefault(one.strip(), "")
            out[one.strip()] += ";" + b
    return out

def _inside(inner, outer):
    il, it, iw, ih = inner; ol, ot, ow, oh = outer
    if None in (il, it, ol, ot, ow, oh): return False
    cx, cy = il + (iw or 0) / 2, it + (ih or 0) / 2
    return ol - 2 <= cx <= ol + ow + 2 and ot - 2 <= cy <= ot + oh + 2

def _answer_choice_cards(lay, cands):
    """Answer-reveal scene (on-screen title 正解と理由): a card is a choice card when it holds the 「正解 X」 chip
    (the correct answer) or an option-letter badge A-D (.k-box) (a wrong choice). Returns set of ids."""
    titles = [lay.text.get(i, "") for i, (cls, st, tag) in lay.el.items() if "v-title" in cls]
    if not any("正解と理由" in t for t in titles): return set()
    chips = [i for i, (cls, st, tag) in lay.el.items()
             if re.match(r"\s*正解\s*[A-DＡ-Ｄ]", lay.text.get(i, "")) or
             ("k-box" in cls and re.fullmatch(r"\s*[A-DＡ-Ｄ]\s*", lay.text.get(i, "")))]
    out = set()
    for c in cands:
        if any(m != c and _inside(_rect(lay.el[m][1]), _rect(lay.el[c][1])) for m in chips): out.add(c)
    return out

def check_side_cards(v):
    rule = "R17 no card beside diagram"
    if _new_legacy(v, rule): return
    cues = _Cues(v)
    files = _scene_sources(v)
    if not files:
        return rec("FAIL", rule, v.name, "no scene sources found")
    hits, bad, ndiag, npairs, nchoice = [], [], 0, 0, 0
    for f in files:
        t = f.read_text(encoding="utf-8", errors="replace")
        if "diagrams/" not in t: continue
        rel = str(f.relative_to(v))
        k = t.find("<script")
        body = t[:k] if k >= 0 else t
        lay = _Layout(); lay.feed(body)
        holders = sorted({h for h, _ in lay.diag if h})
        if not holders: continue
        css = _css_map(t)
        cands = [i for i, (cls, st, tag) in lay.el.items() if any("card" in c for c in cls)]
        for i, cls, st, tag in lay.top:
            if not i or i in cands or i in holders: continue
            if set(cls) & R17_NOT_CARD_CLASSES: continue
            decls = ";".join(css.get("." + c, "") for c in cls) + ";" + st
            if _has_border(decls) and lay.text.get(i, "").strip(): cands.append(i)
        choice = _answer_choice_cards(lay, cands)
        nchoice += len(choice)
        cands = [c for c in cands if c not in choice]
        if not cands: continue
        ndiag += len(holders)
        s = _analyze_scene_any(f, v, cues)
        bad += s["problems"]
        events, tree = s["events"], s["tree"]
        tree.el = lay.el; tree.anc = lay.anc
        dvis = []
        for h in holders:
            hv = _vis(events, tree, h)
            if hv is None: bad.append(f"{rel} #{h}: diagram visibility unresolved"); continue
            dvis.append((h, hv))
        for c in cands:
            cv = _vis(events, tree, c)
            if cv is None: bad.append(f"{rel} #{c}: card visibility unresolved"); continue
            for h, hv in dvis:
                if not _beside(_rect(lay.el[c][1]), _rect(lay.el[h][1]) if h in lay.el else (None,) * 4): continue
                npairs += 1
                both = _intersect(cv, hv)
                if s["scene_dur"] is not None: both = _intersect(both, [(-1e18, s["scene_dur"])])
                ov = [(max(a, 0.0), b) for a, b in both if b - a > 0.05]
                if ov:
                    hits.append(f"{f.stem}: card #{c} beside diagram #{h} at " + ", ".join(f"{a:.2f}-{b:.2f}s" for a, b in ov[:2]))
    errs = []
    if hits: errs.append(f"{len(hits)} card/diagram pair(s) on screen together: " + "; ".join(hits[:6]))
    if bad: errs.append(f"{len(bad)} unparseable/unresolved: " + "; ".join(bad[:5]))
    (rec("FAIL", rule, v.name, "; ".join(errs) + f" (answer choice cards excluded: {nchoice})") if errs
     else rec("PASS", rule, v.name, f"{ndiag} diagram panel(s), {npairs} beside-card pair(s) checked, none shown together (answer choice cards excluded: {nchoice})"))

def resolve_kb(arg):
    """--kb > $VIDEO_CHECK_KB > the git repository this file lives in > /home/box/study/aws-saa-kb."""
    if arg: return Path(arg)
    if os.environ.get("VIDEO_CHECK_KB"): return Path(os.environ["VIDEO_CHECK_KB"])
    f = globals().get("__file__")
    if f and f != "<stdin>":
        d = Path(f).resolve().parent
        for p in (d, *d.parents):
            if (p / ".git").exists(): return p
    return Path("/home/box/study/aws-saa-kb")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--all", action="store_true"); ap.add_argument("--stage", choices=["pre-render", "pre-upload"], default="pre-upload"); ap.add_argument("--root", default=os.environ.get("VIDEO_CHECK_ROOT", "/workspace/hyperframes-aws"))
    ap.add_argument("--kb", default=None, help="knowledge base clone (default: $VIDEO_CHECK_KB, the repository of this file, or /home/box/study/aws-saa-kb)")
    a = ap.parse_args(); root = Path(a.root); vs = video_dirs(root)
    global KB_REPO; KB_REPO = resolve_kb(a.kb)
    global STAGE; STAGE = a.stage
    print(f"stage: {STAGE}")
    if not vs: sys.exit("no videoNN folders")
    newest = vs[-1]
    for v in vs:
        check_leftovers(v, newest)
    for v in (vs if a.all else [newest]):
        check_renders(v, newest)
    for v in (vs if a.all else [newest]):
        for f in (check_setno, check_credits, check_structure, check_sting, check_voice): f(v)
    if STAGE == "pre-render": check_inputs(newest, root)
    check_thumbnail(newest)
    for v in (vs if a.all else [newest]): check_zoom(v)
    for v in (vs if a.all else [newest]): check_highlight(v)
    for v in (vs if a.all else [newest]): check_slow_return(v)
    for v in (vs if a.all else [newest]): check_hf_layout(v)
    for v in (vs if a.all else [newest]): check_content(v, newest)
    if STAGE == "pre-render":
        for v in (vs if a.all else [newest]): check_font_size(v)
        for v in (vs if a.all else [newest]): check_side_cards(v)
        for v in (vs if a.all else [newest]): check_overflow(v)
    check_samples(root); check_kept(root, vs)
    # pre-upload / watch: a SKIP on the newest video means "not checked" -> FAIL (R7 is N/A only for a legacy single-track BGM video)
    if STAGE == "pre-upload":
        for i, (st, rule, vid, msg) in enumerate(RESULTS):
            if st == "SKIP" and vid == newest.name:
                if rule.startswith("R7") and not (newest / "bgm_playlist.json").exists() and (newest / "bgm_choice.json").exists():
                    RESULTS[i] = ("N/A", rule, vid, msg + " (legacy single-track BGM, no START!!)"); continue
                if rule.startswith(("R12", "R13", "R14", "R15")):
                    continue                               # no camP = no diagram camera, legitimately not applicable
                RESULTS[i] = ("FAIL", rule, vid, msg + " -> not checked")
    else:  # pre-render: R5 (credits in description) depends on a post-render file; keep SKIP
        pass
    for s, r, v, m in RESULTS: print(f"{s:4} {r:28} {v:8} {m}")
    sys.exit(1 if any(r[0] == "FAIL" for r in RESULTS) else 0)

if __name__ == "__main__":
    main()
