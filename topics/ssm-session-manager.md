---
slug: ssm-session-manager
title: 踏み台なしのインスタンス接続（Session Manager）
domain: ネットワークセキュリティ
---

# 踏み台なしのインスタンス接続（Session Manager）

## 仕組みの要点
- Session Manager（AWS Systems Manager の機能）は、インスタンス上の SSM Agent が ssm / ssmmessages / ec2messages のエンドポイントへ **外向き** の HTTPS（443）でつなぎ、その接続の上でシェルを中継します。インスタンスの aws_security_group（セキュリティグループ）に受信ルールは不要で、SSH の鍵も使いません。
- インスタンス側に必要なもの：SSM Agent（Amazon Linux 2 / 2023 などには入っています）と、AmazonSSMManagedInstanceCore を付けた aws_iam_instance_profile（インスタンスプロファイル）。
- NAT のないプライベートサブネットでは、com.amazonaws.<リージョン>.ssm / ssmmessages / ec2messages のインターフェイス型エンドポイント（aws_vpc_endpoint、vpc_endpoint_type = Interface、private_dns_enabled = true）が必要です。エンドポイントの SG でインスタンスからの 443 を許可します。ログを S3 に出すなら S3 のゲートウェイ型エンドポイントも置きます。
- 誰が入れるかは IAM の ssm:StartSession（セッションを開始する権限）で決めます。Condition の ssm:resourceTag/<キー> でインスタンスのタグごとに絞れます。
- 記録：開始・終了の API は CloudTrail（StartSession / TerminateSession）。セッション中の入力と出力は、aws_ssm_document（SSM ドキュメント）の SSM-SessionManagerRunShell（document_type = Session）で s3BucketName / cloudWatchLogGroupName を指定して保存します。
- 似た選択肢：aws_ec2_instance_connect_endpoint（EC2 Instance Connect エンドポイント）は、パブリック IP なし・鍵の配布なしで SSH / RDP できますが、インスタンスの SG にエンドポイントからの 22 番（または 3389 番）の受信ルールが必要です。踏み台の aws_instance（EC2）は 22 番の受信ルール・鍵の管理・パッチ当てが残ります。

## よく混同する点・勘太さんの誤答傾向
- 2026-12-06 の Set 27 Q3 で、セッション中のコマンドの保存先として C（aws_cloudtrail（CloudTrail の証跡）のデータイベント）を選びました（正解は D）。CloudTrail が記録するのは StartSession / TerminateSession などの API 呼び出しです。データイベントの対象は S3 のオブジェクト操作や Lambda の実行などで、インスタンスの中で打ったコマンドは含まれません。コマンドの入出力は、aws_ssm_document（SSM ドキュメント）の SSM-SessionManagerRunShell で s3BucketName / cloudWatchLogGroupName を指定して保存します。
- 先回りの注意：通信はエージェントからの外向きなので、「SG で 443 の受信を開ける」は不要です。22 番も使いません。
- 2026-12-06 に Session Manager 一式を「苦手部門」と自己申告しています（Set 27 は 4/5、誤答は Q3 のみ）。

## 実際の会社だと
Okta → IAM Identity Center で本番アカウントの運用用の許可セットに入り、`aws ssm start-session --target i-xxxx` やコンソールの「接続」でインスタンスに入ります。踏み台サーバーを廃止して 22 番の穴と鍵の配布をなくし、セッションログはログ集約アカウントの S3 に送って監査に使います。開発者の許可セットには Env=dev の条件付き ssm:StartSession だけを入れ、本番への接続は運用担当のグループに限ります。

## 出題履歴
<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-12-05 | [Set 27 Q1](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
| 2026-12-05 | [Set 27 Q2](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
| 2026-12-05 | [Set 27 Q3](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ❌（C→D） |
| 2026-12-05 | [Set 27 Q4](../sets/2026-12-05-set27.md) | 踏み台なしのインスタンス接続（Systems Manager Session Manager、ssm 系インターフェイス型エンドポイント、EC2 Instance Connect エンドポイント） | ⭕ |
<!-- AUTO:history:end -->

## 図
作るなら：プライベートサブネットの EC2（SSM Agent、受信ルールなしの SG）→ 外向き 443 → ssm / ssmmessages / ec2messages のインターフェイス型エンドポイント → Systems Manager。左側に Okta → Identity Center → 許可セット → start-session の流れ、下にセッションログが S3 / CloudWatch Logs へ、StartSession が CloudTrail へ流れる線を描きます。比較として、踏み台＋22 番の構成を小さく並べます。

## 関連トピック
- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](vpc-endpoints.md)：NAT なしのサブネットでは ssm / ssmmessages / ec2messages のインターフェイス型エンドポイントが必要
- [セキュリティグループとネットワーク ACL](security-groups-nacl.md)：Session Manager はインスタンスの受信ルールが不要。エンドポイント側の SG で 443 を許可
- [IAM ロールとインスタンスプロファイル](iam-roles.md)：AmazonSSMManagedInstanceCore を付けたインスタンスプロファイルが必要
- [NAT ゲートウェイ](nat-gateway.md)：NAT 経由でも SSM に届くが、閉じた VPC ではエンドポイントで代える
- [AWS CloudTrail（API の操作履歴）](cloudtrail.md)：StartSession は記録されるが、セッション中のコマンドは記録されない
- [フェデレーションと IAM Identity Center](identity-federation.md)：許可セットごとに ssm:StartSession の範囲を分ける
