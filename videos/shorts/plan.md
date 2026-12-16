# ショートの候補 v1

- 更新日: 2026-12-16

| 候補 | 元動画 | 元シーン | 一言でいうと | なぜ山場か | 見せたい図 |
|---|---|---|---|---|---|
| A | video02-passrole-v2 | p02、p04、p05、p07 | ロールに「なる」のは AssumeRole、「渡す」のは PassRole | 全体の軸で、混同すると全問に効く | 人がロールになる流れと、開発者が EC2 にロールを渡す流れの対比 |
| B | video02-passrole-v2 | p03、q01d1、q01d2 | 権限ポリシーと信頼ポリシーは別もの | JSON が同じ見た目なので混乱しやすい | 2 つのポリシーの書く要素と確認タイミングの対比 |
| C | video02-passrole-v2 | p04、p05、q02d4、q02d5 | PassRole は渡す人のポリシーに書く | EC2 起動の AccessDenied で実務に直結する | 開発者の権限ポリシーとロールの信頼ポリシーの左右図 |
| D | video02-passrole-v2 | q04a、q04d1、q04d2 | 外部 ID は「誰の依頼か」を見分ける | 混乱した代理問題が図で一発で分かる | SaaS、顧客 A、顧客 B の 3 アカウント図 |
| E | video02-passrole-v2 | q05b、q05d1 | ABAC はタグの一致で許可する | ポリシーを増やさない実務性が高い | 人の project タグと EC2 の project タグが一致する図 |
| F | video02-passrole-v2 | q03b、q03d1 | MFA は aws:MultiFactorAuthPresent で見る | Deny＋BoolIfExists の注意点が試験向け | Allow 型と Deny 型の 2 枚カード |
| G | video02-passrole-v2 | q02d3 | terraform apply では実行側の PassRole が効く | PowerUserAccess で失敗する実務のつまずき | CI ロール → terraform apply → Lambda 実行ロールの流れ |
| H | video02-passrole-v2 | q04d3 | Principal は名指し、Condition は条件で絞る | 外部 ID・ABAC・組織単位の指定につながる | Principal と Condition の使い分け表 |
| I | video02-passrole-v2 | p05、q02d5 | 信頼ポリシーに開発者は書かない | 誤選択肢 A の危険性が分かる | サービスだけが書かれた信頼ポリシーと、開発者を入れた NG 例 |

## 選んだ 5 本

- s01-assume-vs-passrole: 候補 A
- s02-trust-vs-permission: 候補 B
- s03-passrole-placement: 候補 C
- s04-external-id: 候補 D
- s05-abac-tags: 候補 E

## ネットワーク系パイロット

- s06-interface-endpoint-eni: video04-vpc-network-basics の q11 を元に、インターフェイス型 VPC エンドポイントがサブネットに ENI を作り、SG とプライベート DNS で使うことを確認する。簡略アーキ図（VPC・サブネット・ENI・EC2・SSM・通信矢印）を Shorts 用の縦配置に組み替える試作。

## 追加で作る残り候補

- s07-mfa-condition: 候補 F
- s08-terraform-passrole: 候補 G
- s09-principal-vs-condition: 候補 H
- s10-trust-policy-service-only: 候補 I
