# video02 v2 の根拠

v1 の根拠は [../video02-passrole/sources.md](../video02-passrole/sources.md) と [../video02-passrole/notes-passrole.md](../video02-passrole/notes-passrole.md)。v2 で足した主張の根拠は次のとおり（台本の §5 にも同じ内容）。

| 主張 | 根拠 |
|---|---|
| 信頼ポリシーはリソースベースポリシーでロールに1つ。権限ポリシーはアイデンティティベースで Principal を書かない | https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html 、https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html |
| Principal に名前の一部のワイルドカードは使えない。信頼ポリシーのロール ARN は固有 ID に置き換わり、作り直すと信頼が切れる | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html |
| Condition の aws:PrincipalArn は ARN の文字列で比べ、作り直した同名ロールも一致する | https://aws.amazon.com/blogs/security/how-to-use-trust-policies-with-iam-roles/ |
| aws:PrincipalOrgID で組織の全アカウントを指定できる | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html#condition-keys-principalorgid |
| aws:SourceArn でサービス間の混乱した代理を防ぐ | https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html |
| 同じアカウントで信頼ポリシーがロール ARN を名指しすれば、相手側の sts:AssumeRole の許可は要らない | https://aws.amazon.com/blogs/security/announcing-an-update-to-iam-role-trust-policy-behavior/ |
