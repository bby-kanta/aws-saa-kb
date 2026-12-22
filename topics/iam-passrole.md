---
slug: iam-passrole
title: iam:PassRole（サービスにロールを渡す権限）
domain: IAM・アクセス管理
---

# iam:PassRole（サービスにロールを渡す権限）

## 仕組みの要点

- EC2 や Lambda にロールを渡して起動するとき、操作する人には iam:PassRole（ロールを渡す権限）が必要です。Resource には渡すロールの ARN を書きます。
- EC2 にロールが最初から付いているわけではありません。起動する人（開発者）が、aws_iam_instance_profile（インスタンスプロファイル）を指定してロールを渡します。このときに iam:PassRole が必要です。
- sts:AssumeRole は、自分自身がそのロールになることです（スイッチロールなど）。iam:PassRole は、自分はロールにならずに、EC2 などのサービスへロールを渡すことです。
- PassRole がある理由は、権限の昇格を防ぐためです。この権限が無いと、自分より強いロールを EC2 に付けて起動し、そのインスタンス経由で強い権限を使えてしまいます。
- ロールの信頼ポリシーには、ロールを引き受けるサービス（ec2.amazonaws.com など）を書きます。開発者を書く場所ではありません。

## 起動後のロールと Terraform での PassRole（2026-12-07）

- 起動時に渡したロールは、そのあとずっとそのリソースが使い続けます。EC2 では、一時的な認証情報を IMDS（インスタンスメタデータサービス）から取得し、認証情報は自動で更新されます。インスタンスプロファイルを付け替えるときも、付け替える人に iam:PassRole が必要です。
- これは EC2 だけの話ではありません。ロールの ARN を指定してサービスに渡す操作では、どれも呼び出し側に iam:PassRole が必要です。例：Lambda の実行ロール（aws_lambda_function の role）、ECS のタスクロール / タスク実行ロール、Step Functions（aws_sfn_state_machine）、EventBridge Pipes / ルールのターゲット、CodeBuild、Glue。サービスリンクロールや、S3 のバケットポリシーのようなリソースベースポリシーでは、PassRole は不要です。
- Terraform では、terraform apply を実行するプリンシパル（開発者や CI のロール）に、設定するロールの ARN ごとに iam:PassRole が必要です。管理者向けの許可セットは iam:* を含むので通ります。PowerUserAccess には IAM の操作が無いので、AccessDenied になります。範囲を狭めるときは、Resource に渡してよいロールの ARN を書き、条件キー iam:PassedToService（例：lambda.amazonaws.com）を付けます。

## PassRole はどこに書くか

PassRole は「サービス側の設定」ではなく、**渡す人（開発者ロールや CI のロール）のアイデンティティポリシー**に書きます。ただし、それだけでは不十分です。渡されるロールの **aws_iam_role の assume_role_policy（信頼ポリシー）** にも、どのサービスが引き受けられるかを書きます。サービスがロールを使うには、この両方がそろっている必要があります。

**① 渡す側**（開発者ロールに付けるアイデンティティポリシー）では、誰が、どのロールを、どのサービスへ渡してよいかを決めます。

```json
{
  "Effect": "Allow",
  "Action": "iam:PassRole",
  "Resource": "arn:aws:iam::<アカウント ID>:role/app-*",
  "Condition": {
    "StringEquals": {
      "iam:PassedToService": [
        "lambda.amazonaws.com",
        "ec2.amazonaws.com"
      ]
    }
  }
}
```

- Resource は、渡してよいロールの ARN です（例：`app-*`）。
- 条件キー iam:PassedToService は、渡してよいサービスです。

**② 渡される側**（例：app-worker）の信頼ポリシーでは、どのサービスがこのロールを引き受けられるかを決めます。開発者は書きません。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

両方を満たしたときだけ、EC2 の起動は成功します。開発者の Resource が `role/app-*` だけのとき、AdminRole は名前が合わないので渡せません。

