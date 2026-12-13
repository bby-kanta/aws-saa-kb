---
slug: privatelink
title: AWS PrivateLink（エンドポイントサービス）
domain: ネットワークセキュリティ
---

# AWS PrivateLink（エンドポイントサービス）

## 仕組みの要点

- AWS::EC2::VPCEndpointService / aws_vpc_endpoint_service（エンドポイントサービス）を NLB の前に作ると、他のアカウントの VPC からインターフェイス型の aws_vpc_endpoint で非公開に接続してもらえます。
- 接続は利用者側から提供者側への一方向だけで、VPC 同士の CIDR が重なっていても使えます。VPC 全体をつなぐわけではありません。
- AWS サービス用のインターフェイス型エンドポイントも、同じ PrivateLink の仕組みで動いています。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-26 に、多数の顧客 VPC から1つのサービスだけに接続させる要件で VPC ピアリングを選びました。ピアリングは VPC 全体をつなぎ、CIDR の重複も許されません。「特定のサービスだけ」「多数の顧客」は PrivateLink です。
- 2026-12-03 の Set 25 Q3 は、インターフェイス型エンドポイントの通信条件を問う問題で、aws_route_table（ルートテーブル）へのルート追加が必要だと考えて誤答しました。混同の詳細は [VPC エンドポイント](vpc-endpoints.md) にあります。

## 実際の会社だと

SaaS 事業者が顧客に API を非公開で提供するとき、NLB ＋ エンドポイントサービスを公開し、顧客はインターフェイス型エンドポイントを作ります。社内でも、共通基盤アカウントの認証 API を各事業部の VPC に PrivateLink で提供します。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-25 | [Set 20 Q3](../sets/2026-11-25-set20.md) | AWS PrivateLink（エンドポイントサービス） | ❌（A→D） |
| 2026-12-01 | [Set 25 Q3](../sets/2026-12-01-set25.md) | インターフェイス型エンドポイントのセキュリティグループとプライベート DNS | ❌（B→A） |
| 2026-12-01 | [Set 25 Q5](../sets/2026-12-01-set25.md) | オンプレミスからの S3 プライベート接続（インターフェイス型エンドポイント） | ⭕ |
| 2026-12-08 | [Set 30 Q8](../sets/2026-12-08-set30.md) | AWS PrivateLink（エンドポイントサービス） | ⭕ |
| 2026-12-13 | [Set 32 Q5](../sets/2026-12-13-set32.md) | 別アカウントの VPC から検査用アプライアンスを使う（GWLB のエンドポイントサービスと allowed_principals） | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。
- 作るなら：提供者 VPC の NLB ＋ エンドポイントサービス ← 顧客 VPC のインターフェイス型エンドポイントの図（VPC ピアリングとの対比付き）

## 関連トピック

- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：インターフェイス型エンドポイントは PrivateLink の仕組み
- [Transit Gateway](transit-gateway.md)：サービス単位の公開か、VPC 同士の接続か
- [ELB の運用設定（NLB とターゲットグループ）](elb-nlb.md)：エンドポイントサービスの背後には NLB を置く
- [Gateway Load Balancer と検査用 VPC（GWLB エンドポイント・アプライアンスモード）](gateway-load-balancer.md)：GWLB もエンドポイントサービスで公開し、各 VPC に GWLB エンドポイントを作る
