# YouTube 説明文（v5・制作済み）— video01

- 動画の URL: https://youtu.be/P4zVW7v3yrU（公開前。チャンネル「燕プログラマー」に非公開でアップ済み）
- 尺: 23:52（1920×1080、30 fps）
- サムネイル: `renders/thumbnail_v2.png`
- レンダー本体（mp4）と音声 wav、BGM 音源は、このリポジトリには含めていません

## タイトル

踏み台なしでEC2に入る｜セット27：Session Managerのつなぎ方・コマンド記録・権限

## 説明文

踏み台サーバーも、22番の受信ルールも、SSH鍵もなしで、プライベートサブネットの EC2 に入るには？
AWS SAA レベルの 5 問（勉強用の「セット27」）を解きながら、Session Manager の仕組みを事前学習から順に整理します。

この動画で分かること
・Session Manager が「外向きの 443 番」だけで EC2 に入れる理由（受信ルール 0 件・SSH 鍵なし）
・NAT のないサブネットで必要な ssm / ssmmessages / ec2messages のインターフェイス型 VPC エンドポイント（とプライベート DNS）
・EC2 Instance Connect エンドポイントとの違い（あちらは 22 番の受信ルールが必要）
・セッション中のコマンドを残す方法（SSM-SessionManagerRunShell → S3 / CloudWatch Logs）。CloudTrail のデータイベントでも残らない理由
・Traffic Mirroring は「送り先」ではなく ENI のパケットコピーで、TLS 化されていれば中身は読めないこと。「中身を見たいなら、TLS の終端で取る」
・ssm:StartSession と ssm:resourceTag で、チームごと・タグごとに入れる範囲を絞る方法
・S3 へは、課金機器を増やさずにゲートウェイ型 VPC エンドポイントで届く

どの図も、VPC → サブネット → EC2 → ENI を描いて、どこに何が付くかが分かるようにしています。

▼ チャプター
0:00 タイトル／事前学習：踏み台構成の3つの課題
0:42 事前学習：Session Managerの仕組み
1:36 事前学習：NATのないサブネットにはエンドポイント
2:19 事前学習：誰が入れるか、何を記録するか
2:56 事前学習：EC2 Instance Connectエンドポイントとの違い
3:25 事前学習：実際の会社だと
4:03 事前学習：3行まとめ
4:35 Q1：踏み台なしでEC2に入る構成は？
5:37 Q1 正解：C Session Manager
6:05 Q1 陥りやすいポイント：踏み台・EC2 Instance Connectエンドポイント
6:50 Q1 深掘り：外向きの接続だから、受信ルールが要らない
7:30 Q2：マネージドノードに出てこない原因は？
8:38 Q2 正解：B インターフェイス型エンドポイント3つ
9:16 Q2 陥りやすいポイント：ゲートウェイ型・受信ルール・22番
9:51 Q2 深掘り：3つのエンドポイントとプライベート DNS
10:51 Q3：コマンドの記録はどこに残す？
11:39 Q3 正解：D セッションログ
12:18 Q3 陥りやすいポイント：CloudTrail・フローログ・Traffic Mirroring
13:28 Q3 深掘り1：TLS とは
14:05 Q3 深掘り：Traffic Mirroring は送り先ではない／残すならセッションログ
15:31 Q3 深掘り：原則「TLSの終端で取る」・Web 構成・RDS
17:13 Q4：開発チームだけdevに入れるには？
18:21 Q4 正解：B リソースタグで絞る
18:53 Q4 陥りやすいポイント：セキュリティグループ・ID列挙・SCP
19:34 Q4 深掘り：人はIAMで、対象はタグで決める
20:10 Q5：プライベートからS3へ、課金機器なしで届くには？
21:12 Q5 正解：A ゲートウェイ型エンドポイント
21:36 Q5 陥りやすいポイント：NAT・インターフェイス型・Elastic IP
22:09 Q5 深掘り：課金と経路、セッションログの道
22:50 まとめ：5問の要点とTLS終端の原則

▼ クレジット
VOICEVOX:ずんだもん
BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355

▼ 参考（AWS 公式ドキュメント）
・Session Manager: https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html
・Systems Manager 用の VPC エンドポイント: https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html
・SSM Agent が入っている AMI: https://docs.aws.amazon.com/systems-manager/latest/userguide/ami-preinstalled-agent.html
・Session Manager のインスタンスプロファイル: https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-instance-profile.html
・Session Manager のアクセス制限の例（タグ）: https://docs.aws.amazon.com/systems-manager/latest/userguide/getting-started-restrict-access-examples.html
・セッションのログ記録: https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html
・セッションアクティビティの監査（CloudTrail）: https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-auditing.html
・EC2 Instance Connect エンドポイント: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-with-ec2-instance-connect-endpoint.html
・EC2 Instance Connect エンドポイントのセキュリティグループ: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/eice-security-groups.html
・インターフェイス型 VPC エンドポイント: https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html
・AWS サービスへの PrivateLink（プライベート DNS）: https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html
・ゲートウェイ型 VPC エンドポイント: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
・NAT ゲートウェイの料金: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html
・SCP: https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html
・CloudTrail のデータイベント: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html
・VPC フローログ: https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html
・Traffic Mirroring とは: https://docs.aws.amazon.com/vpc/latest/mirroring/what-is-traffic-mirroring.html
・ALB の HTTPS リスナー: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html
・RDS for PostgreSQL の SSL: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html

#AWS #SAA #SessionManager #SystemsManager #VPCエンドポイント #AWS認定

---

## メモ（説明欄には入れない）

- チャプター時刻は `project/timeline.built.json` の実測値。YouTube の条件（先頭 0:00・昇順・各10秒以上）を確認済み。説明欄用には Q3 の細かいシーンを5つにまとめ、カウントダウン（5秒）とつなぎ（brg・q3h）は前後のチャプターに含め、クレジット（6秒）は省略した。
- BGM はクレジット表記不要のライセンスだが、任意で表記している。OpenTracks の規約上、BGM を Content ID 等に登録しないこと。音源ファイル自体はこのリポジトリに置かない（入手先は `project/assets/bgm/opentracks/SOURCE.md`）。
- 図bot 資産（Identity Center・ポリシー評価・S3 ゲートウェイ型）を使う場面は、補助表示に限る（全画面にしない）。
