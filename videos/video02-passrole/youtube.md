# YouTube 公開準備 — video02

- YouTube: https://youtu.be/-Q-4HKSpflQ（非公開、チャンネル: 燕プログラマー）
- サムネイル: 採用は b（なる vs 渡す の対比）。候補 a は濃色・PassRole 大きく＋VPC 図（thumbnail-src に残してある）
- 公開設定: **非公開**でアップ（公開・限定公開への切り替えは勘太さん本人）。子ども向けではない。再生リストなし
- アップ日: 2026-12-07（JST）

## タイトル

サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所

## 説明文

EC2 や Lambda に IAM ロールを付けるとき、必要なのは AssumeRole ではなく iam:PassRole。
AWS SAA レベルの 5 問を解きながら、「ロールに『なる』AssumeRole」と「ロールを『渡す』PassRole」の違いと、それぞれの権限をどこに書くのかを、事前学習から順に整理します。

この動画で分かること
・AssumeRole（自分がロールになる）と PassRole（サービスにロールを渡す）の違い
・EC2 には最初からロールが付いているわけではなく、起動する人が PassRole で渡していること（IMDS の一時的な認証情報、Lambda・ECS・Step Functions なども同じ）
・Terraform の apply で使われる PassRole と、AdministratorAccess / PowerUserAccess での違い
・PassRole は「渡す人のポリシー」に書く（Resource でロールを、iam:PassedToService でサービスを絞る）
・信頼ポリシーにはサービスだけを書き、開発者は入れない理由
・リソースベースポリシーの Principal、MFA の条件キー（aws:MultiFactorAuthPresent と BoolIfExists）、外部 ID（sts:ExternalId）と混乱した代理問題、ABAC（タグで権限を制御）

どの構成図も、VPC → サブネット → EC2／Lambda → ENI を描いて、どこに何が付くかが分かるようにしています。

▼ チャプター
0:00 タイトル
0:09 事前学習：PassRoleを中心にロールの使われ方
4:46 Q1：リソース側のポリシーにだけ書く要素は？
5:15 Q1 正解：C Principal
6:05 Q1 深掘り：Principalが要るポリシー・要らないポリシー
6:56 Q2：EC2を起動できない。足りない権限は？
7:55 Q2 正解：B iam:PassRole
9:20 Q2 深掘り①：EC2に最初からロールは付いていない
9:59 Q2 深掘り②：渡したロールは使い続ける・EC2だけではない
11:28 Q2 深掘り③：Terraformのapplyで使われるPassRole
12:42 Q2 深掘り④：PassRoleは渡す人のポリシーに書く
13:38 Q2 深掘り⑤：信頼ポリシーに開発者は不要（着地）
15:24 Q3：MFAでサインインした人だけに許可するには？
16:06 Q3 正解：D aws:MultiFactorAuthPresent
17:13 Q3 深掘り：MFA条件の2つの型と注意点
18:25 Q4：他の顧客に自社のデータを読ませないには？
19:37 Q4 正解：A sts:ExternalId を必須にする
20:42 Q4 深掘り：外部IDなし（混乱した代理問題）と、あり
23:21 Q5：プロジェクトが増えてもポリシーを書き換えない方法は？
24:20 Q5 正解：B タグの一致だけで許可する（ABAC）
25:09 Q5 深掘り：ABACのしくみ・タグの出どころ・注意点
26:25 まとめ

▼ クレジット
VOICEVOX:ずんだもん
BGM：ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
BGM：稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
BGM：鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
BGM：いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
BGM：Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
BGM：ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
BGM：Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
BGM：シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
BGM：鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355

▼ 参考（AWS 公式ドキュメント）
・サービスにロールを渡す権限（iam:PassRole）: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html
・EC2 の IAM ロール（インスタンスプロファイル）: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html
・サービスにアクセス許可を委任するロールの作成: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-service.html
・IAM と STS の条件キー（iam:PassedToService）: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_iam-condition-keys.html
・グローバル条件キー（aws:MultiFactorAuthPresent など）: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
・第三者が所有する AWS アカウントへのアクセス（外部 ID）: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html
・混乱した代理問題: https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html
・ABAC: https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction_attribute-based-access-control.html
・アイデンティティベースポリシーとリソースベースポリシー: https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_identity-vs-resource.html

#AWS #SAA #IAM #PassRole #AssumeRole #AWS認定
