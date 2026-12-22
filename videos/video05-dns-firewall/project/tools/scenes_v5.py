#!/usr/bin/env python3
# video05 scene generator. Input: script_gen/scenes_data.py + voice/questions.json + ryo/design.json
import sys,json,re,html,shutil
from pathlib import Path
P=Path(__file__).resolve().parent.parent
V=P.parent
sys.path.insert(0,str(V/'script_gen'))
from scenes_data import SCENES
sys.path.insert(0,str(P/'tools'))
from scenekit import Scene,T,TE
Q=json.loads((V/'voice/questions.json').read_text())
E=html.escape

def esc(s): return E(s,quote=False)
def rich(s):
    s=esc(s).replace('&lt;br&gt;','<br>')
    for a,b in [
        ('DNS Firewall','<b class="o">DNS Firewall</b>'),('DNSファイアウォール','<b class="o">DNSファイアウォール</b>'),
        ('Route 53 Resolver','<b class="b">Route 53 Resolver</b>'),('VPCの先頭に2を足したアドレス','<b class="o">VPCの先頭に2を足したアドレス</b>'),
        ('8.8.8.8','<b class="r">8.8.8.8</b>'),('53番','<b class="o">53番</b>'),('ALLOW','<b class="g">ALLOW</b>'),('BLOCK','<b class="r">BLOCK</b>'),
        ('ALERT','<b class="o">ALERT</b>'),('ENABLED','<b class="g">ENABLED</b>'),('DISABLED','<b class="r">DISABLED</b>'),
        ('フェイルオープン','<b class="g">フェイルオープン</b>'),('フェイル、クローズ','<b class="r">フェイル、クローズ</b>'),
        ('Firewall Manager','<b class="b">Firewall Manager</b>'),('WAF','<b class="b">WAF</b>')]:
        s=s.replace(a,b)
    return s

def base(sid,chip='DNS Firewall',title=None):
    sc=Scene(sid,chip,title)
    sc.css.append('''
    .v-rail { padding: 30px 36px; display:flex; flex-direction:column; justify-content:center; }
    .v-rail .rh { font-size: 28px; font-weight: 900; color:#B84E0B; margin-bottom:20px; }
    .v-rail .rt { font-size: 31px; font-weight: 700; line-height:1.55; color:#232F3E; overflow-wrap:anywhere; }
    .v-rail .rt b.o, .v-mini b.o { color:#D95F12; } .v-rail .rt b.r, .v-mini b.r { color:#C0392B; }
    .v-rail .rt b.g, .v-mini b.g { color:#23724A; } .v-rail .rt b.b, .v-mini b.b { color:#2F6FB5; }
    .v-note { position:absolute; font-size:27px; font-weight:800; color:#3B4B5F; line-height:1.4; }
    .v-mini { position:absolute; background:#fff; border-radius:16px; padding:18px 24px; font-size:27px; font-weight:700; line-height:1.45; color:#232F3E; box-shadow:0 6px 18px rgba(35,47,62,.08); }
    .v-big { position:absolute; font-size:52px; font-weight:900; color:#232F3E; line-height:1.35; }
    .v-big .o { color:#B84E0B; } .v-big .r { color:#C0392B; } .v-big .g { color:#2E8B57; } .v-big .b { color:#2F6FB5; }
    .v-lbl { position:absolute; font-size:24px; font-weight:800; color:#5A6B7F; white-space:nowrap; }
    .v-scan { position:absolute; height:6px; width:1760px; background:#E8772E; border-radius:4px; transform-origin:0 50%; opacity:.8; }
    .v-flowlbl { position:absolute; font-size:24px; font-weight:900; color:#B84E0B; white-space:nowrap; background:#fff; padding:0 8px; }
    ''')
    scan=sc.add('<div class="v-scan" style="left:80px;top:150px"></div>',0.05,how='fade')
    sc.raw_js(f'tl.fromTo("#{scan}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {{{{@dur}}}} + 2.0, ease: "none" }}, 0.05);')
    return sc

