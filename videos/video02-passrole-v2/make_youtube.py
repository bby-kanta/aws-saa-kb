import json, re
b = json.load(open("project/timeline.built.json"))
pl = json.load(open("bgm_playlist.json"))
st = json.load(open("sting_plan.json"))
TITLE = "サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所"
ch = "\n".join(f'{c["mmss"]} {c["title"]}' for c in b["chapters"])
credits = pl["credits_text"].strip() + "\n" + st["credit"]
desc = f"""EC2 や Lambda に IAM ロールを付けるとき、必要なのは AssumeRole ではなく iam:PassRole です。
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
{ch}

▼ クレジット
VOICEVOX:ずんだもん
{credits}

▼ 参考（AWS 公式ドキュメント）
・アイデンティティベースポリシーとリソースベースポリシー: https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html
・Principal 要素: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html
・IAM の条件キー: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
・混乱した代理問題: https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html
・信頼ポリシーと IAM ロール: https://aws.amazon.com/blogs/security/how-to-use-trust-policies-with-iam-roles/
・IAM ロールの信頼ポリシーの動作更新: https://aws.amazon.com/blogs/security/announcing-an-update-to-iam-role-trust-policy-behavior/

#AWS #SAA #IAM #PassRole #AssumeRole #AWS認定
"""
assert not re.search(r"(?<![/A-Za-z0-9_])(セット|set)\s*[0-9０-９]+(?![A-Za-z0-9_])", desc + TITLE, re.I)
open("youtube_description.txt", "w").write(desc)
md = f"""# YouTube 公開準備 — video02 v2

- 動画ファイル: renders/video02_v2_full.mp4
- サムネイル: thumbnail.png
- 公開設定: **公開**でアップ。子ども向けではない。再生リストなし

## タイトル

{TITLE}

## 説明文

{desc}"""
open("youtube.md", "w").write(md)
print(ch)
print("desc chars", len(desc))
