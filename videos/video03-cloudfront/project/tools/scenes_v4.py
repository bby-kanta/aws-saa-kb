# -*- coding: utf-8 -*-
"""video03（CloudFront）のシーンを scenes-src/ に書き出す（python3 tools/scenes_v4.py）。
構成図は draw.io の PNG（VPC・サブネット・ENI 入り）と KB の概念図（S3・KMS・CloudFront だけ、VPC なし）。
図はパネルの中でズーム／パンし、ハイライト枠は画像の座標で置く（カメラと一緒に動く）。
セット番号はどこにも出さない。"""
import json, html, sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scenekit import Scene as _Scene, T, TE, P
from PIL import Image

def esc(s): return html.escape(s)
def mono(s): return f'<span class="k-mono">{s}</span>'

class Scene(_Scene):
    def note(self, x, y, w, h, html_, at=None, out=None, border=None, fs=28, bg=None, color="#232F3E", align="left"):
        st = (f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;flex-direction:column;justify-content:center;"
              f"padding:10px 28px;font-size:{fs}px;font-weight:700;line-height:1.42;color:{color};text-align:{align};")
        if border: st += f"border-color:{border};border-width:4px;"
        if bg: st += f"background:{bg};"
        return self.add(f'<div class="k-card" style="{st}"><div>{html_}</div></div>', at, out=out)
    def opt(self, x, y, w, letter, text, at=None, out=None, fs=27, border=None, h=None):
        st = f"left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px;" + (f"min-height:{h}px;" if h else "") + (f"border-color:{border};" if border else "")
        return self.add(f'<div class="v-opt" style="{st}"><span class="k">{letter}</span>{esc(text)}</div>', at, out=out)
    def table(self, x, y, w, cols, rows, at_rows, at_head=None, fs=26, hl_col=None):
        """cols: 列幅（fr の文字列）。rows[0] は見出し。at_rows: 行ごとの表示時刻"""
        tid = self.nid()
        trs = []
        for i, r in enumerate(rows):
            cls = "tr th" if i == 0 else "tr"
            cells = "".join(f'<div style="font-size:{fs}px"><div>{c}</div></div>' for c in r)
            trs.append(f'<div class="{cls}" id="{tid}-r{i}" style="grid-template-columns:{cols}">{cells}</div>')
        self.els.append(f'<div class="v-tbl" id="{tid}" style="left:{x}px;top:{y}px;width:{w}px">{"".join(trs)}</div>')
        self.js.append(f'fi("#{tid}", {at_head if at_head is not None else at_rows[0]});')
        self.js.append(f'tl.set("#{tid} .tr:not(.th)", {{ opacity: 0.12 }}, 0);')
        for i, a in enumerate(at_rows):
            self.js.append(f'tl.to("#{tid}-r{i + 1}", {{ opacity: 1, duration: 0.3 }}, {a});')
        return tid
    def fig(self, key, steps, x=40, y=160, w=1840, h=790, hls=(), at=0.15, out=None, label=True):
        """図パネル。steps: [(at, rect)]（最初は at=0 の初期表示）。hls: [(at, out, rect, cls)]（画像座標）"""
        src, iw, ih, lab = IMG[key]
        eid = self.nid(); cid = eid + "c"
        hl_html = ""
        for k, (ha, ho, r, cls) in enumerate(hls):
            hl_html += f'<div class="v-hl {cls}" id="{eid}h{k}" style="left:{r[0]}px;top:{r[1]}px;width:{r[2]}px;height:{r[3]}px"></div>'
        # c* (KB SVG) figures carry their own title at top; the label would cover it
        srclab = f'<div class="src">{lab}</div>' if label and not key.startswith("c") else ""
        self.els.append(f'<div class="v-panel" id="{eid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="cam" id="{cid}"><img src="{src}" width="{iw}" height="{ih}" alt="">{hl_html}</div>{srclab}</div>')
        r0 = steps[0][1] if steps else [0, 0, iw, ih]
        self.js.append(f'tl.set("#{cid}", camP({list(r0)}, {w}, {h}, {iw}, {ih}), 0);')
        if at is not None: self.js.append(f'fi("#{eid}", {at});')
        for (t, r) in steps[1:]:
            self.js.append(f'tl.to("#{cid}", {{ ...camP({list(r)}, {w}, {h}, {iw}, {ih}), duration: 0.8, ease: "power2.inOut" }}, {t});')
        for k, (ha, ho, r, cls) in enumerate(hls):
            self.js.append(f'tl.fromTo("#{eid}h{k}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {ha});')
            if ho is not None: self.js.append(f'tl.to("#{eid}h{k}", {{ opacity: 0, duration: 0.3 }}, {ho});')
        if out is not None: self.js.append(f'fo("#{eid}", {out});')
        return eid

D = P / "assets/diagrams"
LABELS = {
 "07": "図：エッジロケーションとは", "01": "図：オリジンとは", "c03": "図：S3 オリジンで OAC", "02": "図：ALB オリジンを守る",
 "c07": "図：地理的制限", "c08": "図：price_class", "c09": "図：OAC は両側で設定", "03": "図：署名付き URL の流れ",
 "04": "図：署名付き Cookie の流れ", "08": "図：S3 の署名付き URL", "c14": "図：OAI × SSE-KMS", "c15": "図：OAC × SSE-KMS",
 "05": "図：CloudFront なし", "06": "図：CloudFront あり", "09": "図：SSE-KMS の2段階", "c21": "図：鍵の記録と管理", "10": "図：WAF を2か所に"}
IMG = {}
for f in sorted(D.glob("*.png")):
    k = f.name.split("-")[0]
    w, h = Image.open(f).size
    IMG[k] = (f"assets/diagrams/{f.name}", w, h, LABELS[k])
def FULL(k): return [0, 0, IMG[k][1], IMG[k][2]]

QS = {q["q"].lower() + "a": q for q in json.load(open(P.parent / "voice/questions.json"))}
def Q(n): return QS[f"q{n}a"]
LESSON = "事前学習"

# ================================================================ タイトル
def ttl():
    src = '''<template>
  <style>
    #root { position: absolute; inset: 0; background: #F5F7FA; font-family: "Noto Sans JP", sans-serif; }
    #ttl-wrap { position: absolute; left: 80px; right: 80px; top: 300px; text-align: center; }
    #ttl-main { font-size: 84px; font-weight: 800; color: #232F3E; line-height: 1.3; }
    #ttl-main .accent { color: #E8772E; }
    #ttl-rule { width: 0px; height: 6px; background: #E8772E; margin: 48px auto 44px; border-radius: 3px; }
    #ttl-sub { font-size: 54px; font-weight: 700; color: #3B4B5F; line-height: 1.4; }
    #ttl-tag { position: absolute; left: 0; right: 0; top: 200px; text-align: center; font-size: 30px; font-weight: 700; color: #6B7A8C; letter-spacing: 0.2em; }
  </style>
  <div id="root" data-composition-id="ttl" data-width="1920" data-height="1080">
    <div id="ttl-tag">AWS 解説 第3弾</div>
    <div id="ttl-wrap">
      <div id="ttl-main">S3 は <span class="accent">OAC</span>、ALB は <span class="accent">SG</span> と<span class="accent">カスタムヘッダー</span></div>
      <div id="ttl-rule"></div>
      <div id="ttl-sub">CloudFront のオリジン保護とアクセス制限の5問</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#ttl-tag", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0);
    tl.fromTo("#ttl-main", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, 0);
    tl.to("#ttl-rule", { width: 640, duration: 0.5, ease: "power2.out" }, 0.4);
    tl.fromTo("#ttl-sub", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }, 0.6);
    tl.to("#ttl-wrap", { opacity: 0, duration: 0.5 }, {{@dur}} - 0.6);
    tl.to("#ttl-tag", { opacity: 0, duration: 0.5 }, {{@dur}} - 0.6);
    tl.to({}, { duration: {{@dur}} }, 0);
    window.__timelines["ttl"] = tl;
  </script>
</template>
'''
    (P / "scenes-src/ttl.html").write_text(src)