def rail(sc,lines,x=1120,y=180,w=720,h=720):
    ids=[]
    for i,(lid,disp,vo) in enumerate(lines):
        nxt=lines[i+1][0] if i+1<len(lines) else None
        out=(f'{{{{{nxt}}}}}-0.38' if nxt else None)
        body=f'<div class="rh">ポイント {i+1}</div><div class="rt">{rich(disp)}</div>'
        eid=sc.add(f'<div class="k-card v-rail" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{body}</div>',T(lid),out=out)
        ids.append(eid)
    return ids

def label(sc,x,y,t,at=0.5,cls='v-note',w=None):
    st=f'left:{x}px;top:{y}px;' + (f'width:{w}px;' if w else '')
    return sc.add(f'<div class="{cls}" style="{st}">{rich(t)}</div>',at)

def visual_network(sc,mode='normal'):
    sc.vpc(90,190,650,630,'VPC（10.0.0.0/16）',0.3)
    sc.subnet(130,300,570,430,'プライベートサブネット',False,0.45)
    ec2=sc.ec2(170,390,210,110,'EC2','aws_instance',0.6)
    sc.eni(388,420,0.7)
    label(sc,390,485,'ENI',0.75,'v-lbl')
    if mode in ('normal','waf','bypass','blocked'):
        r=sc.box(800,285,210,110,'Route 53<br>Resolver','c-ep','VPC +2',0.8,fs=27)
        f=sc.box(800,520,210,110,'DNS Firewall','c-flow','ルールグループ',0.95,fs=27)
        x=sc.box(800,710,210,92,'外部DNS','c-ghost','8.8.8.8',1.05,fs=27)
        sc.arrow([(380,445),(760,445),(760,340),(800,340)],'g',False,True,0.9)
        sc.arrow([(905,395),(905,520)],'o',False,True,1.0)
        if mode in ('normal','waf'):
            sc.arrow([(905,630),(905,675),(905,675),(905,710)],'g',False,True,1.1)
            label(sc,600,655,'許可された名前だけ',1.15,'v-flowlbl')
        if mode in ('bypass','blocked'):
            sc.arrow([(275,500),(275,760),(800,760)],'r',True,True,1.15)
            label(sc,330,735,'すり抜け：直接 UDP/TCP 53',1.25,'v-flowlbl')
            if mode=='blocked':
                sc.xm(700,715,1.45)
                label(sc,430,820,'NACLで拒否 / SGの許可に含めない',1.55,'v-note',420)
        if mode=='waf':
            sc.box(170,600,270,100,'WAF','c-alb','<span style="font-size:23px">内向きHTTP/HTTPS</span>',1.2,fs=28)
            label(sc,460,625,'外向きDNSとは担当が違う',1.3,'v-note',260)
    return sc

def visual_hier(sc,mode='hier'):
    sc.box(120,230,300,115,'ルールグループ','c-flow','VPCに関連付け',0.5,fs=30)
    sc.box(520,190,300,100,'ルール 1','c-ep','優先度 100',0.7,fs=29)
    sc.box(520,350,300,100,'ルール 2','c-ep','優先度 200',0.85,fs=29)
    sc.box(520,510,300,100,'ドメインリスト','c-s3','example.org / *',1.0,fs=28)
    sc.box(520,670,300,100,'アクション','c-ghost','<span style="font-size:23px">ALLOW / BLOCK / ALERT</span>',1.15,fs=27)
    sc.arrow([(420,285),(470,285),(470,240),(520,240)],'k',False,True,0.8)
    sc.arrow([(420,285),(470,285),(470,400),(520,400)],'k',False,True,0.9)
    sc.arrow([(670,290),(670,350)],'k',False,True,1.0)
    sc.arrow([(670,450),(670,510)],'k',False,True,1.1)
    sc.arrow([(670,610),(670,670)],'k',False,True,1.2)
    label(sc,150,400,'VPCごとに<br>関連付ける',0.7,'v-note',240)
    label(sc,850,535,'評価は優先度の小さい順',1.3,'v-flowlbl')
    return sc

