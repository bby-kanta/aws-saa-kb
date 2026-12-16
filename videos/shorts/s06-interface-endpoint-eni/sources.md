# s06-interface-endpoint-eni の根拠

## 元動画の参照箇所

- `videos/video04-vpc-network-basics/script.md`
  - q11a: プライベートサブネットの EC2 から SSM へインターネットに出ずに接続する問題
  - q11b: インターフェイス型はエンドポイントの ENI がサブネットにでき、SG はその ENI に付く。プライベート DNS でサービス名が ENI のプライベート IP に解決される
  - q11c: ルートテーブルの行が必要なのはゲートウェイ型で、インターフェイス型はローカルルートで届く
  - q11d1: ENI とセキュリティグループ
  - q11d2: プライベート DNS と VPC の DNS 設定
  - q11d3: ルートテーブルの行は要らない
  - q11d4: ゲートウェイ型との比較
  - q11d5: SSM Session Manager 用にインターフェイス型エンドポイントを置く実務例
  - sum: 「インターフェイス型は SG とプライベート DNS」のまとめ

## 元動画側の根拠

- `videos/video04-vpc-network-basics/sources.md`
- `topics/vpc-endpoints.md`
- `diagrams/` の VPC エンドポイント関連図
