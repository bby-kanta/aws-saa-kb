# -*- coding: utf-8 -*-
"""台本 v5 の新規シーンを scenes-src/ に書き出す（python3 tools/scenes_v2.py）。"""
import json, html, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scenekit import Scene as _Scene, T, TE, P

class Scene(_Scene):
    """ENI が箱の端に重なるとき、箱の文字を反対側へ寄せて ENI に隠れないようにする"""
    def box(self, x, y, w, h, text, cls="c-ec2", small=None, at=None, how="fi", out=None, fs=None):
        eid = super().box(x, y, w, h, text, cls, small, at, how, out, fs)
        self.__dict__.setdefault("_boxes", []).append((eid, x, y, w, h))
        return eid
    def eni(self, x, y, at=None, out=None, label="ENI", cls=""):
        cx, cy = x + 42, y + 24
        for (eid, bx, by, bw, bh) in self.__dict__.get("_boxes", []):
            if not (by - 30 <= cy <= by + bh + 30): continue
            side = None
            if abs(cx - (bx + bw)) <= 46 and by <= cy <= by + bh: side = "right"
            elif abs(cx - bx) <= 46 and by <= cy <= by + bh: side = "left"
            if side and bw >= 150:
                for i, h in enumerate(self.els):
                    if f'id="{eid}"' in h and "_eni" not in h:
                        pad = 46
                        h = h.replace(f"width:{bw}px;", f"width:{bw}px;padding-{side}:{10 + pad}px;", 1)
                        self.els[i] = h.replace('class="k-box', 'data-x="_eni" class="k-box', 1)
                break
        return super().eni(x, y, at, out, label, cls)

IC = ("assets/diagrams/iam-identity-center-access-portal.png", 4724, 1985)
POL = ("assets/diagrams/iam-policy-evaluation-scp-identity-resource.png", 4673, 1965)
S3GW = ("assets/diagrams/s3-gateway-endpoint-l3-l4-vs-policy.png", 4285, 2563)

def ec2f(S, x, y, w, h, label="EC2", at=None, out=None):
    return S.add(f'<div class="v-ec2f" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span>{label}</span></div>', at, out=out)

LESSON = ("事前学習", "warn")

# ================================================================ タイトル
def ttl():
    src = '''<template>
  <style>
    #root { position: absolute; inset: 0; background: #F5F7FA; font-family: "Noto Sans JP", sans-serif; }
    #ttl-wrap { position: absolute; left: 120px; right: 120px; top: 300px; text-align: center; }
    #ttl-main { font-size: 100px; font-weight: 800; color: #232F3E; line-height: 1.25; letter-spacing: 0.01em; }
    #ttl-main .accent { color: #E8772E; }
    #ttl-rule { width: 0px; height: 6px; background: #E8772E; margin: 48px auto 44px; border-radius: 3px; }
    #ttl-sub { font-size: 48px; font-weight: 700; color: #3B4B5F; line-height: 1.4; }
    #ttl-tag { position: absolute; left: 0; right: 0; top: 200px; text-align: center; font-size: 30px; font-weight: 700; color: #6B7A8C; letter-spacing: 0.2em; }
    #ttl-set { position: absolute; left: 0; right: 0; top: 800px; text-align: center; font-size: 30px; font-weight: 700; color: #6B7A8C; }
  </style>
  <div id="root" data-composition-id="ttl" data-width="1920" data-height="1080">
    <div id="ttl-tag">AWS 解説 第1弾</div>
    <div id="ttl-wrap">
      <div id="ttl-main"><span class="accent">踏み台なし</span>で、EC2に入る</div>
      <div id="ttl-rule"></div>
      <div id="ttl-sub">セット27：Session Managerのつなぎ方・コマンド記録・権限</div>
    </div>
    <div id="ttl-set">事前学習 → 5問（Q1〜Q5）→ まとめ</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#ttl-tag", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0.1);
    tl.fromTo("#ttl-rule", { width: 0 }, { width: 560, duration: 0.6, ease: "power2.out" }, 0.6);
    tl.fromTo("#ttl-set", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 1.4);
    tl.to({}, { duration: {{@dur}} }, 0);
    window.__timelines["ttl"] = tl;
  </script>
</template>
'''
    (P / "scenes-src/ttl.html").write_text(src)

# ================================================================ 事前学習
def l01():
    S = Scene("l01", *LESSON[:1], title="1. 踏み台構成の課題", chip_cls=LESSON[1])
    S.text(560, 106, "5分レッスン：踏み台なしでインスタンスに入る", fs=28, color="#6B7A8C", at=T("l01-01", 0.4), out=T("l01-02"))
    a = T("l01-02")
    S.box(100, 470, 170, 100, "本社", "c-op", at=a)
    S.vpc(330, 200, 900, 700, at=a)
    S.subnet(360, 250, 380, 610, "パブリックサブネット", public=True, at=a)
    S.subnet(790, 250, 410, 610, at=a)
    S.box(440, 470, 220, 120, "踏み台", "c-ec2", "EC2", at=a)
    S.eni(398, 506, at=a)
    S.box(900, 470, 250, 120, "EC2", "c-ec2", "作業対象", at=a)
    S.eni(858, 506, at=a)
    b = T("l01-03")
    S.arrow([(270, 530), (392, 530)], "r", at=b)
    S.text(282, 470, "22番", fs=28, color="#C0392B", weight=800, at=b)
    S.arrow([(660, 530), (852, 530)], "r", at=T("l01-03", 0.6))
    S.text(716, 470, "22番", fs=28, color="#C0392B", weight=800, at=T("l01-03", 0.6))
    S.chip(380, 640, "受信 22番を開ける", "ng", at=T("l01-03", 1.5), fs=26)
    S.chip(400, 730, "🔑 SSH鍵", "warn", at=T("l01-05"))
    S.text(1300, 250, "この構成の課題", fs=34, color="#232F3E", weight=800, at=T("l01-04"))
    S.chip(1300, 330, "① 22番の受信ルール", "ng", at=T("l01-04", 0.4))
    S.chip(1300, 430, "② SSH鍵の配布と回収", "ng", at=T("l01-05", 0.4))
    S.chip(1300, 530, "③ 踏み台のパッチ当て", "ng", at=T("l01-06", 0.4))
    S.write()