def table(sc,x,y,w,cols,rows,at=0.5,fs=26):
    grid=''.join(f'<div class="tr" style="grid-template-columns:{cols}">' + ''.join(f'<div>{rich(c)}</div>' for c in row) + '</div>' for row in rows)
    return sc.add(f'<div class="v-tbl" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px">{grid}</div>',at)

def visual_table(sc,kind):
    if kind=='priority':
        rows=[['優先度','ドメイン','アクション','結果'],['100','example.org','ALLOW','許可'],['200','*','BLOCK','それ以外は拒否']]
        table(sc,100,240,900,'170px 330px 190px 210px',[rows[0]]+rows[1:],0.5)
        label(sc,130,520,'小さい数字ほど先に評価',0.8,'v-big')
        label(sc,130,610,'Aは逆順。Bの「暗黙的拒否」はない。<br>Cの「既定アクション」もない。',1.0,'v-note',850)
    elif kind=='compare':
        rows=[['サービス','見る通信','主な用途'],['WAF','内向き HTTP/HTTPS','Web攻撃の防御'],['Network Firewall','VPC内外の通信全般','FW/IPS'],['DNS Firewall','外向き DNS','悪性ドメインの名前解決を止める']]
        table(sc,90,230,930,'220px 330px 380px',rows,0.5)
    elif kind=='ram':
        rows=[['仕組み','できること','できないこと'],['RAM','ルールグループを共有','VPCへの関連付けの自動化'],['Firewall Manager','ポリシーで関連付け','Organizations全体への自動適用']]
        table(sc,80,240,950,'250px 330px 370px',rows,0.5)
    elif kind=='ip':
        rows=[['アドレス','用途'],['10.0.1.0','ネットワークアドレス'],['10.0.1.1','AWS予約'],['10.0.1.2','DNS（VPC+2）'],['10.0.1.3','将来の利用'],['10.0.1.255','ブロードキャスト']]
        table(sc,150,220,760,'280px 420px',rows,0.5)
        label(sc,180,790,'先頭に 2 を足したアドレスが Resolver',1.0,'v-big')
    elif kind=='fail':
        rows=[['設定','障害時の名前解決','向く場面'],['DISABLED（既定）','止まる（fail-close）','機密性優先'],['ENABLED','通る（fail-open）','可用性優先']]
        table(sc,100,260,900,'280px 330px 290px',rows,0.5)
    return sc

def visual_org(sc):
    sc.box(100,210,270,110,'Organizations','c-ct','30アカウント',0.5,fs=29)
    sc.box(500,190,300,115,'セキュリティ<br>管理アカウント','c-ep','Firewall Manager',0.7,fs=27)
    for i,(y,n) in enumerate([(380,'開発'),(540,'ステージング'),(700,'本番')]):
        sc.box(500,y,230,92,n,'c-web','VPC',0.9+i*.12,fs=28)
        sc.arrow([(650,305),(650,y)],'g',False,True,1.05+i*.12)
    sc.arrow([(370,265),(500,265)],'g',False,True,0.85)
    label(sc,820,410,'ポリシーで自動関連付け',1.3,'v-flowlbl')
    label(sc,820,470,'新しいアカウント・VPCにも適用',1.45,'v-note',250)
    return sc

def visual_ports(sc):
    sc.ec2(110,360,230,120,'EC2','アプリ',0.5)
    sc.box(590,220,300,110,'UDP 53','c-ep','通常のDNS',0.75,fs=34)
    sc.box(590,430,300,110,'TCP 53','c-ep','大きい応答・再送',0.95,fs=34)
    sc.box(590,640,300,110,'TCP 443','c-gw','DNS over HTTPS',1.15,fs=34)
    sc.arrow([(340,400),(430,400),(430,275),(590,275)],'g',False,True,0.8)
    sc.arrow([(340,420),(450,420),(450,485),(590,485)],'g',False,True,1.0)
    sc.arrow([(340,440),(470,440),(470,695),(590,695)],'r',True,True,1.2)
    label(sc,610,780,'443はDNS Firewallでは見えない',1.35,'v-note',360)
    return sc

