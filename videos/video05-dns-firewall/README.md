# 外向きのDNSはDNS Firewallで守る｜Route 53 Resolver DNS Firewallの許可リスト・すり抜け対策・一元管理の5問

- YouTube: https://youtu.be/oNgEsyuAFnI（非公開、2026-12-23 アップロード。公開切替は YouTube Studio）
- YouTube Studio: https://studio.youtube.com/video/oNgEsyuAFnI/edit
- 尺: 31:58（1920×1080、30 fps）。Route 53 Resolver DNS Firewall の5問
- 元にした素材: 勉強DBの問題ID 140〜144、レッスン「Route 53 Resolver DNS Firewall」、KBの関連トピック、AWS公式ドキュメント。出典の一覧は [sources.md](sources.md)
- 制作日: 2026-12-23（JST）。サムネイルは [thumbnail.png](thumbnail.png)
- 説明欄: [youtube.md](youtube.md)。APIでタイトルと説明文がこのファイルと一致することを確認しました

VPCから外へ向かうDNSの名前解決を、ドメイン名単位で制御する Route 53 Resolver DNS Firewall の回です。マネージドドメインリストによるブロック、承認済みドメインだけを許可する設計、外部DNSへの直接問い合わせによるすり抜け、フェイルオープン、Organizations全体への適用を5問で整理しています。Q3の深掘りではサブネットの予約IP、TCPとUDP、DHCPと /etc/resolv.conf も説明しています。

## 構成

タイトル → 事前学習 → Q1〜Q5（問題文 + 画面下端の5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット

実務パートはQ1とQ3の深掘りに入れ、KBの `.drawio.svg` を使っています。Q1ではCloudFront側のWAFとVPC側のDNS Firewall、Q3ではNACLとセキュリティグループでVPC外への53番を止める構成を扱います。

## チャプター

時刻は書き出し時の実測です。

- 0:00 タイトル
- 0:14 事前学習：Route 53 Resolver DNS Firewallの仕組み・許可リスト・適用範囲・使い分け
- 5:01 Q1：既知の悪意あるドメインへの名前解決をブロックする
- 6:23 Q1 正解：B
- 7:25 Q1 深掘り：WAFとの担当の違い、マネージドドメインリスト、実務の構成
- 9:36 Q2：承認済みドメイン以外の名前解決をすべて拒否する
- 10:50 Q2 正解：D
- 11:47 Q2 深掘り：優先度の順番、既定は許可、DNSトンネリング対策
- 13:26 Q3：外部DNSへの直接問い合わせによるすり抜けを防ぐ
- 14:50 Q3 正解：A
- 16:03 Q3 深掘り：すり抜けの経路、DNSの基礎、対策、実務の構成
- 24:08 Q4：DNS Firewallの障害時も名前解決を続ける
- 25:14 Q4 正解：C
- 26:06 Q4 深掘り：フェイルクローズとフェイルオープン、使い分け
- 27:04 Q5：Organizations全体にDNS Firewallを自動適用する
- 28:29 Q5 正解：B
- 29:32 Q5 深掘り：RAMとFirewall Managerの違い、実務での一元適用
- 30:45 まとめ

## クレジット

- ナレーション: VOICEVOX:ずんだもん（話速 約 1.32）
- BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
- BGM：稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
- BGM：ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
- BGM：鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
- BGM：いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
- BGM：ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
- BGM：Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
- BGM：鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
- BGM：Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
- BGM：シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
- BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355

音源ファイルはOpenTracksの規約で再配布できないため、このリポジトリには置いていません。並びと連続プレイリスト上の開始時刻は [bgm_playlist.json](bgm_playlist.json)、START!! の配置は [sting_plan.json](sting_plan.json) にあります。

## 関連トピック・図

- [Route 53 Resolver DNS Firewall](../../topics/route53-dns-firewall.md)
- [セキュリティ系サービスの検出・防御の違い](../../topics/security-detection-services.md)
- 図: [set33-q1-waf-vs-dns-firewall.drawio.svg](../../diagrams/set33-q1-waf-vs-dns-firewall.drawio.svg)、[set33-q3-dns-firewall-bypass.drawio.svg](../../diagrams/set33-q3-dns-firewall-bypass.drawio.svg)

## このディレクトリの中身

| パス | 内容 |
|---|---|
| [sources.md](sources.md) | 根拠と出典の一覧 |
| [plan.md](plan.md) | 企画書 |
| [script.md](script.md) | 台本（読み方まで含む） |
| [ryo_request.md](ryo_request.md) | 実装の依頼文 |
| [ryo/](ryo/) | りょうの設計、実装メモ、レビュー記録 |
| [script_gen/](script_gen/) | 台本データとシーン生成の元データ |
| [voice/](voice/) | 行JSON、合成設定、読みの修正、長さデータ |
| [project/](project/) | HyperFramesプロジェクト（シーン、タイムライン、ツール、図） |
| [bgm_playlist.json](bgm_playlist.json) / [sting_plan.json](sting_plan.json) | BGMの並びとSTART!!の配置 |
| [thumbnail-src/](thumbnail-src/) / [thumbnail.png](thumbnail.png) | サムネイルのソースとPNG |
| [youtube.md](youtube.md) | YouTube用のタイトル、説明文、チャプター |
| [retrospective.md](retrospective.md) | 制作の振り返り |

含めていないもの: レンダー済みmp4、生成した音声wav、BGMのミックスとmp3、フォント、`node_modules`、キャッシュ、ログ。

## 再ビルドの手順

詳細と再生成コマンドは [ryo/build-notes-ryo.md](ryo/build-notes-ryo.md) にあります。VOICEVOXで音声を作り、音声の長さからタイムラインを作り、`project/tools` でシーンとコンポジションを生成し、BGMのbedを作って `npm run check` と外部チェックを通してからレンダーします。
