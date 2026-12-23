# s12-tgw-vpn-ecmp の根拠

- 元の問題: 復習問題（勉強DB 103、正解 C）。長尺には入れていない。
- 企画と根拠のまとめ: /workspace/hyperframes-aws/video05-shorts/plan.md、sources.md
- 見せたい図（KB）: diagrams/set33-q7-vgw-vpn-single-tunnel.drawio.svg、diagrams/set33-q7-tgw-vpn-ecmp.drawio.svg

## 参照箇所

- KB sets/2026-12-18-set33.md の Q7
- 勉強DB questions 103
- KB topics/transit-gateway.md、topics/site-to-site-vpn.md

## 台本の主張と根拠

| 台本の主張 | 根拠 |
|---|---|
| Site-to-Site VPN の標準のトンネル1本あたりの帯域は最大 約1.25 Gbps | 問題文、https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html （"Maximum bandwidth per standard VPN tunnel Up to 1.25 Gbps"）。Large Bandwidth Tunnel（最大 5 Gbps、Transit Gateway か Cloud WAN の VPN のみ）は扱わない |
| 接続1本にはトンネルが2本できる | https://docs.aws.amazon.com/vpn/latest/s2svpn/ |
| 仮想プライベートゲートウェイでは使われるのは1本だけで、ECMP は使えず、接続を増やしてもトンネルを束ねられない | https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-route-priority.html （"one tunnel across all Site-to-Site VPN connections on the gateway will be selected." "ECMP is not supported ... on a virtual private gateway."） |
| Transit Gateway に VPN を接続して ECMP を使う。動的ルーティングが必要 | https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html |
| ECMP は、同じコストの複数の経路に通信を分ける仕組み | 勉強DB 103 の解説（用語の一般的な意味） |
| 接続2本ならトンネルは4本、計算上は合計で約5 Gbps | 1.25 × 4 の計算。公式に「接続2本で約5 Gbps」と書いた記述はないので「計算上」とした |
| Transit Gateway は、複数の VPC とオンプレミスを、まとめてつなぐハブとしても使う（c08、2026-12-23 に足した一言） | https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html （"AWS Transit Gateway is a network transit hub used to interconnect virtual private clouds (VPCs) and on-premises networks."）。同じ VPN 接続を複数の VPC につなぐなら Transit Gateway を使うよう勧める記述: https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html （"To connect the same Site-to-Site VPN connection to multiple VPCs, we recommend that you explore using a transit gateway instead."） |

## 足した一言（2026-12-23）

- c08 を外したことで audio_query の合計が 50.7 秒になり、script_check の尺のエラーが出ていた。公式で確かめられる実務寄りの一言として c08「ハブとしても使う」を足した。外した「1つの流れ」の主張は戻していない。
- 読み: VPC は VOICEVOX用で「ブイピーシー」（s11 と同じ）。VOICEVOX用を「トランジットゲートウェイは、複数のブイピーシーと、」にすると、英字と空白のままより区切りが減って約 1.6 秒短い。カナで確認、耳では未確認。

## 外した主張

- v1 の c08「なお、1つの通信の流れは、トンネル1本を通るとされます。」「大きな帯域が要るのは、流れがたくさんあるときです。」は、公式ドキュメントで確かめられていないため、v1.1 から外したままにした（2026-12-23 の戻しでも同じ）。

## 尺の測り方

- VOICEVOX 0.26.2 の audio_query で、各行の VOICEVOX用テキストの長さを測って合計した（音声は合成していない）。hook はささやき（id 22）1.32 倍、ほかはノーマル（id 3）1.32 倍。
- 行の秒目安は、この測定値を 0.1 秒単位に丸めたもの。
- 測るスクリプト: /workspace/hyperframes-aws/video05-shorts/measure_short.py、sync_timing.py（v1 と同じ、audio_query の値で推定秒を書く）
