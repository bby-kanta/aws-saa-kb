# -*- coding: utf-8 -*-
"""video04（VPC ネットワーク基礎）のシーンを scenes-src/ に書き出す。
図は assets/diagrams の PNG をそのまま全体表示し、強調は画像座標の .v-hl で行う。
時刻は必ず {{行id}} / {{行id.end}} / {{@dur}} 経由にし、実音声差し替えで追従する。"""
import json, html, sys, pathlib, re, struct
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scenekit import Scene as _Scene, T, TE, P

ROOT = P.parent
sys.path.insert(0, str(ROOT / "script_gen"))
import scenes_pre, scenes_q1, scenes_q5, scenes_q6, scenes_end  # noqa: F401
from common import SCENES
DESIGN = json.loads((ROOT / "ryo/design.json").read_text())
DSCENES = {s["id"]: s for s in DESIGN["scenes"]}
SC = {s["id"]: s for s in SCENES}

def esc(s): return html.escape(str(s))
def strip_tags(s): return re.sub(r"<[^>]+>", "", s)
def png_size(p):
    b = p.read_bytes()
    return struct.unpack(">II", b[16:24])

D = P / "assets/diagrams"
IMG = {}
for f in sorted(D.glob("*.png")):
    w, h = png_size(f)
    IMG[f.stem] = (f"assets/diagrams/{f.name}", w, h, "図：" + f.stem)
TARGETS = json.loads((D / "targets.json").read_text()) if (D / "targets.json").exists() else {}
def FULL(k): return [0, 0, IMG[k][1], IMG[k][2]]
def rect_for(k, r):
    if isinstance(r, str):
        if r == "full": return FULL(k)
        return TARGETS.get(k + ".png", TARGETS.get(k, {})).get(r, FULL(k))
    return r

def zoom_rect_for(k, r):
    """カメラ用の矩形。必要な余白は targets.json 側に入れ、ここではそのまま使う。"""
    return rect_for(k, r)

def br_text(s, width=24):
    """日本語の短文を読みやすい位置で改行する（表示用。字幕とは独立）"""
    s = str(s)
    if len(s) <= width: return esc(s)
    # 句読点・接続詞のあとで、幅に近い位置を優先して切る
    out, rest = [], s
    while len(rest) > width and len(out) < 7:
        pos = max([rest.rfind(x, 0, width + 8) for x in ("。", "、", "／", "・", " ")])
        if pos < width * 0.45: pos = width
        out.append(rest[:pos + 1]); rest = rest[pos + 1:]
    out.append(rest)
    return "<br>".join(esc(x) for x in out if x)

def emph(s):
    """esc 済みテキストの重要語だけを太字にする"""
    for w in ["ENI", "CIDR", "VPC", "サブネット", "ルートテーブル", "ゲートウェイ型", "インターフェイス型", "プライベート DNS", "NAT ゲートウェイ", "Client VPN", "セキュリティグループ"]:
        s = s.replace(w, "<b>" + w + "</b>")
    return s

def card_html(text, width=25):
    return emph(br_text(text, width))

class Scene(_Scene):
    def note(self, x, y, w, h, html_, at=None, out=None, border=None, fs=28, bg=None, color="#232F3E", align="left", z=None):
        st = (f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;flex-direction:column;justify-content:center;"
              f"padding:10px 24px;font-size:{fs}px;font-weight:700;line-height:1.38;color:{color};text-align:{align};")
        if border: st += f"border-color:{border};border-width:4px;"
        if bg: st += f"background:{bg};"
        if z: st += f"z-index:{z};"
        return self.add(f'<div class="k-card" style="{st}"><div>{html_}</div></div>', at, out=out)
    def opt(self, x, y, w, letter, text, at=None, out=None, fs=25, border=None, h=None):
        st = f"left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px;" + (f"min-height:{h}px;" if h else "") + (f"border-color:{border};" if border else "")
        return self.add(f'<div class="v-opt" style="{st}"><span class="k">{letter}</span>{esc(text)}</div>', at, out=out)
    def table(self, x, y, w, cols, rows, at_rows, at_head=None, fs=25, row_hl=None):
        tid = self.nid(); trs = []
        body_rows = max(1, len(rows) - 1)
        body_h = int(min(130, max(76, (620 - 54) / body_rows)))
        for i, r in enumerate(rows):
            cls = "tr th" if i == 0 else "tr"
            cells = "".join(f'<div style="font-size:{fs}px"><div>{c}</div></div>' for c in r)
            extra = ";background:#E3F4EA" if row_hl and i in row_hl else ""
            trs.append(f'<div class="{cls}" id="{tid}-r{i}" style="grid-template-columns:{cols};min-height:{54 if i == 0 else body_h}px{extra}">{cells}</div>')
        self.els.append(f'<div class="v-tbl" id="{tid}" style="left:{x}px;top:{y}px;width:{w}px">{"".join(trs)}</div>')
        self.js.append(f'fi("#{tid}", {at_head if at_head is not None else at_rows[0]});')
        self.js.append(f'tl.set("#{tid} .tr:not(.th)", {{ opacity: 0.28 }}, 0);')
        base = at_rows[0] if at_rows else (at_head or 0.2)
        for i in range(1, len(rows)):
            pos = f"({base})+{0.18 * i:.2f}" if isinstance(base, str) else base + 0.18 * i
            self.js.append(f'tl.to("#{tid}-r{i}", {{ opacity: 1, duration: 0.3 }}, {pos});')
        return tid
    def fig(self, key, steps=None, x=40, y=160, w=1220, h=790, hls=(), at=0.15, out=None, label=True):
        src, iw, ih, lab = IMG[key]
        eid = self.nid(); cid = eid + "c"; hl_html = ""
        norm = []
        for k, spec in enumerate(hls):
            ha, ho, r, cls = spec
            rr = rect_for(key, r); norm.append((ha, ho, rr, cls))
            hl_html += f'<div class="v-hl {cls}" id="{eid}h{k}" style="left:{rr[0]}px;top:{rr[1]}px;width:{rr[2]}px;height:{rr[3]}px"></div>'
        srclab = f'<div class="src">{lab}</div>' if label else ""
        self.els.append(f'<div class="v-panel" id="{eid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="cam" id="{cid}"><img src="{src}" width="{iw}" height="{ih}" alt="">{hl_html}</div>{srclab}</div>')
        steps = steps or [(0, FULL(key))]
        r0 = zoom_rect_for(key, steps[0][1])
        self.js.append(f'tl.set("#{cid}", camP({list(r0)}, {w}, {h}, {iw}, {ih}), 0);')
        if at is not None: self.js.append(f'fi("#{eid}", {at});')
        for (t, r) in steps[1:]:
            self.js.append(f'tl.to("#{cid}", {{ ...camP({list(zoom_rect_for(key, r))}, {w}, {h}, {iw}, {ih}), duration: 0.9, ease: "power2.inOut" }}, {t});')
        for k, (ha, ho, r, cls) in enumerate(norm):
            self.js.append(f'tl.fromTo("#{eid}h{k}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {ha});')
            if ho is not None: self.js.append(f'tl.to("#{eid}h{k}", {{ opacity: 0, duration: 0.3 }}, {ho});')
        if out is not None: self.js.append(f'fo("#{eid}", {out});')
        return eid

