# YouTube 公開準備 — video02 v2

- 動画ファイル: renders/video02_v2_full.mp4
- サムネイル: thumbnail.png
- 公開設定: **公開**でアップ。子ども向けではない。再生リストなし

## タイトル

サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所

## 説明文

EC2 や Lambda に IAM ロールを付けるとき、必要なのは AssumeRole ではなく iam:PassRole です。
「ロールになる」のと「ロールを渡す」の違い、権限ポリシーと信頼ポリシーの書き場所を、事前学習と全5問で整理する改訂版です。

この動画で分かること
・sts:AssumeRole と iam:PassRole の違い。誰がロールの権限で動くかの見分け方
・権限ポリシーと信頼ポリシーは同じ JSON の文法でも、付く場所と決めていることが違うこと
・PassRole は渡す人のポリシーに書き、Resource で渡せるロール、iam:PassedToService で渡し先のサービスを絞れること
・信頼ポリシーの Principal にはサービスを書き、開発者を入れると開発者がロールそのものになれること
・MFA を条件にする aws:MultiFactorAuthPresent と、BoolIfExists を使う Deny の型
・外部 ID（sts:ExternalId）で混乱した代理問題を防ぐ仕組み
・Principal に名指しする方法と、aws:PrincipalArn・aws:PrincipalOrgID・aws:SourceArn などを Condition で絞る方法の使い分け
・ABAC で aws:PrincipalTag とリソースタグの一致だけを許可する方法

構成図は VPC・サブネット・ENI 入りです（ゲートウェイ型は ENI なし）。

▼ チャプター
0:00 タイトル
0:10 事前学習：ロールに「なる」と「渡す」、2種類のポリシー
5:15 Q1：リソース側のポリシーにだけ書く要素は？
5:47 Q1 正解：C Principal
6:37 Q1 深掘り①：Principalが要るポリシー・要らないポリシー
7:28 Q1 深掘り②：権限ポリシーと信頼ポリシーの違い
9:04 Q2：EC2を起動できない。足りない権限は？
10:06 Q2 正解：B iam:PassRole
11:32 Q2 深掘り①：EC2に最初からロールは付いていない
12:10 Q2 深掘り②：渡したロールは使い続ける・EC2だけではない
13:39 Q2 深掘り③：Terraformのapplyで使われるPassRole
14:53 Q2 深掘り④：PassRoleは渡す人のポリシーに書く
15:49 Q2 深掘り⑤：信頼ポリシーに開発者は不要（着地）
17:38 Q3：MFAでサインインした人だけに許可するには？
18:23 Q3 正解：D aws:MultiFactorAuthPresent
19:29 Q3 深掘り：MFA条件の2つの型と注意点
20:41 Q4：他の顧客に自社のデータを読ませないには？
21:56 Q4 正解：A sts:ExternalId を必須にする
23:01 Q4 深掘り①②：外部IDなし（混乱した代理問題）と、あり
25:41 Q4 深掘り③：PrincipalとConditionの使い分け
27:44 Q5：プロジェクトが増えてもポリシーを書き換えない方法は？
28:45 Q5 正解：B タグの一致だけで許可する（ABAC）
29:34 Q5 深掘り：ABACのしくみ・タグの出どころ・注意点
30:54 まとめ

▼ クレジット
VOICEVOX:ずんだもん
BGM：鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
BGM：稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
BGM：鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
BGM：シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
BGM：いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
BGM：Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
BGM：ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
BGM：Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
BGM：ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355

▼ 参考（AWS 公式ドキュメント）
・アイデンティティベースポリシーとリソースベースポリシー: https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html
・Principal 要素: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html
・IAM の条件キー: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
・混乱した代理問題: https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html
・信頼ポリシーと IAM ロール: https://aws.amazon.com/blogs/security/how-to-use-trust-policies-with-iam-roles/
・IAM ロールの信頼ポリシーの動作更新: https://aws.amazon.com/blogs/security/announcing-an-update-to-iam-role-trust-policy-behavior/

#AWS #SAA #IAM #PassRole #AssumeRole #AWS認定
