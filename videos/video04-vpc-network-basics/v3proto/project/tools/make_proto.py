#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""video04 v3 試作（事前学習〜Q1）の入力・シーン・タイムラインを作る。
本物の行尺と字幕だけを main の project から引き、画面は PNG に頼らない HTML/CSS 図で組み直す。"""
import html, json, math, re, shutil, struct, subprocess, sys, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # videos/video04-vpc-network-basics
V = ROOT / "v3proto"
P = V / "project"
SRC_PROJECT = ROOT / "project"
SCENE_IDS = ["ttl", "p01", "p02", "p03", "p04", "p05", "p06", "p07", "p08", "brg", "q01a", "q01t", "q01b", "q01c", "q01d1", "q01d2", "q01d3"]


def esc(s): return html.escape(str(s), quote=False)
def T(lid, off=0.0):
    base = "{{" + lid + "}}"
    return base + (f"+{off:.2f}" if off else "")
def TE(lid, off=0.0):
    base = "{{" + lid + ".end}}"
    return base + (f"+{off:.2f}" if off else "")
def PLUS(t, off):
    return f"({t})+{off:.2f}" if isinstance(t, str) else t + off

class Scene:
    def __init__(self, sid, chip=None, title=None, warn=True):
        self.sid = sid; self.n = 0; self.els = []; self.js = []; self.css = []
        if chip:
            cls = "warn" if warn else "dark"
            self.add(f'<div class="k-chip {cls}" style="left:80px;top:96px">{esc(chip)}</div>', at=0.1)
        if title:
            x = 270 if chip else 80
            self.add(f'<div class="v-title" style="left:{x}px;top:98px">{esc(title)}</div>', at=0.15)
    def nid(self):
        self.n += 1
        return f"{self.sid}-e{self.n}"
    def add(self, h, at=None, how="fi", out=None, eid=None):
        eid = eid or self.nid()
        i = h.index(" ") if " " in h[:h.index(">")+1] else h.index(">")
        h = h[:i] + f' id="{eid}"' + h[i:]
        self.els.append(h)
        if at is not None:
            if how == "pop": self.js.append(f'pop("#{eid}", {at});')
            elif how == "fa": self.js.append(f'fa("#{eid}", {at});')
            else: self.js.append(f'fi("#{eid}", {at});')
        if out is not None: self.js.append(f'fo("#{eid}", {out});')
        return eid
    def txt(self, x, y, text, w=None, fs=30, color="#3B4B5F", weight=700, at=None, out=None, align="left", cls="", how="fi", mono=False):
        st = f"left:{x}px;top:{y}px;font-size:{fs}px;color:{color};font-weight:{weight};text-align:{align};line-height:1.42;"
        st += f"width:{w}px;" if w else "white-space:nowrap;"
        if mono: st += 'font-family:"DejaVu Sans Mono","Noto Sans JP",monospace;'
        return self.add(f'<div class="k-t {cls}" style="{st}">{text}</div>', at, how, out)
    def card(self, x, y, w, h, body, at=None, out=None, border="#232F3E", fs=30, bg="#fff", color="#232F3E", align="left", pad=22):
        st = (f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center;"
              f"padding:{pad}px;font-size:{fs}px;font-weight:700;line-height:1.42;color:{color};text-align:{align};"
              f"border-color:{border};border-width:4px;background:{bg};")
        return self.add(f'<div class="k-card" style="{st}"><div>{body}</div></div>', at, out=out)
    def chip(self, x, y, text, cls="ok", at=None, out=None, fs=28):
        return self.add(f'<div class="k-chip {cls}" style="left:{x}px;top:{y}px;font-size:{fs}px">{esc(text)}</div>', at, "pop", out)
    def box(self, x, y, w, h, text, cls="c-ec2", small=None, at=None, out=None, fs=28):
        sm = f"<small>{esc(small)}</small>" if small else ""
        return self.add(f'<div class="k-box {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{fs}px">{esc(text)}{sm}</div>', at, out=out)
    def hl(self, x, y, w, h, at, out=None, color="orange", eid=None):
        st = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px"
        e = self.add(f'<div class="proto-hl {color}" style="{st}"></div>', at=at, how="fa", out=out, eid=eid)
        return e
    def vpc(self, x, y, w, h, label="VPC 10.0.0.0/16", at=0.2, out=None):
        return self.add(f'<div class="v-vpc" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span class="v-tag">{esc(label)}</span></div>', at, out=out)
    def subnet(self, x, y, w, h, label, public=False, at=0.25, out=None):
        c = "v-sub pub" if public else "v-sub"
        return self.add(f'<div class="{c}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span class="v-tag">{esc(label)}</span></div>', at, out=out)
    def eni(self, x, y, at=None, out=None, label="ENI"):
        return self.add(f'<div class="v-eni" style="left:{x}px;top:{y}px">{esc(label)}</div>', at, "pop", out)
    def res(self, x, y, w, h, name, cls="c-ec2", small=None, at=None, out=None, eni=True):
        b = self.box(x, y, w, h, name, cls, small, at, out)
        e = self.eni(x + w - 72, y + h - 48, at, out) if eni else None
        return b, e
    def rt(self, x, y, w, rows, title="ルートテーブル", at=None, out=None):
        body = "".join(f'<div class="r">{esc(r)}</div>' for r in rows)
        return self.add(f'<div class="v-rt" style="left:{x}px;top:{y}px;width:{w}px"><div class="h">{esc(title)}</div>{body}</div>', at, out=out)
    def arrow(self, x1, y1, x2, y2, color="#232F3E", at=None, out=None, width=5, dash=False):
        # SVG line as HTML-absolutely positioned SVG, deterministic draw animation is unnecessary for proto.
        x, y = min(x1, x2), min(y1, y2)
        w, h = abs(x2-x1) or 1, abs(y2-y1) or 1
        sx, sy = x1-x, y1-y; ex, ey = x2-x, y2-y
        dashs = 'stroke-dasharray="12 10"' if dash else ""
        eid = self.nid()
        self.els.append(f'<svg id="{eid}" class="proto-line" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><line x1="{sx}" y1="{sy}" x2="{ex}" y2="{ey}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" {dashs}/><circle cx="{ex}" cy="{ey}" r="8" fill="{color}"/></svg>')
        if at is not None: self.js.append(f'fa("#{eid}", {at});')
        if out is not None: self.js.append(f'fo("{eid}", {out});')
        return eid
    def write(self):
        (P / "scenes-src" / f"{self.sid}.html").write_text(f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; }}
/*@common*/
{chr(10).join(self.css)}
  </style>
  <div id="root" data-composition-id="{self.sid}" data-width="1920" data-height="1080">
    {chr(10)    .join(self.els)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const IN = {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }};
    const fi = (s, t) => tl.fromTo(s, {{ opacity: 0, y: 8 }}, IN, t);
    const fa = (s, t) => tl.fromTo(s, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35 }}, t);
    const fo = (s, t, d = 0.3) => tl.to(s, {{ opacity: 0, duration: d }}, t);
    const pop = (s, t) => tl.fromTo(s, {{ opacity: 0, scale: 0.65 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, t);
    {chr(10)    .join("    " + j for j in self.js)}
    tl.to({{}}, {{ duration: {{{{@dur}}}} }}, 0);
    window.__timelines["{self.sid}"] = tl;
  </script>
</template>
''', encoding="utf-8")

# ---------- reusable diagram pieces ----------
def simple_map(S, x=90, y=185, w=1740, h=650, at=0.2, out=None, with_rt=True):
    ids = {}
    ids["vpc"] = S.vpc(x, y, w, h, at=at, out=out)
    azw = (w - (590 if with_rt else 150)) / 2
    for i, az in enumerate(("ap-northeast-1a", "ap-northeast-1c")):
        ax = x + 55 + i * (azw + 40)
        ids[f"az{i}"] = S.add(f'<div class="proto-az" style="left:{ax}px;top:{y+72}px;width:{azw}px;height:{h-120}px"><span>{az}</span></div>', at+0.15, out=out)
        pub = S.subnet(ax+30, y+140, azw-60, 185, "パブリック 10.0.%d.0/24" % (0 if i == 0 else 1), True, at+0.3, out)
        prv = S.subnet(ax+30, y+365, azw-60, 190, "プライベート 10.0.1%d.0/24" % (0 if i == 0 else 1), False, at+0.42, out)
        ids[f"pub{i}"] = pub; ids[f"prv{i}"] = prv
        if i == 0:
            ids["alb"] = S.res(ax+70, y+205, 205, 82, "ALB", "c-alb", at=at+0.55, out=out)[0]
            ids["ec2a"] = S.res(ax+70, y+430, 205, 82, "EC2", "c-ec2", at=at+0.65, out=out)[0]
            ids["nat"] = S.res(ax+300, y+205, 230, 82, "NAT GW", "c-ep", at=at+0.58, out=out)[0]
        else:
            ids["ec2c"] = S.res(ax+70, y+430, 205, 82, "EC2", "c-ec2", at=at+0.68, out=out)[0]
            ids["rds"] = S.res(ax+300, y+430, 205, 82, "RDS", "c-rds", at=at+0.72, out=out)[0]
    if with_rt:
        ids["rtpub"] = S.rt(x+w-365, y+130, 300, ["10.0.0.0/16 → local", "0.0.0.0/0 → IGW"], "パブリックRT", at+0.8, out)
        ids["rtprv"] = S.rt(x+w-365, y+390, 300, ["10.0.0.0/16 → local", "0.0.0.0/0 → NAT"], "プライベートRT", at+0.9, out)
    return ids

def cidr_row(S, x, y, slash, fixed, free, count, at, active=True, w=1500):
    parts = []
    parts.append(f'<div class="cidr-slash">{slash}</div>')
    for i, part in enumerate(fixed):
        parts.append(f'<div class="cidr-cell fixed">{esc(part)}</div>')
        if i < len(fixed)-1: parts.append('<div class="cidr-dot">.</div>')
    if free:
        parts.append('<div class="cidr-dot">.</div>')
        for j in range(len(free)):
            parts.append('<div class="cidr-cell free">○</div>')
            if j < len(free)-1: parts.append('<div class="cidr-dot">.</div>')
    parts.append(f'<div class="cidr-count">{esc(count)}</div>')
    op = "1" if active else "0.34"
    return S.add(f'<div class="cidr-row" style="left:{x}px;top:{y}px;width:{w}px;opacity:{op}">{"".join(parts)}</div>', at)

def reserved_strip(S, x=160, y=345, w=1600, h=150, at=0.2, out=None, detailed=False):
    ids = {}
    # 4 reserved blocks, usable middle, final reserved block. Widths are schematic, not to scale.
    scale = min(1.0, max(0.68, (w - 240 - 48) / 540.0))
    bw = int(108 * scale); gap = int(8 * scale)
    ux = x + 4*bw + 5*gap
    uw = x + w - ux - bw - gap
    labels = [".0", ".1", ".2", ".3"]
    names = ["ネットワーク", "VPCルーター", "DNS", "将来用"]
    for i in range(4):
        sub = f'<span>{names[i]}</span>' if bw >= 100 else ''
        ids[f"r{i}"] = S.add(f'<div class="ip-block reserved" style="left:{x+i*(bw+gap)}px;top:{y}px;width:{bw}px;height:{h}px"><b>{labels[i]}</b>{sub}</div>', PLUS(at, 0.15*i), "pop", out)
    ids["use"] = S.add(f'<div class="ip-block usable" style="left:{ux}px;top:{y}px;width:{uw}px;height:{h}px"><b>.4 〜 .254</b><span>使える 251個</span></div>', PLUS(at, 0.65), "pop", out)
    ids["r4"] = S.add(f'<div class="ip-block reserved" style="left:{x+w-bw}px;top:{y}px;width:{bw}px;height:{h}px"><b>.255</b><span>末尾</span></div>', PLUS(at, 0.85), "pop", out)
    if detailed:
        ids["ec2"] = S.res(ux+28, y+h+42, 220, 92, "EC2", "c-ec2", "10.0.10.4", PLUS(at, 1.1), out)[0]
    return ids

# ---------- scenes ----------
def scene_ttl():
    S = Scene("ttl")
    S.txt(80, 265, '<span style="color:#E8772E">CIDR</span>は重ねない、IPを持つのは<span style="color:#E8772E">ENI</span>', fs=64, color="#232F3E", weight=900, align="center", w=1760)
    S.add('<div class="proto-rule" style="left:620px;top:390px;width:680px"></div>', at=1.0)
    S.txt(260, 440, "VPCのCIDR・サブネット・ルートテーブル基礎の11問", w=1400, fs=46, color="#232F3E", weight=800, at=1.25, align="center")
    # small native network motif
    S.vpc(610, 570, 700, 250, "VPC", at=1.75)
    S.subnet(670, 665, 250, 105, "subnet", False, at=2.0)
    S.eni(735, 720, at=2.3)
    S.subnet(990, 665, 250, 105, "subnet", True, at=2.2)
    S.eni(1055, 720, at=2.5)
    S.txt(1640, 990, "AWS 解説 第4弾", fs=24, color="#6B7C93", weight=700, at=2.8)
    return S

def scene_p01():
    S = Scene("p01", "事前学習", "0. この動画で使う地図")
    out = T("p01-03", 6.0)
    ids = simple_map(S, out=out)
    S.txt(130, 860, "東京リージョン / AZ 1a・1c / パブリックとプライベートを分ける", w=1660, fs=30, at=T("p01-02", 1.0), out=out, align="center")
    S.hl(90, 185, 1740, 650, T("p01-02", 1.0), T("p01-02", 6.0), "purple")
    S.hl(165, 315, 545, 205, T("p01-02", 6.2), T("p01-02", 11.5), "green")
    S.hl(190, 590, 280, 140, T("p01-03", 0.5), out, "orange")
    # principle slide after the map
    S.card(160, 255, 1600, 190, "<b>VPC そのものは IP アドレスを持たない</b><br>持っているのは、使ってよい範囲（CIDR）だけ", at=T("p01-03", 6.3), border="#8C4FFF", fs=42, align="center")
    S.card(160, 510, 1600, 210, "IP アドレスを実際に持つのは<br><b style='color:#E8772E'>サブネットの中の ENI</b>", at=T("p01-03", 7.0), border="#E8772E", fs=46, align="center")
    S.eni(910, 775, at=T("p01-03", 8.0))
    return S

def scene_p02():
    S = Scene("p02", "事前学習", "1. IP アドレスと CIDR の読み方")
    # example digits
    for i, num in enumerate(["10", "0", "10", "5"]):
        S.add(f'<div class="digit-card" style="left:{430+i*270}px;top:205px">{num}</div>', T("p02-02", 1.0+i*0.35), "pop")
        if i < 3: S.txt(640+i*270, 232, ".", fs=48, color="#6B7C93", weight=900, at=T("p02-02", 1.0+i*0.35))
    S.card(310, 355, 1300, 92, "IP アドレスは <b>0〜255 の数字を4つ</b>並べたもの", at=T("p02-02", 4.0), border="#2F6FB5", fs=34, align="center")
    S.card(310, 475, 1300, 92, "<b>/ の数字</b> ＝ 前から何個目の数字までを固定するか", at=T("p02-03", 0.8), border="#E8772E", fs=34, align="center")
    cidr_row(S, 230, 620, "/8", ["10"], ["○", "○", "○"], "約1677万個", T("p02-04", 0.4))
    cidr_row(S, 230, 715, "/16", ["10", "0"], ["○", "○"], "6万5536個", T("p02-05", 0.4))
    cidr_row(S, 230, 810, "/24", ["10", "0", "10"], ["○"], "256個", T("p02-06", 0.4))
    S.card(430, 925, 1060, 70, "固定する数字が多いほど、範囲は小さい", at=T("p02-07", 0.5), border="#232F3E", fs=30, align="center")
    return S

def scene_p03():
    S = Scene("p03", "事前学習", "2. サブネットで使えるのは 5 つ引いた数")
    reserved_strip(S, at=T("p03-01", 0.7))
    # sequential emphasis during the long explanation
    for i in range(4):
        S.hl(160+i*(108+8)-8, 337, 124, 166, T("p03-02", 1.0+i*3.0), T("p03-02", 3.4+i*3.0), "red")
    S.hl(1600-8, 337, 124, 166, T("p03-02", 13.0), T("p03-02", 16.2), "red")
    S.card(480, 585, 960, 110, "<span class='mono'>256 − 5 ＝ <b style='color:#2E8B57'>251</b></span>", at=T("p03-03", 0.5), border="#2E8B57", fs=48, align="center")
    S.card(260, 745, 1400, 135, "VPC もサブネットも<br><b>/16 より大きい範囲（/8 など）は使えない</b>", at=T("p03-04", 0.5), border="#C0392B", fs=34, align="center")
    return S

def scene_p04():
    S = Scene("p04", "事前学習", "3. VPC の範囲をサブネットに切り分ける")
    out = T("p04-05", 0.2)
    ids = simple_map(S, y=175, h=610, out=out)
    cards = [
        (250, "① VPCの範囲の中"),
        (760, "② ほかのサブネットと重ならない"),
        (1270, "③ 1つのAZにだけ属す"),
    ]
    for i, (x, text) in enumerate(cards):
        S.card(x, 825, 400, 92, text, at=T("p04-02", 4.0+i*3.0), out=out, border=["#8C4FFF", "#E8772E", "#2F6FB5"][i], fs=27, align="center")
    S.hl(165, 305, 545, 205, T("p04-02", 4.0), T("p04-02", 8.0), "purple")
    S.hl(780, 305, 545, 205, T("p04-02", 8.2), T("p04-02", 12.0), "orange")
    S.hl(150, 305, 1190, 430, T("p04-02", 12.2), T("p04-03", 3.5), "blue")
    S.hl(1430, 300, 320, 190, T("p04-04", 0.6), T("p04-04", 4.5), "green")
    # numbering slide
    rows = [
        ("10.0.0.0/24", "パブリック", "1a"), ("10.0.1.0/24", "パブリック", "1c"),
        ("10.0.10.0/24", "アプリ", "1a"), ("10.0.11.0/24", "アプリ", "1c"),
        ("10.0.20.0/24", "DB", "1a"), ("10.0.21.0/24", "DB", "1c"),
    ]
    body = '<div class="slice-table"><div class="th"><span>CIDR</span><span>用途</span><span>AZ</span></div>' + "".join(f'<div><span>{a}</span><span>{b}</span><span>{c}</span></div>' for a,b,c in rows) + '</div>'
    S.card(330, 230, 1260, 610, body, at=T("p04-05", 0.5), border="#232F3E", fs=30, align="center")
    S.txt(360, 865, "3つ目の数字：0番台パブリック / 10番台アプリ / 20番台DB", w=1200, fs=32, color="#232F3E", weight=800, at=T("p04-05", 3.0), align="center")
    return S

def scene_p05():
    S = Scene("p05", "事前学習", "4. IP アドレスを持つのは ENI")
    S.vpc(90, 180, 1320, 650, at=0.2)
    S.subnet(150, 275, 1190, 485, "プライベートサブネット 10.0.10.0/24", False, at=0.3)
    items = [
        ("EC2", "c-ec2", 220, 360), ("RDS", "c-rds", 500, 360), ("ALB / NLB", "c-alb", 790, 360),
        ("NAT GW", "c-ep", 1060, 360), ("Lambda", "c-flow", 220, 580), ("Interface EP", "c-ep", 520, 580), ("Client VPN", "c-ct", 820, 580),
    ]
    rids = []
    for i, (name, cls, x, y) in enumerate(items):
        rids.append(S.res(x, y, 240 if i != 2 else 260, 105, name, cls, at=0.45+i*0.08)[0])
    S.box(1480, 330, 320, 125, "S3 / DynamoDB", "c-gw", "ゲートウェイ型 / ENIなし", at=0.8)
    S.rt(1490, 535, 300, ["10.0.0.0/16 → local", "S3 → endpoint"], "ルートテーブル", at=1.0)
    S.card(180, 825, 1560, 100, "<b>ENI ＝ VPC の中のネットワークカード</b>　サブネットの範囲から IP をもらい、SG は ENI に付く", at=T("p05-02", 0.5), out=T("p05-02", 12.8), border="#232F3E", fs=30, align="center")
    # sequential highlights for seven ENI owners
    dur = 15.6 / 7
    for i, (name, cls, x, y) in enumerate(items):
        w = 240 if i != 2 else 260
        S.hl(x-8, y-8, w+16, 121, T("p05-03", 0.5+i*dur), T("p05-03", 2.0+i*dur), "orange")
    S.hl(1472, 322, 336, 141, T("p05-04", 0.5), TE("p05-04"), "green")
    S.card(260, 825, 1400, 100, "ゲートウェイ型は <b>ENIなし</b>　ルートテーブルに行を足す", at=T("p05-04", 1.0), border="#3F8624", fs=32, align="center")
    return S

def scene_p06():
    S = Scene("p06", "事前学習", "5. ルートテーブル")
    S.vpc(80, 180, 820, 640, at=0.2)
    subs = []
    for i, (lab, pub, y) in enumerate([("パブリック 1a", True, 275), ("パブリック 1c", True, 425), ("プライベート 1a", False, 575), ("プライベート 1c", False, 725)]):
        subs.append(S.subnet(145, y, 660, 115, lab, pub, at=0.3+i*0.08))
        S.eni(705, y+58, at=0.4+i*0.08)
    rtpub = S.rt(1010, 245, 360, ["10.0.0.0/16 → local", "0.0.0.0/0 → IGW"], "パブリックRT（共有）", at=0.7)
    rt1a = S.rt(1010, 500, 360, ["10.0.0.0/16 → local", "0.0.0.0/0 → NAT 1a"], "プライベートRT 1a", at=0.85)
    rt1c = S.rt(1010, 725, 360, ["10.0.0.0/16 → local", "0.0.0.0/0 → NAT 1c"], "プライベートRT 1c", at=1.0)
    rtmain = S.rt(1450, 410, 340, ["10.0.0.0/16 → local"], "メインRT", at=1.15)
    # associations
    for y in (332, 482): S.arrow(805, y, 1010, 320, "#6A9A0E", at=1.0)
    S.arrow(805, 632, 1010, 575, "#147EBA", at=1.1)
    S.arrow(805, 782, 1010, 800, "#147EBA", at=1.2)
    # rules along bottom
    ruletexts = ["① サブネットは同時に1つだけ", "② 1つのRTは共有できる", "③ 紐づけなし ＝ メイン"]
    for i, txt in enumerate(ruletexts):
        S.card(200+i*520, 880, 480, 78, txt, at=T("p06-02", 3.0+i*3.5), border=["#2F6FB5", "#2E8B57", "#E8772E"][i], fs=26, align="center")
    S.hl(1010, 245, 360, 120, T("p06-03", 0.5), T("p06-03", 5.3), "green")
    S.hl(1010, 245, 360, 180, T("p06-04", 0.6), T("p06-04", 5.0), "green")
    S.hl(1010, 500, 360, 180, T("p06-04", 5.2), TE("p06-04"), "orange")
    return S

def scene_p07():
    S = Scene("p07", "事前学習", "6. CIDR の重複")
    # nested OK visual, with ENI inside the subnet because this is an architecture fragment
    S.vpc(180, 210, 880, 520, "VPC 10.0.0.0/16", at=T("p07-01", 0.7))
    S.subnet(330, 390, 570, 210, "subnet 10.0.10.0/24", False, at=T("p07-01", 1.2))
    out = T("p07-04", 0.4)
    S.eni(570, 500, at=T("p07-01", 1.5), out=out)
    S.chip(1090, 280, "中に入るのは OK", "ok", at=T("p07-03", 0.7), out=out, fs=34)
    S.card(1090, 380, 620, 180, "確かめ方<br><b>固定された数字を前から比べる</b><br>1つでも違えば、かぶらない", at=T("p07-02", 0.5), out=out, border="#2F6FB5", fs=31, align="center")
    S.txt(1110, 620, "10.0.<b>10</b>.0/24<br>10.0.<b>20</b>.0/24", w=520, fs=42, color="#232F3E", weight=800, at=T("p07-02", 2.8), out=out, align="center", mono=True)
    # fade conceptual pieces before NG slide
    for eid in list(S.els[:]):
        pass
    S.js.append(f'fo(".v-vpc", {out}); fo(".v-sub", {out});')
    S.card(180, 230, 1560, 150, "<b>NG ＝ 区別しなければいけない2つの範囲がかぶる</b>", at=T("p07-04", 0.6), border="#C0392B", fs=40, align="center")
    ng = [("サブネット同士", 260, 460), ("VPC同士", 760, 460), ("VPCと本社", 1260, 460), ("Client VPNの範囲", 610, 680)]
    for i, (txt, x, y) in enumerate(ng):
        S.card(x, y, 400 if i < 3 else 700, 120, txt, at=T("p07-04", 2.0+i*1.6), border="#C0392B", fs=32, align="center")
        S.xm(x+170 if i < 3 else x+320, y-28, at=T("p07-04", 2.2+i*1.6)) if hasattr(S, 'xm') else None
    return S

def scene_p08():
    S = Scene("p08", "事前学習", "まとめ")
    rows = [
        ("1", "VPC は IP を持たない。<br>IP を持つのは、サブネットの中の <b>ENI</b>", "#8C4FFF"),
        ("2", "サブネットは VPC の範囲を重ならないように切ったもの。<br>1つの AZ に属し、使える数は <b>5つ引いた数</b>", "#2F6FB5"),
        ("3", "ルートテーブルはサブネットに1つ紐づく。共有できる。<br>紐づけがなければメイン。つなぐ相手とは <b>CIDR を重ねない</b>", "#E8772E"),
    ]
    for i, (num, body, color) in enumerate(rows):
        y = 205 + i*230
        S.add(f'<div class="sum-num" style="left:150px;top:{y+35}px;background:{color}">{num}</div>', T(f"p08-0{i+1}", 0.35), "pop")
        S.card(260, y, 1500, 165, body, at=T(f"p08-0{i+1}", 0.55), border=color, fs=34)
    return S

def scene_brg():
    S = Scene("brg")
    S.txt(480, 350, "では、11問です", w=960, fs=76, color="#232F3E", weight=900, at=0.35, align="center")
    for i in range(11):
        x = 310 + i*118
        S.add(f'<div class="q-chip" style="left:{x}px;top:540px">Q{i+1}</div>', 0.85+i*0.06, "pop")
    return S

Q1_PROBLEM = "AWS::EC2::VPC / aws_vpc（VPC）は 10.0.0.0/16 です。この VPC に、AWS::EC2::Subnet / aws_subnet（サブネット）として、プライベートサブネット 10.0.10.0/24 を新しく作りました。このサブネットには、まだほかのリソースはありません。AWS::EC2::Instance / aws_instance（EC2）は、それぞれプライマリのネットワークインターフェイスだけを持ち、プライベート IPv4 アドレスを 1 つずつ使います。このサブネットに、最大で何台の EC2 を起動できますか。"
Q1_OPTIONS = [("A", "256 台"), ("B", "254 台"), ("C", "251 台"), ("D", "252 台")]

def option(S, x, y, w, h, letter, text, at, fs=31, border="#D0D5DD"):
    return S.add(f'<div class="v-opt" style="left:{x}px;top:{y}px;width:{w}px;min-height:{h}px;font-size:{fs}px;border-color:{border}"><span class="k">{letter}</span>{esc(text)}</div>', at)

def scene_q01a():
    S = Scene("q01a", "Q1", "問題", warn=False)
    S.card(90, 165, 1740, 300, esc(Q1_PROBLEM), at=T("q01a-02", 0.3), border="#232F3E", fs=28)
    pos = [(150, 520), (1010, 520), (150, 720), (1010, 720)]
    for i, ((letter, text), (x, y)) in enumerate(zip(Q1_OPTIONS, pos)):
        option(S, x, y, 760, 140, letter, text, T("q01a-04", 0.3+i*0.25), fs=38)
    S.chip(760, 910, "5秒考えてみてください", "warn", at=T("q01a-05", 0.2), fs=32)
    return S

def write_q01t():
    # fixed overlay: copy the proven countdown pattern, transparent except the bottom band/progress.
    src = (SRC_PROJECT / "scenes-src/q01t.html").read_text(encoding="utf-8")
    (P / "scenes-src/q01t.html").write_text(src, encoding="utf-8")

def scene_q01b():
    S = Scene("q01b", "Q1", "正解", warn=False)
    # wrong options compressed at left
    wrong = [("A", "256 台"), ("B", "254 台"), ("D", "252 台")]
    for i, (letter, text) in enumerate(wrong):
        option(S, 90, 220+i*150, 450, 105, letter, text, 0.3, fs=30)
        S.add(f'<div class="k-x" style="left:500px;top:{245+i*150}px">✕</div>', 0.45+i*0.08, "pop")
    option(S, 650, 235, 620, 165, "C", "251 台", 0.25, fs=54, border="#2E8B57")
    S.chip(865, 175, "正解 C", "ok", at=0.4, fs=38)
    # native address strip on right/lower area
    S.txt(720, 470, "10.0.10.0/24 の中身", w=900, fs=34, color="#232F3E", weight=800, at=T("q01b-02", 0.4))
    reserved_strip(S, x=650, y=535, w=1030, h=130, at=T("q01b-02", 0.8), detailed=False)
    S.card(650, 760, 1030, 100, "<span class='mono'>256 − 5 ＝ <b style='color:#2E8B57'>251</b></span>　使えるのは .4〜.254", at=T("q01b-02", 7.2), border="#2E8B57", fs=32, align="center")
    return S

def scene_q01c():
    S = Scene("q01c", "Q1", "陥りやすいポイント", warn=False)
    option(S, 130, 210, 700, 130, "B", "254 台", 0.3, fs=42, border="#E8B93E")
    S.chip(870, 245, "つまずきやすい", "warn", at=0.5, fs=32)
    S.card(130, 390, 900, 160, "オンプレミスの感覚で<br><b>先頭と末尾の2つだけ</b>を引くと 254", at=T("q01c-02", 0.5), border="#E8B93E", fs=34, align="center")
    S.card(1070, 390, 700, 160, "AWS は <b>5つ</b>予約する<br><b style='color:#2E8B57'>251</b> と数字ごと覚える", at=T("q01c-02", 4.0), border="#2E8B57", fs=34, align="center")
    option(S, 180, 650, 520, 105, "A", "256 台", T("q01c-03", 0.4), fs=32)
    S.txt(730, 675, "予約を引き忘れ", fs=30, color="#A93226", weight=800, at=T("q01c-03", 0.8))
    option(S, 180, 810, 520, 105, "D", "252 台", T("q01c-03", 2.0), fs=32)
    S.txt(730, 835, "末尾の1つを忘れた数", fs=30, color="#A93226", weight=800, at=T("q01c-03", 2.4))
    reserved_strip(S, x=1050, y=650, w=700, h=115, at=T("q01c-02", 6.0), detailed=False)
    return S

def scene_q01d1():
    S = Scene("q01d1", "Q1", "深掘り①：CIDRの大きさ", warn=False)
    out = T("q01d1-04", 0.8)
    rows = [
        ("/8", ["10"], ["○", "○", "○"], "約1677万個", 230),
        ("/16", ["10", "0"], ["○", "○"], "6万5536個", 390),
        ("/24", ["10", "0", "10"], ["○"], "256個", 550),
    ]
    rowids=[]
    for i, (slash, fixed, free, count, y) in enumerate(rows):
        rowids.append(cidr_row(S, 260, y, slash, fixed, free, count, T("q01d1-02", 0.5+i*1.5)))
    for e in rowids: S.js.append(f'fo("#{e}", {out});')
    # 16x16 grid for third octet inside a VPC /16
    S.vpc(180, 200, 900, 680, "VPC 10.0.0.0/16", at=T("q01d1-04", 0.15))
    gx, gy, cell = 300, 340, 35
    cells=[]
    for r in range(16):
        for c in range(16):
            cells.append(f'<div class="octet-cell" style="left:{gx+c*cell}px;top:{gy+r*cell}px;width:{cell-3}px;height:{cell-3}px"></div>')
    grid = S.add(f'<div class="octet-grid" style="left:0;top:0">{"".join(cells)}</div>', T("q01d1-04", 1.0), "fa")
    S.txt(300, 295, "3つ目の数字 0〜255", fs=31, color="#232F3E", weight=800, at=T("q01d1-04", 1.2))
    S.card(1130, 330, 610, 220, "10.0.0.0/16 の中に<br><b>/24 が 256個</b>入る", at=T("q01d1-04", 4.0), border="#2F6FB5", fs=39, align="center")
    S.card(1130, 610, 610, 180, "サブネットは<br>大きな範囲を切り分けた<br><b>小さな範囲</b>", at=T("q01d1-04", 8.0), border="#E8772E", fs=34, align="center")
    return S

def scene_q01d2():
    S = Scene("q01d2", "Q1", "深掘り②：予約の5つ", warn=False)
    reserved_strip(S, x=150, y=260, w=1620, h=150, at=T("q01d2-01", 0.6), detailed=True)
    names = [
        (".0", "ネットワークアドレス", 150),
        (".1", "VPCのルーター", 266),
        (".2", "DNSサーバー", 382),
        (".3", "将来のための予約", 498),
        (".255", "ブロードキャスト用", 1662),
    ]
    for i, (num, name, x) in enumerate(names):
        at = T("q01d2-02", 0.6+i*3.0) if i < 4 else T("q01d2-03", 0.4)
        if i < 4:
            S.card(1080, 500+i*96, 500, 82, f"<b>{num}</b>　{name}", at=at, out=TE("q01d2-02", 0.2), border="#C0392B", fs=25, align="center", pad=10)
        else:
            S.card(x-190, 510, 340, 105, f"<b>{num}</b><br>{name}", at=at, border="#C0392B", fs=25, align="center", pad=12)
        S.hl(x-8, 252, 124, 166, at, TE("q01d2-03") if i == 4 else T("q01d2-02", 2.8+i*3.0), "red")
    S.card(530, 700, 860, 120, "最初に使えるのは <b style='color:#2E8B57'>10.0.10.4</b>", at=T("q01d2-03", 3.2), border="#2E8B57", fs=38, align="center")
    S.txt(290, 875, "DNSサーバーは、正確には VPC の CIDR の先頭に 2 を足したアドレス", w=1340, fs=28, color="#5A6B7F", weight=700, at=T("q01d2-02", 12.0), align="center")
    return S

def scene_q01d3():
    S = Scene("q01d3", "Q1", "深掘り③：実際の会社だと", warn=False)
    S.vpc(100, 190, 1120, 620, "VPC 10.0.0.0/16", at=0.25)
    S.subnet(170, 310, 460, 380, "アプリ /24", False, at=0.45)
    S.subnet(700, 310, 460, 380, "DB /24", False, at=0.6)
    S.res(220, 420, 190, 90, "EC2", "c-ec2", at=0.8)
    S.res(425, 420, 195, 90, "ALB", "c-alb", at=0.95)
    S.res(220, 570, 260, 90, "Lambda", "c-flow", at=1.1)
    S.res(770, 440, 200, 90, "RDS", "c-rds", at=1.25)
    S.card(1260, 260, 540, 230, "アプリ用・DB用は<br><b>/24 くらいで切って余白を残す</b>", at=T("q01d3-01", 0.6), border="#2F6FB5", fs=34, align="center")
    S.card(1260, 540, 540, 190, "ALB や Lambda は<br>増えるとサブネットの<br><b>IPアドレスを使う</b>", at=T("q01d3-01", 5.0), border="#E8772E", fs=32, align="center")
    S.card(360, 850, 1200, 92, "一般的な形： <b>VPC は /16</b>　その中を <b>/24 などに切る</b>", at=T("q01d3-03", 0.4), border="#232F3E", fs=34, align="center")
    return S

# ---------- inputs ----------
def write_inputs():
    old_cfg = json.loads((SRC_PROJECT / "timeline.config.json").read_text(encoding="utf-8"))
    scenes = [s for s in old_cfg["scenes"] if s["id"] in SCENE_IDS]
    used = [l for s in scenes for l in s.get("lines", [])]
    caps = {k: v for k, v in old_cfg["captions"].items() if k in used}
    cfg = {
        "_note": "video04 v3 proto。事前学習〜Q1。tools/make_proto.py で生成（手で編集しない）",
        "fps": old_cfg["fps"], "gap": old_cfg["gap"], "topbar": old_cfg["topbar"],
        "scenes": scenes, "captions": caps,
        "chapters": [c for c in old_cfg.get("chapters", []) if c.get("at") in SCENE_IDS or c.get("at") in used],
        "bgm": {"src": "assets/bgm/bed.wav", "speech_volume": 0.125, "idle_volume": 0.2, "license": "無音の試作ベッド（ローカル生成）。本番BGMではない"},
    }
    (P / "timeline.config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    old_meta = json.loads((SRC_PROJECT / "audio_meta.json").read_text(encoding="utf-8"))
    meta = dict(old_meta)
    meta["voices"] = [v for v in old_meta["voices"] if v["id"] in used]
    (P / "audio_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    # narration subset in the exact machine-checkable table shape
    text = (ROOT / "script.md").read_text(encoding="utf-8")
    rows = []
    for line in text.splitlines():
        m = re.match(r"^\| ((?:ttl|p0[1-8]|brg|q01[a-z0-9]*)-\d+) \| [\d.]+ \| .*? \|", line)
        if m and m.group(1) in used:
            rows.append(line)
    (V / "script.md").write_text("# 台本（v3試作：事前学習〜Q1）\n\n元の `../script.md` から、この試作で使う行だけを抽出した機械確認用の写し。\n\n| id | sec | 字幕 | ナレーション |\n|---|---:|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")

COMMON_ADD = r'''
    /* ---- v3 proto: HTML/CSS native diagrams ---- */
    .v-tag { top:10px; padding:6px 10px 2px; }
    .proto-hl { position:absolute; border:10px solid #E8772E; border-radius:22px; box-shadow:0 0 0 8px rgba(232,119,46,.20); opacity:0; z-index:6; pointer-events:none; }
    .proto-hl.red { border-color:#C0392B; box-shadow:0 0 0 8px rgba(192,57,43,.18); }
    .proto-hl.green { border-color:#2E8B57; box-shadow:0 0 0 8px rgba(46,139,87,.18); }
    .proto-hl.blue { border-color:#2F6FB5; box-shadow:0 0 0 8px rgba(47,111,181,.18); }
    .proto-hl.purple { border-color:#8C4FFF; box-shadow:0 0 0 8px rgba(140,79,255,.18); }
    .proto-az { position:absolute; border:2px solid #B8C2CC; border-radius:14px; background:rgba(255,255,255,.45); }
    .proto-az > span { position:absolute; right:12px; top:-16px; background:#fff; padding:0 10px; font-size:24px; font-weight:800; color:#5A6B7F; border-radius:8px; }
    .proto-rule { position:absolute; height:6px; background:#E8772E; border-radius:4px; }
    .proto-line { position:absolute; overflow:visible; z-index:3; opacity:0; }
    .digit-card { position:absolute; width:190px; height:115px; border-radius:22px; background:#232F3E; color:#fff; display:flex; align-items:center; justify-content:center; font-size:58px; font-weight:900; box-shadow:0 8px 22px rgba(35,47,62,.12); z-index:4; }
    .cidr-row { position:absolute; height:76px; display:flex; align-items:center; gap:9px; z-index:4; }
    .cidr-slash { width:125px; font-size:38px; font-weight:900; color:#232F3E; }
    .cidr-cell { width:90px; height:68px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:34px; font-weight:900; }
    .cidr-cell.fixed { color:#fff; background:#232F3E; }
    .cidr-cell.free { color:#8C99AA; background:#E7EBF0; border:2px dashed #AAB5C0; }
    .cidr-dot { font-size:36px; font-weight:900; color:#6B7C93; }
    .cidr-count { margin-left:28px; font-size:32px; font-weight:900; color:#E8772E; white-space:nowrap; }
    .ip-block { position:absolute; border-radius:16px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:8px; z-index:4; }
    .ip-block b { font-size:31px; line-height:1.15; }
    .ip-block span { font-size:24px; font-weight:800; line-height:1.2; margin-top:5px; }
    .ip-block.reserved { background:#FBE7E5; color:#A93226; border:3px solid #C0392B; }
    .ip-block.usable { background:#E3F4EA; color:#1F6B41; border:3px solid #2E8B57; }
    .mono { font-family:"DejaVu Sans Mono","Noto Sans JP",monospace; }
    .slice-table { width:100%; display:grid; grid-template-columns:1fr; gap:0; font-family:"DejaVu Sans Mono","Noto Sans JP",monospace; }
    .slice-table > div { display:grid; grid-template-columns:2fr 1.2fr .8fr; border-top:1px solid #D0D5DD; padding:9px 0; }
    .slice-table > div:first-child { border-top:0; }
    .slice-table .th { color:#fff; background:#232F3E; border-radius:10px; font-weight:900; }
    .sum-num { position:absolute; width:76px; height:76px; border-radius:50%; color:#fff; display:flex; align-items:center; justify-content:center; font-size:40px; font-weight:900; z-index:4; }
    .q-chip { position:absolute; width:88px; height:64px; border-radius:16px; background:#232F3E; color:#fff; display:flex; align-items:center; justify-content:center; font-size:29px; font-weight:900; }
    .octet-grid { position:absolute; z-index:4; }
    .octet-cell { position:absolute; border-radius:5px; background:#2F6FB5; opacity:.78; }
    #root > .octet-grid, #root > .digit-card, #root > .cidr-row, #root > .ip-block, #root > .sum-num, #root > .q-chip, #root > .proto-az { z-index:4; }
    .proto-az > span { top:10px; padding:6px 10px 2px; }
'''


def write_static():
    (P / "scenes-src").mkdir(parents=True, exist_ok=True)
    base = (SRC_PROJECT / "scenes-src/_common.css").read_text(encoding="utf-8")
    (P / "scenes-src/_common.css").write_text(base + COMMON_ADD, encoding="utf-8")
    shutil.copyfile(SRC_PROJECT / "scenes-src/_defs.svg.txt", P / "scenes-src/_defs.svg.txt")
    shutil.copyfile(SRC_PROJECT / "tools/build.py", P / "tools/build.py")
    (P / "package.json").write_text(json.dumps({"name":"video04-v3-proto","private":True,"type":"module","scripts":{"dev":"npx --yes hyperframes@0.10.15 preview","check":"npx --yes hyperframes@0.10.15 check","render":"npx --yes hyperframes@0.10.15 render","share":"npx --yes hyperframes@0.10.15 share"}}, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copyfile(SRC_PROJECT / "hyperframes.json", P / "hyperframes.json")
    (P / "meta.json").write_text(json.dumps({"id":"video04-v3-proto-q1","name":"video04 v3 proto prelearning-q1"}, ensure_ascii=False, indent=1), encoding="utf-8")

def make_silent_wav(path, seconds):
    path.parent.mkdir(parents=True, exist_ok=True)
    rate = 44100
    frames = max(1, int(round(seconds * rate)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        chunk = b"\x00\x00" * rate
        full, rem = divmod(frames, rate)
        for _ in range(full): w.writeframesraw(chunk)
        if rem: w.writeframesraw(b"\x00\x00" * rem)

def write_local_media():
    meta = json.loads((P / "audio_meta.json").read_text(encoding="utf-8"))
    for v in meta["voices"]:
        make_silent_wav(P / v["path"], float(v["duration_s"]))
    make_silent_wav(P / "assets/bgm/bed.wav", 530.0)
    font_src = ROOT.parent / "video01-set27-session-manager/project/assets/fonts/NotoSansJP-VF.ttf"
    if font_src.exists():
        (P / "assets/fonts").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(font_src, P / "assets/fonts/NotoSansJP-VF.ttf")
        ofl = font_src.with_name("OFL.txt")
        if ofl.exists(): shutil.copyfile(ofl, P / "assets/fonts/OFL.txt")

def write_scenes():
    makers = [scene_ttl, scene_p01, scene_p02, scene_p03, scene_p04, scene_p05, scene_p06, scene_p07, scene_p08, scene_brg, scene_q01a, scene_q01b, scene_q01c, scene_q01d1, scene_q01d2, scene_q01d3]
    for make in makers:
        make().write()
    write_q01t()

def main():
    write_static()
    write_inputs()
    write_local_media()
    write_scenes()
    print("proto sources written")

if __name__ == "__main__":
    main()