# ---------------- 台本・設計データ ----------------
def scene_lines(sid): return SC[sid]["lines"]
def content_lines(sid):
    ls = scene_lines(sid)
    return [l for l in ls if not re.match(r"^(ここからは|では、?\d+問目|\d+問目です|最後の、?\d+問目)", l[1])]
def first_content(sid):
    ls = content_lines(sid)
    return ls[0][0] if ls else (scene_lines(sid)[0][0] if scene_lines(sid) else None)

def fig_keys(sid):
    txt = SC[sid].get("asset", "")
    keys = []
    for name in re.findall(r"([a-z0-9-]+\.png)", txt):
        k = name[:-4]
        if k in IMG and k not in keys: keys.append(k)
    return keys

def target_has(key, name): return name in TARGETS.get(key + ".png", {})

def default_hls(key, sid, lids=None):
    """ズームなしでも意味が分かるように、主な領域を残る枠線で示す。左右図は左→右。"""
    lids = lids or [l[0] for l in content_lines(sid)] or [l[0] for l in scene_lines(sid)]
    if not lids: return []
    if target_has(key, "left") and target_has(key, "right"):
        a = T(lids[0], 0.4); b = T(lids[1], 0.4) if len(lids) > 1 else line_at_frac(lids[0], 0.55)
        return [(a, b, "left", ""), (b, None, "right", "g")]
    name = "focus" if target_has(key, "focus") else ("main" if target_has(key, "main") else "full")
    if name == "full": return []
    return [(T(lids[0], 0.5), None, name, "")]

def detail_zoom_target(key, preferred=None):
    """解説中に一時的に寄る対象。正解の選択肢枠があればそれを優先し、なければ focus/main。"""
    targets = TARGETS.get(key + ".png", {})
    if preferred and preferred in targets: return preferred
    for name in ("focus", "main"):
        if name in targets: return name
    return None

def camera_zoom_name(key, target):
    """ハイライトは選択肢、カメラは行全体へ寄る図では専用 target を使う。"""
    targets = TARGETS.get(key + ".png", {})
    row = str(target) + "_row"
    return row if row in targets else target

def detail_zoom_steps(key, first_lid, last_lid, target):
    """全体表示から一度だけ寄り、シーン終了前に全体へ戻す。"""
    if not target or target == "full": return [(0, FULL(key))]
    cam_target = camera_zoom_name(key, target)
    return [(0, FULL(key)), (line_at_frac(first_lid, 0.25), cam_target), (line_at_frac(last_lid, 0.82), "full")]

def trap_zoom_plan(key, detail_lids, letters):
    """選択肢ごとの枠がある図では、説明している誤答選択肢へ順に寄る。"""
    targets = TARGETS.get(key + ".png", {})
    letter_targets = [L.lower() for L in letters[:2] if L.lower() in targets]
    first_lid = detail_lids[0]; last_lid = detail_lids[-1]
    back = line_at_frac(last_lid, 0.82)
    if len(letter_targets) >= 2:
        if len(detail_lids) >= 2:
            times = [line_at_frac(detail_lids[0], 0.25), T(detail_lids[1], 0.35)]
        else:
            times = [line_at_frac(first_lid, 0.25), line_at_frac(first_lid, 0.55)]
        steps = [(0, FULL(key)), (times[0], camera_zoom_name(key, letter_targets[0])), (times[1], camera_zoom_name(key, letter_targets[1])), (back, "full")]
        hls = [(times[0], times[1], letter_targets[0], "r"), (times[1], None, letter_targets[1], "r")]
        return steps, hls
    if letter_targets:
        zt = letter_targets[0]
        return detail_zoom_steps(key, first_lid, last_lid, zt), [(T(first_lid, 0.4), None, zt, "r")]
    zt = detail_zoom_target(key)
    if zt:
        return detail_zoom_steps(key, first_lid, last_lid, zt), [(T(first_lid, 0.4), None, zt, "")]
    return [(0, FULL(key))], []

def expr_mix(a, b, frac):
    """位置式 a から b までの frac 倍の地点を返す（build.py 展開後の JS 式）。"""
    return f"(({a}) + (({b}) - ({a})) * {frac:.3f})"

def expr_offset(a, off):
    return f"({a})+{off:.2f}" if off else a

def line_at_frac(lid, frac):
    return "{{" + lid + "}} + ({{" + lid + ".end}} - {{" + lid + "}}) * %.2f" % frac

def summary_spec(sid):
    """design.json v2 のメモから、図→要約スライドの切り替え行と式を読む。"""
    note = DSCENES.get(sid, {}).get("notes", "")
    if "【要約スライド化】" not in note: return None
    cm = re.search(r"要約カード\s*(\d+)\s*枚", note)
    m = re.search(r"切り替えは\s+([a-z0-9-]+)\s+の頭", note)
    if m:
        lid = m.group(1); at = "{{" + lid + "}}+0.3"; frac = False
    else:
        m = re.search(r"その行（([a-z0-9-]+)）の後半", note)
        if not m: raise SystemExit(f"{sid}: summary transition not found in design notes")
        lid = m.group(1); at = line_at_frac(lid, 0.6); frac = True
    return {"count": int(cm.group(1)) if cm else None, "line": lid, "at": at, "frac": frac}