信頼ポリシーに開発者を書く必要はありません。書くのはサービス（例：`ec2.amazonaws.com`）だけです。信頼ポリシーは、誰が sts:AssumeRole でそのロールになれるかを決めます。開発者を Principal に足すと、その人が AppRole を直接引き受けられるようになります。これは Set 28 Q5 の選択肢 A であり、権限昇格のリスクがあります。人（IAM ユーザーやロール）を信頼ポリシーに書くのは、その人が自分でロールに切り替えるとき（クロスアカウントや運用ロール）だけです。その場合、切り替える側のアイデンティティポリシーに sts:AssumeRole も必要です。流れは下の図を参照してください。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-16 に「信頼ポリシーに開発者を追加する」と答えました。信頼ポリシー（誰が引き受けるか）と PassRole（誰が渡せるか）を混同しています。
- 2026-12-07：Set 28 Q5 で C（sts:AssumeRole）を選んだ（正解は B：iam:PassRole）。「EC2 には元から IAM ロールが紐づく」と思い、起動する側がロールを渡すことに気づかなかった、とのことでした。AssumeRole は自分がロールになる操作、PassRole はサービスにロールを渡す操作です。流れは下の図を参照してください。
- 2026-12-07：Set 28 Q5 のあと、「IAM はリソースを作るときから紐づいていると思っていた」「Terraform を実行する開発者に PassRole が付いているのか」と質問がありました。ロールは呼び出し側が ARN を渡して初めて付き、apply するプリンシパルに iam:PassRole が必要です。上の節と図を参照してください。
- 2026-12-07：「PassRole は IAM ごとに誰が渡せるかを書くのか、サービスごとに指定するのか」と質問がありました。渡す人のアイデンティティポリシーに iam:PassRole を書き（Resource と iam:PassedToService で範囲を決める）、渡されるロールの信頼ポリシーに引き受けられるサービスを書きます。両方必要です。上の「PassRole はどこに書くか」を参照してください。
- 2026-12-07：「信頼ポリシーに開発者のロールを指定する許可は不要なのか。Service だけでよいのか」と質問がありました。不要です。信頼ポリシーに書くのはサービスだけで、開発者を足すと本人が AppRole を直接引き受けられ、Q5 の選択肢 A になり、権限昇格のリスクがあります。人が入るのは自分でロールに切り替えるとき（クロスアカウントや運用ロール）だけで、そのときは sts:AssumeRole も必要です。上の「PassRole はどこに書くか」を参照してください。

## 実際の会社だと

dev アカウントでは、開発者のロールに「app- で始まるロールだけ PassRole 可」と書き、管理者用ロールを EC2 に付けて権限を広げることを防ぎます。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-16 | [Set 8 Q2](../sets/2026-11-16-set8.md) | iam:PassRole（サービスにロールを渡す権限） | ❌（A→B） |
| 2026-11-17 | [Set 10 Q5](../sets/2026-11-17-set10.md) | iam:PassRole（サービスにロールを渡す権限） | ⭕ |
| 2026-12-06 | [Set 28 Q5](../sets/2026-12-06-set28.md) | iam:PassRole（サービスにロールを渡す権限） | ❌（C→B） |
<!-- AUTO:history:end -->

## 図

![Q5：EC2 にロールを渡して起動する（iam:PassRole）](../diagrams/q5-passrole.drawio.svg)

Set 28 Q5（正解 B）：開発者に ec2:RunInstances と、AppRole の ARN だけに限定した iam:PassRole を付けます。起動する人がインスタンスプロファイル経由でロールを渡し、EC2 がそのロールを使います。ロールは EC2 に最初から付いているわけではありません。

![Terraform でリソースを作るとき、iam:PassRole が確認される](../diagrams/passrole-terraform-flow.drawio.svg)

terraform apply は、lambda:CreateFunction のように role にロールの ARN を付ける API 呼び出しになります。IAM は、呼び出し側にその ARN への iam:PassRole があるかを確認します。権限があれば作成に成功し、aws_lambda_function（Lambda 関数）は一時的な認証情報で、動いているあいだそのロールを使い続けます。権限が無いと AccessDenied になります。

![サービスがロールを使うには、両側のポリシーが必要](../diagrams/passrole-two-sided-check.drawio.svg)

渡す側のアイデンティティポリシー（iam:PassRole、Resource、iam:PassedToService）と、渡されるロール app-worker の assume_role_policy（信頼ポリシー）の両方を満たしたときだけ、EC2 の起動が成功します。AdminRole は Resource の app-* に合わないので、開発者は渡せません。信頼ポリシーに書くのはサービスだけで、開発者は不要です。開発者を足すと本人が sts:AssumeRole でロールを直接引き受けられ、Q5 の選択肢 A になり、権限昇格のリスクがあります。

## 解説動画

主題です。AssumeRole との違い、起動する人がロールを渡すこと、Terraform の apply、権限の書き場所（渡す人のポリシーと信頼ポリシー）を、事前学習から全5問まで通して整理しています。

- [サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所](../videos/video02-passrole-v2/README.md)（[YouTube](https://youtu.be/Was1xjUdi5g)、公開、32:03。旧版: [youtu.be/-Q-4HKSpflQ](https://youtu.be/-Q-4HKSpflQ)）

## 関連トピック

- [IAM ロールとインスタンスプロファイル](iam-roles.md)：ロールを EC2 や Lambda に渡すときの権限
- [権限境界（Permissions Boundary）](permissions-boundary.md)：PassRole と権限境界で権限の昇格を防ぐ

- [ECS と EKS（Kubernetes）の違い](ecs-vs-eks.md)：ECS のタスクロール・タスク実行ロールを ECS に渡すときにも iam:PassRole が必要
