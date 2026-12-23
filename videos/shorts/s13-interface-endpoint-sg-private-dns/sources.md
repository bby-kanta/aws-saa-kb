# s13-interface-endpoint-sg-private-dns の根拠

- 元の問題: 復習問題（勉強DB 106、正解 A）。長尺には入れていない。
- 切り口: 「つながらないときの確認」を入口にする（企画の確認で決定）。
- 企画と根拠のまとめ: /workspace/hyperframes-aws/video05-shorts/plan.md、sources.md
- 内容が重なる既存ショート: KB videos/shorts/s06-interface-endpoint-eni/script.md

## 参照箇所

- KB sets/2026-12-18-set33.md の Q8
- 勉強DB questions 106
- KB topics/vpc-endpoints.md

## 台本の主張と根拠

| 台本の主張 | 根拠 |
|---|---|
| インターフェイス型のエンドポイントは、サブネットに ENI を作る | https://docs.aws.amazon.com/vpc/latest/privatelink/interface-endpoints.html |
| エンドポイントのセキュリティグループが EC2 からの 443 を許可しているか確認する | https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html （"must allow incoming connections on port 443 from the private subnet of the managed instance."） |
| プライベート DNS が有効か確認する。有効なら、サービス名が ENI のプライベート IP に解決される | 勉強DB 106 の解説、https://docs.aws.amazon.com/vpc/latest/privatelink/interface-endpoints.html |
| ルートテーブルに個別のルートは要らない。ENI は VPC の中にあり local ルートで届く | https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html （local ルートは VPC 内の通信の既定ルート）。「個別ルート不要」と直接書いた公式の記述は見ていない |
| 行を足すのは S3 と DynamoDB のゲートウェイ型 | 勉強DB 106 の解説、KB topics/vpc-endpoints.md |
| インターネットゲートウェイや NAT ゲートウェイは、インターネットに出るためのもの | 勉強DB 106 の解説、https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html |
| 実際の会社では、踏み台を置かず Session Manager で入るために、SSM 用のインターフェイス型エンドポイントを置く（c10） | 勉強DB 106 の「実際の会社だと」、KB topics/vpc-endpoints.md（実務例） |

## 尺の測り方

- VOICEVOX 0.26.2 の audio_query で、各行の VOICEVOX用テキストの長さを測って合計した（音声は合成していない）。hook はささやき（id 22）1.32 倍、ほかはノーマル（id 3）1.32 倍。
- 行の秒目安は、この測定値を 0.1 秒単位に丸めたもの。
- 測るスクリプト: /workspace/hyperframes-aws/video05-shorts/measure_short.py、sync_timing.py（v1 と同じ、audio_query の値で推定秒を書く）
