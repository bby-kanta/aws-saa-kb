# -*- coding: utf-8 -*-
"""v2 新規シーン用の小さな DSL。scenes-src/<id>.html（build.py のテンプレ形式）を書き出す。
座標は 1920x1080 の絶対座標。時刻は "{{line-id}}+0.3" のような式（build.py が展開）か数値。
ネットワーク図の部品（VPC / サブネット / EC2 / ENI / エンドポイント / ルートテーブル）を共通化し、
すべての構成図が VPC → サブネット → EC2 ＋ ENI を持つようにする。
"""
import html, pathlib
P = pathlib.Path(__file__).resolve().parent.parent

def T(lid, off=0.0):
    return f"{{{{{lid}}}}}+{off}" if off else f"{{{{{lid}}}}}"
def TE(lid, off=0.0):
    return f"{{{{{lid}.end}}}}+{off}"

class Scene:
    def __init__(self, sid, chip=None, title=None, chip_cls="dark"):
        self.sid = sid; self.n = 0; self.els = []; self.svg = []; self.js = []; self.css = []
        self.hidden0 = []
        if chip:
            self.chip_el = self.add(f'<div class="k-chip {chip_cls}" style="left:80px;top:96px">{chip}</div>', at=0.1)
        if title:
            self.add(f'<div class="v-title" style="left:{80 + (len(chip or "") * 22 + 65 if chip else 0)}px;top:98px">{title}</div>', at=0.15)

    def nid(self):
        self.n += 1; return f"{self.sid}-e{self.n}"

    # 汎用: html は id を持たない1要素（先頭タグに id を挿入）
    def add(self, h, at=None, how="fi", out=None, eid=None, d=None):
        eid = eid or self.nid()
        i = h.index(" ") if h.index(" ") < h.index(">") else h.index(">")
        h = h[:i] + f' id="{eid}"' + h[i:]
        self.els.append(h)
        self.anim(eid, at, how, out, d)
        return eid

    def anim(self, eid, at, how="fi", out=None, d=None):
        sel = f'"#{eid}"'
        if at is not None:
            if how == "fi":
                self.js.append(f"fi({sel}, {at});")
            elif how == "pop":
                self.js.append(f"pop({sel}, {at});")
            elif how == "draw":
                self.js.append(f"draw({sel}, {at}, {d or 0.5});")
            elif how == "grow":
                self.js.append(f'tl.fromTo({sel}, {{ scaleX: 0 }}, {{ scaleX: 1, duration: {d or 0.5}, ease: "power2.out" }}, {at});')
            elif how == "fade":
                self.js.append(f"fa({sel}, {at});")
        if out is not None:
            self.js.append(f"fo({sel}, {out});")

    def raw_js(self, s): self.js.append(s)
    def hl(self, eid, at, color="46,139,87"):
        self.js.append(f'tl.fromTo("#{eid}", {{ boxShadow: "0 0 0 0 rgba({color},0)" }}, {{ boxShadow: "0 0 0 12px rgba({color},0.40)", duration: 0.35, yoyo: true, repeat: 1 }}, {at});')
    def dim(self, eids, at, op=0.3):
        sel = ",".join(f'"#{e}"' for e in eids)
        self.js.append(f"tl.to([{sel}], {{ opacity: {op}, duration: 0.3 }}, {at});")

    # ---- 基本部品
    def card(self, x, y, w, h, title=None, at=None, out=None, border=None, tcolor="#232F3E", bg=None):
        st = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;" + (f"border-color:{border};border-width:4px;" if border else "") + (f"background:{bg};" if bg else "")
        inner = f'<div class="v-ct" style="color:{tcolor}">{title}</div>' if title else ""
        return self.add(f'<div class="k-card" style="{st}">{inner}</div>', at, out=out)
    def box(self, x, y, w, h, text, cls="c-ec2", small=None, at=None, how="fi", out=None, fs=None):
        sm = f"<small>{small}</small>" if small else ""
        st = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;" + (f"font-size:{fs}px;" if fs else "")
        return self.add(f'<div class="k-box {cls}" style="{st}">{text}{sm}</div>', at, how, out)
    def chip(self, x, y, text, cls="ok", at=None, how="pop", out=None, fs=None):
        st = f"left:{x}px;top:{y}px;" + (f"font-size:{fs}px;" if fs else "")
        return self.add(f'<div class="k-chip {cls}" style="{st}">{text}</div>', at, how, out)
    def text(self, x, y, text, w=None, fs=30, color="#3B4B5F", weight=700, at=None, how="fi", out=None, align="left", cls=""):
        st = f"left:{x}px;top:{y}px;font-size:{fs}px;color:{color};font-weight:{weight};text-align:{align};" + (f"width:{w}px;" if w else "white-space:nowrap;")
        return self.add(f'<div class="k-t {cls}" style="{st}">{text}</div>', at, how, out)
    def code(self, x, y, w, lines, at=None, out=None, fs=28):
        body = "<br>".join(lines)
        return self.add(f'<div class="v-code" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px">{body}</div>', at, out=out)
    def xm(self, x, y, at=None, out=None): return self.add(f'<div class="k-x" style="left:{x}px;top:{y}px">✕</div>', at, "pop", out)
    def vm(self, x, y, at=None, out=None): return self.add(f'<div class="k-v" style="left:{x}px;top:{y}px">✓</div>', at, "pop", out)
    def arrow(self, pts, color="k", dash=False, head=True, at=None, out=None, d=0.5, both=False, width=None):
        dd = "M" + " L".join(f"{x} {y}" for x, y in pts)
        mk = {"k": "ak", "g": "ag", "o": "ao", "r": "ar", "p": "ap", "b": "ab"}[color]
        cls = "ln" + ("" if color == "k" else f" {color}") + (" dash" if dash else "")
        eid = self.nid()
        m = f' marker-end="url(#{self.sid}-{mk})"' if head else ""
        if both: m += f' marker-start="url(#{self.sid}-{mk})"'
        st = (f"stroke-width:{width};" if width else "") + ("opacity:0;" if (at is not None and not dash) else "")
        sw = f' style="{st}"' if st else ""
        self.svg.append(f'<path id="{eid}" class="{cls}" pathLength="1" d="{dd}"{m}{sw}/>')
        if at is not None:
            if dash:
                self.js.append(f'fa("#{eid}", {at});')
            else:
                self.js.append(f'draw("#{eid}", {at}, {d});')
        if out is not None: self.js.append(f'fo("#{eid}", {out});')
        return eid

    # ---- ネットワーク部品
    def vpc(self, x, y, w, h, label="VPC", at=None, out=None):
        return self.add(f'<div class="v-vpc" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span class="v-tag">{label}</span></div>', at, out=out)
    def subnet(self, x, y, w, h, label="プライベートサブネット", public=False, at=None, out=None):
        c = "v-sub pub" if public else "v-sub"
        return self.add(f'<div class="{c}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span class="v-tag">{label}</span></div>', at, out=out)
    def ec2(self, x, y, w=200, h=110, text="EC2", small=None, at=None, out=None, fs=None):
        return self.box(x, y, w, h, text, "c-ec2", small, at, "fi", out, fs)
    def eni(self, x, y, at=None, out=None, label="ENI", cls=""):
        return self.add(f'<div class="v-eni {cls}" style="left:{x}px;top:{y}px">{label}</div>', at, "fi", out)
    def ifep(self, x, y, w, h, name, at=None, out=None, eni_side="left", fs=None):
        """インターフェイス型エンドポイント（自分の ENI 付き）。ENI の座標を返す"""
        b = self.box(x, y, w, h, name, "c-ep", "インターフェイス型", at, "fi", out, fs)
        ex = x - 46 if eni_side == "left" else (x + w - 38 if eni_side == "right" else x + w // 2 - 42)
        ey = y + h // 2 - 24 if eni_side in ("left", "right") else y + h - 24
        e = self.eni(ex, ey, at, out)
        return b, e, (ex, ey)
    def gwep(self, x, y, w, h, name="S3 ゲートウェイ型", at=None, out=None, small="ENI なし"):
        return self.box(x, y, w, h, name, "c-gw", small, at, "fi", out)
    def rt(self, x, y, w, rows, title="ルートテーブル", at=None, out=None, hl_rows=None):
        rs = "".join(f'<div class="r{" hl" if hl_rows and i in hl_rows else ""}">{r}</div>' for i, r in enumerate(rows))
        return self.add(f'<div class="v-rt" style="left:{x}px;top:{y}px;width:{w}px"><div class="h">{title}</div>{rs}</div>', at, out=out)
    def sg(self, x, y, text, cls="ok", at=None, out=None):
        return self.chip(x, y, f"SG：{text}", cls, at, "pop", out)
    def cloud(self, x, y, w, h, text, small=None, cls="c-ssm", at=None, out=None):
        return self.box(x, y, w, h, text, cls + " v-cloud", small, at, "fi", out)
    def person(self, x, y, text, at=None, out=None, w=170, h=96):
        return self.box(x, y, w, h, text, "c-op", None, at, "fi", out)
    def panel(self, x, y, w, h, src, iw, ih, rect, label, at=None, out=None, moves=(), hl_moves=()):
        """draw.io 図のパネル。moves は (時刻, カメラ矩形, 秒)、hl_moves は (時刻, 強調矩形 or None)。"""
        eid = self.nid(); cid = eid + "c"
        hls = []
        for i, (_t, r) in enumerate(hl_moves):
            if r is None:
                continue
            hid = f"{cid}h{i}"
            hls.append((hid, r, i))
        hl_html = "".join(f'<div class="v-hl" id="{hid}" style="left:{r[0]}px;top:{r[1]}px;width:{r[2]}px;height:{r[3]}px"></div>' for hid, r, _i in hls)
        self.els.append(f'<div class="v-panel" id="{eid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="cam" id="{cid}"><img src="{src}" width="{iw}" height="{ih}" alt="">{hl_html}</div><div class="src">{label}</div></div>')
        self.js.append(f'tl.set("#{cid}", camP({list(rect)}, {w}, {h}, {iw}, {ih}), 0);')
        if at is not None: self.js.append(f'fi("#{eid}", {at});')
        for (t, r, dur) in moves:
            self.js.append(f'tl.to("#{cid}", {{ ...camP({list(r)}, {w}, {h}, {iw}, {ih}), duration: {dur}, ease: "power2.inOut" }}, {t});')
        by_id = {i: hid for hid, _r, i in hls}
        current = None
        for i, (t, r) in enumerate(hl_moves):
            if current and (r is None or i not in by_id or by_id.get(i) != current):
                self.js.append(f'fo("#{current}", {t}, 0.2);')
                current = None
            if r is not None and i in by_id:
                hid = by_id[i]
                if hid != current:
                    self.js.append(f'tl.set("#{hid}", {{ opacity: 1 }}, {t});')
                    current = hid
        if current:
            self.js.append(f'fo("#{current}", {{{{@dur}}}} - 0.8, 0.3);')
        if out is not None: self.js.append(f'fo("#{eid}", {out});')
        return eid

    def write(self):
        css = "\n".join(self.css)
        svg = "\n".join(self.svg)
        els = "\n    ".join(self.els)
        src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; }}
