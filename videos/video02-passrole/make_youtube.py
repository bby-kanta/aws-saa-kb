import json, re
b = json.load(open("project/timeline.built.json"))
pl = json.load(open("bgm_playlist.json"))
TITLE = "サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所"
ch = "\n".join(f'{c["mmss"]} {c["title"]}' for c in b["chapters"])
credits = pl["credits_text"].strip() + "\nBGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355"
desc = f"""EC2 や Lambda に IAM ロールを付けるとき、必要なのは AssumeRole ではなく iam:PassRole。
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
{ch}

▼ クレジット
VOICEVOX:ずんだもん
{credits}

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
"""
assert not re.search(r"セット\s*[0-9０-９]|[Ss]et\s*[0-9]", desc + TITLE)
open("youtube_description.txt", "w").write(desc)
md = f"""# YouTube 公開準備 — video02

- 動画ファイル: renders/video02_full.mp4
- サムネイル候補: renders/thumbnail_a.png（濃色・PassRole 大きく＋VPC 図）／ renders/thumbnail_b.png（なる vs 渡す の対比）
- 公開設定: **非公開**でアップ（公開・限定公開への切り替えは勘太さん本人）。子ども向けではない。再生リストなし
- アップロードは、勘太さんの確認のあと

## タイトル

{TITLE}

## 説明文

{desc}"""
open("youtube.md", "w").write(md)
print(ch)
