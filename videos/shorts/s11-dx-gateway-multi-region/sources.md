# s11-dx-gateway-multi-region の根拠

- 元の問題: 復習問題（勉強DB 101、正解 D）。長尺には入れていない。
- 企画と根拠のまとめ: /workspace/hyperframes-aws/video05-shorts/plan.md、sources.md

## 参照箇所

- KB sets/2026-12-18-set33.md の Q6（問題文・選択肢・解説・「実際の会社だと」）
- 勉強DB /home/box/study/aws-saa.db の questions 101
- KB topics/direct-connect.md

## 台本の主張と根拠

| 台本の主張 | 根拠 |
|---|---|
| Direct Connect ゲートウェイはグローバルなリソース | https://docs.aws.amazon.com/directconnect/latest/UserGuide/direct-connect-gateways-intro.html （"A Direct Connect gateway is a globally available resource."） |
| 複数のアカウントの VPC にもつなげられる（c06-02 で追加） | https://docs.aws.amazon.com/directconnect/latest/UserGuide/direct-connect-gateways.html （"one or more VPCs in any account located in the same or different Regions"）、https://docs.aws.amazon.com/whitepapers/latest/aws-vpc-connectivity-options/aws-direct-connect.html |
| Private 仮想インターフェイスでつなぐと、どのリージョンの VPC にも届く | https://docs.aws.amazon.com/directconnect/latest/UserGuide/remote_regions.html |
| つなぐ相手は各 VPC の仮想プライベートゲートウェイ | 勉強DB 101 の解説、https://docs.aws.amazon.com/directconnect/latest/UserGuide/multi-account-associate-vgw.html |
| VPC ごとに専用線を引くとコストも手間も大きい | 勉強DB 101 の解説 |
| VPC ピアリングは VPC 同士の接続で、本社とはつなげない | 勉強DB 101 の解説、https://docs.aws.amazon.com/vpc/latest/userguide/vpc-peering.html |
| インターネットゲートウェイを経由するとインターネット経由になる | 勉強DB 101 の解説 |
| 実際の会社では、東京と大阪の開発・本番の VPC を、専用線を増やさずまとめて本社へつなぐ（c09） | 勉強DB 101 の解説と「実際の会社だと」（実務例） |

## 尺の測り方

- VOICEVOX 0.26.2 の audio_query で、各行の VOICEVOX用テキストの長さを測って合計した（音声は合成していない）。hook はささやき（id 22）1.32 倍、ほかはノーマル（id 3）1.32 倍。
- 行の秒目安は、この測定値を 0.1 秒単位に丸めたもの。
- 測るスクリプト: /workspace/hyperframes-aws/video05-shorts/measure_short.py、sync_timing.py（v1 と同じ、audio_query の値で推定秒を書く）
