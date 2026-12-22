---
slug: security-groups-nacl
title: セキュリティグループとネットワーク ACL
domain: ネットワークセキュリティ
---

# セキュリティグループとネットワーク ACL

## 仕組みの要点

- AWS::EC2::SecurityGroup / aws_security_group（セキュリティグループ）は ENI 単位で、許可ルールだけを書きます。ステートフルなので、戻りの通信は自動で許可されます。送信元に別のセキュリティグループを指定できます。
- AWS::EC2::NetworkAcl / aws_network_acl（ネットワーク ACL）はサブネット単位で、許可と拒否の両方を書けます。ステートレスなので、戻り通信（エフェメラルポート 1024〜65535）も明示的に許可が必要です。
- ネットワーク ACL はルール番号の小さい順に評価し、最初に一致したルールで決まります。
- 同じサブネット内の通信はネットワーク ACL を通りません。
- セキュリティグループもネットワーク ACL も L3/L4 の制御です。見えるのは IP とポートだけで、HTTPS の中身（S3 のバケット名など）は TLS で暗号化されているため見えません。S3 の IP は全バケットで共有されています。
- 拒否した場合は応答が返らずタイムアウトになります。403 AccessDenied は、エンドポイントポリシーや aws_s3_bucket_policy（バケットポリシー）、IAM など、API を受け取る側で拒否されたときに返ります。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-03 の Set 25 Q1 は正解でしたが、「aws_security_group（セキュリティグループ）でバケットを絞れそう」と迷いました。セキュリティグループも aws_network_acl（ネットワーク ACL）も、IP とポートでしか判定できず、S3 のバケット名は見えません。
- 2026-12-03 の Set 25 Q4 で、AccessDenied の原因をネットワーク ACL の拒否（D）と考えました。ネットワーク ACL で拒否された場合は応答が返らずタイムアウトになります。AccessDenied は aws_s3_bucket_policy（バケットポリシー）など、S3 側のポリシーで拒否されたときに返ります。
- 2026-12-05 の Set 26 Q5 は同じ問題の復習で、「分からない（未選択）」として 2 回連続の誤答になりました。前回選んだ D を外すには、エラーが AccessDenied ならネットワーク ACL ではなく S3 側のポリシーを疑う、という見分けを使います。

## 実際の会社だと

Web 層のセキュリティグループを DB 層のセキュリティグループの送信元に指定し、IP アドレスに依存しない構成にします。特定の攻撃元 IP を止めるときだけネットワーク ACL の拒否ルールを使います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-24 | [Set 19 Q1](../sets/2026-11-24-set19.md) | セキュリティグループのステートフル（戻り通信） | ⭕ |
| 2026-11-24 | [Set 19 Q2](../sets/2026-11-24-set19.md) | ネットワーク ACL による特定 IP の拒否 | ⭕ |
| 2026-11-24 | [Set 19 Q3](../sets/2026-11-24-set19.md) | セキュリティグループ同士の参照（送信元にグループを指定） | ⭕ |
| 2026-11-24 | [Set 19 Q4](../sets/2026-11-24-set19.md) | ネットワーク ACL のルール番号（小さい番号が優先） | ⭕ |
| 2026-11-24 | [Set 19 Q5](../sets/2026-11-24-set19.md) | 同一サブネット内の通信とネットワーク ACL | ⭕ |
| 2026-12-01 | [Set 25 Q4](../sets/2026-12-01-set25.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | ❌（D→C） |
| 2026-12-03 | [Set 26 Q5](../sets/2026-12-03-set26.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | ❌（未回答→C） |
| 2026-12-07 | [Set 29 Q2](../sets/2026-12-07-set29.md) | CloudFront を迂回した ALB への直接アクセスを防ぐ（マネージドプレフィックスリストとカスタムヘッダー） | ❌（A→D） |
| 2026-12-22 | [Set 34 Q6](../sets/2026-12-22-set34.md) | ゲートウェイ型エンドポイント経由のアクセスと送信元 IP の条件 | 未回答 |
<!-- AUTO:history:end -->

## 図

S3 のバケット名は HTTPS の中身にあり、セキュリティグループとネットワーク ACL からは見えません。拒否した場合はタイムアウトになり、AccessDenied は返りません。層ごとの見えるものと結果の違いは下図を参照してください。TLS の経路のどこで中身が取れるかは、[TLS と終端する場所（中身を取れる場所）](tls-termination.md) も参照してください。

![S3 ゲートウェイ型エンドポイントと L3/L4・L7 の判定](../diagrams/s3-gateway-endpoint-l3-l4-vs-policy.drawio.svg)

![TLS：どこで中身が取れるか（Session Manager と、ALB で終端するよくある Web 構成の比較）](../diagrams/tls-where-content-is-visible.drawio.svg)

- 作るなら（追加）：セキュリティグループ（ENI 単位）とネットワーク ACL（サブネット単位）の適用範囲の図


## 解説動画

Q2。ALB への直接アクセスを止めるため、ALB のセキュリティグループの送信元を CloudFront 用のマネージドプレフィックスリストにし、カスタムヘッダーをリスナールールで確かめる構成を扱っています。

- [S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問](../videos/video03-cloudfront/README.md)（[YouTube](https://youtu.be/NfkFAN2YpBQ)、公開、32:22）

## 関連トピック

- [VPC Reachability Analyzer](reachability-analyzer.md)：分析で止めている SG / NACL を特定する
- [VPC フローログ](vpc-flow-logs.md)：SG / NACL で拒否された通信は REJECT として記録される
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：インターフェイス型エンドポイントの SG で 443 を許可
- [S3 バケットポリシーと経路の制限](s3-bucket-policy.md)：ネットワーク ACL で拒否されるとタイムアウトになり、AccessDenied はバケットポリシー側の拒否
- [Site-to-Site VPN](site-to-site-vpn.md)：VPN が UP でも届かないときの確認先
- [AWS Network Firewall](network-firewall.md)：ドメインリストは TLS の SNI を見られる。セキュリティグループとネットワーク ACL は IP とポートだけを見る
- [Route 53 Resolver（ハイブリッド DNS）](route53-resolver.md)：インバウンドエンドポイントの SG で本社 CIDR からの UDP/TCP 53 を許可する
- [踏み台なしのインスタンス接続（Session Manager）](ssm-session-manager.md)：エージェントからの外向き 443 なので、インスタンスの受信ルールは不要
- [TLS と終端する場所（中身を取れる場所）](tls-termination.md)：SG / NACL は IP とポートだけを見る。中身は暗号を解く端点で取る
- [CloudFront のオリジン保護とアクセス制限（OAC・署名付き URL / Cookie・地理的制限）](cloudfront-origin-protection.md)：ALB のセキュリティグループの送信元に CloudFront 用のマネージドプレフィックスリストを使う