/*@common*/
{css}
  </style>
  <div id="root" data-composition-id="{self.sid}" data-width="1920" data-height="1080">
    <svg class="k-svg" viewBox="0 0 1920 1080" style="z-index:3">
{{{{>defs}}}}
{svg}
    </svg>
    {els}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const IN = {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }};
    const fi = (s, t) => tl.fromTo(s, {{ opacity: 0, y: 8 }}, IN, t);
    const fa = (s, t) => tl.fromTo(s, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35 }}, t);
    const fo = (s, t, d = 0.3) => tl.to(s, {{ opacity: 0, duration: d }}, t);
    const pop = (s, t) => tl.fromTo(s, {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, t);
    const draw = (s, t, d = 0.5) => {{ tl.set(s, {{ opacity: 1 }}, t); tl.fromTo(s, {{ strokeDasharray: "0 1" }}, {{ strokeDasharray: "1 0", duration: d, ease: "power1.inOut" }}, t); }};
    const camP = (r, W, H, iw, ih) => {{ const s = Math.min(W / r[2], H / r[3]); let x = (W - r[2] * s) / 2 - r[0] * s, y = (H - r[3] * s) / 2 - r[1] * s;
      if (ih) {{ const sw = iw * s, sh = ih * s; x = sw > W ? Math.min(0, Math.max(W - sw, x)) : (W - sw) / 2; y = sh > H ? Math.min(0, Math.max(H - sh, y)) : (H - sh) / 2; }}
      return {{ x: x, y: y, scale: s }}; }};
    {chr(10).join("    " + j for j in self.js)}
    tl.to({{}}, {{ duration: {{{{@dur}}}} }}, 0);
    window.__timelines["{self.sid}"] = tl;
  </script>
</template>
'''
        (P / "scenes-src" / f"{self.sid}.html").write_text(src)