def visual_dhcp(sc):
    sc.box(100,260,280,115,'DHCPオプションセット','c-ep','VPCの既定',0.5,fs=27)
    sc.box(520,260,280,115,'EC2のOS','c-ec2','/etc/resolv.conf',0.75,fs=28)
    sc.box(520,590,280,115,'手動で書き換え','c-ghost','nameserver 8.8.8.8',1.15,fs=27)
    sc.arrow([(380,320),(520,320)],'g',False,True,0.85)
    sc.arrow([(660,375),(660,590)],'r',True,True,1.2)
    label(sc,110,460,'既定は AmazonProvidedDNS',0.65,'v-note',330)
    label(sc,100,720,'DHCPは配るだけ。OS内の設定まで強制しない',1.35,'v-big')
    return sc

def visual_doh(sc):
    sc.ec2(110,360,230,120,'アプリ','EC2',0.5)
    sc.box(560,250,330,110,'通常のDNS','c-ep','UDP/TCP 53',0.75,fs=31)
    sc.box(560,550,330,110,'DNS over HTTPS','c-gw','TCP 443',1.0,fs=30)
    sc.arrow([(340,400),(430,400),(430,305),(560,305)],'g',False,True,0.85)
    sc.arrow([(340,440),(450,440),(450,605),(560,605)],'r',False,True,1.1)
    label(sc,570,690,'443に乗るとDNS Firewallでは判別しにくい',1.3,'v-note',380)
    return sc