# ================================================================ 事前学習
def e01():
    S = Scene("e01", LESSON, "0. エッジロケーションとオリジン", "warn")
    TOKYO = [0, 230, 1450, 640]; NOTE = [1090, 1570, 1439, 365]
    S.fig("07", [(0, FULL("07")), (T("e01-03", 0.2), TOKYO), (T("e01-03", 5.2), NOTE), (T("e01-04"), TOKYO),
                 (T("e01-04", 3.2), [440, 220, 2089, 900]), (TE("e01-04", 0.2), FULL("07"))],
          hls=[(T("e01-03", 1.0), T("e01-03", 5.0), [575, 380, 200, 200], ""),
               (T("e01-04", 0.6), T("e01-04", 3.2), [515, 625, 735, 90], ""),
               (T("e01-04", 3.6), TE("e01-04"), [1425, 315, 1035, 1200], "g")])
    S.write()

def e02():
    S = Scene("e02", LESSON, "0. エッジロケーションとオリジン", "warn")
    HM = [0, 330, 1700, 700]; ORI = [790, 220, 1779, 1080]
    S.fig("01", [(0, FULL("01")), (T("e02-01", 0.2), ORI), (T("e02-02"), HM), (T("e02-03"), ORI), (TE("e02-03", 0.1), FULL("01"))],
          hls=[(T("e02-01", 0.8), TE("e02-01"), [1640, 235, 875, 1050], "g"),
               (T("e02-02", 0.4), T("e02-02", 3.6), [12, 778, 565, 185], "g"),
               (T("e02-02", 3.8), TE("e02-02"), [823, 778, 660, 185], ""),
               (T("e02-03", 2.6), TE("e02-03"), [818, 296, 667, 206], ""),
               (T("e02-03", 3.4), TE("e02-03"), [818, 1074, 667, 206], "")])
    S.write()

def l01():
    S = Scene("l01", LESSON, "1. 今日のテーマ", "warn")
    S.fig("01", [(0, FULL("01"))], at=0.1, out=T("l01-02", 0.2))
    S.note(160, 260, 1600, 230, "オリジンに直接アクセスできると、<br><span style='color:#C0392B'>WAF もキャッシュも通らない</span>", at=T("l01-02", 0.4), border="#C0392B", fs=52, align="center")
    S.note(160, 560, 760, 170, "① CloudFront を通ったリクエストだけをオリジンへ", at=T("l01-03", 0.3), border="#2E8B57", fs=34)
    S.note(1000, 560, 760, 170, "② CloudFront の入口で利用者を絞る", at=T("l01-03", 3.6), border="#2F6FB5", fs=34)
    S.write()

def l02():
    S = Scene("l02", LESSON, "2. S3 オリジンを CloudFront 経由だけにする", "warn")
    CF = [0, 200, 1500, 600]; POL = [0, 900, 1460, 486]; DIR = [0, 540, 2188, 420]; PAB = [1420, 900, 768, 486]
    S.fig("c03", [(0, FULL("c03")), (T("l02-02"), CF), (T("l02-03"), POL), (T("l02-04"), PAB), (T("l02-04", 4.6), DIR), (T("l02-05"), FULL("c03"))],
          x=40, w=1180,
          hls=[(T("l02-02", 0.6), TE("l02-02"), [470, 220, 720, 130], ""),
               (T("l02-03", 0.5), TE("l02-03"), [25, 945, 1390, 330], "")])
    S.note(1250, 170, 630, 150, "パブリックアクセスのブロック：<br><b style='color:#1F6B41'>全部有効のまま</b>", at=T("l02-04"), border="#2E8B57", fs=28)
    S.note(1250, 340, 630, 170, "SSE-KMS なら キーポリシーにも<br>" + mono("kms:Decrypt"), at=T("l02-05"), border="#7A4FD8", fs=28)
    S.note(1250, 530, 630, 150, "OAI（旧方式）は<br><b style='color:#A93226'>SSE-KMS 非対応</b> → OAC", at=T("l02-06"), border="#C0392B", fs=28)
    S.note(1250, 700, 630, 230, "静的ウェブサイトの<br>エンドポイントは OAC で守れない<br>→ <b>REST エンドポイント</b>をオリジンに", at=T("l02-07"), border="#E8772E", fs=28)
    S.write()

def l03():
    S = Scene("l03", LESSON, "3. ALB オリジンへの直接アクセスを止める", "warn")
    SG = [1300, 330, 1117, 520]; LH = [1380, 760, 1037, 560]; ATT = [0, 1080, 2417, 360]; CFSET = [330, 260, 1050, 1000]
    S.fig("02", [(0, FULL("02")), (T("l03-03"), SG), (T("l03-04"), LH), (T("l03-05"), CFSET), (T("l03-05", 4.4), ATT), (TE("l03-05", 0.1), FULL("02"))],
          hls=[(T("l03-03", 1.2), TE("l03-03"), [1545, 670, 735, 100], ""),
               (T("l03-04", 3.5), TE("l03-04"), [1520, 790, 785, 450], ""),
               (T("l03-05", 0.4), T("l03-05", 4.2), [500, 745, 560, 300], "r")])
    S.note(1080, 170, 800, 110, "OAC は S3 など用。<b style='color:#A93226'>ALB には使えない</b>", at=T("l03-02"), out=T("l03-03"), border="#C0392B", fs=32)
    S.add('<div class="k-chip dark" style="left:60px;top:880px;font-size:30px"><span class="k-mono">com.amazonaws.global.cloudfront.origin-facing</span></div>', T("l03-03", 3.0), "pop", T("l03-04"))
    S.write()

def l04():
    S = Scene("l04", LESSON, "4. CloudFront の入口で利用者を絞る", "warn")
    rows = [["設定", "見るもの", "向いている場面"],
            ["署名付き URL<br><span class='k-mono' style='font-size:22px'>trusted_key_groups</span>", "URL のクエリ文字列の<br>署名と有効期限", "1ファイル（PDF など）を期限付きで。<br>URL はファイルごとに変わる"],
            ["署名付き Cookie<br><span class='k-mono' style='font-size:22px'>trusted_key_groups</span>", "Cookie の署名と有効期限", "数百ファイル（HLS の動画など）を<br>URL を変えずにまとめて"],
            ["geo_restriction<br>（地理的制限）", "IP から判定した国", "国単位で止める。止めた国には 403"],
            ["price_class<br>（価格クラス）", "<b style='color:#A93226'>制限はしない</b>", "使うエッジの範囲と費用を選ぶだけ"]]
    S.table(60, 165, 1800, "1.1fr 1fr 1.6fr", rows, [T("l04-02"), T("l04-03"), T("l04-04"), T("l04-05")], at_head=T("l04-01", 0.3), fs=27)
    S.note(60, 800, 870, 130, "公開鍵 → キーグループ → " + mono("trusted_key_groups") + "<br><span style='font-size:24px;color:#6B7A8C'>秘密鍵はアプリ側（Secrets Manager など）</span>", at=T("l04-06"), border="#7A4FD8", fs=26)
    S.note(990, 800, 870, 130, "S3 の presigned URL は CloudFront を通らない<br><span style='font-size:24px'>→ キャッシュも WAF も効かない</span>", at=T("l04-06", 6.4), border="#C0392B", fs=26, color="#A93226")
    S.write()