def l02():
    S = Scene("l02", "事前学習", "2. Session Manager の仕組み", "warn")
    a = T("l02-01", 0.3)
    S.vpc(80, 190, 1020, 720, at=a)
    S.subnet(110, 240, 960, 640, at=a)
    ec2f(S, 160, 300, 560, 400, "EC2", at=a)
    S.box(200, 370, 300, 100, "SSM エージェント", "c-ec2", at=a)
    S.box(200, 520, 300, 100, "シェル", "c-ghost", at=a)
    S.eni(678, 426, at=a)
    S.cloud(1250, 300, 590, 230, "AWS Systems Manager", "ssm / ssmmessages / ec2messages", at=T("l02-01", 1.2))
    b = T("l02-02", 1.0)
    S.arrow([(764, 450), (1240, 450)], "g", at=b, d=0.8)
    S.text(790, 386, "外向き HTTPS 443", fs=30, color="#1F6B41", weight=800, at=T("l02-02", 4.0))
    S.text(790, 470, "インスタンスから →", fs=26, color="#1F6B41", weight=700, at=T("l02-02", 5.0))
    S.chip(1250, 570, "この接続の上でシェルを中継", "ok", at=T("l02-03", 0.3))
    S.arrow([(500, 570), (560, 570), (560, 450), (670, 450)], "g", dash=True, head=False, at=T("l02-03", 0.6))
    S.chip(760, 560, "待ち受けポートなし", "dark", at=T("l02-04", 0.3), fs=26)
    S.chip(760, 300, "SG：受信ルール 0件", "ok", at=T("l02-05", 0.3), fs=26)
    S.chip(760, 650, "🔑 SSH鍵 不要", "ok", at=T("l02-05", 3.2), fs=26)
    S.box(160, 730, 560, 110, "インスタンスプロファイル", "c-ghost", "AmazonSSMManagedInstanceCore", at=T("l02-06", 2.6), fs=28)
    S.text(1250, 660, "必要なもの", fs=30, color="#232F3E", weight=800, at=T("l02-06"))
    S.chip(1250, 710, "① SSM エージェント", "ok", at=T("l02-06", 1.0))
    S.chip(1250, 780, "② インスタンスプロファイル", "ok", at=T("l02-06", 2.6))
    S.chip(1250, 860, "AL2 / AL2023 は最初から入っている", "warn", at=T("l02-07", 0.5), fs=26)
    S.write()

def l03():
    S = Scene("l03", "事前学習", "3. NAT のないサブネット", "warn")
    a = T("l03-01", 0.3)
    S.vpc(80, 190, 1180, 720, at=a)
    S.subnet(110, 240, 1120, 610, at=a)
    S.box(150, 320, 290, 120, "EC2", "c-ec2", "SSM エージェント", at=a)
    S.eni(398, 356, at=a)
    S.cloud(1330, 300, 510, 200, "AWS Systems Manager", "ssm / ssmmessages / ec2messages", at=a)
    S.rt(150, 520, 400, ["10.0.0.0/16 → local", "0.0.0.0/0 → なし"], at=T("l03-03"), out=T("l03-07"))
    S.chip(150, 690, "NAT・IGW なし", "ng", at=T("l03-03", 0.8), out=T("l03-07"), fs=26)
    S.arrow([(482, 380), (1320, 380)], "r", dash=True, at=T("l03-02", 0.5), out=T("l03-04"))
    S.xm(860, 352, at=T("l03-03", 1.5), out=T("l03-04"))
    c = T("l03-04", 1.5)
    ys = [290, 440, 590]
    for i, (y, nm) in enumerate(zip(ys, ["ssm", "ssmmessages", "ec2messages"])):
        S.ifep(740, y, 330, 110, nm, at=T("l03-04", 1.0 + i * 0.8))
        S.arrow([(482, 380), (600, 380), (600, y + 55), (690, y + 55)], "g", at=T("l03-04", 1.4 + i * 0.8))
        S.arrow([(1070, y + 55), (1180, y + 55), (1180, 400), (1320, 400)], "g", at=T("l03-04", 1.6 + i * 0.8))
    S.text(700, 720, "インターフェイス型は ENI ができる", fs=26, color="#4B5B70", at=T("l03-04", 4.5))
    S.chip(1330, 540, "プライベートDNS 有効", "warn", at=T("l03-05", 0.3))
    S.text(1330, 610, "いつもの名前のまま届く", fs=28, color="#A4501A", at=T("l03-05", 2.5))
    S.box(1330, 680, 510, 110, "エンドポイントの SG", "c-ghost", "受信 443 ← インスタンス", at=T("l03-06", 0.3))
    S.rt(150, 520, 470, ["10.0.0.0/16 → local", "S3 プレフィックスリスト → GW"], at=T("l03-07"), hl_rows=[1])
    S.gwep(640, 800, 380, 96, "S3 ゲートウェイ型", at=T("l03-07", 0.8), small="ENI なし（ルートで届く）")
    S.box(1600, 810, 220, 90, "S3", "c-s3", at=T("l03-07", 1.0))
    S.arrow([(620, 600), (720, 600), (720, 792)], "g", at=T("l03-07", 1.2))
    S.arrow([(1020, 848), (1592, 848)], "g", at=T("l03-07", 1.6))
    S.write()

def l04():
    S = Scene("l04", "事前学習", "4. 誰が入れるか・何を記録するか", "warn")
    a = T("l04-01", 0.3)
    S.card(80, 190, 520, 300, "IAM ポリシー", at=T("l04-02"))
    S.code(110, 260, 460, ['<span class="y">ssm:StartSession</span>', '<span class="c">セッションを開始する権限</span>'], at=T("l04-02", 1.0))
    S.chip(110, 400, "Condition で対象を絞れる", "warn", at=T("l04-03", 0.4), fs=26)
    S.person(120, 720, "運用者", at=a, w=200, h=100)
    S.vpc(660, 190, 600, 460, at=a)
    S.subnet(690, 240, 540, 380, at=a)
    S.box(820, 330, 320, 130, "EC2", "c-ec2", "SSM エージェント", at=a)
    S.eni(778, 371, at=a)
    S.box(820, 740, 340, 110, "Session Manager", "c-ssm", "サービス", at=a)
    S.arrow([(320, 770), (812, 790)], "k", at=T("l04-01", 0.8))
    S.arrow([(600, 340), (690, 395), (772, 395)], "g", at=T("l04-02", 2.0))
    S.text(610, 300, "入れるか", fs=26, color="#1F6B41", weight=800, at=T("l04-02", 2.4))
    S.arrow([(980, 732), (980, 470)], "k", dash=True, head=False, at=T("l04-01", 1.2))
    S.box(1340, 200, 500, 150, "CloudTrail", "c-ct", "StartSession /<br>TerminateSession", at=T("l04-04"))
    S.arrow([(1160, 790), (1290, 790), (1290, 280), (1332, 280)], "b", at=T("l04-04", 0.6))
    S.chip(1340, 370, "開始と終了（API）", "ok", at=T("l04-04", 2.5), fs=26)
    S.text(1340, 500, "入力と出力（セッションログ）", fs=28, color="#1F6B41", weight=800, at=T("l04-05"))
    S.box(1340, 550, 220, 110, "S3", "c-s3", at=T("l04-05", 4.5))
    S.box(1590, 550, 250, 110, "CloudWatch Logs", "c-cwl", at=T("l04-05", 5.5))
    S.arrow([(1140, 395), (1250, 395), (1250, 605), (1332, 605)], "g", at=T("l04-05", 1.0))
    S.chip(1340, 690, "SSM-SessionManagerRunShell", "dark", at=T("l04-05", 2.0), fs=26)
    S.write()

