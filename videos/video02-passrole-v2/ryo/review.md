# レビュー記録

- コンタクトシート: 43枚（全シーン、各5コマ）。ほかに beats 6枚、phone 6枚、seam montage 6枚（42か所分）を確認。
- 個別に開いたコマ: 16枚（修正前後の q02d3、p06、q04d1、q04d2 のズームを含む）。

| シーンid | OK または 直した | メモ（見たこと、直した内容） |
|---|---|---|
| ttl | OK | タイトルと副題、構成の3段階を確認。冒頭の無地は入りの演出。 |
| p01 | OK | iam:PassRole の大見出しと補足が読める。 |
| p02 | OK | AssumeRole の往復と会社の例が順に出る。 |
| p03 | OK | 権限ポリシーと信頼ポリシーの2カードが読める。 |
| p04 | OK | PassRole の流れ、赤い×、補足コードが重ならない。 |
| p05 | OK | 2か所の許可と誤り2件が順に出る。 |
| p06 | 直した | 等幅フォント内の日本語が豆腐になったため、フォントスタックへ Noto Sans JP を足して見直した。 |
| p07 | OK | 3行まとめが順に出る。 |
| brg | OK | 5問の題目とQ2の強調を確認。 |
| q01a | OK | 問題文と4択、選択肢の強調が読める。 |
| q01t | OK | カウントダウンが問題へ重ならず進む。 |
| q01b | OK | 正解Cと2つのポリシー例、誤り3件を確認。 |
| q01c | OK | ActionとPrincipalの違いが順に出る。 |
| q01d1 | OK | S3ゲートウェイ型、ENIなし、バケット側のPrincipalを確認。 |
| q01d2 | OK | Terraform風の2カードと3つの違いが読める。 |
| q02a | OK | 長い選択肢が4枚に収まり、強調が順に出る。 |
| q02t | OK | カウントダウンが問題へ重ならず進む。 |
| q02b | OK | 正解B、RunInstancesとPassRoleの矢印、信頼ポリシーを確認。 |
| q02c | OK | AssumeRole・信頼ポリシー・CreateRoleの誤り3件が順に出る。 |
| q02d1 | OK | EC2には最初ロールがなく、プロファイル指定で付く流れを確認。 |
| q02d2 | OK | IMDSと使い続けるサービスの一覧が読める。 |
| q02d3 | 直した | draw.io の日本語と、PassRoleが要るサービス一覧への寄り方を直し、個別コマで文字を確認。 |
| q02d4 | OK | PassRoleを書く場所と3つの絞り方、会社の例を確認。 |
| q02d5 | OK | 信頼ポリシーに開発者不要の対比、まとめ帯を確認。 |
| q03a | OK | 条件キーの問題文と4択が読める。 |
| q03t | OK | カウントダウンが問題へ重ならず進む。 |
| q03b | OK | 正解DとBool条件、誤り3件を確認。 |
| q03c | OK | SourceIp・RequestedRegion・PrincipalOrgIDとの違いが順に出る。 |
| q03d1 | OK | Allow/Denyの2型とIdP側で確認する注意、EC2の図を確認。 |
| q04a | OK | 長い問題文と4択が画面内に収まる。 |
| q04t | OK | カウントダウンが問題へ重ならず進む。 |
| q04b | OK | 正解A、ExternalIdのCondition、誤り3件を確認。 |
| q04c | OK | 権限境界・アクセスキー・Principal＋IPの誤りが順に出る。 |
| q04d1 | 直した | draw.io の日本語を直し、SaaS側・顧客側・S3への強調を個別コマで確認。 |
| q04d2 | 直した | draw.io の日本語を直し、ExternalIdの発行と流れの説明を個別コマで確認。 |
| q04d3 | OK | PrincipalとConditionの比較、3行の判断表、注意帯を確認。 |
| q05a | OK | ABACの問題文と4択が読める。 |
| q05t | OK | カウントダウンが問題へ重ならず進む。 |
| q05b | OK | 正解B、project=a/bへの可否の矢印を確認。 |
| q05c | OK | ARN列挙・アカウント分割・FullAccess監視の誤りが順に出る。 |
| q05d1 | OK | ABACの仕組み、セッションタグ、注意2件を確認。 |
| sum | OK | まとめの3行、信頼ポリシーとPassRoleの対比、Q1〜Q5の回収を確認。 |
| crd | OK | VOICEVOX、BGM、START!!、OpenTracksのクレジットを確認。 |

## 直せなかったこと・迷ったこと・懸念

なし。`hyperframes check` の警告は、説明に合わせた静止時間と補足ラベルの小さい文字が中心で、本文と字幕は台本へ同期している。

content_check: exit 0
overflow_check: exit 0
layout_check: exit 0
hyperframes check: エラー 0 件
