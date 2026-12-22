#!/usr/bin/env python3
"""ryo/design.json を組み立てる。画面設計の正本。"""
import json,re,sys
from pathlib import Path
V=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(V/'script_gen'))
from scenes_data import SCENES
VIS={'p01':'normal','p02':'hier','p03':'priority','p04':'org','p05':'compare','q01d1':'waf','q01d2':'hier','q02d1':'priority','q02d2':'priority','q02d3':'tunnel','q03d1':'bypass','q03d2':'ip','q03d3':'ports','q03d4':'dhcp','q03d5':'dhcp','q03d6':'blocked','q03d7':'doh','q04d1':'fail','q04d2':'fail','q05d1':'ram','q05d2':'org'}
NAMES={'normal':'VPC・EC2/ENI・Resolver・DNS Firewallの基本経路','hier':'ルールグループ→ルール→ドメインリスト→アクションの構成','priority':'優先度100 ALLOW / 優先度200 * BLOCK の表','org':'OrganizationsとFirewall Managerの展開図','compare':'WAF/Network Firewall/DNS Firewallの比較表','waf':'内向きWAFと外向きDNS Firewallの担当分離','tunnel':'DNSトンネリングでデータが出る流れ','bypass':'8.8.8.8への直接53番のすり抜け経路','blocked':'NACL拒否とSG未許可で53番を塞ぐ経路','ip':'サブネット予約IPとVPC+2の表','ports':'UDP/TCP 53とTCP 443の対比','dhcp':'DHCPオプションセットとOS側設定の関係','doh':'通常DNSとDNS over HTTPSの対比','fail':'fail-close/fail-openの対比表','ram':'RAMとFirewall Managerの役割比較表'}
out=[]
for sc in SCENES:
    sid=sc['id']
    item={'id':sid,'on_screen_text':[],'assets':[],'notes':''}
    if re.fullmatch(r'q\d{2}a',sid):
        item['on_screen_text']=['台本の問題文を一字一句どおり表示','A〜Dの選択肢を読む行に合わせて表示','最後に思考時間の案内']
        item['notes']='問題カード＋4枚の選択肢カード。カウントダウンは下帯のoverlay。'
    elif re.fullmatch(r'q\d{2}t',sid):
        item['on_screen_text']=['5秒考えてみてください','5・4・3・2・1']
        item['notes']='問題シーンを隠さない下端だけのカウントダウン。'
    elif re.fullmatch(r'q\d{2}b',sid):
        item['on_screen_text']=['正解の文字','正解選択肢を一字一句どおり表示','理由の要点']
        item['notes']='正解カードを緑で示し、下段に要点カード。正解パートなのでanswer_reveal。'
    elif re.fullmatch(r'q\d{2}c',sid):
        item['on_screen_text']=['3つの誤答選択肢','各行で、どこが違うか']
        item['notes']='左に誤答カードと✕、右に行ごとの説明カード。'
    elif sid in ('q01d3','q03d8'):
        fig='set33-q1-waf-vs-dns-firewall.drawio.svg' if sid=='q01d3' else 'set33-q3-dns-firewall-bypass.drawio.svg'
        item['assets']=[fig]
        item['on_screen_text']=['実務の構成図','最後に1点の注釈']
        item['notes']='届いた.drawio.svgをそのまま全幅パネルに表示し、行に合わせてカメラと強調枠を切り替える。図の横に要約カードは置かない。'
    elif sid=='ttl':
        item['on_screen_text']=['外向きのDNSは DNS Firewall で守る','Route 53 Resolver DNS Firewall の許可リスト・すり抜け対策・一元管理']
        item['notes']='タイトルと基本経路。'
    elif sid=='brg':
        item['on_screen_text']=['外向きDNSは Route 53 Resolver と DNS Firewall で守る']
        item['notes']='橋渡しの大きな原則カード。'
    elif sid=='p06':
        item['on_screen_text']=['内向きはWAF、外向きDNSはDNS Firewall','評価は優先度順。許可リストは末尾に * のBLOCK','適用はVPCごと。組織展開はFirewall Manager']
        item['notes']='3行まとめ。'
    elif sid=='sum':
        item['on_screen_text']=['Q1〜Q5の一行まとめ']
        item['notes']='5問の対応付けを大きな文字で復習。'
    elif sid=='crd':
        item['on_screen_text']=['VOICEVOX:ずんだもん','bgm_playlist.jsonの曲','Regu『START!!』']
        item['notes']='クレジット。'
    else:
        kind=VIS.get(sid,'normal')
        item['on_screen_text']=[NAMES.get(kind,'概念図'),'ナレーション行ごとの説明カード']
        item['notes']=f'左にHTML/CSSの{NAMES.get(kind,"概念図")}、右に行ごとの説明カード。draw.ioは使わない。'
    # cues are image px coordinates calculated from the embedded drawio cell positions, not measured by eye.
    if sid=='q01d3':
        ls=[x[0] for x in sc['lines']]
        item['figure_cues']=[
          {'lines':[ls[0]],'figure':'set33-q1-waf-vs-dns-firewall.drawio.svg','camera':[0,0,1529,858],'highlight':None},
          {'lines':[ls[1]],'figure':'set33-q1-waf-vs-dns-firewall.drawio.svg','camera':[20,135,1060,680],'highlight':[20,140,1000,650]},
          {'lines':[ls[2]],'figure':'set33-q1-waf-vs-dns-firewall.drawio.svg','camera':[420,360,1100,490],'highlight':[430,370,1080,480]},
          {'lines':[ls[3]],'figure':'set33-q1-waf-vs-dns-firewall.drawio.svg','camera':[0,0,1529,858],'highlight':None}]
    if sid=='q03d8':
        ls=[x[0] for x in sc['lines']]
        item['figure_cues']=[
          {'lines':[ls[0]],'figure':'set33-q3-dns-firewall-bypass.drawio.svg','camera':[0,0,1514,838],'highlight':None},
          {'lines':[ls[1]],'figure':'set33-q3-dns-firewall-bypass.drawio.svg','camera':[100,190,1220,620],'highlight':[120,210,1120,570]},
          {'lines':[ls[2]],'figure':'set33-q3-dns-firewall-bypass.drawio.svg','camera':[450,390,1060,430],'highlight':[600,430,880,330]},
          {'lines':[ls[3]],'figure':'set33-q3-dns-firewall-bypass.drawio.svg','camera':[300,380,650,420],'highlight':[350,420,500,250]},
          {'lines':[ls[4]],'figure':'set33-q3-dns-firewall-bypass.drawio.svg','camera':[80,180,1240,640],'highlight':[120,760,750,60]},
          {'lines':[ls[5]],'figure':'set33-q3-dns-firewall-bypass.drawio.svg','camera':[0,0,1514,838],'highlight':None}]
    out.append(item)
(V/'ryo').mkdir(exist_ok=True)
(V/'ryo/design.json').write_text(json.dumps({'scenes':out},ensure_ascii=False,indent=1)+'\n')
print('design scenes',len(out))