def l05():
    S = Scene("l05", "事前学習", "5. EC2 Instance Connect エンドポイント", "warn")
    a = T("l05-01", 0.3)
    S.card(80, 170, 860, 760, "EC2 Instance Connect エンドポイント", at=a)
    S.vpc(110, 240, 800, 500, at=a)
    S.subnet(140, 290, 740, 420, at=a)
    S.box(180, 420, 230, 120, "EIC", "c-ep", "エンドポイント", at=a)
    S.eni(372, 456, at=a)
    S.box(640, 420, 210, 120, "EC2", "c-ec2", at=a)
    S.eni(598, 456, at=a)
    S.chip(180, 600, "✓ パブリックIPなし", "ok", at=T("l05-02", 1.0), fs=26)
    S.chip(500, 600, "✓ 鍵の配布なし", "ok", at=T("l05-02", 2.0), fs=26)
    S.arrow([(456, 480), (592, 480)], "r", at=T("l05-03", 1.5))
    S.text(430, 360, "22番（RDP は 3389番）", fs=26, color="#C0392B", weight=800, at=T("l05-03", 2.5))
    S.chip(110, 780, "SG に受信ルールが必要（22 ← エンドポイント）", "ng", at=T("l05-03", 3.5), fs=26)
    b = T("l05-04")
    S.card(980, 170, 860, 760, "Session Manager", at=b, border="#2E8B57", tcolor="#1F6B41")
    S.vpc(1010, 240, 800, 500, at=b)
    S.subnet(1040, 290, 740, 420, at=b)
    S.box(1150, 420, 300, 120, "EC2", "c-ec2", "SSM エージェント", at=b)
    S.eni(1408, 456, at=b)
    S.arrow([(1492, 480), (1820, 480)], "g", at=T("l05-04", 0.6))
    S.text(1540, 420, "外向き 443", fs=28, color="#1F6B41", weight=800, at=T("l05-04", 0.8))
    S.chip(1150, 600, "SG：受信 0件", "ok", at=T("l05-04", 1.0))
    S.chip(1010, 780, "受信ルールをゼロにしたい → Session Manager", "ok", at=T("l05-04", 1.8))
    S.write()

def l06():
    S = Scene("l06", "事前学習", "実際の会社だと", "warn")
    a = T("l06-01")
    S.panel(80, 170, 860, 520, *IC, rect=[0, 300, 2100, 1150], label="図：IAM Identity Center とアクセスポータル", at=a,
            moves=[(T("l06-01", 4.0), [250, 850, 2300, 1100], 1.6)])
    S.code(1000, 170, 840, ['<span class="g">$</span> aws ssm start-session --target i-xxxx'], at=T("l06-02", 0.3), fs=26)
    S.chip(1000, 260, "またはコンソールの「接続」", "dark", at=T("l06-02", 2.5), fs=26)
    S.vpc(1000, 350, 840, 400, "VPC（本番アカウント）", at=T("l06-02"))
    S.subnet(1030, 400, 780, 310, at=T("l06-02"))
    S.box(1070, 480, 230, 110, "EC2", "c-ec2", at=T("l06-02"))
    S.eni(1258, 511, at=T("l06-02"))
    S.arrow([(1420, 230), (1420, 330), (1180, 330), (1180, 472)], "g", at=T("l06-02", 1.2))
    S.box(80, 720, 260, 100, "踏み台サーバー", "c-op", at=T("l06-03"))
    S.xm(300, 700, at=T("l06-03", 1.0))
    S.chip(380, 745, "22番の穴・鍵の配布をなくす", "ok", at=T("l06-03", 1.6), fs=26)
    S.box(80, 840, 860, 90, "セッションログ → ログ集約アカウントの S3", "c-s3", at=T("l06-04", 0.3), fs=28)
    for i, nm in enumerate(["ssm", "ssmmessages", "ec2messages"]):
        S.box(1520, 420 + i * 92, 270, 80, nm, "c-ep", at=T("l06-05", 1.5 + i * 0.4), fs=26)
        S.eni(1474, 436 + i * 92, at=T("l06-05", 1.5 + i * 0.4))
    S.gwep(1070, 700, 300, 84, "S3 ゲートウェイ型", at=T("l06-05", 3.0))
    S.chip(1000, 810, "Terraform モジュール：dev・本番の両方", "warn", at=T("l06-05", 4.5), fs=26)
    S.write()

def l07():
    S = Scene("l07", "事前学習", "まとめ", "warn")
    S.text(80, 180, "事前学習のまとめ（3行）", fs=40, color="#232F3E", weight=800, at=T("l07-01"))
    items = [("l07-02", "外向き 443番で接続するので、受信ルールも SSH 鍵も要らない"),
             ("l07-03", "NAT のないサブネットでは ssm / ssmmessages / ec2messages の<br>インターフェイス型エンドポイントが必要"),
             ("l07-04", "誰が入れるかは ssm:StartSession で絞り、操作の中身はセッションログで残す")]
    for i, (lid, tx) in enumerate(items):
        S.add(f'<div class="k-card" style="left:80px;top:{270 + i * 210}px;width:1760px;height:180px;display:flex;align-items:center;padding:0 40px 0 120px;font-size:36px;font-weight:800;line-height:1.4">{tx}</div>', T(lid, 0.2))
        S.vm(110, 330 + i * 210, at=T(lid, 0.5))
    S.write()

def brg():
    S = Scene("brg")
    S.text(0, 330, "セット27　Q1 〜 Q5", w=1920, fs=80, color="#232F3E", weight=900, align="center", at=0.2)
    for i in range(5):
        cls = "warn" if i == 0 else "dark"
        S.chip(560 + i * 170, 540, f"Q{i+1}", cls, at=0.6 + i * 0.12, fs=40)
    S.text(0, 680, "問題 → 5秒考える → 正解 → 陥りやすいポイント → 深掘り", w=1920, fs=32, color="#3B4B5F", align="center", at=1.4)
    S.write()

