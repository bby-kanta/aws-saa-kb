# -*- coding: utf-8 -*-
"""video02 のシーンを scenes-src/ に書き出す（python3 tools/scenes_v3.py）。
構成図は必ず VPC → サブネット → EC2/Lambda ＋ ENI。ゲートウェイ型エンドポイントは ENI なし、インターフェイス型は ENI あり。
セット番号はどこにも出さない。"""
import json, html, sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scenekit import Scene as _Scene, T, TE, P

class Scene(_Scene):
    def box(self, x, y, w, h, text, cls="c-ec2", small=None, at=None, how="fi", out=None, fs=None):
        eid = super().box(x, y, w, h, text, cls, small, at, how, out, fs)
        self.__dict__.setdefault("_boxes", []).append((eid, x, y, w, h))
        return eid
    def eni(self, x, y, at=None, out=None, label="ENI", cls=""):
        cx, cy = x + 42, y + 24
        for (eid, bx, by, bw, bh) in self.__dict__.get("_boxes", []):
            side = None
            if abs(cx - (bx + bw)) <= 46 and by <= cy <= by + bh: side = "right"
            elif abs(cx - bx) <= 46 and by <= cy <= by + bh: side = "left"
            if side and bw >= 150:
                for i, h in enumerate(self.els):
                    if f'id="{eid}"' in h and "_eni" not in h:
                        h = h.replace(f"width:{bw}px;", f"width:{bw}px;padding-{side}:56px;", 1)
                        self.els[i] = h.replace('class="k-box', 'data-x="_eni" class="k-box', 1)
                break
        return super().eni(x, y, at, out, label, cls)
    def note(self, x, y, w, h, html_, at=None, out=None, border=None, fs=28, bg=None, color="#232F3E"):
        st = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;flex-direction:column;justify-content:center;padding:10px 28px;font-size:{fs}px;font-weight:700;line-height:1.4;color:{color};"
        if border: st += f"border-color:{border};border-width:4px;"
        if bg: st += f"background:{bg};"
        h2 = html_
        for c in ("color:#6B7A8C", "color:#A4501A", "color:#B8520F;font-size:32px"):
            h2 = h2.replace(f"<span style='{c}'>", f"<span style='{c};display:block'>", 1) if h2.startswith(f"<span style='{c}'>") or h2.startswith(f"<span class='k-mono' style='{c}'>") else h2
        if h2.startswith("<span class='k-mono' style='color:#B8520F;font-size:32px'>"):
            h2 = h2.replace("font-size:32px'>", "font-size:32px;display:block'>", 1)
        if h2.startswith("<b style='color:#A93226'>"):
            h2 = h2.replace("<b style='color:#A93226'>", "<b style='color:#A93226;display:block'>", 1)
        return self.add(f'<div class="k-card" style="{st}"><div>{h2}</div></div>', at, out=out)
    def node(self, x, y, w, h, text, small=None, cls="c-ec2", at=None, out=None, fs=None):
        return self.box(x, y, w, h, text, cls, small, at, "fi", out, fs)

