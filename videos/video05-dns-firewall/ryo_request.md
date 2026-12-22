# HyperFrames 実装の依頼（video05-dns-firewall）

Route 53 Resolver DNS Firewall の解説動画（全5問＋事前学習）の実装をお願いします。台本 v1.1 は 2026-12-23 に承認済みです。

## 1. 作業場所とブランチ
- ブランチ: `ryo/video05-dns-firewall`（このブランチに依頼文・台本・図を置いてあります。基点は origin/main の 0bb2f3f）
- 書き込んでよい場所: `videos/video05-dns-firewall/`
- main へはマージしない（マージは勘太さんの指示に従う）

## 2. 入力
- 台本: `videos/video05-dns-firewall/script.md`（v1.1。読み方表は §1、VOICEVOX に渡すテキストは §4、読みの確認結果は §8）
- 企画書: `videos/video05-dns-firewall/plan.md`、根拠: `videos/video05-dns-firewall/sources.md`（参考）
- 実務パートの図: `videos/video05-dns-firewall/project/assets/diagrams/` に2枚（どちらも `.drawio.svg`。KB の `diagrams/` にある図をそのままコピーしたもの）
  - `set33-q1-waf-vs-dns-firewall.drawio.svg`: q01d3（Q1 深掘り③、実務パート）
  - `set33-q3-dns-firewall-bypass.drawio.svg`: q03d8（Q3 深掘り⑧、実務パート）
- 音声: まだありません。台本の尺（約31分40秒、1900秒）は VOICEVOX の audio_query の mora 長から出した推定で、音声は合成していません
- 参照プロジェクト: 既定の `videos/video04-vpc-network-basics/project/`

## 3. この動画だけの条件
- 総尺: 台本の見積もりどおり約31分40秒で承認されています。短くしなくてよいです
- 範囲: 本編は Q1〜Q5 の5問です。復習の3問は本編に入れません（あとで別のショート動画にします）
- Q3 の実務パートの図（q03d8）は、NAT ゲートウェイを省いた今の図のままでよいと承認されています。NAT ゲートウェイは描き足さないでください
- 読み: 台本の読みは VOICEVOX の audio_query のカナで確かめただけで、耳では聴いていません。音声を生成したあと、全編の読みを耳で確かめてください。特に次の語です
  - 443番（VOICEVOX用は「ヨンヨンサンバン」。2026-12-23 の指定）、「53番」などのポート番号
  - IP アドレス（「ハチテンハチテンハチテンハチ」「ヒャクロクジュウキュウテン…」など）
  - Route 53、DNS Firewall、Firewall Manager、Network Firewall、GuardDuty、RAM、SNI、Organizations、CIDR、WAF
  - ALLOW、OVERRIDE、ENABLED / DISABLED、Amazon Provided DNS
  - /etc/resolv.conf、example.org、DNS over HTTPS
  - フェイル、クローズ、DHCP、SAA、選択肢の A〜D（エー / ビー / シイ / ディー）
  - アクセントの高低と区切りの自然さ
  - 読みがおかしいところがあれば、直す前に報告してください

## 4. 範囲外
- アップロードは担当がまだ決まっていないので、勘太さんの指示に従う

## 5. 報告してほしいこと
- 耳で確かめた読みの結果（直した語、直していないが気になった語）