# ================================================================ 問題文（DB の原文）
QS = json.load(open(P.parent / "voice/set27_questions.json"))
def esc(s): return html.escape(s)
def question(sid, qid, qn, opt_lines, last, ask, tl_id):
    q = QS[str(qid)]
    opts = "".join(f'<div class="{sid}-qo" id="{sid}-o{k.lower()}"><span class="k">{k}</span>{esc(q["choice_" + k.lower()])}</div>' for k in "ABCD")
    cues = ", ".join(f"{{{{{l}}}}}" for l in opt_lines)
    src = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #232F3E; }}
    #{sid}-label {{ position: absolute; left: 80px; top: 96px; height: 52px; padding: 0 22px; border-radius: 26px; background: #232F3E; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-src {{ position: absolute; left: 230px; top: 102px; font-size: 28px; font-weight: 600; color: #6B7A8C; }}
    #{sid}-ask {{ position: absolute; right: 80px; top: 96px; height: 52px; padding: 0 24px; border-radius: 26px; background: #B8520F; color: #fff; font-size: 28px; font-weight: 800; display: flex; align-items: center; }}
    #{sid}-col {{ position: absolute; left: 80px; right: 80px; top: 164px; bottom: 136px; display: flex; flex-direction: column; gap: 18px; }}
    #{sid}-q {{ background: #fff; border: 2px solid #D0D5DD; border-radius: 18px; padding: 18px 28px; font-size: 29px; line-height: 1.5; font-weight: 500; flex: none; }}
    #{sid}-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 18px; min-height: 0; }}
    .{sid}-qo {{ background: #fff; border: 3px solid #D0D5DD; border-radius: 18px; padding: 14px 22px 14px 86px; position: relative; font-size: 27px; line-height: 1.42; font-weight: 500; overflow: hidden; }}
    .{sid}-qo .k {{ position: absolute; left: 20px; top: 16px; width: 50px; height: 50px; border-radius: 12px; background: #232F3E; color: #fff; font-size: 30px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-label">Q{qn}</div>
    <div id="{sid}-src">AWS SAA 勉強セット27 Q{qn}{"（復習）" if qn == 5 else ""}</div>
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
    tl.fromTo("#{sid}-ask", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {{{{{opt_lines[0]}}}}} - 0.8);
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
    s = (P / "scenes-src/s04.html").read_text().replace("s04", sid)
    (P / f"scenes-src/{sid}.html").write_text(s)

# ================================================================ 正解シーン共通（左カラム）
def answer_left(S, letter, lines, wrong, first):
    S.card(80, 160, 520, 300, None, at=T(first), border="#2E8B57")
    S.chip(104, 180, f"正解 {letter}", "ok", at=T(first, 0.1), fs=34)
    S.add('<div class="k-t" style="left:104px;top:256px;width:480px;font-size:28px;font-weight:800;color:#1F4E8C;line-height:1.45">' + "<br>".join(lines) + "</div>", T(first, 0.4))
    for i, (L, tx) in enumerate(wrong):
        y = 490 + i * 150
        S.add(f'<div class="k-card" style="left:80px;top:{y}px;width:520px;height:130px;display:flex;align-items:center;padding:0 90px 0 100px;font-size:28px;font-weight:700;line-height:1.3">{tx}</div>', T(first, 0.5))
        S.add(f'<div class="k-box" style="left:100px;top:{y + 35}px;width:60px;height:60px;background:#232F3E;font-size:32px">{L}</div>', T(first, 0.5))
        S.xm(524, y + 37, at=T(first, 0.9 + i * 0.12))

def three_cards(S, specs):
    """specs: [(ox, header, at, border)] → カード3枚"""
    for ox, hd, at, bd in specs:
        S.card(ox, 160, 560, 776, hd, at=at, border=bd)

# ================================================================ Q1
def q1b():
    S = Scene("q1b", "Q1", "正解と理由", "ok")
    answer_left(S, "C", ["インスタンスプロファイル", "受信ルールなし", "セッション記録 → S3"],
                [("A", "踏み台＋22番"), ("B", "EIC エンドポイント"), ("D", "NACL 22番＋EIP")], "q1b-01")
    S.card(640, 160, 1200, 776, None, at=T("q1b-01"))
    a = T("q1b-02")
    S.person(680, 200, "運用チーム", at=a, w=220, h=100)
    S.cloud(960, 190, 430, 120, "Session Manager", at=a)
    S.vpc(680, 400, 780, 510, at=a)
    S.subnet(710, 446, 720, 440, at=a)
    S.box(860, 580, 300, 130, "EC2 ×20", "c-ec2", "SSM エージェント", at=a)
    S.eni(968, 524, at=a)
    S.arrow([(1010, 516), (1010, 320)], "g", at=T("q1b-02", 1.6))
    S.text(1030, 400, "外向き 443", fs=28, color="#1F6B41", weight=800, at=T("q1b-02", 2.4))
    S.arrow([(900, 250), (952, 250)], "k", at=T("q1b-02", 0.6))
    S.chip(730, 760, "SG：受信 0件", "ok", at=T("q1b-03", 0.6))
    S.chip(1020, 760, "待ち受けポートなし", "dark", at=T("q1b-03", 1.6), fs=26)
    S.chip(680, 330, "ssm:StartSession", "warn", at=T("q1b-04", 0.8), fs=26)
    S.box(1480, 190, 330, 120, "CloudTrail", "c-ct", "開始・終了", at=T("q1b-05", 0.3))
    S.arrow([(1390, 250), (1472, 250)], "b", at=T("q1b-05", 0.5))
    S.box(1500, 560, 310, 110, "S3", "c-s3", "入力・出力", at=T("q1b-05", 2.5))
    S.box(1500, 700, 310, 110, "CloudWatch Logs", "c-cwl", at=T("q1b-05", 3.2))
    S.arrow([(1160, 640), (1492, 615)], "g", at=T("q1b-05", 2.7))
    S.write()

def q1c():
    S = Scene("q1c", "Q1", "陥りやすいポイント", "ng")
    three_cards(S, [(80, "A　踏み台", T("q1c-01"), None), (680, "B　EIC エンドポイント", T("q1c-03"), "#E8772E"), (1280, "D　EIP＋NACL", T("q1c-07"), None)])
    # A
    a = T("q1c-01")
    S.vpc(100, 230, 520, 420, at=a); S.subnet(120, 270, 230, 360, "パブリック", public=True, at=a); S.subnet(370, 270, 230, 360, "プライベート", at=a)
    S.box(170, 400, 160, 100, "踏み台", "c-ec2", at=a); S.eni(110, 426, at=a)
    S.box(430, 400, 150, 100, "EC2", "c-ec2", at=a); S.eni(372, 426, at=a)
    S.arrow([(330, 450), (366, 450)], "r", at=T("q1c-01", 0.6))
    S.chip(100, 680, "受信 22番が必要", "ng", at=T("q1c-01", 1.0), fs=26)
    S.chip(100, 750, "🔑 鍵の管理が残る", "ng", at=T("q1c-01", 2.5), fs=26)
    S.chip(100, 820, "踏み台のパッチ当て", "ng", at=T("q1c-02", 0.4), fs=26)
    # B
    b = T("q1c-03")
    S.vpc(700, 230, 520, 420, at=b); S.subnet(720, 270, 480, 360, at=b)
    S.box(740, 410, 160, 100, "EIC", "c-ep", at=b); S.eni(876, 436, at=b)
    S.box(1070, 410, 120, 100, "EC2", "c-ec2", at=b); S.eni(1010, 436, at=b)
    S.arrow([(960, 460), (1004, 460)], "r", at=T("q1c-05", 0.8))
    S.chip(700, 680, "✓ パブリックIPなし・鍵配布なし", "ok", at=T("q1c-04", 1.0), fs=26)
    S.chip(700, 760, "SG：受信 22番 ← エンドポイント", "ng", at=T("q1c-05", 1.0), fs=26)
    S.chip(700, 840, "「受信ルール追加なし」を満たさない", "ng", at=T("q1c-06", 0.3), fs=26)
    # D
    d = T("q1c-07")
    S.vpc(1300, 230, 520, 420, at=d); S.subnet(1320, 270, 480, 360, "パブリックサブネット", public=True, at=d)
    S.box(1520, 410, 200, 100, "EC2", "c-ec2", "Elastic IP", at=d); S.eni(1478, 436, at=d)
    S.arrow([(1340, 460), (1472, 460)], "r", at=T("q1c-07", 1.5))
    S.text(1330, 300, "IGW 経由で外から 22番", fs=26, color="#C0392B", weight=800, at=T("q1c-07", 1.8))
    S.chip(1300, 680, "インスタンスを外に出す", "ng", at=T("q1c-07", 1.0), fs=26)
    S.chip(1300, 760, "CloudTrail ＝ API 呼び出しの記録", "dark", at=T("q1c-08", 0.3), fs=26)
    S.chip(1300, 840, "SSH 内のコマンドは残らない", "ng", at=T("q1c-08", 3.0), fs=26)
    S.write()

def q1d():
    S = Scene("q1d", "Q1", "深掘り：内向きと外向き", "dark")
    a = T("q1d-02")
    S.card(80, 170, 1760, 360, "入ってくる接続（踏み台・EIC エンドポイント）", at=a, border="#C0392B", tcolor="#C0392B")
    S.box(130, 335, 240, 110, "踏み台 / EIC", "c-op", at=a)
    S.vpc(520, 250, 760, 260, at=a); S.subnet(550, 290, 700, 200, at=a)
    S.box(900, 335, 260, 110, "EC2", "c-ec2", at=a); S.eni(858, 366, at=a)
    S.arrow([(370, 390), (852, 390)], "r", at=T("q1d-02", 1.0))
    S.chip(1330, 330, "SG：受信 22番が必要", "ng", at=T("q1d-03", 0.4))
    b = T("q1d-04")
    S.card(80, 560, 1760, 370, "Session Manager（外へつなぎに出る）", at=b, border="#2E8B57", tcolor="#1F6B41")
    S.vpc(130, 640, 760, 270, at=b); S.subnet(160, 680, 700, 210, at=b)
    S.box(240, 730, 300, 110, "EC2", "c-ec2", "SSM エージェント", at=b); S.eni(498, 761, at=b)
    S.cloud(1100, 710, 400, 150, "AWS（Systems Manager）", at=b)
    S.arrow([(582, 785), (1092, 785)], "g", at=T("q1d-04", 1.6))
    S.text(910, 725, "外向き 443", fs=28, color="#1F6B41", weight=800, at=T("q1d-04", 2.0))
    S.chip(1540, 740, "SG：受信 0件", "ok", at=T("q1d-05", 0.5))
    S.chip(1330, 420, "踏み台廃止 → 22番の穴と鍵配布をなくす", "warn", at=T("q1d-06", 0.5), fs=26)
    S.write()

# ================================================================ Q2
def q2b():
    S = Scene("q2b", "Q2", "正解と理由", "ok")
    answer_left(S, "B", ["ssm / ssmmessages /", "ec2messages の", "インターフェイス型エンドポイント"],
                [("A", "S3 ゲートウェイ型だけ"), ("C", "SG に受信ルール"), ("D", "22番を開ける")], "q2b-01")
    S.card(640, 160, 1200, 776, None, at=T("q2b-01"))
    a = T("q2b-02")
    S.vpc(670, 190, 830, 720, at=a); S.subnet(700, 240, 770, 640, "プライベートサブネット（NAT・IGW なし）", at=a)
    S.box(720, 320, 280, 120, "EC2", "c-ec2", "SSM エージェント", at=a); S.eni(958, 356, at=a)
    S.cloud(1530, 330, 290, 200, "Systems Manager", at=a)
    S.arrow([(1042, 380), (1522, 380)], "r", dash=True, at=T("q2b-03", 0.5), out=T("q2b-04"))
    S.xm(1240, 352, at=T("q2b-03", 1.5), out=T("q2b-04"))
    S.box(1530, 620, 290, 140, "マネージドノード", "c-ghost", "一覧に出ない", at=T("q2b-03", 4.0), out=T("q2b-05"))
    for i, nm in enumerate(["ssm", "ssmmessages", "ec2messages"]):
        y = 290 + i * 130
        S.ifep(1160, y, 280, 100, nm, at=T("q2b-04", 0.4 + i * 0.7), fs=26)
        S.arrow([(1042, 380), (1080, 380), (1080, y + 50), (1112, y + 50)], "g", at=T("q2b-04", 0.8 + i * 0.7))
    S.box(1530, 620, 290, 140, "マネージドノード", "c-ok", "✓ 表示される", at=T("q2b-05", 3.0))
    S.chip(740, 700, "プライベートDNS 有効 → ENI に届く", "warn", at=T("q2b-05", 0.3), fs=26)
    S.box(740, 770, 700, 90, "エンドポイントの SG：受信 443 ← インスタンス", "c-ghost", at=T("q2b-06", 0.3), fs=28)
    S.write()

def q2c():
    S = Scene("q2c", "Q2", "陥りやすいポイント", "ng")
    three_cards(S, [(80, "A　S3 ゲートウェイ型", T("q2c-01"), "#E8772E"), (680, "C　SG に受信ルール", T("q2c-03"), None), (1280, "D　22番を開ける", T("q2c-05"), None)])
    a = T("q2c-01")
    S.vpc(100, 230, 520, 420, at=a); S.subnet(120, 270, 480, 330, at=a)
    S.box(150, 360, 180, 100, "EC2", "c-ec2", at=a); S.eni(288, 386, at=a)
    S.gwep(170, 570, 280, 90, "S3 ゲートウェイ型", at=a)
    S.box(470, 490, 120, 70, "S3", "c-s3", at=T("q2c-02", 0.4), fs=26)
    S.box(440, 310, 160, 90, "SSM", "c-ssm", at=T("q2c-02", 2.0), fs=26)
    S.xm(480, 405, at=T("q2c-02", 3.0))
    S.chip(100, 690, "S3・DynamoDB 専用", "warn", at=T("q2c-01", 1.5), fs=26)
    S.chip(100, 770, "ログ出力には役立つ", "ok", at=T("q2c-02", 0.4), fs=26)
    S.chip(100, 850, "SSM 本体には届かない", "ng", at=T("q2c-02", 3.0), fs=26)
    c = T("q2c-03")
    S.vpc(700, 230, 520, 420, at=c); S.subnet(720, 270, 480, 360, at=c)
    S.box(730, 400, 270, 110, "EC2", "c-ec2", "エージェント", at=c); S.eni(958, 431, at=c)
    S.arrow([(1042, 455), (1190, 455)], "g", at=T("q2c-03", 1.0))
    S.text(1050, 390, "外向き", fs=26, color="#1F6B41", weight=800, at=T("q2c-03", 1.2))
    S.chip(700, 690, "受信ルールは不要", "ok", at=T("q2c-03", 2.5), fs=26)
    S.chip(700, 770, "原因：外へ出る経路がない", "ng", at=T("q2c-04", 0.3), fs=26)
    d = T("q2c-05")
    S.vpc(1300, 230, 520, 420, at=d); S.subnet(1320, 270, 480, 360, at=d)
    S.box(1360, 400, 200, 110, "EC2", "c-ec2", at=d); S.eni(1518, 431, at=d)
    S.chip(1600, 420, "22", "ng", at=T("q2c-05", 0.6), fs=30)
    S.chip(1300, 690, "22番 ＝ SSH 用", "ng", at=T("q2c-05", 1.0), fs=26)
    S.chip(1300, 770, "SG・NACL を開けても", "dark", at=T("q2c-06", 0.3), fs=26)
    S.chip(1300, 850, "経路がないのは同じ", "ng", at=T("q2c-06", 3.0), fs=26)
    S.write()

def q2d():
    S = Scene("q2d", "Q2", "深掘り：3つのエンドポイント", "dark")
    a = T("q2d-01")
    S.vpc(80, 170, 1080, 760, at=a); S.subnet(110, 220, 1020, 680, at=a)
    S.box(130, 440, 250, 120, "EC2", "c-ec2", "エージェント", at=a); S.eni(338, 476, at=a)
    desc = [("ssm", "Systems Manager 本体の窓口", "q2d-02"), ("ssmmessages", "セッションのデータのやり取り", "q2d-03"), ("ec2messages", "エージェント → SSM の呼び出し", "q2d-04")]
    for i, (nm, ds, lid) in enumerate(desc):
        y = 260 + i * 160
        S.box(560, y, 520, 130, nm, "c-ep", ds, at=T(lid, 0.3), fs=30)
        S.eni(514, y + 41, at=T("q2d-06", 0.5 + i * 0.3))
        S.arrow([(422, 500), (460, 500), (460, y + 65), (508, y + 65)], "g", at=T(lid, 0.6))
    S.add('<div class="k-card" style="left:560px;top:760px;width:540px;height:120px;padding:12px 20px;font-size:24px;font-weight:700;line-height:1.5;border-color:#E8772E">新しいエージェントは ssmmessages を優先<br>公式手順では <b>3つとも作る</b></div>', T("q2d-05", 0.3))
    S.chip(130, 760, "3つともインターフェイス型", "warn", at=T("q2d-06", 0.2), fs=26)
    S.text(140, 830, "サブネットごとに ENI", fs=26, color="#4B5B70", at=T("q2d-06", 1.5))
    S.card(1200, 170, 640, 300, "プライベートDNS", at=T("q2d-07"))
    S.code(1220, 240, 600, ["ssm.<リージョン>.amazonaws.com", '<span class="g">→ エンドポイントの ENI</span>'], at=T("q2d-07", 0.8), fs=26)
    S.card(1200, 500, 640, 140, "エンドポイントの SG", at=T("q2d-08"))
    S.text(1230, 570, "受信 443 ← インスタンス", fs=28, color="#1F6B41", weight=800, at=T("q2d-08", 0.6))
    S.card(1200, 670, 640, 260, "実際の会社では", at=T("q2d-09"), border="#E8772E")
    S.add('<div class="k-t" style="left:1230px;top:730px;width:590px;font-size:26px;font-weight:700;line-height:1.5">NAT なしの本番 VPC に<br>3つ＋ログ用 S3・CloudWatch Logs<br>→ Terraform モジュールで dev・本番に一式</div>', T("q2d-09", 1.0))
    S.write()

def q3h():
    S = Scene("q3h")
    S.text(0, 380, "Q3", w=1920, fs=120, color="#232F3E", weight=900, align="center", at=0.2)
    S.text(0, 560, "コマンドの記録はどこに残す？", w=1920, fs=48, color="#3B4B5F", align="center", at=0.6)
    S.write()

# ================================================================ Q4
def q4b():
    S = Scene("q4b", "Q4", "正解と理由", "ok")
    answer_left(S, "B", ["ssm:StartSession を", "Condition", "ssm:resourceTag/Env = dev"],
                [("A", "SG で人を区別"), ("C", "ARN を列挙"), ("D", "SCP で拒否")], "q4b-01")
    S.card(640, 160, 1200, 776, None, at=T("q4b-01"))
    S.person(680, 200, "開発チーム", at=T("q4b-02"), w=240, h=110)
    S.code(980, 190, 840, ['"Action": <span class="y">"ssm:StartSession"</span>', '"Resource": "…:instance/*"', '"Condition": <span class="g">{ "ssm:resourceTag/Env": "dev" }</span>'], at=T("q4b-02", 1.5), fs=26)
    a = T("q4b-04")
    S.vpc(680, 440, 1140, 470, at=T("q4b-03")); S.subnet(710, 490, 1080, 390, at=T("q4b-03"))
    S.box(720, 600, 280, 130, "EC2", "c-ec2", "Env = dev", at=T("q4b-03")); S.eni(818, 576, at=T("q4b-03"))
    S.box(1380, 600, 300, 130, "EC2", "c-ec2", "Env = prod", at=T("q4b-03")); S.eni(1488, 576, at=T("q4b-03"))
    S.arrow([(800, 310), (800, 420), (860, 420), (860, 570)], "g", at=a)
    S.arrow([(880, 310), (880, 400), (1530, 400), (1530, 570)], "r", dash=True, at=T("q4b-04", 0.6))
    S.xm(1180, 372, at=T("q4b-04", 1.2))
    S.chip(720, 780, "セッション開始 OK", "ok", at=T("q4b-04", 0.8), fs=26)
    S.chip(1380, 780, "拒否", "ng", at=T("q4b-04", 1.4), fs=26)
    S.chip(1020, 820, "ID が変わっても タグで一致 → 書き換え不要", "warn", at=T("q4b-05", 2.0), fs=26)
    S.write()

def q4c():
    S = Scene("q4c", "Q4", "陥りやすいポイント", "ng")
    three_cards(S, [(80, "A　SG で人を区別", T("q4c-01"), None), (680, "C　ARN を列挙", T("q4c-03"), None), (1280, "D　SCP で拒否", T("q4c-05"), "#E8772E")])
    a = T("q4c-01")
    S.vpc(100, 230, 520, 420, at=a); S.subnet(120, 270, 480, 360, at=a)
    S.box(150, 400, 200, 110, "EC2", "c-ec2", at=a); S.eni(308, 431, at=a)
    S.arrow([(392, 455), (590, 455)], "g", at=T("q4c-01", 1.5))
    S.text(400, 390, "外向き", fs=26, color="#1F6B41", weight=800, at=T("q4c-01", 1.8))
    S.chip(100, 690, "受信ルールで人は区別できない", "ng", at=T("q4c-01", 3.0), fs=26)
    S.chip(100, 770, "SG が見るのは IP とポートだけ", "dark", at=T("q4c-02", 0.3), fs=26)
    c = T("q4c-03")
    S.code(700, 230, 520, ['"Resource": [', '  "…:instance/i-0a1…",', '  "…:instance/i-0b2…",', '  <span class="c">… 入れ替わるたびに更新</span>', ']'], at=c, fs=26)
    S.chip(700, 560, "動作はする", "ok", at=T("q4c-03", 0.6), fs=26)
    S.chip(700, 640, "入れ替えのたびにポリシー更新", "ng", at=T("q4c-03", 2.0), fs=26)
    S.chip(700, 720, "「手間が少ない」を満たさない", "ng", at=T("q4c-04", 0.3), fs=26)
    d = T("q4c-05")
    S.panel(1300, 230, 520, 170, *POL, rect=[3330, 360, 1330, 300], label="図：SCP（アカウント・OU 単位）", at=d)
    S.add('<div class="v-sub" style="left:1300px;top:440px;width:520px;height:220px;border-color:#8C4FFF;border-style:solid"><span class="v-tag" style="color:#5B3FA0">本番アカウント</span></div>', T("q4c-06"))
    S.box(1330, 500, 220, 110, "開発チーム", "c-op", at=T("q4c-06", 0.2), fs=28)
    S.box(1570, 500, 220, 110, "運用チーム", "c-op", at=T("q4c-06", 0.2), fs=28)
    S.xm(1410, 590, at=T("q4c-06", 1.0)); S.xm(1650, 590, at=T("q4c-06", 2.0))
    S.chip(1300, 700, "運用チームの操作まで止まる", "ng", at=T("q4c-06", 2.4), fs=26)
    S.chip(1300, 780, "区別は許可セット・IAM ポリシーで", "ok", at=T("q4c-07", 0.3), fs=26)
    S.write()

def q4d():
    S = Scene("q4d", "Q4", "深掘り：誰が・どこへ", "dark")
    S.card(80, 170, 800, 120, None, at=T("q4d-02"))
    S.text(110, 200, "誰が入れるか → IAM", fs=32, color="#1F4E8C", weight=800, at=T("q4d-02", 0.2))
    S.card(80, 310, 800, 120, None, at=T("q4d-02", 2.5))
    S.text(110, 340, "どのインスタンスか → タグ", fs=32, color="#1F6B41", weight=800, at=T("q4d-02", 2.7))
    S.card(80, 450, 800, 120, None, at=T("q4d-03"))
    S.text(110, 480, "受信ルール：0件 → 人の区別には使えない", fs=30, color="#C0392B", weight=800, at=T("q4d-03", 0.2))
    S.panel(80, 600, 800, 330, *IC, rect=[250, 850, 2300, 1100], label="図：Okta → Identity Center → 許可セット", at=T("q4d-04"))
    S.box(960, 190, 360, 100, "dev-developer", "c-s3", "開発者の許可セット", at=T("q4d-04", 2.5), fs=28)
    S.box(1460, 190, 380, 100, "prod-operator", "c-ssm", "運用担当の許可セット", at=T("q4d-04", 3.5), fs=28)
    S.chip(960, 320, "Env=dev 条件付き StartSession のみ", "warn", at=T("q4d-05", 2.5), fs=26)
    S.vpc(940, 440, 900, 480, at=T("q4d-04")); S.subnet(970, 490, 840, 400, at=T("q4d-04"))
    S.box(1020, 640, 280, 130, "EC2", "c-ec2", "Env = dev", at=T("q4d-04")); S.eni(1118, 616, at=T("q4d-04"))
    S.box(1500, 640, 280, 130, "EC2", "c-ec2", "Env = prod", at=T("q4d-04")); S.eni(1598, 616, at=T("q4d-04"))
    S.arrow([(1160, 380), (1160, 610)], "g", at=T("q4d-05", 3.5))
    S.arrow([(1650, 290), (1650, 610)], "b", at=T("q4d-06", 0.5))
    S.chip(1500, 800, "運用担当のグループだけ", "dark", at=T("q4d-06", 1.5), fs=26)
    S.write()

# ================================================================ Q5
def q5b():
    S = Scene("q5b", "Q5", "正解と理由", "ok")
    answer_left(S, "A", ["S3 ゲートウェイ型の", "VPC エンドポイント", "＋ルートテーブル"],
                [("B", "NAT ゲートウェイ"), ("C", "S3 インターフェイス型"), ("D", "EIP＋IGW")], "q5b-01")
    S.card(640, 160, 1200, 776, None, at=T("q5b-01"))
    a = T("q5b-02")
    S.vpc(670, 190, 900, 720, at=a); S.subnet(700, 240, 760, 640, at=a)
    S.box(750, 320, 240, 120, "EC2", "c-ec2", at=a); S.eni(948, 356, at=a)
    S.gwep(1420, 360, 310, 110, "S3 ゲートウェイ型", at=T("q5b-02", 0.8))
    S.box(1620, 560, 200, 100, "S3", "c-s3", at=T("q5b-02", 0.8))
    S.chip(1060, 250, "S3・DynamoDB 向け", "warn", at=T("q5b-02", 1.5), fs=26)
    S.rt(750, 500, 640, ["10.0.0.0/16 → local", "pl-xxxx（S3） → vpce-xxxx"], at=T("q5b-03"), hl_rows=[1])
    S.arrow([(1032, 400), (1412, 410)], "g", at=T("q5b-03", 2.0))
    S.arrow([(1640, 470), (1700, 552)], "g", at=T("q5b-03", 2.5))
    S.chip(750, 700, "IGW・NAT・パブリックIP なし", "ok", at=T("q5b-04", 0.5), fs=26)
    S.chip(750, 780, "追加料金なし", "ok", at=T("q5b-05", 0.5), fs=30)
    S.text(1060, 790, "ENI なし（ルートで届く）", fs=26, color="#3F8624", weight=700, at=T("q5b-05", 1.5))
    S.write()

def q5c():
    S = Scene("q5c", "Q5", "陥りやすいポイント", "ng")
    three_cards(S, [(80, "B　NAT ゲートウェイ", T("q5c-01"), None), (680, "C　S3 インターフェイス型", T("q5c-03"), "#E8772E"), (1280, "D　EIP＋IGW", T("q5c-05"), None)])
    b = T("q5c-01")
    S.vpc(100, 230, 520, 420, at=b)
    S.subnet(120, 270, 230, 360, "パブリック", public=True, at=b); S.subnet(370, 270, 230, 360, "プライベート", at=b)
    S.box(140, 420, 190, 90, "NAT GW", "c-op", at=b, fs=26)
    S.box(420, 420, 160, 90, "EC2", "c-ec2", at=b); S.eni(380, 441, at=b)
    S.box(140, 300, 190, 70, "IGW", "c-ghost", at=T("q5c-02", 0.8), fs=26)
    S.chip(100, 690, "時間課金＋データ処理料金", "ng", at=T("q5c-01", 1.5), fs=26)
    S.chip(100, 770, "パブリックサブネットに IGW が必要", "ng", at=T("q5c-02", 1.5), fs=26)
    c = T("q5c-03")
    S.vpc(700, 230, 520, 420, at=c)
    S.subnet(720, 270, 230, 360, "AZ-a", at=c); S.subnet(970, 270, 230, 360, "AZ-c", at=c)
    S.box(745, 330, 180, 90, "EC2", "c-ec2", at=c, fs=26); S.box(995, 330, 180, 90, "EC2", "c-ec2", at=c, fs=26)
    S.box(745, 500, 180, 90, "S3 IF型", "c-ep", at=T("q5c-04", 0.4), fs=26); S.eni(793, 600, at=T("q5c-04", 0.6))
    S.box(995, 500, 180, 90, "S3 IF型", "c-ep", at=T("q5c-04", 0.4), fs=26); S.eni(1043, 600, at=T("q5c-04", 0.6))
    S.chip(700, 690, "✓ Amazon のネットワーク内", "ok", at=T("q5c-03", 1.5), fs=26)
    S.chip(700, 770, "AZ ごとに ENI", "warn", at=T("q5c-04", 1.0), fs=26)
    S.chip(700, 850, "時間課金＋データ処理料金", "ng", at=T("q5c-04", 2.5), fs=26)
    d = T("q5c-05")
    S.vpc(1300, 230, 520, 420, at=d); S.subnet(1320, 270, 480, 360, "パブリック", public=True, at=d)
    S.box(1380, 420, 220, 100, "EC2", "c-ec2", "Elastic IP", at=d); S.eni(1338, 446, at=d)
    S.box(1640, 300, 150, 70, "IGW", "c-ghost", at=d, fs=26)
    S.chip(1300, 690, "インターネット側の経路を通る", "ng", at=T("q5c-05", 2.0), fs=26)
    S.write()

def q5d():
    S = Scene("q5d", "Q5", "深掘り：課金と経路", "dark")
    S.card(80, 170, 1760, 230, None, at=T("q5d-02"))
    rows = '<div class="v-rt" style="left:110px;top:190px;width:1700px"><div class="h">方式　｜　追加料金　｜　経路</div>' \
           '<div class="r" id="q5d-r1">ゲートウェイ型　｜　なし　｜　ルートテーブル → S3（ENI なし）</div>' \
           '<div class="r ng">インターフェイス型 ／ NAT　｜　時間課金＋データ処理料金　｜　ENI ／ NAT 経由</div></div>'
    S.add(rows, T("q5d-02", 0.3))
    a = T("q5d-03")
    S.vpc(80, 460, 1000, 470, at=a); S.subnet(110, 510, 780, 390, at=a)
    S.box(150, 560, 240, 110, "EC2", "c-ec2", "ログ・バッチ", at=a); S.eni(348, 591, at=a)
    S.rt(150, 720, 540, ["pl-xxxx（S3） → vpce-xxxx"], at=a, hl_rows=[0])
    S.gwep(900, 590, 310, 100, "S3 ゲートウェイ型", at=T("q5d-03", 0.6))
    S.box(1170, 760, 140, 90, "S3", "c-s3", at=T("q5d-03", 0.8), fs=28)
    S.arrow([(432, 615), (892, 630)], "g", at=T("q5d-03", 1.2))
    S.arrow([(1100, 690), (1200, 752)], "g", at=T("q5d-03", 1.6))
    S.chip(150, 830, "Q3 のセッションログも同じ道", "warn", at=T("q5d-04", 0.3), fs=26)
    S.panel(1330, 460, 510, 470, *S3GW, rect=[2050, 481, 1004, 858], label="図：ゲートウェイ型＋エンドポイントポリシー", at=T("q5d-06"))
    S.chip(560, 830, "自社の特定バケットだけ許可", "ok", at=T("q5d-06", 2.5), fs=26)
    S.chip(1000, 404, "バッチ・ETL → データレイクの S3", "dark", at=T("q5d-07", 0.5), fs=26)
    S.write()

# ================================================================ まとめ
def s16():
    S = Scene("s16", "まとめ", "セット27のまとめ", "warn")
    cards = [("sum-02", "Q1", "受信ルール・鍵なし<br>→ Session Manager"),
             ("sum-03", "Q2", "NAT なし<br>→ ssm / ssmmessages /<br>ec2messages"),
             ("sum-04", "Q3", "コマンドを残す<br>→ セッションログ"),
             ("sum-05", "Q4", "誰がどこへ<br>→ StartSession<br>＋リソースタグ"),
             ("sum-06", "Q5", "S3 へ追加課金なし<br>→ ゲートウェイ型")]
    for i, (lid, q, tx) in enumerate(cards):
        x = 80 + i * 356
        S.add(f'<div class="k-card" style="left:{x}px;top:180px;width:336px;height:300px;padding:70px 20px 16px;font-size:28px;font-weight:800;line-height:1.45;color:#1F4E8C">{tx}</div>', T(lid, 0.2))
        S.chip(x + 20, 196, q, "dark", at=T(lid, 0.2), fs=26)
    S.text(80, 520, "注意", fs=30, color="#C0392B", weight=800, at=T("s16-07"))
    S.chip(200, 516, "CloudTrail：開始・終了のみ。中のコマンドは残らない", "ng", at=T("s16-07", 0.3), fs=26)
    S.chip(200, 596, "Traffic Mirroring：ENI のパケットコピー。TLS なら読めない", "ng", at=T("s16-08", 0.3), fs=26)
    S.chip(200, 676, "ゲートウェイ型：S3 と DynamoDB 専用", "ng", at=T("sum-07", 0.3), fs=26)
    S.add('<div class="k-card" style="left:80px;top:790px;width:1760px;height:120px;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:900;color:#B8520F;border-color:#E8772E">中身を見たいなら、TLS の終端（暗号を解く場所）で取る</div>', T("s16-09", 0.3))
    S.write()

if __name__ == "__main__":
    old = P / "scenes-src/s16.html"; bak = P / "scenes-src/s16_v1.html"
    if old.exists() and not bak.exists(): bak.write_text(old.read_text())
    ttl(); l01(); l02(); l03(); l04(); l05(); l06(); l07(); brg()
    question("q1a", 113, 1, ["q1a-06", "q1a-07", "q1a-08", "q1a-09"], "q1a-10", "最も適切な構成はどれか", "q1a")
    question("q2a", 114, 2, ["q2a-06", "q2a-07", "q2a-08", "q2a-09"], "q2a-10", "何を追加すればよいか", "q2a")
    question("q4a", 116, 4, ["q4a-07", "q4a-08", "q4a-09", "q4a-10"], "q4a-11", "最も運用の手間が少ない方法はどれか", "q4a")
    question("q5a", 65, 5, ["q5a-06", "q5a-07", "q5a-08", "q5a-09"], "q5a-10", "最も適切な構成はどれか", "q5a")
    for t in ["q1t", "q2t", "q4t", "q5t"]: countdown(t)
    q1b(); q1c(); q1d(); q2b(); q2c(); q2d(); q3h(); q4b(); q4c(); q4d(); q5b(); q5c(); q5d(); s16()
    print("ok")