def fig_panel(S, sid, keys, x=40, y=150, w=1220, h=730, hls_map=None, switch_at=None, end_at=None, distribute_end=None, zoom_map=None):
    """図を同じ枠に全体表示し、複数枚は台本の進行に合わせて順に切り替える。"""
    if not keys: return None
    lids = [l[0] for l in content_lines(sid)] or [l[0] for l in scene_lines(sid)]
    cues = [0.15]
    if len(keys) > 1:
        if distribute_end is not None:
            base = T(lids[0], 0.15) if lids else 0.15
            for i in range(1, len(keys)):
                cues.append(expr_mix(base, distribute_end, i / len(keys)))
        else:
            for i in range(1, len(keys)):
                if switch_at is not None and i == 1:
                    cues.append(switch_at)
                else:
                    idx = max(1, min(len(lids) - 1, int(len(lids) * i / len(keys))))
                    cues.append(T(lids[idx], 0.25) if lids else 1.0)
    for i, key in enumerate(keys):
        at = cues[i]
        out = cues[i + 1] if i + 1 < len(keys) else end_at
        hm = (hls_map or {}).get(key, default_hls(key, sid))
        steps = [(0, FULL(key))] + list((zoom_map or {}).get(key, []))
        S.fig(key, steps, x=x, y=y, w=w, h=h, hls=hm, at=at, out=out)