def visual_tunnel(sc):
    sc.ec2(100,380,220,115,'EC2','悪意ある処理',0.5)
    sc.box(520,270,380,95,'暗号化した断片','c-flow','dnza==.bad.example',0.75,fs=27)
    sc.box(520,450,380,95,'DNSクエリに乗せる','c-ep','TXT/SVCB など',0.95,fs=27)
    sc.box(520,630,380,95,'外部の権威DNS','c-ghost','攻撃者側',1.15,fs=28)
    for y in [317,497,677]: sc.arrow([(320,437),(410,437),(410,y),(520,y)],'r' if y==677 else 'o',False,True,0.9+(y//100)*.1)
    label(sc,100,770,'許可リストで<br>必要な名前だけに絞る',1.35,'v-big')
    return sc

def visual_waf(sc):
    visual_network(sc,'waf')
    return sc

def visual_failopen(sc):
    visual_table(sc,'fail')
    return sc

def visual_simple(sc,kind):
    if kind in ('normal','waf','bypass','blocked'): return visual_network(sc,kind)
    if kind=='hier': return visual_hier(sc)
    if kind in ('priority','compare','ram','ip','fail'): return visual_table(sc,kind)
    if kind=='org': return visual_org(sc)
    if kind=='ports': return visual_ports(sc)
    if kind=='dhcp': return visual_dhcp(sc)
    if kind=='doh': return visual_doh(sc)
    if kind=='tunnel': return visual_tunnel(sc)
    return sc

def generic_scene(scd,kind):
    sc=base(scd['id'],title=scd['title'].split('：')[-1])
    visual_simple(sc,kind)
    rail(sc,scd['lines'])
    sc.write()

def title_scene(scd):
    sc=Scene('ttl')
    sc.css.append('.ttl-sub{font-size:34px;font-weight:700;color:#3B4B5F;line-height:1.55}.ttl-main{font-size:58px;font-weight:900;line-height:1.35;color:#232F3E}.ttl-main .o{color:#B84E0B}')
    sc.add('<div class="k-chip dark" style="left:110px;top:130px">AWS SAA 5問</div>',0.3)
    sc.add('<div class="ttl-main" style="position:absolute;left:110px;top:230px;width:1700px">外向きのDNSは <span class="o">DNS Firewall</span> で守る</div>',T('ttl-01'))
    sc.add('<div class="ttl-sub" style="position:absolute;left:110px;top:350px;width:1600px">Route 53 Resolver DNS Firewall の<br>許可リスト・すり抜け対策・一元管理</div>',T('ttl-01')+'+0.5')
    sc.box(240,640,260,115,"EC2","c-ec2","VPC内",T('ttl-01',0.1),fs=30)
    sc.box(750,640,330,115,"Route 53 Resolver","c-ep","VPC +2",T('ttl-01',0.4),fs=29)
    sc.box(1330,640,330,115,"DNS Firewall","c-flow","外向きDNS",T('ttl-01',0.7),fs=30)
    sc.arrow([(500,697),(750,697)],"g",False,True,T('ttl-01',0.45))
    sc.arrow([(1080,697),(1330,697)],"o",False,True,T('ttl-01',0.75))
    scan=sc.add('<div class="v-scan" style="left:80px;top:150px;width:1760px"></div>',0.05,how='fade')
    sc.raw_js(f'tl.fromTo("#{scan}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {{{{@dur}}}} + 2.0, ease: "none" }}, 0.05);')
    sc.write()

def bridge_scene(scd):
    sc=base('brg',chip='ここまでの整理',title='DNS Firewallの見方')
    sc.add('<div class="k-principle" style="top:360px">外向きDNSは <span class="o">Route 53 Resolver</span> と <span class="o">DNS Firewall</span> で守る</div>',T('brg-01'))
    sc.write()

def question_scene(scd):
    qid=scd['id']; q=Q[qid]
    sc=base(qid,chip=f'問題 {qid[1:3].lstrip("0")}',title='次の構成として最も適切なものはどれか')
    # stem card
    sc.add(f'<div class="k-card" style="left:80px;top:165px;width:1760px;height:220px;padding:28px 36px"><div style="font-size:26px;font-weight:750;line-height:1.42;color:#232F3E">{esc(q["stem"])}</div></div>',T(scd['lines'][1][0]))
    ys=[420,535,650,765]
    opt_lines=scd['lines'][3:7]
    for i,L in enumerate('ABCD'):
        lid=opt_lines[i][0]
        txt=esc(q['choices'][L])
        eid=sc.add(f'<div class="v-opt" id-x="{L}" style="left:80px;top:{ys[i]}px;width:1760px;height:102px;font-size:24px;line-height:1.35;padding:10px 20px 10px 90px"><span class="k">{L}</span>{txt}</div>',T(lid))
        sc.hl(eid,T(lid)+'+0.1','232,119,46')
    label(sc,80,895,'5秒考えてみてください',T(scd['lines'][-1][0]),'v-big')
    sc.write()

def answer_scene(scd):
    qid=scd['id'][:3]+'a'; q=Q[qid]; correct=q['correct']; n=scd['id'][1:3].lstrip('0')
    sc=base(scd['id'],chip=f'問題 {n}',title='正解と理由')
    sc.add(f'<div class="k-chip ok" style="left:90px;top:170px;font-size:36px">正解 {correct}</div>',T(scd['lines'][0][0]))
    sc.add(f'<div class="v-opt" style="left:90px;top:245px;width:1740px;height:130px;border-color:#2E8B57;font-size:24px;line-height:1.35"><span class="k" style="background:#2E8B57">{correct}</span>{esc(q["choices"][correct])}</div>',T(scd['lines'][0][0]))
    rail(sc,scd['lines'][1:],1120,430,720,450)
    principle={'q01b':'外向きDNSはDNS Firewall','q02b':'ALLOW を先、* の BLOCK を後','q03b':'外部への53番を塞ぐ','q04b':'可用性優先なら fail-open','q05b':'組織適用はFirewall Manager'}[scd['id']]
    sc.add(f'<div class="k-principle" style="top:430px;width:980px;left:90px;right:auto;font-size:37px">{rich(principle)}</div>',T(scd['lines'][1][0]))
    sc.write()

def trap_scene(scd):
    qid=scd['id'][:3]+'a'; q=Q[qid]; correct=q['correct']; n=scd['id'][1:3].lstrip('0')
    sc=base(scd['id'],chip=f'問題 {n}',title='誤答選択肢のどこが違うか')
    wrong=[x for x in 'ABCD' if x!=correct]
    for i,L in enumerate(wrong):
        y=175+i*205
        sc.add(f'<div class="v-opt" style="left:80px;top:{y}px;width:900px;height:175px;font-size:24px;line-height:1.32"><span class="k" style="background:#C0392B">{L}</span>{esc(q["choices"][L])}</div>',T(scd['lines'][i+1][0]))
        sc.xm(1000,y+20,T(scd['lines'][i+1][0])+ '+0.15')
    rail(sc,scd['lines'],1120,175,720,700)
    sc.write()

def p06_sum_scene(scd):
    sc=base(scd['id'],chip='事前学習',title='まとめ3行')
    msgs=['外向きDNSはDNS Firewall<br>許可リストはALLOWを先、*のBLOCKを後','対象はResolver経由だけ<br>外部への53番を塞ぎ、必要ならフェイルオープン','組織展開はFirewall Manager']
    for i,m in enumerate(msgs):
        lid=scd['lines'][i+1][0]
        sc.add(f'<div class="k-num" style="left:130px;top:{230+i*190}px">{i+1}</div>',T(lid),'pop')
        sc.add(f'<div class="v-big" style="left:240px;top:{210+i*190}px;width:1500px;font-size:43px">{rich(m)}</div>',T(lid))
    sc.write()

def summary_scene(scd):
    sc=base('sum',chip='まとめ',title='DNS Firewallの3つの論点')
    msgs=['外向きDNSはDNS Firewall<br>許可リストは ALLOW を先、* の BLOCK を後','対象はResolver経由だけ<br>外部への53番を塞ぎ、必要ならフェイルオープン','組織展開はFirewall Manager']
    for i,m in enumerate(msgs):
        lid=scd['lines'][i+1][0]
        y=185+i*135
        sc.add(f'<div class="k-num" style="left:110px;top:{y}px">{i+1}</div>',T(lid),'pop')
        sc.add(f'<div class="v-big" style="left:225px;top:{y+2}px;width:1560px;font-size:38px">{rich(m)}</div>',T(lid))
    rec=[('Q1','AWSマネージドをBLOCK'),('Q2','ALLOW→* BLOCK'),('Q3','53番を塞ぐ'),('Q4','フェイルオープン'),('Q5','Firewall Manager')]
    for i,(qn,m) in enumerate(rec):
        lid=scd['lines'][4][0] if i<2 else scd['lines'][5][0]
        x=110+i*350
        sc.add(f'<div class="k-card" style="left:{x}px;top:650px;width:320px;height:180px;padding:24px"><div style="font-size:28px;font-weight:900;color:#B84E0B">{qn}</div><div style="font-size:29px;font-weight:800;line-height:1.4;margin-top:14px">{rich(m)}</div></div>',T(lid),'pop')
    sc.write()

def credits_scene(scd):
    sc=Scene('crd')
    sc.css.append('.crd{position:absolute;left:170px;width:1580px;text-align:center;color:#232F3E}.crd h1{font-size:46px;margin-bottom:28px}.crd p{font-size:28px;line-height:1.45;font-weight:650;margin-bottom:12px}.crd .small{font-size:28px;color:#5A6B7F}')
    credits=[]
    pl=V/'bgm_playlist.json'
    if pl.exists():
        data=json.loads(pl.read_text())
        for item in data.get('items',[]):
            c=item.get('credit','')
            if c and c not in credits: credits.append(c)
    if not credits:
        credits=['BGM：いまたく『やる気がでまへん』（OpenTracks）']
    # split into two paragraphs so the credits fit the 10-second closing scene
    mid=(len(credits)+1)//2
    fmt=lambda rows:'<br>'.join(esc(x.split(' http')[0]) for x in rows)
    body=(f'<div class="crd" style="top:130px"><h1>クレジット</h1>'
          f'<p>音声：VOICEVOX:ずんだもん</p><p>{fmt(credits[:mid])}</p><p>{fmt(credits[mid:])}</p>'
          f'<p>BGM（正解パート）：Regu『START!!』（OpenTracks）</p>'
          f'<p class="small">音源のクレジット表記は bgm_playlist.json と sting_plan.json に従う</p></div>')
    sc.add(body,0.2)
    scan=sc.add('<div class="v-scan" style="left:80px;top:120px;width:1760px"></div>',0.05,how='fade')
    sc.raw_js(f'tl.fromTo("#{scan}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {{{{@dur}}}} + 2.0, ease: "none" }}, 0.05);')
    sc.write()

def drawio_scene(scd):
    is_q1=scd['id']=='q01d3'
    img='assets/diagrams/set33-q1-waf-vs-dns-firewall.drawio.svg' if is_q1 else 'assets/diagrams/set33-q3-dns-firewall-bypass.drawio.svg'
    iw,ih=(1529,858) if is_q1 else (1514,838)
    sc=base(scd['id'],chip='実務の構成',title='届いた draw.io 構成図を読む')
    lines=scd['lines']
    if is_q1:
        full=[0,0,iw,ih]
        c2=[20,135,1060,680]; h2=[20,140,1000,650]
        c3=[420,360,1100,490]; h3=[430,370,1080,480]
        seq=[(lines[0][0],full,None),(lines[1][0],c2,h2),(lines[2][0],c3,h3),(lines[3][0],full,None)]
    else:
        full=[0,0,iw,ih]
        c2=[100,190,1220,620]; h2=[120,210,1120,570]
        c3=[450,390,1060,430]; h3=[600,430,880,330]
        c4=[300,380,650,420]; h4=[350,420,500,250]
        c5=[80,180,1240,640]; h5=[120,760,750,60]
        seq=[(lines[0][0],full,None),(lines[1][0],c2,h2),(lines[2][0],c3,h3),(lines[3][0],c4,h4),(lines[4][0],c5,h5),(lines[5][0],full,None)]
    moves=[]; hls=[]
    for i,(lid,cam,hl) in enumerate(seq[1:],1):
        st=T(lid)
        moves.append((st+'+0.35',cam,1.0))
        if hl:
            hls.append((st+'+0.1',hl))
            # keep highlight through the later zoom-out; next cue replaces it
            hls.append((T(seq[i+1][0] if i+1<len(seq) else lid)+'+1.45' if i+1<len(seq) else '{{@dur}}-0.4',None))
    sc.panel(80,155,1760,770,img,iw,ih,full,'draw.io構成図',0.2,moves=moves,hl_moves=hls)
    # one-point annotation, exempt from summary-card rule
    last=lines[-1]
    sc.add(f'<div class="k-chip dark" data-annotation-for="diagram" style="left:110px;top:885px">{esc("ログで確認") if not is_q1 else esc("内向きWAF / 外向きDNS Firewall")}</div>',T(last[0]))
    sc.write()

def countdown(sid):
    txt=(P/'scenes-src/_countdown.html').read_text().replace('q1t',sid)
    (P/'scenes-src'/f'{sid}.html').write_text(txt)

KIND={
'p01':'normal','p02':'hier','p03':'priority','p04':'org','p05':'compare','q01d1':'waf','q01d2':'hier',
'q02d1':'priority','q02d2':'priority','q02d3':'tunnel','q03d1':'bypass','q03d2':'ip','q03d3':'ports','q03d4':'dhcp','q03d5':'dhcp','q03d6':'blocked','q03d7':'doh',
'q04d1':'fail','q04d2':'fail','q05d1':'ram','q05d2':'org'}

def main():
    for scd in SCENES:
        sid=scd['id']
        if sid=='ttl': title_scene(scd)
        elif sid=='brg': bridge_scene(scd)
        elif re.fullmatch(r'q\d{2}a',sid): question_scene(scd)
        elif re.fullmatch(r'q\d{2}t',sid): countdown(sid)
        elif re.fullmatch(r'q\d{2}b',sid): answer_scene(scd)
        elif re.fullmatch(r'q\d{2}c',sid): trap_scene(scd)
        elif sid in ('q01d3','q03d8'): drawio_scene(scd)
        elif sid=='p06': p06_sum_scene(scd)
        elif sid=='sum': summary_scene(scd)
        elif sid=='crd': credits_scene(scd)
        else: generic_scene(scd,KIND.get(sid,'normal'))
    print('wrote',len(SCENES),'scenes')
if __name__=='__main__': main()