def l05():
    S = Scene("l05", LESSON, "5. 実際の会社だと／まとめ", "warn")
    S.card(60, 165, 1800, 290, None, at=T("l05-01"), border="#7A4FD8")
    S.chip(90, 180, "本番アカウントの1つのディストリビューション", "dark", at=T("l05-01", 0.2), fs=26)
    S.note(100, 250, 540, 180, mono("/static/*") + " → S3<br><span style='font-size:24px'>OAC ＋ バケットポリシー</span>", at=T("l05-01", 2.5), border="#3F8624", fs=28)
    S.note(690, 250, 540, 180, mono("/api/*") + " → ALB<br><span style='font-size:24px'>プレフィックスリスト ＋ カスタムヘッダー</span>", at=T("l05-01", 5.5), border="#8C4FFF", fs=28)
    S.note(1280, 250, 540, 180, mono("/videos/*") + "<br><span style='font-size:24px'>trusted_key_groups（署名付き Cookie）</span>", at=T("l05-01", 8.0), border="#2F6FB5", fs=28)
    S.chip(60, 490, "まとめ", "warn", at=T("l05-03"), fs=30)
    S.note(60, 560, 1800, 110, "① S3 は OAC ＋ バケットポリシー（SSE-KMS ならキーポリシーも）", at=T("l05-04"), border="#E8772E", fs=32)
    S.note(60, 690, 1800, 110, "② ALB は SG の CloudFront 用プレフィックスリスト ＋ カスタムヘッダー", at=T("l05-05"), border="#E8772E", fs=32)
    S.note(60, 820, 1800, 110, "③ 利用者を絞るのは署名付き URL／Cookie。国単位は geo_restriction。price_class は制限ではない", at=T("l05-06"), border="#E8772E", fs=30)
    S.write()

def brg():
    S = Scene("brg")
    S.text(0, 440, "では、この内容で5問", w=1920, fs=80, color="#232F3E", weight=800, align="center", at=0.2)
    S.write()