def est_card_h(txt, fs=25):
    n = len(strip_tags(txt))
    lines = max(2, (n + 22) // 23)
    return min(265, max(105, 52 + lines * int(fs * 1.18)))

def card_lines(html_, fs, w):
    """カードの実際の行数を見積もる（<br> ごとに、全角1・半角0.6 の幅で折り返し）。"""
    import math
    per = (w - 48 - 8) / fs
    n = 0
    for seg in re.split(r"<br\s*/?>", html_):
        t = strip_tags(seg)
        u = sum(0.6 if ord(ch) < 0x2E80 else 1.0 for ch in t)
        n += max(1, math.ceil(u / per))
    return n

def rail_cards(S, cards, x=1300, y=170, w=580, bottom=870):
    """右レールにカードを縦に積む。cards: (at, html, border, optional hue)
    高さは文字数と折り返しから出し、入らなければ文字を小さくする（はみ出し・重なりを出さない）。"""
    if not cards: return
    avail = bottom - y
    for fs in (25, 24, 23):
        hs = [max(c[3] if len(c) > 3 and c[3] else 0, int(card_lines(c[1], fs, w) * fs * 1.38 + 34)) for c in cards]
        total = sum(hs) + 16 * (len(cards) - 1)
        if total <= avail: break
    cy = y
    for i, c in enumerate(cards):
        at, body, border = c[0], c[1], c[2] if len(c) > 2 else "#232F3E"
        S.note(x, cy, w, hs[i], body, at=at, border=border, fs=fs)
        cy += hs[i] + 16

def summary_cards(S, sid, cards, spec, x=80, y=160, w=1760, bottom=870):
    """図のあとの要約スライド。文面は従来の右レールカードのまま、30px以上で縦に積む。"""
    if not cards: return
    fs = 30
    gap = 22
    hs = [max(104, int(card_lines(c[1], fs, w) * fs * 1.34 + 30)) for c in cards]
    total = sum(hs) + gap * (len(cards) - 1)
    avail = bottom - y
    if total > avail:
        raise SystemExit(f"{sid}: summary cards do not fit ({total}px > {avail}px)")
    cy = y + max(0, (avail - total) // 2)
    ids = [l[0] for l in scene_lines(sid)]
    try:
        start_i = ids.index(spec["line"])
    except ValueError:
        start_i = 0
    after = ids[start_i:] or [spec["line"]]
    # 残っている行があるシーンでは行頭に分け、行が足りないときは同じ行の頭から短い間隔で順に出す。
    assigned = []
    if len(after) >= len(cards):
        for i in range(len(cards)): assigned.append((after[i], i, 0, i == 0))
    else:
        counts = [0] * len(after)
        for i in range(len(cards)):
            li = min(len(after) - 1, (i * len(after)) // len(cards))
            assigned.append((after[li], i, counts[li], li == 0))
            counts[li] += 1
    positions = []
    for i, c in enumerate(cards):
        lid, _ci, occurrence, first_line = assigned[i]
        base = spec["at"] if first_line and occurrence == 0 else (expr_offset(spec["at"], occurrence * 0.34) if first_line else expr_offset(T(lid, 0.2), occurrence * 0.34))
        body, border = c[1], c[2] if len(c) > 2 else "#232F3E"
        positions.append(S.note(x, cy, w, hs[i], body, at=base, border=border, fs=fs))
        cy += hs[i] + gap
    return positions

def zoom_steps(sid):
    """要約スライド化シーンでだけ使う、控えめな camP ズーム。必ず切り替え前に full へ戻す。"""
    spec = summary_spec(sid)
    if not spec: return {}
    back = expr_offset(spec["at"], -1.2)
    z = {}
    def frac(lid, f): return line_at_frac(lid, f)
    if sid == "p02":
        z["cidr-fixed-digits"] = [(T("p02-04", 0.35), "row8"), (T("p02-05", 0.35), "row16"), (back, "full")]
    elif sid == "q01d1":
        z["cidr-fixed-digits"] = [(frac("q01d1-02", 0.18), "row8"), (frac("q01d1-02", 0.48), "row16"), (frac("q01d1-02", 0.76), "row24"), (back, "full")]
    elif sid == "q05d1":
        lid = sid + "-02"
        z["cidr-fixed-digits"] = [(frac(lid, 0.2), "row8"), (frac(lid, 0.52), "row16"), (frac(lid, 0.8), "row24"), (back, "full")]
    elif sid == "q02d1":
        z["vpc-network-map"] = [(frac("q02d1-01", 0.28), "eni"), (back, "full")]
    elif sid == "q03d2":
        z["eni-owners"] = [(frac("q03d2-01", 0.28), "private"), (back, "full")]
    elif sid == "q04d4":
        z["route-tables-per-subnet"] = [(frac("q04d4-01", 0.45), "tables"), (back, "full")]
    elif sid == "q07d2":
        z["client-vpn-two-az"] = [(frac("q07d2-01", 0.3), "right"), (back, "full")]
    elif sid == "q08d1":
        z["nat-per-az"] = [(T("q08d1-01", 0.45), "right"), (T("q08d1-02", 0.3), "left"), (back, "full")]
    elif sid == "q10d1":
        z["s3-gateway-endpoint-routes"] = [(T("q10d1-02", 0.4), "focus"), (back, "full")]
    elif sid == "q11d1":
        z["interface-endpoint-ssm"] = [(T("q11d1-02", 0.4), "focus"), (back, "full")]
    return z

def zoom_aligned_hls(sid):
    """R13 修正対象では、ズームインの前からズームアウト後まで v-hl を残す。"""
    spec = summary_spec(sid)
    if not spec: return {}
    end = spec["at"]
    if sid == "q02d1":
        return {"vpc-network-map": [(T("q02d1-01", 0.45), end, "eni", "")]}
    if sid == "q08d1":
        return {"nat-per-az": [
            (T("q08d1-02", 0.1), end, "left", ""),
            (T("q08d1-01"), T("q08d1-02", 0.8), "right", "g"),
        ]}
    if sid == "q10d1":
        return {"s3-gateway-endpoint-routes": [(T("q10d1-02"), end, "focus", "")]}
    if sid == "q11d1":
        return {"interface-endpoint-ssm": [(T("q11d1-02"), end, "focus", "")]}
    return {}

def auto_cards(sid, max_cards=3):
    cards = []
    for lid, txt, _ in content_lines(sid)[:max_cards]:
        # 長い行は文ごとに分け、右レールに収まる要点カードにする。文面は台本の表示用を使う。
        parts = [x + "。" for x in txt.split("。") if x.strip()]
        use = "".join(parts[:3]) if len(parts) > 1 else txt
        if len(use) > 150: use = "".join(parts[:2])
        cards.append((T(lid, 0.35), card_html(use, 999), "#232F3E"))
    return cards

def generic_scene(sid, title=None, chip=None, cards=None, hls_map=None, full=False):
    sc = SC[sid]
    qn = sc.get("q")
    if chip is None:
        chip = f"Q{qn} 深掘り" if qn else ("事前学習" if sid.startswith("p") else None)
    if title is None:
        title = re.sub(r"^Q\d+ 深掘り[①②③④⑤⑥⑦⑧]：", "", sc["title"])
        title = re.sub(r"^事前学習\d+：", "", title)
    S = Scene(sid, chip, title, "dark" if qn else "warn")
    keys = fig_keys(sid)
    if keys:
        cs = cards if cards is not None else auto_cards(sid)
        spec = summary_spec(sid)
        if spec:
            fig_panel(S, sid, keys, w=1840, hls_map=hls_map or zoom_aligned_hls(sid), end_at=spec["at"], distribute_end=spec["at"], zoom_map=zoom_steps(sid))
            summary_cards(S, sid, cs, spec)
        else:
            w = 1840 if full else 1220
            fig_panel(S, sid, keys, w=w, hls_map=hls_map)
            if not full: rail_cards(S, cs)
    else:
        cs = cards if cards is not None else auto_cards(sid, 4)
        y = 180
        for i, (at, body, border, *rest) in enumerate(cs):
            S.note(80, y, 1760, 150 if len(cs) <= 4 else 128, body, at=at, border=border, fs=30 if len(cs) <= 3 else 27)
            y += (150 if len(cs) <= 4 else 128) + 28
    S.write()
    return S

# ---------------- タイトル・橋渡し・クレジット ----------------
def ttl():
    src = '''<template>
  <style>
    #root { position: absolute; inset: 0; background: #F5F7FA; font-family: "Noto Sans JP", sans-serif; }
    #ttl-tag { position: absolute; left: 0; right: 0; top: 190px; text-align: center; font-size: 30px; font-weight: 700; color: #6B7A8C; letter-spacing: 0.18em; }
    #ttl-wrap { position: absolute; left: 70px; right: 70px; top: 295px; text-align: center; }
    #ttl-main { font-size: 78px; font-weight: 800; color: #232F3E; line-height: 1.32; }
    #ttl-main .accent { color: #E8772E; }
    #ttl-rule { width: 0px; height: 6px; background: #E8772E; margin: 42px auto 38px; border-radius: 3px; }
    #ttl-sub { font-size: 48px; font-weight: 700; color: #3B4B5F; line-height: 1.42; }
    #ttl-no { position: absolute; right: 72px; bottom: 54px; font-size: 26px; font-weight: 700; color: #6B7A8C; }
  </style>
  <div id="root" data-composition-id="ttl" data-width="1920" data-height="1080">
    <div id="ttl-tag">AWS 解説 第4弾</div>
    <div id="ttl-wrap">
      <div id="ttl-main"><span class="accent">CIDR</span>は重ねない、IPを持つのは<span class="accent">ENI</span></div>
      <div id="ttl-rule"></div>
      <div id="ttl-sub">VPCのCIDR・サブネット・ルートテーブル基礎の11問</div>
    </div>
    <div id="ttl-no">AWS 解説 第4弾</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#ttl-tag", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0.1);
    tl.fromTo("#ttl-main", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, 0.25);
    tl.to("#ttl-rule", { width: 660, duration: 0.5, ease: "power2.out" }, 0.65);
    tl.fromTo("#ttl-sub", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }, 0.85);
    tl.fromTo("#ttl-no", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 1.0);
    tl.to(["#ttl-wrap", "#ttl-tag", "#ttl-no"], { opacity: 0, duration: 0.5 }, {{@dur}} - 0.6);
    tl.to({}, { duration: {{@dur}} }, 0);
    window.__timelines["ttl"] = tl;
  </script>
</template>
'''
    (P / "scenes-src/ttl.html").write_text(src)

def brg():
    S = Scene("brg")
    S.text(0, 365, "では、11問です", w=1920, fs=82, color="#232F3E", weight=800, align="center", at=0.2)
    for i in range(11):
        x = 310 + i * 118
        S.add(f'<div class="k-chip dark" style="left:{x}px;top:535px;font-size:28px;padding:8px 18px">Q{i+1}</div>', T("brg-01", 0.3 + i * 0.06), "pop")
    S.write()

def crd():
    # box 側で曲名・作曲者名を差し替えやすいよう、クレジットは JS 配列にしている。
    src = '''<template>
  <style>
    #root { position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; background: #FFFFFF; }
    #crd-w { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px; }
    #crd-v { font-size: 58px; font-weight: 800; }
    #crd-h { font-size: 34px; font-weight: 800; color: #6B7A8C; margin-top: 10px; }
    #crd-b { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 64px; font-size: 29px; font-weight: 650; color: #3B4B5F; }
    #crd-o, #crd-r { font-size: 29px; font-weight: 700; color: #3B4B5F; }
  </style>
  <div id="root" data-composition-id="crd" data-width="1920" data-height="1080">
    <div id="crd-w">
      <div id="crd-v">音声: VOICEVOX:ずんだもん</div>
      <div id="crd-h">BGM・効果音（OpenTracks）</div>
      <div id="crd-b"></div>
      <div id="crd-o">音源：OpenTracks（opentracks.com）</div>
      <div id="crd-r">参考：AWS 公式ドキュメント</div>
    </div>
  </div>
  <script>
    const CREDIT_ITEMS = __CREDIT_ITEMS__;
    document.querySelector("#crd-b").innerHTML = CREDIT_ITEMS.map((x) => `<div>${x}</div>`).join("");
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#crd-w", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0.2);
    tl.to("#crd-w", { opacity: 0, duration: 0.8 }, {{@dur}} - 1.2);
    tl.to({}, { duration: {{@dur}} }, 0);
    window.__timelines["crd"] = tl;
  </script>
</template>
'''
    # 曲名・作曲者名は ../bgm_playlist.json（box の pick_bgm.py）から。無ければ仮文。
    pl = P.parent / "bgm_playlist.json"
    if pl.exists():
        cr = json.loads(pl.read_text())["credits"]
        items = [f"{re.sub(r'（[^）]*）', '', c['composer'])}『{c['title']}』" for c in cr] + ["Regu『START!!』（正解パート）"]
    else:
        items = ["BGM: （曲名・作曲者名は box が確定後に差し替え）", "正解パート: Regu『START!!』"]
    src = src.replace("__CREDIT_ITEMS__", json.dumps(items, ensure_ascii=False))
    (P / "scenes-src/crd.html").write_text(src)

# ---------------- 問題文・カウントダウン・正解 ----------------
def questions():
    out = {}
    for n in range(1, 12):
        sid = f"q{n:02d}a"; ds = DSCENES[sid]; stem = ""; choices = {}; correct = ""
        for x in ds["on_screen_text"]:
            if x.startswith("問題文"):
                stem = x.split(": ", 1)[1]
            elif re.match(r"^[ABCD]\. ", x):
                choices[x[0]] = x[3:]
            elif x.startswith("正解: "):
                correct = x[-1]
        topic = (SC[sid].get("chapter") or "").split("：", 1)[-1]
        out[n] = {"sid": sid, "stem": stem, "choices": choices, "correct": correct, "topic": topic}
    return out
QS = questions()

def choice_cues(sid):
    ls = SC[sid]["lines"]; found = {}
    for lid, txt, _ in ls:
        hits = [(m.group(1), m.start()) for m in re.finditer(r"([ABCD])は、", txt)]
        for order, (letter, _pos) in enumerate(hits):
            if letter not in found:
                idx = len([x for x in found.values() if x[0] == lid])
                found[letter] = (lid, 0.25 + idx * 1.4)
    # 1行に複数ある場合は、出現順に間隔を空ける
    for lid, txt, _ in ls:
        letters = [m.group(1) for m in re.finditer(r"([ABCD])は、", txt)]
        if len(letters) > 1:
            for i, letter in enumerate(letters): found[letter] = (lid, 0.25 + i * 1.5)
    return {k: f"{{{{{v[0]}}}}}+{v[1]:.2f}" for k, v in found.items()}

def question(n):
    q = QS[n]; sid = q["sid"]
    maxopt = max(len(x) for x in q["choices"].values())
    fq = 24 if len(q["stem"]) > 250 else (25 if len(q["stem"]) > 180 else 27)
    fo = 23 if maxopt > 95 else (24 if maxopt > 62 else 26)
    opts = "".join(f'<div class="{sid}-qo" id="{sid}-o{k.lower()}"><span class="k">{k}</span>{esc(q["choices"][k])}</div>' for k in "ABCD")
    cues = choice_cues(sid)
    cue_js = "{" + ",".join(f'"{k}":{v}' for k, v in cues.items()) + "}"
    src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; }}
    #{sid}-label {{ position: absolute; left: 80px; top: 92px; height: 52px; padding: 0 22px; border-radius: 26px; background: #232F3E; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-src {{ position: absolute; left: 190px; top: 98px; font-size: 27px; font-weight: 650; color: #6B7A8C; }}
    #{sid}-ask {{ position: absolute; right: 80px; top: 92px; height: 52px; padding: 0 24px; border-radius: 26px; background: #B8520F; color: #fff; font-size: 27px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-col {{ position: absolute; left: 60px; right: 60px; top: 156px; bottom: 132px; display: flex; flex-direction: column; gap: 14px; }}
    #{sid}-q {{ background: #fff; border: 2px solid #D0D5DD; border-radius: 18px; padding: 13px 25px; font-size: {fq}px; line-height: 1.42; font-weight: 520; flex: none; }}
    #{sid}-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 14px; min-height: 0; }}
    .{sid}-qo {{ background: #fff; border: 3px solid #D0D5DD; border-radius: 18px; padding: 10px 20px 10px 80px; position: relative; font-size: {fo}px; line-height: 1.34; font-weight: 520; overflow: hidden; display: flex; align-items: center; }}
    .{sid}-qo .k {{ position: absolute; left: 16px; top: 14px; width: 48px; height: 48px; border-radius: 12px; background: #232F3E; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-label">Q{n}</div>
    <div id="{sid}-src">{esc(q["topic"])}</div>
    <div id="{sid}-ask">どれですか</div>
    <div id="{sid}-col"><div id="{sid}-q">{esc(q["stem"])}</div><div id="{sid}-grid">{opts}</div></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo(["#{sid}-label", "#{sid}-src"], {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0.1);
    tl.fromTo("#{sid}-q", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, 0.3);
    tl.fromTo(".{sid}-qo", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, stagger: 0.12, ease: "power2.out" }}, 0.8);
    tl.fromTo("#{sid}-ask", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {{{{{sid}-02}}}});
    const cues = {cue_js};
    Object.entries(cues).forEach(([letter, cue]) => {{
      const sel = "#{sid}-o" + letter.toLowerCase();
      const others = ["A", "B", "C", "D"].filter((x) => x !== letter).map((x) => "#{sid}-o" + x.toLowerCase());
      tl.to(others, {{ opacity: 0.42, duration: 0.2 }}, cue);
      tl.to(sel, {{ opacity: 1, borderColor: "#232F3E", backgroundColor: "#FFF7F0", duration: 0.2 }}, cue);
    }});
    tl.to(".{sid}-qo", {{ opacity: 1, borderColor: "#D0D5DD", backgroundColor: "#FFFFFF", duration: 0.25 }}, {{{{{sid}-0{len(SC[sid]['lines'])}}}}});
    tl.to({{}}, {{ duration: {{{{@dur}}}} }}, 0);
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''
    (P / f"scenes-src/{sid}.html").write_text(src)

def countdown(sid):
    s = (P / "scenes-src/_countdown.html").read_text().replace("q1t", sid)
    (P / f"scenes-src/{sid}.html").write_text(s)

def answer(n):
    sid = f"q{n:02d}b"; q = QS[n]; letter = q["correct"]
    lines = scene_lines(sid); first = lines[0][0]; reason = lines[1][0] if len(lines) > 1 else first
    S = Scene(sid, f"Q{n}", "正解と理由", "ok")
    S.chip(1600, 96, f"正解 {letter}", "ok", at=T(first, 0.1), fs=28)

    # 正解発表の最初だけ選択肢を全幅で見せ、理由に入る行で draw.io 図を全幅に切り替える。
    fs = 24 if len(q["choices"][letter]) > 88 else (25 if len(q["choices"][letter]) > 65 else 27)
    fade_ids = []
    fade_ids.append(S.note(60, 160, 1800, 220, esc(q["choices"][letter]), at=T(first, 0.2), border="#2E8B57", fs=fs, align="center"))
    wrong = [x for x in "ABCD" if x != letter]
    for i, L in enumerate(wrong):
        y = 420 + i * 130
        short = q["choices"][L]
        fade_ids.append(S.add(f'<div class="k-card" style="left:60px;top:{y}px;width:1800px;height:104px;display:flex;align-items:center;padding:0 64px 0 88px;font-size:23px;font-weight:700;line-height:1.25">{esc(short)}</div>', T(first, 0.4)))
        fade_ids.append(S.add(f'<div class="k-box" style="left:74px;top:{y + 24}px;width:56px;height:56px;background:#232F3E;font-size:30px">{L}</div>', T(first, 0.4)))
        fade_ids.append(S.xm(1810, y + 26, at=T(first, 0.75 + i * 0.12)))
    for eid in fade_ids:
        S.anim(eid, None, out=T(reason, 0.12))

    keys = fig_keys(sid)
    if keys:
        detail_lids = [l[0] for l in lines[1:]] or [first]
        if n == 3 and "eni-owners" in keys and "gateway-vs-interface-endpoint" in keys and len(detail_lids) >= 2:
            # q03b-02 はゲートウェイ型、q03b-03 は ENI を持つ側の説明なので、
            # 比較図の左側から ENI 一覧図へ切り替える。
            gateway_key = "gateway-vs-interface-endpoint"
            owners_key = "eni-owners"
            gateway_lid = detail_lids[0]
            eni_lid = detail_lids[1]
            gateway_steps = [
                (0, FULL(gateway_key)),
                (line_at_frac(gateway_lid, 0.25), "left"),
                (line_at_frac(gateway_lid, 0.9), "full"),
            ]
            gateway_hls = [(T(gateway_lid, 0.4), line_at_frac(gateway_lid, 0.88), "left", "g")]
            S.fig(gateway_key, gateway_steps, x=40, y=150, w=1840, h=730, hls=gateway_hls, at=T(reason, 0.2), out=T(eni_lid, 0.2))
            owners_steps = [
                (0, FULL(owners_key)),
                (T(eni_lid, 1.0), "eni_items"),
                (line_at_frac(detail_lids[-1], 0.82), "full"),
            ]
            owners_hls = [(T(eni_lid, 1.0), None, "eni_items", "r")]
            S.fig(owners_key, owners_steps, x=40, y=150, w=1840, h=730, hls=owners_hls, at=T(eni_lid, 0.2))
        else:
            zt = detail_zoom_target(keys[0], letter.lower())
            hm = [(T(detail_lids[0], 0.4), None, zt, "g")] if zt else default_hls(keys[0], sid, detail_lids)
            steps = detail_zoom_steps(keys[0], detail_lids[0], detail_lids[-1], zt)
            S.fig(keys[0], steps, x=40, y=150, w=1840, h=730, hls=hm, at=T(reason, 0.2))
    S.write()

TRAP_LETTERS = {1:"B",2:"AD",3:"CD",4:"A",5:"AB",6:"B",7:"A",8:"C",9:"B",10:"C",11:"B"}
def trap(n):
    sid = f"q{n:02d}c"; q = QS[n]; letters = TRAP_LETTERS.get(n, "")
    lines = scene_lines(sid); base = lines[0][0]; detail = lines[1][0] if len(lines) > 1 else base
    S = Scene(sid, f"Q{n}", "陥りやすいポイント", "warn")
    fade_ids = []
    for i, L in enumerate(letters[:2]):
        fade_ids.append(S.opt(60, 165 + i * 200, 1800, L, q["choices"][L], at=T(base, 0.25 + i * 0.12), fs=23 if len(q["choices"][L]) > 90 else 24, border="#E8772E"))
    for eid in fade_ids:
        S.anim(eid, None, out=T(detail, 0.12))
    keys = fig_keys(sid)
    if keys:
        detail_lids = [l[0] for l in lines[1:]] or [base]
        steps, hm = trap_zoom_plan(keys[0], detail_lids, letters)
        S.fig(keys[0], steps, x=40, y=150, w=1840, h=730, hls=hm, at=T(detail, 0.2))
    S.write()

# ---------------- 事前学習 ----------------
def pre_scenes():
    generic_scene("p01", title="0. この動画で使う地図", cards=[
        (T("p01-02",0.4), "<b>VPC 10.0.0.0/16</b><br>東京リージョン<br>AZ 1a・1cに4つのサブネット", "#2F6FB5"),
        (T("p01-03",0.4), "VPC は IP を持たない<br>持つのは範囲（CIDR）だけ<br><b style='color:#E8772E'>IP を持つのは ENI</b>", "#E8772E")])
    generic_scene("p02", title="1. IPアドレスとCIDRの読み方", cards=[
        (T("p02-02",0.4), "10.0.10.5<br>＝ <b>10 / 0 / 10 / 5</b><br>0〜255の数字が4つ", "#232F3E"),
        (T("p02-04",0.2), "<b>/8</b> 10.○.○.○<br>動く数字3つ → 約1677万個", "#2F6FB5"),
        (T("p02-05",0.2), "<b>/16</b> 10.0.○.○<br>動く数字2つ → 65,536個", "#2F6FB5"),
        (T("p02-06",0.2), "<b>/24</b> 10.0.10.○<br>動く数字1つ → 256個", "#2F6FB5")])
    generic_scene("p03", title="2. 予約される5個", cards=[
        (T("p03-02",0.4), ".0 ネットワーク<br>.1 VPCルーター<br>.2 DNSサーバー<br>.3 将来用<br>.255 末尾", "#C0392B"),
        (T("p03-03",0.3), "<span style='font-size:42px'><b>256 − 5 ＝ 251</b></span><br>使えるのは .4〜.254", "#2E8B57"),
        (T("p03-04",0.3), "VPCもサブネットも<br><b>/16より大きい範囲<br>（/8など）は使えない</b>", "#E8772E")])
    generic_scene("p04", title="3. VPCの範囲をサブネットに切り分ける", cards=[
        (T("p04-02",0.4), "条件3つ<br>① VPCの範囲の中<br>② ほかと重ならない<br>③ 1つのAZだけ", "#2F6FB5"),
        (T("p04-04",0.3), "IGW宛てがある<br>→ <b>パブリック</b><br>ない → <b>プライベート</b>", "#E8772E"),
        (T("p04-05",0.3), "0番台 パブリック<br>10番台 アプリ<br>20番台 DB<br>3つ目の数字で用途を分ける", "#2E8B57")])
    generic_scene("p05", title="4. IPアドレスを持つのはENI", cards=[
        (T("p05-02",0.4), "<b>ENI ＝ VPCの中のネットワークカード</b><br>1つのサブネットに作られ、範囲からIPをもらう<br>SGはENIに付く", "#E8772E"),
        (T("p05-03",0.3), "EC2／RDS／ALB・NLB<br>NAT／VPC内Lambda<br>インターフェイス型／Client VPN", "#2E8B57"),
        (T("p05-04",0.3), "ゲートウェイ型だけ<br><b>ENIなし</b><br>ルートテーブルに行を足す", "#C0392B")])
    generic_scene("p06", title="5. ルートテーブル", cards=[
        (T("p06-02",0.4), "① サブネットは同時に1つ<br>② 1つを複数で共有できる<br>③ 紐づけなし＝メイン", "#2F6FB5"),
        (T("p06-03",0.3), "local ルート<br><span class='k-mono'>10.0.0.0/16 → local</span><br>最初から入っていて消せない", "#232F3E"),
        (T("p06-04",0.3), "パブリック<br><span class='k-mono'>0.0.0.0/0 → IGW</span><br>プライベート<br><span class='k-mono'>0.0.0.0/0 → 同じAZのNAT</span>", "#E8772E")])
    generic_scene("p07", title="6. CIDRの重複", cards=[
        (T("p07-02",0.3), "確かめ方<br><b>固定された数字を前から比べる</b><br>1つでも違えばかぶらない", "#2F6FB5"),
        (T("p07-03",0.3), "中に入るのは <b style='color:#2E8B57'>OK</b><br>サブネットはVPCの中に入るのが正しい", "#2E8B57"),
        (T("p07-04",0.3), "区別する2つがかぶると <b style='color:#C0392B'>NG</b><br>サブネット同士／VPC同士<br>VPCと本社／Client VPN", "#C0392B")])
    # p08 は図なしのまとめカード
    S = Scene("p08", "事前学習", "まとめ3行", "warn")
    rows=[("p08-01","① VPCはIPを持たない<br>IPを持つのはサブネットの中の <b>ENI</b>"),("p08-02","② サブネットはVPCの範囲を重ならないように切る<br>1つのAZ・使える数は <b>5つ引いた数</b>"),("p08-03","③ ルートテーブルは1つ紐づく・共有できる・なければメイン<br>つなぐ相手とは <b>CIDRを重ねない</b>")]
    for i,(lid,tx) in enumerate(rows): S.note(100,180+i*235,1720,190,tx,at=T(lid,0.25),border="#E8772E",fs=34)
    S.write()

# ---------------- 表カードが主役の深掘り ----------------
def table_scene(sid, rows, cols="1fr 1fr 1fr", fs=25, figkey=None, title=None, extra=None):
    sc=SC[sid]; qn=sc.get('q')
    S=Scene(sid,f"Q{qn} 深掘り" if qn else None,title or re.sub(r"^Q\d+ 深掘り[①②③④⑤⑥⑦⑧]：","",sc['title']),"dark")
    lids=[l[0] for l in scene_lines(sid)]
    ats=[T(x,0.35) for x in lids]
    # 数値比較が主役の場面では、小さい参照図を横に置かず HTML の表を全幅にする。
    # figkey は台本上の参照として残すが、ここでは draw.io パネルを出さない。
    S.table(60,165,1800,cols,rows,ats,at_head=T(lids[0],0.1),fs=fs)
    if extra: extra(S)
    S.write()

def special_tables():
    table_scene("q02d3",[
      ["例","判定","理由"],
      ["10.0.10.○ と 10.0.20.○","<b style='color:#2E8B57'>OK</b>","3つ目が違う"],
      ["10.0.10.○ と 10.0.10.○","<b style='color:#C0392B'>NG</b>","全部同じ（A）"],
      ["10.0.○.○ /16 と 10.0.10.○ /24","<b style='color:#C0392B'>NG</b>","サブネット同士の入れ子"],
      ["10.1.0.○","<b style='color:#C0392B'>作れない</b>","2つ目が違い VPC の外"]],"1.15fr .55fr 1.3fr",24,"cidr-overlap-ng-subnets","数値で比べる：重なるサブネット")
    table_scene("q05d7",[
      ["関係","OK例","NG例"],
      ["サブネット同士","10.0.10.0/24 と 10.0.20.0/24","同じ 10.0.10.0/24／/16 と /24 の入れ子"],
      ["VPC 同士","10.0.0.0/16 と 10.1.0.0/16","10.0.0.0/16 同士"],
      ["VPC と本社","VPC 10.0.0.0/16・本社 192.168.0.0/16","本社 10.0.0.0/8 が VPC を含む"],
      ["クライアント CIDR","172.16.0.0/22","VPC や本社と重なる／/22より小さい"]],".9fr 1.35fr 1.55fr",23,None,"まとめの表と、実際の会社だと",
      extra=lambda S:S.note(60,750,1800,120,"実際の会社だと：本番 <span class='k-mono'>10.0.0.0/16</span>・dev <span class='k-mono'>10.1.0.0/16</span>・本社 <span class='k-mono'>192.168.0.0/16</span>・Client VPN <span class='k-mono'>172.16.0.0/22</span>。IPAM で割り当てを管理する",at=T("q05d7-04",0.4),border="#2F6FB5",fs=24))
    table_scene("q06d3",[
      ["選択肢","判定","数値の見方"],
      ["A 10.0.252.0/22","<b style='color:#C0392B'>NG</b>","前から 10・0 が VPC と同じ（VPCの中）"],
      ["D 192.168.252.0/22","<b style='color:#C0392B'>NG</b>","192・168 が本社と同じ（本社の中）"],
      ["B 172.16.0.0/28","<b style='color:#C0392B'>NG</b>","かぶらないが /22 より小さい"],
      ["C 172.16.0.0/22","<b style='color:#2E8B57'>正解</b>","VPCとも本社とも重ならない"]],"1.05fr .45fr 1.65fr",23,"client-cidr-ng-cases","NGの選択肢を数値で見る")
    table_scene("q09d3",[
      ["","NATゲートウェイ","送信専用IGW"],
      ["対象","IPv4","IPv6"],
      ["デフォルトルート","0.0.0.0/0","::/0"],
      ["置き場所","パブリックサブネットにENIとElastic IP","VPCに付ける"],
      ["料金","時間料金とデータ処理料金","追加料金なし"]],".75fr 1.35fr 1.35fr",23,"egress-only-igw-ipv6","NATゲートウェイと比べる")
    rows=[
      ["","ゲートウェイ型","インターフェイス型"],
      ["対象","S3・DynamoDB","多くのサービス"],
      ["ENI","なし","あり"],
      ["料金","追加料金なし","時間とデータ処理"],
      ["オンプレから","使えない","使える"]]
    table_scene("q10d3",rows,".8fr 1.3fr 1.35fr",23,"gateway-vs-interface-endpoint","ゲートウェイ型とインターフェイス型の比較")
    rows2=[
      ["","ゲートウェイ型","インターフェイス型"],
      ["ENI","なし","あり"],
      ["ルートテーブルの行","足す","足さない"],
      ["セキュリティグループ","付けられない","ENIに付く"],
      ["料金","追加料金なし","時間とデータ処理"],
      ["対象","S3・DynamoDB","多くのサービス"]]
    table_scene("q11d4",rows2,".9fr 1.25fr 1.35fr",23,"gateway-vs-interface-endpoint","ゲートウェイ型との比較表")

# ---------------- まとめ ----------------
def sum_scene():
    S=Scene("sum","まとめ",None,"warn")
    basics=[("sum-02","① IPを持つのは VPC ではなく ENI"),("sum-03","② CIDRは前から数字を比べる。区別する範囲は重ねない"),("sum-04","③ ルートテーブルは1つ紐づく・共有・なければメイン")]
    for i,(lid,tx) in enumerate(basics): S.note(60,160+i*100,1800,84,tx,at=T(lid,0.2),border="#E8772E",fs=29)
    qs=[("sum-06","Q1 251個　Q2 VPCの内側・重ならない・1つのAZ　Q3 ゲートウェイ型だけENIなし　Q4 紐づけなし＝メイン"),("sum-07","Q5 前から数字を比べる　Q6 クライアントCIDRは3つと重ねない　Q7 入口のENIを2つのAZに　Q8 NATはAZごと"),("sum-08","Q9 IPv6は送信専用IGW　Q10 S3はゲートウェイ型　Q11 インターフェイス型はSGとプライベートDNS")]
    for i,(lid,tx) in enumerate(qs): S.note(60,470+i*140,1800,105,tx,at=T(lid,0.25),border="#232F3E",fs=26)
    S.chip(1000,96,"つなぐ相手とは CIDR を重ねない。IP を持つのは ENI","ok",at=T("sum-09",0.1),fs=24)
    S.write()

# ---------------- 生成本体 ----------------
def generate():
    ttl(); pre_scenes(); brg(); sum_scene(); crd()
    for n in range(1,12):
        question(n); countdown(f"q{n:02d}t"); answer(n); trap(n)
    special_tables()
    special = {"ttl", "brg", "sum", "crd"} | {f"p{i:02d}" for i in range(1, 9)}
    for n in range(1, 12):
        special.update({f"q{n:02d}a", f"q{n:02d}t", f"q{n:02d}b", f"q{n:02d}c"})
    special.update({"q02d3", "q05d7", "q06d3", "q09d3", "q10d3", "q11d4"})
    for sc in SCENES:
        sid=sc["id"]
        if sid not in special:
            generic_scene(sid)
    # HTML/CSS ネイティブ図の v3 シーンを、PNG ベースの生成結果へ上書きする。
    # 概念・数値・包含関係の事前学習と Q1 は v3、実務構成中心の Q2 以降は PNG 図を使う。
    import shutil
    overrides = P / "scenes-v3-overrides"
    if overrides.exists():
        for src in overrides.glob("*.html"):
            shutil.copy2(src, P / "scenes-src" / src.name)

    # 必須シーンが全部あるか、禁則語が画面ソースに入っていないかを確かめる
    missing=[sc["id"] for sc in SCENES if not (P/f"scenes-src/{sc['id']}.html").exists()]
    if missing: raise SystemExit("missing scenes: "+",".join(missing))
    import glob
    for f in glob.glob(str(P/"scenes-src/*.html")):
        txt=open(f).read()
        assert not re.search(r"セット\s*[0-9０-９]+|勘太|てつや|虫眼鏡",txt),f
    print("wrote",len(list((P/'scenes-src').glob('*.html'))),"scene sources")

if __name__ == "__main__":
    generate()