def ec2_in_vpc(S, x, y, w, h, at, label="EC2", small=None, out=None, sub_label="プライベートサブネット", eni_side="right", bw=None, cls="c-ec2"):
    """VPC 枠 → サブネット枠 → 箱 ＋ ENI。箱の座標を返す"""
    S.vpc(x, y, w, h, at=at, out=out)
    S.subnet(x + 28, y + 50, w - 56, h - 80, sub_label, at=at, out=out)
    bw = bw or min(320, w - 220); bh = 130
    bx = x + (w - bw) // 2 - 20; by = y + 50 + (h - 80 - bh) // 2 + 6
    S.node(bx, by, bw, bh, label, small, cls, at=at, out=out)
    if eni_side == "right":
        S.eni(bx + bw - 42, by + bh // 2 - 24, at=at, out=out)
    else:
        S.eni(bx - 42, by + bh // 2 - 24, at=at, out=out)
    return bx, by, bw, bh

LESSON = "事前学習"
def esc(s): return html.escape(s)
def mono(s): return f'<span class="k-mono">{s}</span>'

# ================================================================ タイトル
def ttl():
    src = '''<template>
  <style>
    #root { position: absolute; inset: 0; background: #F5F7FA; font-family: "Noto Sans JP", sans-serif; }
    #ttl-wrap { position: absolute; left: 100px; right: 100px; top: 300px; text-align: center; }
    #ttl-main { font-size: 96px; font-weight: 800; color: #232F3E; line-height: 1.25; }
    #ttl-main .accent { color: #E8772E; }
    #ttl-rule { width: 0px; height: 6px; background: #E8772E; margin: 48px auto 44px; border-radius: 3px; }
    #ttl-sub { font-size: 54px; font-weight: 700; color: #3B4B5F; line-height: 1.4; }
    #ttl-tag { position: absolute; left: 0; right: 0; top: 200px; text-align: center; font-size: 30px; font-weight: 700; color: #6B7A8C; letter-spacing: 0.2em; }
    #ttl-set { position: absolute; left: 0; right: 0; top: 820px; text-align: center; font-size: 30px; font-weight: 700; color: #6B7A8C; }
  </style>
  <div id="root" data-composition-id="ttl" data-width="1920" data-height="1080">
    <div id="ttl-tag">AWS 解説 第2弾</div>
    <div id="ttl-wrap">
      <div id="ttl-main">サービスにロールを渡すのは<span class="accent">PassRole</span></div>
      <div id="ttl-rule"></div>
      <div id="ttl-sub">AssumeRole との違いと権限の書き場所</div>
    </div>
    <div id="ttl-set">事前学習 → 5問（Q1〜Q5）→ まとめ</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#ttl-tag", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0.1);
    tl.fromTo("#ttl-main", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 0.0);
    tl.fromTo("#ttl-rule", { width: 0 }, { width: 560, duration: 0.6, ease: "power2.out" }, 0.6);
    tl.fromTo("#ttl-sub", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 0.6);
    tl.fromTo("#ttl-set", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 1.4);
    tl.to({}, { duration: {{@dur}} }, 0);
    window.__timelines["ttl"] = tl;
  </script>
</template>
'''
    (P / "scenes-src/ttl.html").write_text(src)

# ================================================================ 事前学習
def l01():
    S = Scene("l01", LESSON, "1. はじめに", "warn")
    S.text(0, 380, mono("iam:PassRole"), w=1920, fs=110, color="#E8772E", weight=800, align="center", at=T("l01-02", 0.6))
    S.text(0, 540, "ロールを渡す権限", w=1920, fs=56, color="#232F3E", weight=800, align="center", at=T("l01-02", 2.4))
    S.text(0, 700, "この動画の5問は、どれもこのレッスンの用語を使います", w=1920, fs=34, color="#3B4B5F", align="center", at=T("l01-03"))
    S.write()

def l02():
    S = Scene("l02", LESSON, "2. ロールに『なる』AssumeRole", "warn")
    a = T("l02-01", 0.3)
    S.person(120, 330, "人・サービス", at=a, w=260, h=110)
    S.node(820, 300, 380, 170, "IAM ロール", "権限をまとめたもの", "c-ghost", at=T("l02-02"))
    S.chip(820, 500, "ログインするユーザーではない", "dark", at=T("l02-02", 1.6), fs=26)
    S.arrow([(390, 370), (810, 370)], "k", at=T("l02-03", 0.5), d=0.7)
    S.text(430, 310, mono("sts:AssumeRole"), fs=32, color="#232F3E", weight=800, at=T("l02-03", 0.5))
    S.arrow([(810, 430), (390, 430)], "g", at=T("l02-03", 5.0), d=0.7)
    S.text(440, 450, "一時的な認証情報", fs=30, color="#1F6B41", weight=800, at=T("l02-03", 5.0))
    S.code(1280, 290, 560, ['<span class="c">信頼ポリシー</span>', '<span class="y">Principal</span>:', '  引き受けてよい相手'], at=T("l02-04"))
    S.arrow([(1270, 380), (1210, 380)], "o", at=T("l02-05"))
    S.chip(1280, 500, "書かれた相手だけが引き受けられる", "ok", at=T("l02-05", 1.5), fs=26)
    b = T("l02-06")
    S.text(120, 640, "実際の会社だと", fs=30, color="#6B7A8C", at=b)
    S.node(120, 700, 300, 120, "Okta", "ログイン", "c-op", at=b)
    S.node(560, 700, 520, 120, "IAM Identity Center", "許可セットを選ぶ", "c-ct", at=T("l02-06", 2.0))
    S.node(1220, 700, 600, 120, "本番アカウントのロール", "裏で AssumeRole", "c-ghost", at=T("l02-06", 5.0))
    S.arrow([(430, 760), (550, 760)], "k", at=T("l02-06", 1.8))
    S.arrow([(1090, 760), (1210, 760)], "k", at=T("l02-06", 4.8))
    S.write()

def l03():
    S = Scene("l03", LESSON, "3. ロールを『渡す』PassRole", "warn")
    a = T("l03-01", 0.3)
    S.person(90, 330, "開発者", at=a, w=220, h=110)
    S.vpc(560, 200, 820, 560, at=a)
    S.subnet(590, 250, 760, 480, at=a)
    S.node(720, 410, 320, 140, "EC2", "インスタンスプロファイル", "c-ec2", at=a)
    S.eni(998, 456, at=a)
    S.chip(740, 580, "AppRole", "warn", at=T("l03-02", 1.5))
    S.arrow([(320, 400), (450, 400), (450, 480), (710, 480)], "k", at=T("l03-02", 0.4), d=0.7)
    S.text(330, 330, mono("RunInstances"), fs=26, color="#232F3E", weight=800, at=T("l03-02", 0.4))
    S.node(1450, 240, 380, 120, "AppRole", "IAM ロール", "c-ghost", at=T("l03-02", 1.5))
    S.arrow([(320, 360), (420, 300), (1440, 300)], "r", dash=True, head=True, at=T("l03-03"))
    S.xm(860, 272, at=T("l03-03", 0.4))
    S.chip(640, 330, "開発者は AppRole に切り替えていない", "ng", at=T("l03-03", 0.6), fs=24)
    S.chip(330, 500, "iam:PassRole（AppRole を渡す）", "ok", at=T("l03-04"), fs=24)
    S.code(60, 580, 470, ['<span class="y">Action</span>:', '  ec2:RunInstances', '  <span class="g">iam:PassRole</span>', '<span class="y">Resource</span>:', '  AppRole の ARN'], at=T("l03-05"), fs=24)
    S.chip(620, 660, "Lambda も同じ（実行ロールを指定）", "dark", at=T("l03-06"), fs=24)
    S.note(1420, 420, 430, 330, "<b style='color:#A93226'>PassRole の確認がないと</b><br>管理者ロールを EC2 に付けて、<br>中から管理者の権限を<br>使えてしまう", at=T("l03-07"), border="#C0392B", fs=26)
    S.write()

def l04():
    S = Scene("l04", LESSON, "4. 2か所の許可がそろって初めて動く", "warn")
    S.chip(1500, 98, "ここが一番大事", "warn", at=T("l04-01"), fs=30)
    S.note(60, 180, 560, 360, "<span style='color:#6B7A8C'>① 渡す人の側</span>開発者の IAM ポリシーに<br><span class='k-mono' style='color:#1F6B41'>iam:PassRole</span>", at=T("l04-03"), border="#2E8B57", fs=30)
    S.note(1300, 180, 560, 360, "<span style='color:#6B7A8C'>② ロールの側</span>AppRole の信頼ポリシー<br>Principal に<br><span class='k-mono' style='font-size:24px'>ec2.amazonaws.com<br>lambda.amazonaws.com</span>", at=T("l04-04"), border="#2E8B57", fs=28)
    a = T("l04-02")
    S.vpc(680, 190, 560, 360, at=a)
    S.subnet(705, 240, 510, 280, at=a)
    S.node(790, 320, 280, 120, "EC2", "AppRole", "c-ec2", at=a)
    S.eni(1028, 356, at=a)
    S.arrow([(630, 360), (780, 360)], "g", at=T("l04-03", 0.5))
    S.arrow([(1290, 300), (1150, 300), (1150, 330)], "g", at=T("l04-04", 0.5))
    S.chip(1300, 560, "サービスがあとで AssumeRole するため", "ok", at=T("l04-05"), fs=24, out=T("l04-06"))
    o1 = T("l04-10")
    S.chip(60, 620, "✕ 信頼ポリシーに開発者を足す", "ng", at=T("l04-06", 1.0), out=o1)
    S.chip(700, 620, "✕ 開発者に sts:AssumeRole を付ける", "ng", at=T("l04-06", 3.5), out=o1)
    S.text(60, 690, "どちらも「自分がロールになる」設定。「サービスに渡す」ことには使わない", fs=28, color="#6B7A8C", at=T("l04-07"), out=o1)
    S.note(60, 750, 1800, 170, "見分け方：<b>誰がそのロールの権限で動くか</b><br>自分が動く → <span class='k-mono'>AssumeRole</span>　／　サービスに動かさせる → 渡す人に <span class='k-mono' style='color:#1F6B41'>PassRole</span>", at=T("l04-08"), out=o1, border="#E8772E", fs=30)
    S.text(60, 620, "実際の会社だと", fs=30, color="#6B7A8C", at=o1)
    S.code(60, 680, 900, ['<span class="c"># dev の開発者用 許可セット</span>', '<span class="y">Action</span>:   iam:PassRole', '<span class="y">Resource</span>: arn:aws:iam::*:role/<span class="g">app-*</span>'], at=T("l04-10", 0.5), fs=26)
    S.note(1000, 680, 860, 180, "CI のロールにも、そのアプリの<br>実行ロールだけを渡せる PassRole", at=T("l04-11"), border="#2E8B57", fs=30)
    S.write()

def l05():
    S = Scene("l05", LESSON, "5. ほかに出てくる用語", "warn")
    rows = [("l05-02", "aws:MultiFactorAuthPresent", "MFA でサインインしたかを表す条件キー。Condition に書いて、MFA のときだけ許可"),
            ("l05-03", "sts:ExternalId（外部 ID）", "外部の会社にロールを引き受けてもらうとき、信頼ポリシーの Condition に書く文字列。値が一致したときだけ引き受けられる"),
            ("l05-05", "ABAC（属性ベースのアクセス制御）", "aws:PrincipalTag と aws:ResourceTag が一致したときだけ許可")]
    for i, (lid, k, v) in enumerate(rows):
        y = 180 + i * 210
        S.note(60, y, 1800, 190, f"<span class='k-mono' style='color:#B8520F;font-size:32px'>{k}</span><span style='font-weight:600'>{v}</span>", at=T(lid, 0.2), fs=28)
    S.chip(60, 830, "会社の例：チームごとにロールとリソースのタグをそろえ、ポリシーを1つに", "dark", at=T("l05-06"), fs=28)
    S.write()

def l06():
    S = Scene("l06", LESSON, "6. まとめ", "warn")
    S.text(80, 180, "事前学習のまとめ（3行）", fs=40, color="#232F3E", weight=800, at=T("l06-01"))
    items = [("l06-02", "ロールになるのは <span class='k-mono'>sts:AssumeRole</span>。誰がなれるかは、信頼ポリシーの Principal で決める"),
             ("l06-03", "サービスにロールを渡すのは <span class='k-mono' style='color:#1F6B41'>iam:PassRole</span>。渡す人のポリシーに必要"),
             ("l06-04", "サービスがロールを使うには、信頼ポリシーの Principal に<br>そのサービスが書かれている必要がある")]
    for i, (lid, tx) in enumerate(items):
        S.add(f'<div class="k-card" style="left:80px;top:{270 + i * 210}px;width:1760px;height:180px;display:flex;align-items:center;padding:0 40px 0 120px;font-size:34px;font-weight:800;line-height:1.4">{tx}</div>', T(lid, 0.2))
        S.vm(110, 330 + i * 210, at=T(lid, 0.5))
    S.write()

def brg():
    S = Scene("brg")
    S.text(0, 300, "この動画の5問", w=1920, fs=80, color="#232F3E", weight=900, align="center", at=0.2)
    tops = ["Principal", "PassRole", "MFA", "外部 ID", "ABAC"]
    for i, tp in enumerate(tops):
        x = 260 + i * 290
        S.chip(x + 60, 500, f"Q{i+1}", "warn" if i == 1 else "dark", at=0.5 + i * 0.12, fs=40)
        S.text(x - 20, 600, tp, w=280, fs=30, color="#3B4B5F", align="center", at=0.7 + i * 0.12)
    S.text(0, 720, "問題 → 5秒考える → 正解 → 陥りやすいポイント → 深掘り", w=1920, fs=32, color="#3B4B5F", align="center", at=1.2)
    S.write()

# ================================================================ 問題文（DB の原文）
QS = {q["q"].lower() + "a": q for q in json.load(open(P.parent / "voice/questions.json"))}
WORDS = P.parent / "voice/words"
def opt_cues(lines):
    """選択肢の読み上げ開始（シーン内の式）。1 行で A〜D を読む場合は語タイミングから"""
    if len(lines) == 4:
        return [T(l) for l in lines]
    w = json.load(open(WORDS / f"{lines[0]}.json"))["words"]
    st = {}
    for x in w:
        for k, kana in (("A", "エエワ"), ("B", "ビイワ"), ("C", "シイワ"), ("D", "ディイワ")):
            if x["text"].startswith(kana) and k not in st: st[k] = x["start"]
    return [T(lines[0], round(st[k], 2)) for k in "ABCD"]

def question(sid, qn, opt_lines, last, ask):
    q = QS[sid]
    opts = "".join(f'<div class="{sid}-qo" id="{sid}-o{k.lower()}"><span class="k">{k}</span>{esc(q["choices"][k])}</div>' for k in "ABCD")
    cues = ", ".join(opt_cues(opt_lines))
    first = opt_cues(opt_lines)[0]
    src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; }}
    #{sid}-label {{ position: absolute; left: 80px; top: 96px; height: 52px; padding: 0 22px; border-radius: 26px; background: #232F3E; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-src {{ position: absolute; left: 190px; top: 102px; font-size: 28px; font-weight: 600; color: #6B7A8C; }}
    #{sid}-ask {{ position: absolute; right: 80px; top: 96px; height: 52px; padding: 0 24px; border-radius: 26px; background: #B8520F; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-col {{ position: absolute; left: 80px; right: 80px; top: 164px; bottom: 136px; display: flex; flex-direction: column; gap: 18px; }}
    #{sid}-q {{ background: #fff; border: 2px solid #D0D5DD; border-radius: 18px; padding: 18px 28px; font-size: 30px; line-height: 1.5; font-weight: 500; flex: none; }}
    #{sid}-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 18px; min-height: 0; }}
    .{sid}-qo {{ background: #fff; border: 3px solid #D0D5DD; border-radius: 18px; padding: 14px 22px 14px 86px; position: relative; font-size: 28px; line-height: 1.42; font-weight: 500; overflow: hidden; display: flex; align-items: center; }}
    .{sid}-qo .k {{ position: absolute; left: 20px; top: 16px; width: 50px; height: 50px; border-radius: 12px; background: #232F3E; color: #fff; font-size: 30px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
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
    tl.fromTo("#{sid}-ask", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {first} - 0.8);
    const opts = ["#{sid}-oa", "#{sid}-ob", "#{sid}-oc", "#{sid}-od"];
    const cues = [{cues}];
    opts.forEach((sel, i) => {{
      tl.to(opts.filter((s) => s !== sel), {{ opacity: 0.4, duration: 0.2 }}, cues[i]);
      tl.to(sel, {{ opacity: 1, borderColor: "#232F3E", backgroundColor: "#FFF7F0", duration: 0.2 }}, cues[i]);
      if (i < 3) tl.to(sel, {{ borderColor: "#D0D5DD", backgroundColor: "#FFFFFF", duration: 0.2 }}, cues[i + 1]);
    }});
    tl.to(opts, {{ opacity: 1, borderColor: "#D0D5DD", backgroundColor: "#FFFFFF", duration: 0.25 }}, {{{{{last}}}}});
    tl.to({{}}, {{ duration: {{{{@dur}}}} }}, 0);
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''
    (P / f"scenes-src/{sid}.html").write_text(src)

def countdown(sid):
    s = (P / "scenes-src/_countdown.html").read_text().replace("q1t", sid)
    (P / f"scenes-src/{sid}.html").write_text(s)

# ================================================================ 正解シーン共通（左カラム）
def answer_left(S, letter, lines, wrong, first):
    S.card(80, 160, 520, 300, None, at=T(first), border="#2E8B57")
    S.chip(104, 180, f"正解 {letter}", "ok", at=T(first, 0.1), fs=34)
    S.add('<div class="k-t" style="left:104px;top:256px;width:480px;font-size:28px;font-weight:800;color:#1F4E8C;line-height:1.45">' + "<br>".join(lines) + "</div>", T(first, 0.4))
    for i, (L, tx) in enumerate(wrong):
        y = 490 + i * 150
        S.add(f'<div class="k-card" style="left:80px;top:{y}px;width:520px;height:130px;display:flex;align-items:center;padding:0 90px 0 100px;font-size:26px;font-weight:700;line-height:1.3">{tx}</div>', T(first, 0.5))
        S.add(f'<div class="k-box" style="left:100px;top:{y + 35}px;width:60px;height:60px;background:#232F3E;font-size:32px">{L}</div>', T(first, 0.5))
        S.xm(524, y + 37, at=T(first, 0.9 + i * 0.12))

def three_cards(S, specs, y=170, h=600):
    """specs: [(letter, title, [(lid, text)], border)]"""
    for k, (L, title, items, bd) in enumerate(specs):
        x = 60 + k * 610
        at = items[0][0]
        S.card(x, y, 580, h, None, at=at, border=bd)
        S.add(f'<div class="k-box" style="left:{x + 24}px;top:{y + 22}px;width:64px;height:64px;background:#232F3E;font-size:34px">{L}</div>', at)
        S.add(f'<div class="k-t" style="left:{x + 104}px;top:{y + 26}px;width:450px;font-size:30px;font-weight:800;color:#232F3E">{title}</div>', at)
        for j, (lid_at, tx) in enumerate(items):
            S.add(f'<div class="k-t" style="left:{x + 30}px;top:{y + 120 + j * 150}px;width:520px;font-size:27px;font-weight:600;line-height:1.45">{tx}</div>', lid_at)
        S.xm(x + 500, y + 24, at=items[-1][0])

# ================================================================ Q1
def q1b():
    S = Scene("q1b", "Q1", "正解と理由", "ok")
    answer_left(S, "C", ["Principal（誰が）", "リソース側のポリシーに", "必ず書く要素"], [("A", "Effect"), ("B", "Action"), ("D", "Resource")], "q1b-01")
    S.code(660, 200, 560, ['<span class="c"># アイデンティティベース</span>', '<span class="c"># （ユーザー・ロールに付ける）</span>', 'Effect', 'Action', 'Resource'], at=T("q1b-03"), fs=28)
    S.code(1260, 200, 600, ['<span class="c"># リソースベース</span>', '<span class="c"># （バケットなどに付ける）</span>', 'Effect', 'Action', 'Resource', '<span class="g">Principal  ← 誰が</span>'], at=T("q1b-02"), fs=28)
    S.chip(660, 560, "付けた相手が、そのまま「誰」になる", "dark", at=T("q1b-03", 1.5), fs=26)
    S.chip(660, 660, "Effect・Action・Resource はどちらにも出てくる", "ok", at=T("q1b-04"), fs=28)
    S.write()

def q1c():
    S = Scene("q1c", "Q1", "陥りやすいポイント", "warn")
    S.note(60, 180, 880, 420, "<span style='color:#A4501A'>B：Action を選んでしまう</span><br>「リソース側にだけある要素」と聞かれて、<br>操作を表す Action を選びがち", at=T("q1c-01"), border="#E8772E", fs=30)
    S.note(980, 180, 880, 200, "<b>Action</b> = 何をするか → <b>どちらにも書く</b>", at=T("q1c-03"), fs=30)
    S.xm(1780, 250, at=T("q1c-03", 1.0))
    S.note(980, 410, 880, 200, "<b>Principal</b> = 誰が → <b>リソース側だけ</b>", at=T("q1c-04"), border="#2E8B57", fs=30)
    S.vm(1780, 480, at=T("q1c-04", 0.6))
    S.note(60, 650, 1800, 160, "Resource も同じ：アイデンティティベースポリシーでも、対象のリソースを書く", at=T("q1c-05"), fs=30)
    S.write()

def q1d():
    S = Scene("q1d", "Q1", "深掘り：「誰が」を書く場所", "dark")
    a = T("q1d-01", 0.3)
    S.vpc(60, 190, 1000, 700, at=a)
    S.subnet(90, 250, 560, 600, at=a)
    S.node(150, 380, 300, 130, "EC2", "AppRole", "c-ec2", at=a)
    S.eni(408, 421, at=a)
    S.rt(130, 620, 470, ["10.0.0.0/16 → local", "S3 のプレフィックス → vpce"], at=a, hl_rows=[1])
    S.gwep(720, 380, 300, 130, "S3 ゲートウェイ型", at=a)
    S.node(1140, 380, 260, 130, "S3 バケット", None, "c-s3", at=a)
    S.arrow([(496, 445), (710, 445)], "g", at=T("q1d-01", 1.0))
    S.arrow([(1030, 445), (1130, 445)], "g", at=T("q1d-01", 1.4))
    S.code(1120, 560, 740, ['<span class="c"># AppRole のポリシー</span>', '<span class="c"># Principal なし（付けた相手＝誰）</span>', 'Action: s3:GetObject'], at=T("q1d-02"), out=T("q1d-06"), fs=26)
    S.code(1440, 190, 420, ['<span class="c"># バケットポリシー</span>', '<span class="g">Principal: AppRole</span>', 'Action: s3:GetObject'], at=T("q1d-03"), fs=24)
    S.chip(1120, 780, "信頼ポリシーもリソースベース（ロールに付く）", "warn", at=T("q1d-04"), fs=26)
    S.chip(1120, 850, "→ 2問目で大事になる", "dark", at=T("q1d-05"), fs=26)
    S.note(1120, 560, 740, 190, "会社の例：ログ集約バケットのポリシーで<br>Principal に CloudTrail のサービスや<br>各アカウントのロールを書く", at=T("q1d-06"), fs=26, border="#2F6FB5")
    S.write()

# ================================================================ Q2
def q2b():
    S = Scene("q2b", "Q2", "正解と理由", "ok")
    answer_left(S, "B", ["開発者のポリシーに", "iam:PassRole", "Resource = AppRole の ARN"], [("A", "信頼ポリシーに開発者"), ("C", "sts:AssumeRole"), ("D", "CreateRole など")], "q2b-01")
    a = T("q2b-02")
    S.person(650, 220, "開発者", at=a, w=200, h=100)
    S.vpc(980, 190, 860, 560, at=a)
    S.subnet(1010, 240, 800, 480, at=a)
    S.node(1180, 400, 340, 140, "EC2", "インスタンスプロファイル", "c-ec2", at=a)
    S.eni(1478, 446, at=a)
    S.chip(1200, 570, "AppRole", "warn", at=a)
    S.arrow([(860, 270), (930, 270), (930, 470), (1170, 470)], "g", at=T("q2b-02", 1.0), d=0.7)
    S.chip(650, 360, "ec2:RunInstances", "dark", at=T("q2b-03"), fs=24)
    S.chip(650, 430, "＋ iam:PassRole", "ok", at=T("q2b-03", 2.0), fs=26)
    S.code(650, 770, 1190, ['<span class="c"># AppRole の信頼ポリシー</span>   <span class="y">Principal</span>: ec2.amazonaws.com'], at=T("q2b-03", 3.5), fs=26)
    S.chip(1010, 660, "PassRole がないと、強いロールを勝手に付けられる", "ng", at=T("q2b-04"), fs=24)
    S.write()

def q2c():
    S = Scene("q2c", "Q2", "陥りやすいポイント", "warn")
    three_cards(S, [
        ("C", "sts:AssumeRole", [(T("q2c-02"), "開発者が<b>自分で</b> AppRole になる権限"), (T("q2c-03"), "ロールを使うのは EC2。開発者は渡すだけ"), (T("q2c-04"), "同じロールの権限なので選びがち")], "#C0392B"),
        ("A", "信頼ポリシーに開発者", [(T("q2c-05"), "信頼ポリシーに書くのは<br>ロールを<b>引き受ける</b>相手"), (T("q2c-05", 4.0), "EC2 用なら<br><span class='k-mono'>ec2.amazonaws.com</span>")], "#C0392B"),
        ("D", "CreateRole など", [(T("q2c-06"), "ロールを作る・ポリシーを付ける権限"), (T("q2c-06", 3.0), "ロールはもうある")], "#C0392B"),
    ], h=560)
    S.add('<div class="k-principle" style="top:770px;background:#FDEBDC;color:#A4501A;border:3px solid #E8772E">根っこの思い込み：「EC2 には最初から IAM ロールが付いている」</div>', T("q2c-07", 0.5))
    S.write()

def q2d1():
    S = Scene("q2d1", "Q2 深掘り①", "EC2 に最初からロールは付いていない", "dark")
    S.chip(80, 170, "疑問：EC2 には最初から IAM ロールが紐づいている？", "warn", at=T("q2d1-02"), fs=28)
    S.chip(1000, 170, "いいえ", "ng", at=T("q2d1-03"), fs=30)
    S.chip(80, 250, "① 起動前：ロールなし", "dark", at=T("q2d1-03", 1.5), fs=26)
    S.chip(500, 250, "② 起動する人が AppRole を指定 ＝ PassRole", "ok", at=T("q2d1-04"), fs=26)
    S.chip(1200, 250, "③ 起動後：EC2 が AppRole を使う", "dark", at=T("q2d1-06"), fs=26)
    a = T("q2d1-03", 0.5)
    S.person(80, 560, "開発者", at=a, w=200, h=100)
    S.vpc(400, 340, 900, 560, at=a)
    S.subnet(430, 390, 840, 480, at=a)
    S.node(600, 550, 320, 140, "EC2", "最初はロールなし", "c-ec2", at=a)
    S.eni(878, 596, at=a)
    S.node(1380, 550, 460, 140, "インスタンスプロファイル", "AppRole", "c-ghost", at=T("q2d1-04"))
    S.arrow([(1370, 620), (1060, 620), (1060, 650), (970, 650)], "o", at=T("q2d1-05"), d=0.6)
    S.chip(620, 720, "AppRole が付く", "warn", at=T("q2d1-05", 0.6))
    S.arrow([(290, 610), (590, 610)], "k", at=T("q2d1-06", 0.8))
    S.text(300, 545, mono("RunInstances"), fs=24, color="#232F3E", weight=800, at=T("q2d1-06", 0.8))
    S.write()

def q2d2():
    S = Scene("q2d2", "Q2 深掘り②", "渡したロールは使い続ける・EC2 だけではない", "dark")
    a = T("q2d2-01", 0.3)
    S.vpc(60, 180, 1000, 560, at=a)
    S.subnet(90, 230, 940, 480, at=a)
    S.add('<div class="v-ec2f" style="left:130px;top:290px;width:540px;height:370px"><span>EC2</span></div>', a)
    S.node(180, 350, 240, 100, "アプリ", None, "c-op", at=a)
    S.node(180, 520, 240, 110, "IMDS", "169.254.169.254", "c-ct", at=T("q2d2-03"))
    S.eni(628, 451, at=a)
    S.node(760, 300, 250, 140, "インスタンス<br>プロファイル", "AppRole", "c-ghost", at=a)
    S.chip(720, 470, "起動後も付いたまま", "ok", at=T("q2d2-02"), fs=24)
    S.arrow([(300, 515), (300, 460)], "g", at=T("q2d2-03", 3.0))
    S.chip(440, 380, "一時的な認証情報", "ok", at=T("q2d2-03", 3.0), fs=22)
    S.chip(60, 760, "認証情報は自動で更新され続ける", "dark", at=T("q2d2-03", 6.0), fs=26)
    S.chip(60, 840, "付け替える人にも PassRole", "warn", at=T("q2d2-04"), fs=26)
    S.note(1100, 180, 760, 560, "<span style='color:#6B7A8C'>リソースがあとで自分でロールを使うサービス</span>"
           "・Lambda の実行ロール<br>・ECS のタスクロール／タスク実行ロール<br>・Step Functions<br>・EventBridge Pipes／ルールのターゲット<br>・CodeBuild、Glue など", at=T("q2d2-06"), fs=28)
    S.chip(1100, 760, "作る API に role の ARN → PassRole を確認", "ok", at=T("q2d2-09"), fs=24)
    S.chip(1100, 840, "不要：サービスリンクロール（ふつう）／リソースベースポリシー", "dark", at=T("q2d2-10"), fs=22)
    S.write()

def q2d3():
    S = Scene("q2d3", "Q2 深掘り③", "Terraform の apply で使われる PassRole", "dark")
    a = T("q2d3-02")
    S.node(60, 280, 300, 150, "terraform apply", "開発者／CI のロール", "c-op", at=T("q2d3-01"))
    S.node(440, 280, 340, 150, "Lambda 関数の作成", "role = ロールの ARN", "c-ct", at=a)
    S.node(860, 280, 280, 150, "iam:PassRole<br>の確認", None, "c-ghost", at=T("q2d3-02", 3.0))
    S.arrow([(370, 355), (430, 355)], "k", at=a)
    S.arrow([(790, 355), (850, 355)], "k", at=T("q2d3-02", 3.0))
    S.vpc(1220, 180, 640, 400, at=T("q2d3-02", 4.0))
    S.subnet(1248, 230, 584, 320, at=T("q2d3-02", 4.0))
    S.node(1340, 320, 300, 130, "Lambda", "VPC 接続", "c-ec2", at=T("q2d3-02", 4.0))
    S.eni(1598, 361, at=T("q2d3-02", 4.0))
    S.arrow([(1150, 355), (1330, 385)], "g", at=T("q2d3-02", 4.5))
    S.chip(1380, 480, "作成後もロールを使い続ける", "ok", at=T("q2d3-02", 5.0), fs=22)
    S.chip(860, 460, "なければ AccessDenied", "ng", at=T("q2d3-03"), fs=26)
    o = T("q2d3-07")
    S.note(60, 620, 880, 150, "① 許可セットが <b>AdministratorAccess</b><br>（iam:* を含む）→ PassRole も入っていた", at=T("q2d3-05"), out=o, fs=26)
    S.note(980, 620, 880, 150, "② CI のデプロイ用ロールに<br>誰かが PassRole を付けていた", at=T("q2d3-05", 7.0), out=o, fs=26)
    S.note(60, 800, 1800, 110, "<span style='color:#A93226'>PowerUserAccess は IAM がほぼ無い → Lambda 作成で PassRole が無く失敗</span>", at=T("q2d3-06"), out=o, border="#C0392B", fs=28)
    S.code(60, 640, 1800, ['<span class="y">Resource</span>:  渡してよいロールの ARN', '<span class="y">Condition</span>: StringEquals  <span class="g">iam:PassedToService</span> = lambda.amazonaws.com など'], at=T("q2d3-07", 0.3), fs=28)
    S.write()

def q2d4():
    S = Scene("q2d4", "Q2 深掘り④", "PassRole は渡す人のポリシーに書く", "dark")
    S.chip(1220, 170, "サービスごとの設定ではない", "ng", at=T("q2d4-02"), fs=28)
    S.code(60, 200, 1120, [
        '<span class="c">// 開発者ロールのポリシー</span>',
        '{',
        '  "Effect": "Allow",',
        '  "Action": <span class="g">"iam:PassRole"</span>,',
        '  "Resource": <span class="y">"arn:aws:iam::&lt;アカウントID&gt;:role/app-*"</span>,',
        '  "Condition": { "StringEquals": {',
        '    <span class="y">"iam:PassedToService"</span>: [',
        '      "lambda.amazonaws.com", "ec2.amazonaws.com" ] } }',
        '}'], at=T("q2d4-02", 1.0), fs=24)
    S.note(1220, 250, 640, 150, "誰が渡せるか<br>→ このポリシーを付けた開発者ロール", at=T("q2d4-04"), border="#2E8B57", fs=26)
    S.note(1220, 420, 640, 150, "どのロールを渡せるか<br>→ <span class='k-mono'>Resource</span>（ワイルドカード可）", at=T("q2d4-05"), border="#2E8B57", fs=26)
    S.note(1220, 590, 640, 150, "どのサービスに渡せるか<br>→ <span class='k-mono'>iam:PassedToService</span>（省略可）", at=T("q2d4-05", 7.0), border="#2E8B57", fs=26)
    S.note(60, 770, 1800, 130, "会社の例：AdminRole は <span class='k-mono'>role/app-*</span> に合わない → 開発者は渡せない", at=T("q2d4-06"), border="#E8772E", fs=30)
    S.xm(1780, 805, at=T("q2d4-06", 6.0))
    S.write()

def q2d5():
    S = Scene("q2d5", "Q2 深掘り⑤", "信頼ポリシーに開発者は不要", "dark")
    o1 = T("q2d5-10")
    a = T("q2d5-01", 0.5)
    S.note(60, 180, 540, 400, "<span style='color:#6B7A8C'>① 渡す側</span>開発者ロールのポリシー<br><span class='k-mono' style='color:#1F6B41'>iam:PassRole</span>", at=T("q2d5-02"), out=o1, border="#2E8B57", fs=30)
    S.note(1320, 180, 540, 400, "<span style='color:#6B7A8C'>② 渡される側</span>AppRole の信頼ポリシー<br>Principal:<br><span class='k-mono' style='font-size:26px'>ec2.amazonaws.com</span><b style='color:#1F6B41'>（Service だけ）</b>", at=T("q2d5-02", 2.5), out=o1, border="#2E8B57", fs=28)
    S.vpc(650, 180, 620, 400, at=a, out=o1)
    S.subnet(675, 230, 570, 320, at=a, out=o1)
    S.node(790, 320, 300, 130, "EC2", "AppRole", "c-ec2", at=a, out=o1)
    S.eni(1048, 361, at=a, out=o1)
    S.arrow([(610, 385), (780, 385)], "g", at=T("q2d5-03"), out=o1)
    S.arrow([(1310, 300), (1160, 300), (1160, 320)], "g", at=T("q2d5-03", 0.3), out=o1)
    S.chip(800, 470, "起動に成功", "ok", at=T("q2d5-03", 1.0), out=o1)
    S.note(60, 620, 1800, 110, "疑問：信頼ポリシーに開発者のロールを書く許可は要らない？　Service だけでよい？", at=T("q2d5-05"), out=o1, border="#E8772E", fs=30)
    S.chip(60, 770, "Service だけでよい", "ok", at=T("q2d5-06"), out=o1, fs=40)
    S.note(560, 750, 1300, 160, "信頼ポリシー ＝ 誰がロールそのものとして動けるか → EC2 だけ<br>開発者は渡すだけ（ロールにはならない）", at=T("q2d5-07"), out=o1, fs=28)
    # 図2（別の1図）: 失敗例
    o2 = T("q2d5-14")
    b = T("q2d5-10", 0.4)
    S.chip(60, 170, "もし開発者を信頼ポリシーに入れると…", "ng", at=b, out=o2, fs=30)
    S.person(80, 330, "開発者", at=b, out=o2, w=200, h=100)
    S.node(560, 300, 380, 160, "AppRole", "開発者がロールそのものに", "c-ghost", at=T("q2d5-11"), out=o2)
    S.arrow([(290, 380), (550, 380)], "r", at=T("q2d5-11", 0.3), out=o2)
    S.text(300, 320, mono("sts:AssumeRole"), fs=24, color="#A93226", weight=800, at=T("q2d5-11", 0.3), out=o2)
    S.code(1020, 260, 840, ['<span class="c"># 信頼ポリシー（悪い例）</span>', '<span class="y">Principal</span>:', '  ec2.amazonaws.com', '  <span style="color:#FF9C8F">開発者のロール  ← 選択肢 A</span>'], at=b, out=o2, fs=26)
    S.vpc(560, 520, 620, 330, at=T("q2d5-11", 4.0), out=o2)
    S.subnet(585, 570, 570, 250, at=T("q2d5-11", 4.0), out=o2)
    S.node(700, 630, 300, 120, "EC2", "使わせるはずだった権限", "c-ec2", at=T("q2d5-11", 4.0), out=o2, fs=26)
    S.eni(958, 666, at=T("q2d5-11", 4.0), out=o2)
    S.chip(60, 870, "選択肢 A：不正解・セキュリティ上も良くない", "ng", at=T("q2d5-12"), out=o2, fs=28)
    S.note(1220, 520, 640, 300, "開発者を入れるのは<br>切り替え用・調査用のロールなど、<br>本人がロールになって操作するときだけ<br>（開発者に sts:AssumeRole も必要）", at=T("q2d5-13"), out=o2, border="#E8772E", fs=26)
    # 着地
    S.add('<div class="k-principle" style="top:300px;height:140px;font-size:50px">信頼ポリシー ＝ 誰がそのロールに<span class="o">なれるか</span></div>', T("q2d5-14", 1.0))
    S.add('<div class="k-principle" style="top:500px;height:140px;font-size:50px;background:#1F6B41">PassRole ＝ 誰がそのロールを<span class="o">渡せるか</span></div>', T("q2d5-14", 4.5))
    S.text(0, 720, "決めていることが違う", w=1920, fs=40, color="#232F3E", weight=800, align="center", at=T("q2d5-14", 7.5))
    S.write()

# ================================================================ Q3
def q3b():
    S = Scene("q3b", "Q3", "正解と理由", "ok")
    answer_left(S, "D", ["aws:MultiFactor-", "AuthPresent", "＝ MFA のセッションか"], [("A", "aws:SourceIp"), ("B", "aws:RequestedRegion"), ("C", "aws:PrincipalOrgID")], "q3b-01")
    S.code(660, 200, 1200, ['<span class="y">Effect</span>:   Allow', '<span class="y">Action</span>:   ec2:TerminateInstances', '<span class="y">Condition</span>:', '  Bool:', '    <span class="g">aws:MultiFactorAuthPresent: "true"</span>'], at=T("q3b-03"), fs=30)
    S.chip(660, 560, "MFA でサインインしたセッションか、を表す", "dark", at=T("q3b-02", 2.0), fs=28)
    S.chip(660, 660, "MFA なし → EC2 を削除できない", "ok", at=T("q3b-04"), fs=30)
    S.write()

def q3c():
    S = Scene("q3c", "Q3", "陥りやすいポイント", "warn")
    rows = [("A", "aws:SourceIp", "送信元の IP アドレス（どこから）", "q3c-02"),
            ("B", "aws:RequestedRegion", "リクエスト先のリージョン（どこへ）", "q3c-03"),
            ("C", "aws:PrincipalOrgID", "呼び出した人の組織（どの組織か）", "q3c-04"),
            ("D", "aws:MultiFactorAuthPresent", "どうサインインしたか（MFA）", "q3c-05")]
    for i, (L, k, v, lid) in enumerate(rows):
        y = 180 + i * 165
        bd = "#2E8B57" if L == "D" else None
        S.note(60, y, 1800, 140, f"<span><span class='k-mono' style='color:#B8520F'>{k}</span>　→　{v}</span>", at=T(lid), border=bd, fs=30)
        S.add(f'<div class="k-box" style="left:1700px;top:{y + 40}px;width:60px;height:60px;background:#232F3E;font-size:32px">{L}</div>', T(lid))
        if L == "D": S.vm(1780, y + 42, at=T(lid, 2.0))
        else: S.xm(1780, y + 42, at=T(lid, 1.5))
    S.write()

def q3d():
    S = Scene("q3d", "Q3 深掘り", "MFA 条件の2つの型と注意点", "dark")
    S.code(60, 180, 880, ['<span class="c"># ① Allow の型</span>', '<span class="y">Effect</span>: Allow', 'Action: ec2:TerminateInstances', 'Condition: Bool:', '  <span class="g">aws:MultiFactorAuthPresent = true</span>'], at=T("q3d-02"), fs=24)
    S.code(980, 180, 880, ['<span class="c"># ② Deny の型</span>', '<span class="y">Effect</span>: Deny', 'Action: ec2:TerminateInstances', 'Condition: <span class="g">BoolIfExists</span>:', '  aws:MultiFactorAuthPresent = false'], at=T("q3d-03"), fs=24)
    S.chip(980, 450, "キーが無いときも拒否できる", "ok", at=T("q3d-06"), fs=26)
    S.note(60, 520, 880, 110, "長期のアクセスキー → このキーが入らない", at=T("q3d-04"), border="#E8772E", fs=28)
    S.chip(60, 650, "単純な Bool ではキーが無いリクエストを拒否できない", "ng", at=T("q3d-05"), fs=24)
    S.note(60, 710, 880, 110, "Okta などのフェデレーションでも入らない<br>→ IdP 側で MFA を必須にして確認", at=T("q3d-07"), border="#E8772E", fs=26)
    S.chip(60, 850, "ルートユーザーの MFA とは別の話", "dark", at=T("q3d-08"), fs=26)
    b = T("q3d-09")
    S.vpc(980, 520, 640, 380, at=b)
    S.subnet(1005, 570, 590, 300, at=b)
    S.node(1080, 660, 260, 120, "本番 EC2", None, "c-ec2", at=b)
    S.eni(1298, 696, at=b)
    S.person(1660, 670, "運用者", at=b, w=180, h=96)
    S.arrow([(1650, 720), (1390, 720)], "r", at=T("q3d-09", 0.8))
    S.chip(1400, 610, "削除は MFA 条件付き", "warn", at=T("q3d-09", 1.2), fs=22)
    S.write()

# ================================================================ Q4
def q4b():
    S = Scene("q4b", "Q4", "正解と理由", "ok")
    answer_left(S, "A", ["信頼ポリシーで事業者を許可", "Condition に sts:ExternalId", "事業者が発行した値を必須に"], [("B", "専用ユーザー＋アクセスキー"), ("C", "Principal \"*\" ＋ IP"), ("D", "権限境界")], "q4b-01")
    S.code(660, 200, 1200, ['<span class="c"># 自社ロールの信頼ポリシー</span>', '<span class="y">Principal</span>: { AWS: 事業者のアカウント }', '<span class="y">Condition</span>:', '  StringEquals:', '    <span class="g">sts:ExternalId: 顧客ごとの値</span>'], at=T("q4b-03"), fs=30)
    S.chip(660, 580, "外部 ID ＝ 事業者が顧客ごとに発行する値", "dark", at=T("q4b-02"), fs=28)
    S.chip(660, 680, "別の顧客が ARN を入力しても、値が合わず拒否", "ok", at=T("q4b-04"), fs=28)
    S.write()

def q4c():
    S = Scene("q4c", "Q4", "陥りやすいポイント", "warn")
    three_cards(S, [
        ("D", "権限境界", [(T("q4c-02"), "できることの<b>上限</b>を決める"), (T("q4c-03"), "「誰の依頼か」は確認できない<br>→ 別の顧客でも読める")], "#C0392B"),
        ("B", "アクセスキー", [(T("q4c-04"), "長期の認証情報。漏れたときの影響が大きい"), (T("q4c-04", 5.0), "ローテーションの手間。<br>顧客の取り違えも防げない")], "#C0392B"),
        ("C", "Principal \"*\" ＋ IP", [(T("q4c-05"), "誰でも引き受けられる設定"), (T("q4c-05", 4.0), "事業者の同じ IP から来る<br>別の顧客の依頼は区別できない")], "#C0392B"),
    ], h=640)
    S.write()

def ext_scene(sid, title, src, steps, label):
    """図bot の図を全面に。steps: [(at, rect, chip or None)]。rect は 1600x1225 の座標"""
    S = Scene(sid, "Q4 深掘り", title, "dark")
    full = [0, 0, 1600, 1225]
    moves = [(at, r, 0.8) for (at, r, _) in steps]
    S.panel(40, 160, 1840, 790, src, 1600, 1225, full, label, at=0.2, moves=moves)
    S.write()

def q4d1():
    F = [0, 0, 1600, 1225]
    ext_scene("q4d1", "外部 ID なし（混乱した代理問題）", "assets/diagrams/externalid-without.png", [
        (T("q4d1-03"), [0, 140, 800, 620], None),
        (T("q4d1-04"), [0, 740, 800, 485], None),
        (T("q4d1-05"), [250, 200, 1350, 500], None),
        (T("q4d1-07"), [100, 500, 1100, 500], None),
        (T("q4d1-08"), F, None),
        (T("q4d1-09"), [450, 860, 1150, 365], None),
        (TE("q4d1-09", 0.3), F, None)], "図：外部IDなし")

def q4d2():
    F = [0, 0, 1600, 1225]
    ext_scene("q4d2", "外部 ID あり", "assets/diagrams/externalid-with.png", [
        (T("q4d2-02"), [800, 220, 800, 520], None),
        (T("q4d2-03"), [0, 250, 1600, 520], None),
        (T("q4d2-04"), F, None),
        (T("q4d2-05"), [450, 880, 1150, 345], None),
        (T("q4d2-06"), [0, 740, 800, 485], None),
        (T("q4d2-07"), F, None)], "図：外部IDあり")

# ================================================================ Q5
def q5b():
    S = Scene("q5b", "Q5", "正解と理由", "ok")
    answer_left(S, "B", ["aws:PrincipalTag/project", "＝ ec2:ResourceTag/project", "のときだけ許可"], [("A", "ARN を列挙"), ("C", "アカウント分割＋SCP"), ("D", "FullAccess＋監視")], "q5b-01")
    a = T("q5b-02")
    S.person(650, 380, "開発者", at=a, w=220, h=110)
    S.chip(650, 510, "project=a", "warn", at=a, fs=24)
    S.vpc(980, 180, 860, 580, at=a)
    S.subnet(1010, 230, 800, 500, at=a)
    S.node(1140, 290, 300, 130, "EC2", "project=a", "c-ec2", at=a)
    S.eni(1398, 331, at=a)
    S.node(1140, 520, 300, 130, "EC2", "project=b", "c-ec2", at=a)
    S.eni(1398, 561, at=a)
    S.arrow([(880, 420), (1000, 355), (1130, 355)], "g", at=T("q5b-02", 2.0))
    S.vm(1480, 327, at=T("q5b-02", 2.6))
    S.arrow([(880, 450), (1000, 585), (1130, 585)], "r", dash=True, at=T("q5b-02", 3.2))
    S.xm(1480, 557, at=T("q5b-02", 3.6))
    S.chip(650, 800, "ポリシーは1つ。プロジェクトが増えてもタグをそろえるだけ", "ok", at=T("q5b-03"), fs=28)
    S.write()

def q5c():
    S = Scene("q5c", "Q5", "陥りやすいポイント", "warn")
    three_cards(S, [
        ("A", "ARN を列挙", [(T("q5c-02"), "プロジェクトが増えるたびに<br>ポリシーを書き換える")], "#C0392B"),
        ("C", "アカウント分割＋SCP", [(T("q5c-03"), "大がかり。<br>この要件の最短ではない")], "#C0392B"),
        ("D", "FullAccess＋監視", [(T("q5c-04"), "監視は事後の確認。<br>許可を絞ることにならない")], "#C0392B"),
    ], h=480)
    S.write()

def q5d():
    S = Scene("q5d", "Q5 深掘り", "ABAC のしくみ・タグの出どころ・注意点", "dark")
    S.chip(1220, 180, "ABAC ＝ タグ（属性）で権限を決める", "dark", at=T("q5d-01"), fs=26)
    S.chip(1220, 250, "ロール・ポリシーを増やさなくて済む", "ok", at=T("q5d-02"), fs=26)
    S.code(60, 180, 1120, ['<span class="y">Condition</span>:', '  StringEquals:', '    ec2:ResourceTag/project: <span class="g">${aws:PrincipalTag/project}</span>'], at=T("q5d-03"), fs=26)
    a = T("q5d-04")
    S.node(60, 400, 460, 120, "ロール／ユーザーのタグ", "project=a", "c-ghost", at=a)
    S.node(60, 560, 460, 120, "サインイン時のセッションタグ", "Okta グループ → 許可セット", "c-ghost", at=T("q5d-04", 3.0))
    S.person(600, 480, "開発者", at=a, w=220, h=110)
    S.arrow([(530, 460), (590, 510)], "k", at=a)
    S.arrow([(530, 620), (590, 560)], "k", at=T("q5d-04", 3.0))
    S.vpc(900, 370, 960, 450, at=a)
    S.subnet(925, 420, 910, 370, at=a)
    S.node(1000, 460, 300, 120, "EC2", "project=a", "c-ec2", at=a)
    S.eni(1258, 496, at=a)
    S.node(1000, 640, 300, 120, "EC2", "project=b", "c-ec2", at=a)
    S.eni(1258, 676, at=a)
    S.arrow([(830, 530), (990, 520)], "g", at=T("q5d-04", 1.0))
    S.chip(1380, 470, "会社の例：チームが増えても", "warn", at=T("q5d-05"), fs=22)
    S.chip(1380, 530, "タグを足すだけ", "warn", at=T("q5d-05", 1.0), fs=22)
    S.chip(60, 840, "① 新規作成（RunInstances）→ aws:RequestTag も確認", "ng", at=T("q5d-06"), fs=24)
    S.chip(980, 840, "② タグを付ける権限（ec2:CreateTags）も絞る", "ng", at=T("q5d-07"), fs=24)
    S.write()

# ================================================================ まとめ・クレジット
def sum_():
    S = Scene("sum", "まとめ", None, "warn")
    items = [("sum-02", "ロールになる → <span class='k-mono'>sts:AssumeRole</span>（誰がなれるかは信頼ポリシー）"),
             ("sum-03", "サービスに渡す → <span class='k-mono' style='color:#1F6B41'>iam:PassRole</span>（渡す人のポリシーに書く）"),
             ("sum-04", "信頼ポリシーにはサービスだけ（開発者を入れるとロールそのものになれる）")]
    for i, (lid, tx) in enumerate(items):
        S.note(80, 170 + i * 110, 1760, 96, tx, at=T(lid), fs=30)
    S.add('<div class="k-principle" style="top:510px;font-size:40px">信頼ポリシー ＝ 誰が<span class="o">なれるか</span>　／　PassRole ＝ 誰が<span class="o">渡せるか</span></div>', T("sum-05"))
    qs = [("sum-06", "Q1 Principal はリソース側のポリシーに書く"), ("sum-07", "Q3 MFA は条件キーで見る"),
          ("sum-08", "Q4 外部 ID で誰の依頼かを見分ける"), ("sum-09", "Q5 ABAC はタグの一致で許可する")]
    for i, (lid, tx) in enumerate(qs):
        S.chip(80 + (i % 2) * 900, 660 + (i // 2) * 90, tx, "dark", at=T(lid), fs=28)
    S.write()

def crd():
    pl = json.loads((P.parent / "bgm_playlist.json").read_text())
    names = []
    seen = set()
    for it in pl.get("items", pl.get("playlist", [])):
        key = it.get("id") or it.get("title")
        if key in seen: continue
        seen.add(key); names.append(re.sub(r"^BGM：", "", it["credit"]).split("（OpenTracks）")[0])
    names.append("Regu『START!!』")
    lis = "".join(f"<div>{esc(n)}</div>" for n in names)
    src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; background: #FFFFFF; }}
    #crd-w {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 26px; }}
    #crd-v {{ font-size: 60px; font-weight: 800; }}
    #crd-h {{ font-size: 34px; font-weight: 800; color: #6B7A8C; margin-top: 20px; }}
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
    ttl(); l01(); l02(); l03(); l04(); l05(); l06(); brg()
    question("q1a", 1, ["q1a-03"], "q1a-04", "どれか")
    question("q2a", 2, ["q2a-05", "q2a-06", "q2a-07", "q2a-08"], "q2a-09", "追加で必要な権限は")
    question("q3a", 3, ["q3a-04"], "q3a-05", "最も適切な条件キーは")
    question("q4a", 4, ["q4a-06", "q4a-07", "q4a-08", "q4a-09"], "q4a-10", "最も適切なのは")
    question("q5a", 5, ["q5a-04", "q5a-05", "q5a-06", "q5a-07"], "q5a-08", "最も適切なのは")
    for t in ["q1t", "q2t", "q3t", "q4t", "q5t"]: countdown(t)
    q1b(); q1c(); q1d(); q2b(); q2c(); q2d1(); q2d2(); q2d3(); q2d4(); q2d5()
    q3b(); q3c(); q3d(); q4b(); q4c(); q4d1(); q4d2(); q5b(); q5c(); q5d(); sum_()
    if (P.parent / "bgm_playlist.json").exists(): crd()
    # セット番号が出ていないことを確認
    import glob
    for f in glob.glob(str(P / "scenes-src/*.html")):
        t = open(f).read()
        assert not re.search(r"セット\s*[0-9０-９]|[Ss]et\s*[0-9]", t), f
    print("ok")