# ================================================================ 問題文（原文そのまま）・カウントダウン
def question(sid, qn, ask):
    q = QS[sid]
    long_ = max(len(v) for v in q["choices"].values()) > 135 or len(q["stem"]) > 260
    fq, fo = (28, 26) if long_ else (29, 27)
    opts = "".join(f'<div class="{sid}-qo" id="{sid}-o{k.lower()}"><span class="k">{k}</span>{esc(q["choices"][k])}</div>' for k in "ABCD")
    cues = ", ".join(f"{{{{{sid}-0{k}}}}}" for k in (4, 5, 6, 7))
    src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; }}
    #{sid}-label {{ position: absolute; left: 80px; top: 92px; height: 52px; padding: 0 22px; border-radius: 26px; background: #232F3E; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-src {{ position: absolute; left: 190px; top: 98px; font-size: 28px; font-weight: 600; color: #6B7A8C; }}
    #{sid}-ask {{ position: absolute; right: 80px; top: 92px; height: 52px; padding: 0 24px; border-radius: 26px; background: #B8520F; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-col {{ position: absolute; left: 60px; right: 60px; top: 156px; bottom: 132px; display: flex; flex-direction: column; gap: 14px; }}
    #{sid}-q {{ background: #fff; border: 2px solid #D0D5DD; border-radius: 18px; padding: 14px 26px; font-size: {fq}px; line-height: 1.45; font-weight: 500; flex: none; }}
    #{sid}-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 14px; min-height: 0; }}
    .{sid}-qo {{ background: #fff; border: 3px solid #D0D5DD; border-radius: 18px; padding: 10px 20px 10px 80px; position: relative; font-size: {fo}px; line-height: 1.4; font-weight: 500; overflow: hidden; display: flex; align-items: center; }}
    .{sid}-qo .k {{ position: absolute; left: 16px; top: 14px; width: 48px; height: 48px; border-radius: 12px; background: #232F3E; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-label">Q{qn}</div>
    <div id="{sid}-src">{esc(q["topic"])}</div>
    <div id="{sid}-ask">{ask}</div>
    <div id="{sid}-col">
      <div id="{sid}-q">{esc(q["stem"])}</div>
      <div id="{sid}-grid">{opts}</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo(["#{sid}-label", "#{sid}-src"], {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0.1);
    tl.fromTo("#{sid}-q", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, 0.3);
    tl.fromTo(".{sid}-qo", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, stagger: 0.12, ease: "power2.out" }}, 0.8);
    tl.fromTo("#{sid}-ask", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {{{{{sid}-03}}}});
    const opts = ["#{sid}-oa", "#{sid}-ob", "#{sid}-oc", "#{sid}-od"];
    const cues = [{cues}];
    opts.forEach((sel, i) => {{
      tl.to(opts.filter((s) => s !== sel), {{ opacity: 0.4, duration: 0.2 }}, cues[i]);
      tl.to(sel, {{ opacity: 1, borderColor: "#232F3E", backgroundColor: "#FFF7F0", duration: 0.2 }}, cues[i]);
      if (i < 3) tl.to(sel, {{ borderColor: "#D0D5DD", backgroundColor: "#FFFFFF", duration: 0.2 }}, cues[i + 1]);
    }});
    tl.to(opts, {{ opacity: 1, borderColor: "#D0D5DD", backgroundColor: "#FFFFFF", duration: 0.25 }}, {{{{{sid}-08}}}});
    tl.to({{}}, {{ duration: {{{{@dur}}}} }}, 0);
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''
    (P / f"scenes-src/{sid}.html").write_text(src)

def countdown(sid):
    s = (P / "scenes-src/_countdown.html").read_text().replace("q1t", sid)
    (P / f"scenes-src/{sid}.html").write_text(s)

# ================================================================ 正解シーン共通
def answer(sid, n, letter, lines, wrong, figkey, steps, hls=(), extra=None):
    S = Scene(sid, f"Q{n}", "正解と理由", "ok")
    first = f"{sid}-01"
    S.card(60, 160, 540, 330, None, at=T(first), border="#2E8B57")
    S.chip(84, 180, f"正解 {letter}", "ok", at=T(first, 0.1), fs=34)
    S.add('<div class="k-t" style="left:84px;top:256px;width:500px;font-size:28px;font-weight:800;color:#1F4E8C;line-height:1.45">' + "<br>".join(lines) + "</div>", T(first, 0.4))
    for i, (L, tx) in enumerate(wrong):
        y = 510 + i * 148
        S.add(f'<div class="k-card" style="left:60px;top:{y}px;width:540px;height:132px;display:flex;align-items:center;padding:0 84px 0 96px;font-size:25px;font-weight:700;line-height:1.3">{tx}</div>', T(first, 0.5))
        S.add(f'<div class="k-box" style="left:78px;top:{y + 36}px;width:60px;height:60px;background:#232F3E;font-size:32px">{L}</div>', T(first, 0.5))
        S.xm(528, y + 38, at=T(first, 0.9 + i * 0.12))
    S.fig(figkey, steps, x=630, y=160, w=1250, h=790, hls=hls, at=T(first, 0.6))
    if extra: extra(S)
    S.write()

def opt_reason(sid, n, title, letter, reasons, chip_cls="dark", chip=None, fs_opt=27):
    """選択肢カードを上に、理由カードを下に。reasons: [(at, html, border)]"""
    S = Scene(sid, chip or f"Q{n} 深掘り", title, chip_cls)
    S.opt(60, 170, 1800, letter, Q(n)["choices"][letter], at=0.2, fs=fs_opt)
    k = len(reasons); w = (1800 - (k - 1) * 30) // k
    for i, (a, h, bd) in enumerate(reasons):
        S.note(60 + i * (w + 30), 450, w, 420, h, at=a, border=bd, fs=30)
        S.xm(60 + i * (w + 30) + w - 70, 470, at=a)
    S.write()

# ================================================================ Q1
def q1b():
    answer("q1b", 1, "B", ["OAC をオリジンに指定", "バケットポリシーで", "cloudfront.amazonaws.com に", "SourceArn で絞って許可"],
           [("A", "静的ウェブサイト＋Referer"), ("C", "aws:SourceIp に IP 範囲"), ("D", "ゲートウェイ型 VPC エンドポイント")],
           "c03", [(0, FULL("c03")), (T("q1b-02"), [0, 200, 1500, 600]), (T("q1b-03"), [0, 900, 1460, 486]), (T("q1b-04"), [1420, 900, 768, 486]), (TE("q1b-04", 0.1), FULL("c03"))],
           hls=[(T("q1b-03", 0.5), TE("q1b-03"), [25, 945, 1390, 330], "g")])

def q1c():
    S = Scene("q1c", "Q1", "陥りやすいポイント", "warn")
    q = Q(1)["choices"]
    for i, L in enumerate("ACD"):
        S.opt(60, 165 + i * 160, 1100, L, q[L], at=T("q1c-01", 0.3 + i * 0.15), fs=22, border="#E8772E")
    S.note(1200, 165, 660, 300, "B を選べても、<br><b style='color:#A4501A'>ほかがダメな理由まで<br>言えるか</b>", at=T("q1c-01", 1.0), border="#E8772E", fs=34)
    S.note(60, 660, 1800, 260, "3つの切り方<br>A：<b>公開と両立しない</b>　／　C：IP 範囲は<b>変わる</b>　／　D：CloudFront は<b>自社の VPC の中にない</b>", at=T("q1c-03"), border="#232F3E", fs=32)
    S.write()

def q1d1():
    opt_reason("q1d1", 1, "A はなぜダメか", "A", [
        (T("q1d1-02", 2.5), "静的ウェブサイトの<br>エンドポイントは<b>公開が前提</b><br>→ パブリックアクセスの<br>ブロックと両立しない", "#C0392B"),
        (T("q1d1-03"), "Referer は<br><b>利用者が書き換えられる</b><br>→ アクセス制御にならない", "#C0392B")])

def q1d2():
    opt_reason("q1d2", 1, "C はなぜダメか", "C", [
        (T("q1d2-02"), "CloudFront の<br>IP 範囲は<b>変わる</b><br>→ 保守が大変", "#C0392B"),
        (T("q1d2-02", 4.5), "IP で許可する<br>バケットポリシーは<br><b>公開ポリシー扱い</b><br>→ ブロックと両立しない", "#C0392B"),
        (T("q1d2-03"), "<b>ほかの人の<br>CloudFront</b> からも<br>読めてしまう", "#C0392B")])

def q1d3():
    opt_reason("q1d3", 1, "D はなぜダメか", "D", [
        (T("q1d3-02"), "CloudFront のエッジは<br><b>自社の VPC の中にない</b><br>→ VPC エンドポイントは通らない", "#C0392B"),
        (T("q1d3-03"), mono("aws:SourceVpce") + " は<br>VPC 内の EC2 などからの<br>アクセスを絞る条件", "#C0392B")])

def q1d4():
    S = Scene("q1d4", "Q1 深掘り", "OAC は両側で設定する", "dark")
    L = [0, 180, 1100, 960]; R = [1300, 180, 1088, 960]; N = [0, 1170, 2388, 396]
    S.fig("c09", [(0, FULL("c09")), (T("q1d4-02"), L), (T("q1d4-03"), R), (T("q1d4-03", 6.0), N), (T("q1d4-04"), FULL("c09"))])
    S.chip(1180, 880, "片方だけだと 403", "ng", at=T("q1d4-03", 6.0), fs=30)
    S.write()

# ================================================================ Q2
F02 = {"SG": [1300, 330, 1117, 520], "LH": [1380, 760, 1037, 560], "ATT": [0, 1080, 2417, 360], "CFSET": [330, 260, 1050, 1000]}
def q2b():
    answer("q2b", 2, "D", ["SG の送信元を", "CloudFront 用の", "プレフィックスリストに", "＋ カスタムヘッダーを確認"],
           [("A", "ALB を OAC の対象に"), ("B", "NACL で日本の IP だけ"), ("C", "CloudFront の地理的制限")],
           "02", [(0, FULL("02")), (T("q2b-02"), F02["SG"]), (T("q2b-03"), F02["LH"]), (TE("q2b-03", 0.1), FULL("02"))],
           hls=[(T("q2b-02", 0.8), TE("q2b-02"), [1545, 670, 735, 100], "g"), (T("q2b-03", 4.0), TE("q2b-03"), [1520, 790, 785, 450], "g")])

def q2c():
    S = Scene("q2c", "Q2", "陥りやすいポイント", "warn")
    S.opt(60, 165, 1080, "A", Q(2)["choices"]["A"], at=T("q2c-01"), fs=24, border="#E8772E")
    S.note(60, 420, 1080, 150, "OAC は S3 などのオリジン用。<b style='color:#A93226'>ALB は対象外</b><br><span style='font-size:26px'>ALB は CloudFront の署名を検証しない</span>", at=T("q2c-02", 3.0), border="#C0392B", fs=30)
    S.fig("02", [(0, FULL("02"))], x=1170, y=165, w=690, h=405, at=T("q2c-01", 0.3))
    S.note(60, 600, 885, 150, "S3 → <b>OAC ＋ バケットポリシー</b>", at=T("q2c-03", 1.5), border="#3F8624", fs=32)
    S.note(975, 600, 885, 150, "ALB → <b>SG のプレフィックスリスト<br>＋ カスタムヘッダー</b>", at=T("q2c-03", 5.0), border="#8C4FFF", fs=32)
    S.note(60, 780, 885, 150, "B：日本の IP から直接来られると通る", at=T("q2c-04"), border="#C0392B", fs=28)
    S.note(975, 780, 885, 150, "C：地理的制限は CloudFront を<br>通るリクエストにしか効かない", at=T("q2c-04", 4.0), border="#C0392B", fs=28)
    S.write()

def q2d1():
    S = Scene("q2d1", "Q2 深掘り①", "ほかの選択肢の整理", "dark")
    S.fig("02", [(0, FULL("02")), (T("q2d1-02"), F02["ATT"]), (T("q2d1-03"), F02["CFSET"]), (T("q2d1-04"), FULL("02"))], w=1180,
          hls=[(T("q2d1-03", 0.5), TE("q2d1-03"), [500, 745, 560, 300], "r")])
    S.note(1250, 170, 630, 330, "<b>B</b>（NACL で日本の IP だけ）<br>・日本の IP から直接来れば通る<br>・CloudFront がオリジンへ接続する IP は日本だけではない", at=T("q2d1-02"), border="#C0392B", fs=26)
    S.note(1250, 520, 630, 260, "<b>C</b>（地理的制限）<br>CloudFront を通らない<br>リクエストは止められない", at=T("q2d1-03"), border="#C0392B", fs=26)
    S.note(1250, 800, 630, 130, "なぜ ALB の前段に<br>CloudFront を置く？", at=T("q2d1-04"), border="#232F3E", fs=28)
    S.write()

def q2d2():
    S = Scene("q2d2", "Q2 深掘り②", "CloudFront なしの場合", "dark")
    S.fig("05", [(0, FULL("05")), (T("q2d2-01"), [0, 200, 2569, 1150]), (T("q2d2-02", 3.0), [1330, 400, 1239, 540]), (T("q2d2-02", 6.5), [0, 1350, 2569, 355]), (T("q2d2-04"), [1330, 400, 1239, 540]), (TE("q2d2-04", 0.1), FULL("05"))],
          hls=[(T("q2d2-02", 3.4), T("q2d2-02", 6.4), [1400, 530, 760, 200], ""), (T("q2d2-04", 0.4), TE("q2d2-04"), [2120, 530, 330, 300], "r")])
    S.write()

def q2d3():
    S = Scene("q2d3", "Q2 深掘り③", "CloudFront ありの場合と4つの利点", "dark")
    S.fig("06", [(0, FULL("06")), (T("q2d3-01"), [0, 280, 1500, 640]), (T("q2d3-02"), [300, 600, 1060, 520]), (T("q2d3-03"), [0, 1020, 1800, 520]),
                 (T("q2d3-04"), [300, 600, 1060, 520]), (T("q2d3-05"), [1230, 250, 1567, 1300]), (TE("q2d3-05", 0.1), FULL("06"))], w=1240,
          hls=[(T("q2d3-02", 1.5), TE("q2d3-02"), [400, 760, 840, 110], ""), (T("q2d3-04", 0.3), TE("q2d3-04"), [400, 860, 840, 200], "")])
    for i, (lid, tx) in enumerate([("q2d3-02", "① キャッシュ<br><span style='font-size:24px'>ヒットは ALB・EC2 に届かない</span>"),
                                   ("q2d3-03", "② 遅延の短縮<br><span style='font-size:24px'>近くのエッジに接続</span>"),
                                   ("q2d3-04", "③ エッジで WAF・Shield・<br>地理的制限"),
                                   ("q2d3-05", "④ 1つのドメインで<br>パスで振り分け")]):
        S.note(1310, 165 + i * 195, 570, 175, tx, at=T(lid, 0.2), border="#2E8B57", fs=29)
    S.write()

def q2d4():
    S = Scene("q2d4", "Q2 深掘り④", "エッジで止める良さと費用感", "dark")
    S.chip(60, 170, "エッジで止める良さ", "ok", at=T("q2d4-01"), fs=30)
    S.note(60, 240, 580, 250, "攻撃が <b>ALB・EC2 に届かない</b><br><span style='font-size:24px'>ALB に負荷がかからず、<br>Auto Scaling の費用も増えない</span>", at=T("q2d4-02"), border="#2E8B57", fs=28)
    S.note(670, 240, 580, 250, "<b>DDoS をエッジで分散</b><br><span style='font-size:24px'>Shield Standard が SYN フラッド<br>など L3・L4 の攻撃を止める</span>", at=T("q2d4-03"), border="#2E8B57", fs=28)
    S.note(1280, 240, 580, 250, "<b>オリジンを隠せる</b><br><span style='font-size:24px'>ALB を利用者から見えなくする</span>", at=T("q2d4-03", 9.0), border="#2E8B57", fs=28)
    S.chip(60, 530, "費用感", "warn", at=T("q2d4-04"), fs=30)
    S.note(60, 600, 580, 320, "AWS のオリジン → CloudFront の転送は<b>無料</b><br><span style='font-size:24px'>インターネットへの送信料金は<br>直接送るのと同じくらいか安い</span>", at=T("q2d4-04"), border="#E8772E", fs=27)
    S.note(670, 600, 580, 320, "常時無料枠<br><b>月 1TB の転送・1000万リクエスト</b><br><span style='font-size:24px'>ヒットが増えるほど<br>ALB・EC2 の使用量が減る</span>", at=T("q2d4-05"), border="#E8772E", fs=27)
    S.note(1280, 600, 580, 320, "高くなるとき<br><span style='font-size:25px'>・キャッシュヒット率が低い<br>・WAF のルールが多い<br>・Shield Advanced を使う</span><br><span style='font-size:22px;color:#6B7A8C'>正確な金額は AWS Pricing Calculator</span>", at=T("q2d4-06"), border="#C0392B", fs=27)
    S.write()

F10 = {"CFW": [400, 330, 1150, 520], "ALBW": [1650, 460, 1300, 560], "CACHE": [380, 1120, 1060, 330], "NOTE": [0, 1540, 3009, 245]}
def q2d5():
    S = Scene("q2d5", "Q2 深掘り⑤", "WAF は両方に置ける（WCU の分散）", "dark")
    S.fig("10", [(0, FULL("10")), (T("q2d5-02"), F10["CFW"]), (T("q2d5-02", 6.5), F10["ALBW"]), (T("q2d5-03"), FULL("10")),
                 (T("q2d5-06"), F10["CACHE"]), (T("q2d5-06", 5.0), FULL("10"))], w=1240,
          hls=[(T("q2d5-03", 2.0), T("q2d5-04"), [500, 380, 780, 220], ""), (T("q2d5-03", 2.0), T("q2d5-04"), [1740, 545, 760, 180], ""),
               (T("q2d5-06", 0.3), T("q2d5-06", 4.8), [490, 1170, 790, 200], "")])
    S.note(1310, 165, 570, 200, "WCU 上限 <b>1500</b> は<br>Web ACL ごと<br>→ 2つに分ければ<b>合計 3000</b>", at=T("q2d5-03", 2.0), border="#E8772E", fs=28)
    S.note(1310, 380, 570, 260, "<span style='font-size:24px'>CloudFront 側：地域制限・レートベース・<br>マネージドの共通ルール・Bot Control<br>ALB 側：アプリ固有のパスやヘッダー</span>", at=T("q2d5-04"), border="#2F6FB5", fs=24)
    S.note(1310, 655, 570, 290, "<span style='font-size:24px'>注意点<br>① ALB から見た送信元は CloudFront の IP → X-Forwarded-For<br>② キャッシュヒットは ALB の WAF を通らない<br>③ 両方通るとリクエスト料金が2回</span>", at=T("q2d5-05"), border="#C0392B", fs=24)
    S.write()

def q2d6():
    S = Scene("q2d6", "Q2 深掘り⑥", "WAF を2回通さない工夫", "dark")
    S.note(60, 165, 1800, 140, "Web ACL は<b>リソース（ALB）に紐づく</b> → CloudFront のオリジンの設定だけでは、ALB の Web ACL は避けられない", at=T("q2d6-02"), border="#C0392B", fs=30)
    S.note(60, 330, 580, 400, "<b>① スコープダウン条件</b><br><span style='font-size:25px'>ALB 側のルールで対象のパスだけ見る<br><b style='color:#A93226'>ただし料金は Web ACL を通った件数でかかる</b></span>", at=T("q2d6-03"), border="#2F6FB5", fs=28)
    S.note(670, 330, 580, 400, "<b>② パスでオリジンを分ける</b><br><span style='font-size:25px'>" + mono("/static/*") + " を S3 へ → ALB の WAF を通らない<br>（WAF なしの別 ALB は、コストと管理が増える）</span>", at=T("q2d6-04"), border="#2F6FB5", fs=28)
    S.note(1280, 330, 580, 400, "<b>③ ALB の Web ACL をやめる</b><br><span style='font-size:25px'>CloudFront の Web ACL 1つでパスごとに絞る<br>直接アクセスは SG のプレフィックスリスト＋カスタムヘッダーで塞ぐ<br><b style='color:#1F6B41'>課金は1回</b></span>", at=T("q2d6-05"), border="#2E8B57", fs=28)
    S.note(60, 760, 880, 170, "リクエスト料金の目安<br><b>100万件あたり 約0.6ドル</b>", at=T("q2d6-06"), border="#E8772E", fs=30)
    S.note(980, 760, 880, 170, "実際の会社だと：まず CloudFront 側の<br>Web ACL 1つ → WCU が足りなくなったら ALB 側にも", at=T("q2d6-06", 5.0), border="#232F3E", fs=28)
    S.write()

def q2d7():
    S = Scene("q2d7", "Q2 深掘り⑦", "2問目に戻る", "dark")
    S.fig("02", [(0, FULL("02")), (T("q2d7-03"), F02["SG"])], w=1180)
    S.note(1250, 220, 630, 330, "前段の CloudFront の WAF・地理的制限を確実に効かせるには<br><b style='color:#A93226'>ALB への直接アクセスを塞ぐ</b>", at=T("q2d7-02"), border="#C0392B", fs=30)
    S.note(1250, 590, 630, 260, "それが <b>D</b><br>SG のプレフィックスリスト<br>＋ カスタムヘッダー", at=T("q2d7-03"), border="#2E8B57", fs=32)
    S.write()

# ================================================================ Q3
F34 = {"PREP": [0, 200, 2983, 360], "LOGIN": [0, 1150, 1750, 620], "SECRET": [0, 1150, 1750, 800], "GET": [0, 520, 2400, 1000],
       "VER": [1650, 900, 1333, 700], "S3": [1650, 1480, 1333, 580], "BL": [0, 1975, 1520, 310], "BR": [1500, 1975, 1483, 310]}
URL_CODE = ['<span class="c"># ② アプリが作る署名付き URL（1ファイル）</span>', 'https://dxxx.cloudfront.net/docs/report.pdf', '  ?Expires=…&Signature=…&Key-Pair-Id=K…']
COOKIE_CODE = ['<span class="c"># ② アプリが返す Set-Cookie（3つ）</span>', 'Set-Cookie: CloudFront-Policy=…', '  <span class="c">（または CloudFront-Expires=…）</span>', 'Set-Cookie: CloudFront-Signature=…',
               'Set-Cookie: CloudFront-Key-Pair-Id=K…', '<span class="c"># ポリシーの Resource</span>', '<span class="y">https://cdn.example.com/videos/course1/*</span>']
def codecard(S, x, y, w, lines, at, out, fs=30):
    eid = S.code(x, y, w, lines, at=at, out=out, fs=fs)
    S.els[-1] = S.els[-1].replace('class="v-code" style="', 'class="v-code" style="font-family:\'DejaVu Sans Mono\',\'Noto Sans JP\',monospace;z-index:6;box-shadow:0 10px 30px rgba(0,0,0,0.25);')
    return eid

def q3b():
    answer("q3b", 3, "A", ["キーグループを", "trusted_key_groups に指定", "ログイン後にアプリが", "署名付き Cookie を発行"],
           [("B", "各ファイルの署名付き URL"), ("C", "S3 の署名付き URL"), ("D", "地理的制限のホワイトリスト")],
           "04", [(0, FULL("04")), (T("q3b-02"), F34["VER"]), (T("q3b-03"), FULL("04")), (T("q3b-03", 6.5), F34["BR"]), (TE("q3b-03", 0.1), FULL("04"))],
           extra=lambda S: codecard(S, 660, 300, 1190, COOKIE_CODE, T("q3b-03", 0.3), T("q3b-03", 6.4), fs=28))

def q3c():
    S = Scene("q3c", "Q3", "陥りやすいポイント", "warn")
    S.opt(60, 165, 1800, "B", Q(3)["choices"]["B"], at=T("q3c-01"), fs=27, border="#E8772E")
    S.note(60, 360, 1800, 130, "署名付き URL も Cookie も、<b>同じキーグループ</b>で署名を検証する → どちらでもよさそうに見える", at=T("q3c-02"), border="#6B7A8C", fs=30)
    S.note(60, 520, 885, 220, "署名付き URL<br><b style='color:#A93226'>ファイルごとに URL が変わる</b>", at=T("q3c-03"), border="#C0392B", fs=34)
    S.note(975, 520, 885, 220, "署名付き Cookie<br><b style='color:#1F6B41'>URL が変わらない</b>", at=T("q3c-03", 2.5), border="#2E8B57", fs=34)
    S.chip(60, 780, "「各ファイルの URL は変えたくない」→ Cookie", "warn", at=T("q3c-03", 5.0), fs=32)
    S.write()

def q3d1():
    opt_reason("q3d1", 3, "B がダメな理由", "B", [
        (T("q3d1-02"), "1つの URL ごとに<br>署名を<b>クエリ文字列</b>に付ける<br>→ ファイルごとに URL が変わる", "#C0392B"),
        (T("q3d1-03"), ".m3u8 の中の<br>数百個の .ts の URL も<br><b>書き換えが必要</b>", "#C0392B"),
        (T("q3d1-03", 6.0), "署名付き URL は<br><b>1つのファイル</b><br>（PDF など）向き", "#6B7A8C")])

def q3d2():
    S = Scene("q3d2", "Q3 深掘り②", "署名付き URL の流れ", "dark")
    S.fig("03", [(0, FULL("03")), (T("q3d2-02"), F34["LOGIN"]), (T("q3d2-03"), F34["SECRET"]), (T("q3d2-04"), F34["GET"]),
                 (T("q3d2-05"), F34["VER"]), (T("q3d2-06"), F34["S3"]), (T("q3d2-06", 7.0), F34["BR"]), (TE("q3d2-06", 0.2), FULL("03"))],
          hls=[(T("q3d2-05", 0.5), TE("q3d2-05"), [1790, 1265, 655, 240], "")])
    codecard(S, 160, 560, 1600, URL_CODE, T("q3d2-03", 3.0), T("q3d2-04"), fs=34)
    S.write()

def q3d3():
    S = Scene("q3d3", "Q3 深掘り③", "署名付き Cookie の流れ", "dark")
    S.fig("04", [(0, FULL("04")), (T("q3d3-02"), F34["SECRET"]), (T("q3d3-03"), F34["BR"]), (T("q3d3-03", 5.0), F34["GET"]), (T("q3d3-04"), F34["VER"]), (T("q3d3-04", 5.5), F34["BR"]), (TE("q3d3-04", 0.2), FULL("04"))],
          hls=[])
    codecard(S, 260, 300, 1400, COOKIE_CODE, T("q3d3-02", 0.3), T("q3d3-03"), fs=32)
    S.note(1080, 830, 800, 110, "違うのは ②アプリが返すもの と ③リクエストの仕方", at=T("q3d3-01", 4.0), out=T("q3d3-02"), border="#232F3E", fs=26)
    S.write()

def q3d4():
    S = Scene("q3d4", "Q3 深掘り④", "C と D がダメな理由", "dark")
    S.fig("08", [(0, FULL("08")), (T("q3d4-02"), [0, 740, 2200, 480]), (T("q3d4-02", 4.0), [860, 190, 1000, 480]), (TE("q3d4-02", 0.1), FULL("08"))], w=1180,
          out=T("q3d4-03"))
    S.note(1250, 170, 630, 300, "<b>C</b>（S3 の署名付き URL）<br>S3 へ直接 → キャッシュも WAF も使えない<br>各ファイルの URL も変わる", at=T("q3d4-02"), border="#C0392B", fs=27)
    S.opt(60, 170, 1100, "D", Q(3)["choices"]["D"], at=T("q3d4-03"), fs=26, border="#C0392B")
    S.note(60, 420, 1100, 150, "地理的制限は国単位。<b>ログインや有料会員かどうかは判別できない</b>", at=T("q3d4-03", 0.5), border="#C0392B", fs=28)
    S.note(60, 600, 1820, 320, "実際の会社だと<br><span style='font-size:28px'>動画の " + mono("/videos/*") + " だけに " + mono("trusted_key_groups") + "。トップページや画像は誰でも見られる<br>1本の PDF を期限付きで配るなら、署名付き URL を使い分ける</span>", at=T("q3d4-04"), border="#2F6FB5", fs=30)
    S.write()

# ================================================================ Q4
def q4b():
    answer("q4b", 4, "C", ["geo_restriction を", "ホワイトリスト・JP に", "ほかの国には 403", "追加料金なし"],
           [("A", "price_class を 200 に"), ("B", "Route 53 の位置情報ルーティング"), ("D", "ALB の SG で日本の IP だけ")],
           "c07", [(0, FULL("c07")), (T("q4b-03"), [280, 250, 1926, 800]), (TE("q4b-03", 0.1), FULL("c07"))])

def q4c():
    S = Scene("q4c", "Q4", "陥りやすいポイント", "warn")
    S.opt(60, 165, 1080, "A", Q(4)["choices"]["A"], at=T("q4c-01"), fs=24, border="#E8772E")
    S.fig("c08", [(0, FULL("c08"))], x=1170, y=165, w=690, h=430, at=T("q4c-01", 0.3))
    S.note(60, 440, 1080, 155, "「地域」「エッジロケーション」という言葉<br>→ 国を制限する設定だと思ってしまう", at=T("q4c-02"), border="#E8772E", fs=28)
    S.note(60, 630, 1800, 140, "price_class は<b style='color:#A93226'>制限ではない</b>。使うエッジの範囲と費用を選ぶ設定", at=T("q4c-03"), border="#C0392B", fs=34)
    S.chip(60, 810, "「日本だけ」→ geo_restriction", "ok", at=T("q4c-04"), fs=34)
    S.write()

def q4d1():
    S = Scene("q4d1", "Q4 深掘り①", "geo_restriction のしくみ", "dark")
    S.fig("c07", [(0, FULL("c07"))], w=1180)
    S.chip(1250, 180, "追加料金なし", "ok", at=T("q4d1-02", 5.0), fs=30)
    S.code(1250, 270, 630, ['<span class="c"># aws_cloudfront_distribution</span>', 'restrictions {', '  geo_restriction {', '    restriction_type', '      = <span class="y">"whitelist"</span>', '    locations', '      = [<span class="y">"JP"</span>]', '  }', '}'], at=T("q4d1-03"), fs=28)
    S.write()

def q4d2():
    S = Scene("q4d2", "Q4 深掘り②", "price_class との違い", "dark")
    S.fig("c08", [(0, FULL("c08")), (T("q4d2-01"), [0, 200, 1120, 850]), (T("q4d2-02"), [1120, 200, 1068, 850]), (TE("q4d2-02", 0.1), FULL("c08"))])
    S.chip(1500, 840, "止まらない", "ng", at=T("q4d2-02", 3.5), fs=36)
    S.write()

def q4d3():
    S = Scene("q4d3", "Q4 深掘り③", "B と D がダメな理由", "dark")
    q = Q(4)["choices"]
    S.opt(60, 165, 885, "B", q["B"], at=T("q4d3-01"), fs=22)
    S.opt(975, 165, 885, "D", q["D"], at=T("q4d3-03"), fs=22)
    S.note(60, 420, 885, 330, "・名前解決の結果を変えるだけ<br>・CloudFront のドメイン名を直接使われると止められない<br>・DNS リゾルバーの場所で判定 → 国の判定も正確でない", at=T("q4d3-01", 0.5), border="#C0392B", fs=26)
    S.xm(870, 435, at=T("q4d3-02"))
    S.note(975, 420, 885, 330, "・ALB に届くのは<b>エッジからの通信</b>で、利用者の IP ではない<br>・日本の IP に絞ると、海外のエッジからの正規の通信が止まる", at=T("q4d3-03", 0.5), border="#C0392B", fs=26)
    S.xm(1785, 435, at=T("q4d3-03", 4.0))
    S.note(60, 780, 1800, 140, "補足：パスごとに国で止めたい・ログに理由を残したい → <b>WAF の地理一致ルール</b>", at=T("q4d3-04"), border="#2F6FB5", fs=30)
    S.write()

# ================================================================ Q5
F1415 = {"FLOW": [0, 200, 2188, 520], "POL": [0, 780, 2188, 460], "RES": [0, 1250, 2188, 236]}
F09 = {"TOP": [0, 240, 2905, 860], "BOT": [0, 1140, 2905, 850], "SMALL": [0, 1655, 1560, 290], "NOTE": [0, 1975, 2905, 230]}
def q5b():
    answer("q5b", 5, "B", ["OAI をやめて OAC に", "バケットポリシーで s3:GetObject", "キーポリシーで kms:Decrypt", "どちらも CloudFront に"],
           [("A", "OAI にキーポリシーで許可"), ("C", "オリジンシールド"), ("D", "https-only にしてブラウザで復号")],
           "c15", [(0, FULL("c15")), (T("q5b-02"), F1415["FLOW"]), (T("q5b-03"), F1415["POL"]), (T("q5b-04"), F1415["POL"]), (TE("q5b-04", 0.1), FULL("c15"))])

def q5c():
    S = Scene("q5c", "Q5", "陥りやすいポイント", "warn")
    S.opt(60, 165, 1080, "A", Q(5)["choices"]["A"], at=T("q5c-01"), fs=24, border="#E8772E")
    S.fig("c14", [(0, FULL("c14"))], x=1170, y=165, w=690, h=470, at=T("q5c-01", 0.3))
    S.note(60, 450, 1080, 185, "方向は合っている。でも <b style='color:#A93226'>OAI はキーポリシーに<br>書いても読めるようにならない</b>", at=T("q5c-02"), border="#C0392B", fs=29)
    S.note(60, 665, 1800, 110, "もうひとつ：「S3 に権限を付けるのは違和感がある」", at=T("q5c-03"), border="#E8772E", fs=32)
    S.note(60, 795, 1800, 135, "復号は S3 がサーバー側で行う。でも<b>許可する相手は、どちらのポリシーでも CloudFront</b>", at=T("q5c-04"), border="#2E8B57", fs=31)
    S.write()

def q5d1():
    S = Scene("q5d1", "Q5 深掘り①", "ほかの選択肢と OAI が読めない理由", "dark")
    S.fig("c14", [(0, FULL("c14")), (T("q5d1-02"), F1415["FLOW"]), (T("q5d1-02", 4.0), F1415["POL"]), (T("q5d1-03"), FULL("c14"))], w=1180)
    S.note(1250, 170, 630, 220, "<b>A</b>：OAI は SSE-KMS の復号に非対応<br>→ キーポリシーに書いても読めない", at=T("q5d1-02"), border="#C0392B", fs=26)
    S.note(1250, 410, 630, 240, "<b>C</b>：オリジンシールドは<br>オリジンへのリクエストを減らすキャッシュ層。<br>復号の権限とは無関係", at=T("q5d1-03"), border="#C0392B", fs=26)
    S.note(1250, 670, 630, 260, "<b>D</b>：" + mono("viewer_protocol_policy") + " は利用者と CloudFront の間の設定。<br>復号は S3 がサーバー側で行う", at=T("q5d1-04"), border="#C0392B", fs=26)
    S.write()

def q5d2():
    S = Scene("q5d2", "Q5 深掘り②", "OAI と OAC の違い", "dark")
    rows = [["", "OAI（旧方式）", "OAC（推奨）"],
            ["S3 から見た<br>アクセス元", "CloudFront 専用のユーザー", "CloudFront というサービス"],
            ["Principal", mono('"AWS": OAI ユーザー'), mono('"Service": cloudfront.amazonaws.com') + "<br>＋ AWS:SourceArn"],
            ["署名", "—", "リクエストごとに SigV4"],
            ["SSE-KMS", "<b style='color:#A93226'>非対応</b>", "<b style='color:#1F6B41'>対応</b>"],
            ["新しいリージョン<br>（2022年12月以降）", "使えない", "使える"],
            ["PUT・DELETE", "送れない", "送れる"]]
    S.table(60, 165, 1800, "0.8fr 1fr 1.5fr", rows, [T("q5d2-01", 1.0), T("q5d2-02", 3.0), T("q5d2-03"), T("q5d2-04", 2.5), T("q5d2-04", 6.0), T("q5d2-04", 9.5)], at_head=T("q5d2-01"), fs=27)
    S.write()

def q5d3():
    S = Scene("q5d3", "Q5 深掘り③", "SSE-KMS で何が良くなるか", "dark")
    S.note(60, 170, 1800, 120, "S3 は 2023年1月以降、何も設定しなくても新しいオブジェクトを <b>SSE-S3</b> で暗号化 → 暗号化そのものは理由ではない", at=T("q5d3-02"), out=T("q5d3-04"), border="#6B7A8C", fs=28)
    S.note(60, 310, 1800, 110, "SSE-KMS → S3 の権限とは別に<b>鍵の権限がもう1枚</b>（" + mono("s3:GetObject") + " ＋ " + mono("kms:Decrypt") + "）", at=T("q5d3-03"), out=T("q5d3-04"), border="#7A4FD8", fs=30)
    S.fig("09", [(0, FULL("09")), (T("q5d3-04", 0.3), F09["TOP"]), (T("q5d3-04", 8.0), F09["BOT"]), (T("q5d3-04", 12.5), F09["SMALL"]), (T("q5d3-05"), F09["TOP"])],
          at=T("q5d3-04"), out=T("q5d3-06"), hls=[(T("q5d3-04", 9.0), T("q5d3-04", 12.4), [1235, 1240, 915, 220], "r")])
    S.fig("c21", [(0, FULL("c21")), (T("q5d3-06"), [0, 250, 1450, 1300]), (T("q5d3-07"), [1450, 250, 1496, 1300]), (T("q5d3-09"), [0, 1560, 2946, 266])],
          w=1180, at=T("q5d3-06"))
    for i, (a, tx) in enumerate([(T("q5d3-05"), "① 鍵の権限で絞れる"), (T("q5d3-06"), "② CloudTrail に記録が残る"), (T("q5d3-07"), "③ 鍵を自分で管理<br><span style='font-size:22px'>自動ローテーション・無効化</span>"),
                                 (T("q5d3-08"), "④ クロスアカウントを<br>キーポリシーで制御")]):
        S.note(1250, 170 + i * 150, 630, 135, tx, at=a if i else T("q5d3-06"), border="#2E8B57", fs=27)
    S.note(1250, 780, 630, 150, "注意：KMS は課金・秒間上限あり<br>→ <b>S3 バケットキー</b>で呼び出しを減らす", at=T("q5d3-09"), border="#C0392B", fs=25)
    S.write()

def q5d4():
    S = Scene("q5d4", "Q5 深掘り④", "2段階の確認と会社の例", "dark")
    S.fig("09", [(0, F09["TOP"]), (T("q5d4-02", 0.3), [250, 240, 1000, 300]), (T("q5d4-02", 8.0), [1200, 240, 1000, 300]), (T("q5d4-03"), F09["TOP"])], h=560,
          hls=[(T("q5d4-02", 0.6), T("q5d4-02", 7.8), [290, 280, 840, 230], "g"), (T("q5d4-02", 8.3), TE("q5d4-02"), [1230, 280, 920, 230], "g")])
    S.chip(1160, 640, "許可する相手は、どちらも CloudFront", "ok", at=T("q5d4-03"), fs=32)
    S.note(60, 740, 1800, 190, "実際の会社だと：セキュリティ部門が AWS Config で「S3 はカスタマー管理キーで暗号化」を必須に → OAI から OAC へ移行<br>Terraform：OAC を追加して " + mono("origin_access_control_id") + " に切り替え、同じ apply でバケットポリシーとキーポリシーの両方に足す", at=T("q5d4-04"), border="#2F6FB5", fs=26)
    S.write()

# ================================================================ まとめ・クレジット
def sum_():
    S = Scene("sum", "まとめ", None, "warn")
    S.note(60, 165, 1800, 120, "S3 オリジン → <b>OAC ＋ バケットポリシー</b>（SSE-KMS ならキーポリシーも）／ ALB オリジン → <b>SG のプレフィックスリスト ＋ カスタムヘッダー</b>", at=T("sum-02"), border="#E8772E", fs=28)
    S.note(60, 300, 1800, 90, "利用者を絞る → <b>署名付き URL／Cookie</b>。国単位なら <b>geo_restriction</b>", at=T("sum-03"), border="#E8772E", fs=30)
    qs = [("sum-04", "Q1 Referer・IP の列挙・VPC エンドポイントでは「CloudFront 経由だけ」にならない"),
          ("sum-05", "Q2 OAC は ALB に使えない。前段に CloudFront を置いたら直接アクセスを塞ぐ"),
          ("sum-06", "Q3 URL を変えたくないなら署名付き Cookie"),
          ("sum-07", "Q4 price_class は制限ではなく、使うエッジの範囲"),
          ("sum-08", "Q5 許可する相手はどちらのポリシーでも CloudFront。OAI は OAC に切り替える")]
    for i, (lid, tx) in enumerate(qs):
        S.note(60, 420 + i * 104, 1800, 90, tx, at=T(lid), border="#232F3E", fs=28)
    S.write()

def crd():
    pl = json.loads((P.parent / "bgm_playlist.json").read_text())
    names, seen = [], set()
    for it in pl.get("items", []):
        key = it.get("id") or it.get("title")
        if key in seen: continue
        seen.add(key); names.append(re.sub(r"^BGM：", "", it["credit"]).split("（OpenTracks）")[0])
    names.append("Regu『START!!』")
    lis = "".join(f"<div>{esc(n)}</div>" for n in names)
    src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; background: #FFFFFF; }}
    #crd-w {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 24px; }}
    #crd-v {{ font-size: 60px; font-weight: 800; }}
    #crd-h {{ font-size: 34px; font-weight: 800; color: #6B7A8C; margin-top: 16px; }}
    #crd-b {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px 60px; font-size: 30px; font-weight: 600; color: #3B4B5F; }}
    #crd-o {{ font-size: 30px; font-weight: 700; color: #3B4B5F; }}
  </style>
  <div id="root" data-composition-id="crd" data-width="1920" data-height="1080">
    <div id="crd-w">
      <div id="crd-v">VOICEVOX:ずんだもん</div>
      <div id="crd-h">BGM（OpenTracks）</div>
      <div id="crd-b">{lis}</div>
      <div id="crd-o">音源：OpenTracks（opentracks.com）</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#crd-w", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 0.2);
    tl.to("#crd-w", {{ opacity: 0, duration: 0.8 }}, {{{{@dur}}}} - 1.2);
    tl.to({{}}, {{ duration: {{{{@dur}}}} }}, 0);
    window.__timelines["crd"] = tl;
  </script>
</template>
'''
    (P / "scenes-src/crd.html").write_text(src)

if __name__ == "__main__":
    ttl(); e01(); e02(); l01(); l02(); l03(); l04(); l05(); brg()
    asks = {1: "最も適切な方法は", 2: "最も適切なのは", 3: "最も適切な方法は", 4: "最も適切なのは", 5: "最も適切な対応は"}
    for n in range(1, 6):
        question(f"q{n}a", n, asks[n]); countdown(f"q{n}t")
    q1b(); q1c(); q1d1(); q1d2(); q1d3(); q1d4()
    q2b(); q2c(); q2d1(); q2d2(); q2d3(); q2d4(); q2d5(); q2d6(); q2d7()
    q3b(); q3c(); q3d1(); q3d2(); q3d3(); q3d4()
    q4b(); q4c(); q4d1(); q4d2(); q4d3()
    q5b(); q5c(); q5d1(); q5d2(); q5d3(); q5d4(); sum_()
    if (P.parent / "bgm_playlist.json").exists(): crd()
    else:  # 仮（build 用）。pick_bgm のあとに作り直す
        (P / "scenes-src/crd.html").write_text((P / "scenes-src/brg.html").read_text().replace('"brg"', '"crd"').replace("brg-", "crd-").replace("では、この内容で5問", ""))
    import glob
    for f in glob.glob(str(P / "scenes-src/*.html")):
        t = open(f).read()
        assert not re.search(r"(?<![/A-Za-z0-9_])(セット|set)\s*[0-9０-９]+(?![A-Za-z0-9_])", t, re.I), f
    print("ok")
