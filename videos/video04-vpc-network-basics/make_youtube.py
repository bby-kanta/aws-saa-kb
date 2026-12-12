import json, re
b = json.load(open("project/timeline.built.json"))
pl = json.load(open("bgm_playlist.json"))
st = json.load(open("sting_plan.json"))
TITLE = "CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問"
ch = "\n".join(f'{c["mmss"]} {c["title"]}' for c in b["chapters"])
credits = pl["credits_text"].strip() + "\n" + st["credit"]
desc = f"""「10.0.0.0/16 から 10.0.10.0/24 を切り出す」「CIDR が重なると NG」と言われても、数字の何がかぶっているのか分からない。
そんな VPC ネットワークの基礎を、オリジナル問題と過去問の全 11 問で整理する特別回です。CIDR の例は /8・/16・/24 だけに絞り、数値を並べて OK と NG を比べます。

この動画で分かること
・CIDR の読み方（IP は 0〜255 の数字4つ、/ の数字は前から何個を固定するか）。/24 で使えるのは 256 − 予約5個 ＝ 251 個
・VPC の範囲をサブネットに切り分ける意味（AZ ごと・パブリックとプライベート）。VPC 自体は IP を持たず、IP を持つのは ENI
・ENI を持つサービス（EC2、RDS、ALB／NLB、インターフェイス型エンドポイント、NAT ゲートウェイ、Client VPN、Lambda の VPC 接続）と、持たないもの（ゲートウェイ型エンドポイントなど）
・ルートテーブル（サブネットごとに1つ、共有できる、紐づけがなければメインルートテーブル、ローカルルートといちばん細かい行が優先）
・CIDR の重複：サブネット同士、VPC 同士（ピアリング・Transit Gateway）、VPC と本社、Client VPN のクライアント CIDR の OK と NG
・Client VPN のクライアント CIDR と複数 AZ、AZ ごとの NAT ゲートウェイ、送信専用インターネットゲートウェイ（IPv6）
・ゲートウェイ型（S3）とインターフェイス型（SSM）の VPC エンドポイントの違い

構成図は VPC → サブネット → ENI まで描いています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。

▼ チャプター
{ch}

▼ クレジット
VOICEVOX:ずんだもん
{credits}

▼ 参考（AWS 公式ドキュメント）
・VPC の CIDR ブロック: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html
・サブネットのサイズ（予約される5つの IP）: https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html
・サブネットのルートテーブル: https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html
・ルートの優先順位: https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html
・VPC ピアリング: https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html
・Transit Gateway の VPC アタッチメント: https://docs.aws.amazon.com/vpc/latest/tgw/tgw-vpc-attachments.html
・NAT ゲートウェイ: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html
・プライベート NAT ゲートウェイ（重なるネットワーク）: https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/private-nat-gateway.html
・Client VPN: https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/what-is.html
・Client VPN と Transit Gateway: https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-tgw.html
・ゲートウェイ型エンドポイント: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
・PrivateLink の概念: https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html
・Lambda の VPC 接続: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html

#AWS #SAA #VPC #CIDR #サブネット #AWS認定
"""
assert not re.search(r"(?<![/A-Za-z0-9_])(セット|set)\s*[0-9０-９]+(?![A-Za-z0-9_])", desc + TITLE, re.I)
open("youtube_description.txt", "w").write(desc)
md = f"""# YouTube 公開準備 — video04

- 動画ファイル: renders/video04_full.mp4
- サムネイル: thumbnail.png
- 公開設定: **公開**でアップ。子ども向けではない。再生リストなし
- アップロードは、勘太さんの確認のあと

## タイトル

{TITLE}

## 説明文

{desc}"""
open("youtube.md", "w").write(md)
print(ch)
print("desc chars", len(desc))
