# video02 ソース調査メモ（セット8）

調査日: 2026-12-07（Asia/Tokyo）
範囲: 読み取りのみ。企画・台本・音声・レンダーは未着手。他Botへの連絡と git push はしていない。
リポジトリ: `/home/box/study/aws-saa-kb` を `git fetch` / `git pull origin main` 済み。既に最新（`55455cb`「信頼ポリシーに書くのはサービスだけで、開発者は不要と追記」）。

前動画の片付け: `video01/project/assets` は空。完成動画はアップ後に削除済み。`video01/renders/` に確認用フレーム・サムネ・ログが残っている（約29MB）。今回は調査のみのため消していない。

---

## セット8の要約

- 送信: 2026-11-16 00:06:03（JST）、mode=lesson、分野指定なし、採点済み。
- 5問（Q1は復習、Q2〜Q5は新規 coverage）。結果 **3/5**。
- 問題文・選択肢・正解・当時の回答は DB（`questions` / `set_items` / `answers`）と、下のセット記録ページが正本。

| # | 問題ID | 種別 | 論点（1行） | 正解 | セット8での回答 |
|---|---|---|---|---|---|
| Q1 | 11 | review | リソースベースポリシーにだけ書く要素は Principal | C | C ⭕（2026-11-16 00:06） |
| Q2 | 29 | coverage | EC2 起動で RunInstances はあるのに AccessDenied。追加で必要なのは iam:PassRole | B | A ❌（2026-11-16 00:09）。誤答メモ: 信頼ポリシーに開発者を追加と考えた |
| Q3 | 30 | coverage | 本番の TerminateInstances を MFA 済みに限る条件キーは aws:MultiFactorAuthPresent | D | D ⭕（2026-11-16 09:26） |
| Q4 | 31 | coverage | 監視 SaaS への AssumeRole で混乱した代理を防ぐのは sts:ExternalId | A | D ❌（2026-11-16 09:28）。権限境界と混同 |
| Q5 | 32 | coverage | プロジェクトが増えてもポリシーを書き換えずに、自分のタグの EC2 だけ触れるようにする（ABAC） | B | B ⭕（2026-11-16 09:34） |

### 今日（2026-12-07）の PassRole ミスはどこに入るか

**セット8の Q2 と同一問題（question_id=29）** が、今日のセット28の復習 Q5 として再出題された。別セットの別問ではない。

経緯:

1. 2026-11-16 セット8 Q2: A を選んで不正解（信頼ポリシーに開発者を足す、と考えた）
2. 2026-11-17 セット10 Q5（復習）: B で正解
3. 2026-12-07 19:43（JST）セット28 Q5（復習）: C（sts:AssumeRole）を選んで再ミス。「EC2 には元から IAM ロールが紐づく」と思い、起動する側が渡すことに気づかなかった、とのこと。勉強Botは「初出はセット8、セット10では正解、3週間空いて抜けた」と説明している。

今日のセット28自体は、新しい問題が Q1〜Q3（TLS / ACM）、復習が Q4（Resolver、これもミス）と Q5（PassRole）。動画の本編問題はセット8の5問を全部入れる前提。今日のミスはセット8 Q2 の深掘りを厚くする根拠になる。PassRole 用の補強問題は、同一問がすでにセット8に入っているので、原則は不要。

---

## 事前学習についてのギャップ（重要）

動画ルールでは、勉強Botの事前学習レッスンを冒頭に置く。しかし **セット8専用の5分レッスンは `lessons` テーブルに無い**。

- セット8の開始メッセージ（2026-11-16 00:06）は「お試し IAM 5問セット」で、レッスン本文なし。前回苦手の Principal 復習1問＋新論点4問、とだけ案内している。
- `lessons.id=8` は同日夜（21:26）の **SQS** レッスン（セット9用）。セット8のものではない。
- IAM の正式レッスンはセット8より前:
  - lessons.id=1（2026-11-12）「IAMの基本（ユーザー・グループ・ロール・ポリシー）」
  - lessons.id=4（2026-11-12）「ポリシーの種類と評価（アイデンティティベース／リソースベース／権限境界／条件キー）」
- `lessons` テーブルは topic / metaphor / taught_at のみで、本文は持たない。本文は勉強Botの会話側。

事前学習の候補（勘太さんの確認待ち）:

- A: 既存の lessons.id=1 と id=4 を冒頭に使う（セット8直前の正式レッスンだが、PassRole 自体は教えていない）
- B: セット8当日の誤答後解説（「なる」と「渡す」）と、今日の図Bot深掘りを再構成して事前学習にする（レッスンとしては未登録）
- C: ソース確認のあと、勉強Botに PassRole / AssumeRole / 信頼ポリシーを中心にした新しい5分レッスンを依頼する（今回は連絡していない）

---

## 提案するソース一覧（確認用）

使い先を末尾に付した。URL はすべて `https://github.com/bby-kanta/aws-saa-kb/blob/main/...`。

### セット本体（全問の問題文・正解・当時の解説）

- AWS SAA勉強Bot 2026/11/16 「お試し IAM 5問セット」（セット8）の出題・即時解説・3/5の結果まとめ  
  → 全問の問題文 / 正解 / 陥りやすいポイントの一次ソース
- GitHub [sets/2026-11-16-set8.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-11-16-set8.md)  
  → 上と同じ内容の正本（問題・選択肢・正解・回答・解説）

### 今日の PassRole 再ミス（セット8 Q2 と同一問）

- AWS SAA勉強Bot 2026/12/07 セット28の採点と、復習 Q5（PassRole）を C で再ミスした解説。初出はセット8、セット10では正解、と整理した会話  
  → Q2 の正解 / 陥りやすいポイント（今日の勘違い: AssumeRole と「ロールは最初から付いている」）
- GitHub [sets/2026-12-06-set28.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-12-06-set28.md)  
  → 今日の再出題記録（Q5 が question_id=29）
- GitHub [log/manual/2026-12-07.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/log/manual/2026-12-07.md)  
  → 今日の誤答と、その後の深掘り（Terraform、両側のポリシー、信頼ポリシーに開発者は不要）の要約

### 事前学習（候補。正式レッスンがセット8に無い）

- AWS SAA勉強Bot 2026/11/12 lessons.id=1「IAMの基本（ユーザー・グループ・ロール・ポリシー）」の会話  
  → 事前学習の候補（ロール・ポリシーの土台）
- AWS SAA勉強Bot 2026/11/12 lessons.id=4「ポリシーの種類と評価」の会話  
  → 事前学習の候補（Principal、条件キー。Q1 / Q3 / Q5 の土台）

### Q1（Principal）

- AWS SAA勉強Bot 2026/11/16 セット8 Q1 の解説  
  → Q1
- GitHub [topics/iam-policy-evaluation.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/iam-policy-evaluation.md)  
  → Q1 深掘り（リソースベースにだけ Principal がある、という要点。ABAC の記述もあり Q5 にも使う）
- GitHub [diagrams/iam-policy-evaluation-scp-identity-resource.drawio.svg](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/iam-policy-evaluation-scp-identity-resource.drawio.svg)  
  → Q1 図（2026-12-02。SCP / アイデンティティ / リソースベースの評価）
- 補足: この問の初出はセット3（不正解）、セット7でも「?」で不正解、セット8で初めて正解。セット7前後（2026/11/15）にも Principal の説明がある。

### Q2（PassRole）— 深掘りの主役。ここが最も厚い

- AWS SAA勉強Bot 2026/11/16 Q2 誤答のあとの「AssumeRole（なる）」と「PassRole（渡す）」の整理、IMDS、PassRole を書く場所の会話  
  → Q2 深掘り
- AWSの質問受付&図作成Bot 2026/12/07 セット28 Q5（同一問）の誤答深掘りと図。内容は、ロールは最初から付かない、Terraform apply 時の PassRole、渡す側のポリシーと信頼ポリシーの両方、信頼ポリシーには Service だけで開発者は不要  
  → Q2 深掘り / 図
- GitHub [topics/iam-passrole.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/iam-passrole.md)  
  → Q2 深掘り（今日追記済み。誤答傾向と JSON 例）
- GitHub [topics/iam-roles.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/iam-roles.md)  
  → Q2 深掘り（インスタンスプロファイル、信頼ポリシー）
- GitHub 図3枚（いずれも 2026-12-07、図Bot作）:
  - [diagrams/q5-passrole.drawio.svg](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/q5-passrole.drawio.svg)（起動時に PassRole で渡す流れ）
  - [diagrams/passrole-terraform-flow.drawio.svg](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/passrole-terraform-flow.drawio.svg)（Terraform apply での確認）
  - [diagrams/passrole-two-sided-check.drawio.svg](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/passrole-two-sided-check.drawio.svg)（渡す側と信頼ポリシーの両側）
  → Q2 図

同一問の復習（参考。本編の5問には含めない）:

- AWS SAA勉強Bot 2026/11/17 セット10 の復習で PassRole と外部IDがどちらも正解した会話
- GitHub [sets/2026-11-17-set10.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-11-17-set10.md)

### Q3（MFA 条件キー）

- AWS SAA勉強Bot 2026/11/16 セット8 Q3 の解説  
  → Q3
- GitHub [topics/root-user-mfa.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/root-user-mfa.md)  
  → Q3 深掘り（ページ主題はルートユーザーだが、`aws:MultiFactorAuthPresent` とセット8 Q3 の出題履歴がある）
- GitHub [topics/iam-policy-evaluation.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/iam-policy-evaluation.md)（条件キーの欄）  
  → Q3 深掘り
- ギャップ: `aws:MultiFactorAuthPresent` 専用の図は無い。当時正解しているので、深掘りは薄め。補強問題は必須ではない。

### Q4（外部ID・混乱した代理）

- AWS SAA勉強Bot 2026/11/16 Q4 誤答のあと、混乱した代理問題・Datadog・sts:ExternalId を続けて解説した会話（mermaid 図あり）  
  → Q4 深掘り（会話としては厚い）
- GitHub [topics/cross-account-access.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/cross-account-access.md)  
  → Q4 深掘り（権限境界と混同した、と明記）
- GitHub [topics/permissions-boundary.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/permissions-boundary.md)  
  → Q4 の誤答先（External ID の代わりにはならない）
- ギャップ: KB 側は「図はまだありません。作るなら：SaaS 事業者 → 顧客アカウントのロール（外部 ID 付き）の AssumeRole の流れ図」。勉強Bot会話の mermaid はあるが、図Botの drawio は未作成。確認後に図Botへ依頼する候補（今回は連絡していない）。

### Q5（ABAC）

- AWS SAA勉強Bot 2026/11/16 セット8 Q5 の解説  
  → Q5
- GitHub [topics/iam-policy-evaluation.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/iam-policy-evaluation.md)（ABAC / aws:PrincipalTag と aws:ResourceTag の節）  
  → Q5 深掘り
- ギャップ: ABAC 専用トピックも専用図も無い。当時正解。深掘りは薄め。ルールどおり問題自体は省かない。補強問題は、深掘りを主役にしきれないときだけ検討。

---

## その他のギャップ・注意

- 補強問題: PassRole は既存の Q2 の中で深掘りの主役にできる（今日の再ミスと図Botの図が厚い）ので、追加問は原則不要。薄いのは Q3 と Q5。
- オリジナル構成図のルール（VPC・サブネット・ENI 必須）: 既存の PassRole 図3枚は IAM の流れ図。動画用に構成図を描き直すなら、EC2 を置く VPC / サブネット / ENI を足す必要がある。ゲートウェイ型エンドポイントはこの題材では通常出てこない。
- 今日のセット28 Q4（Resolver）のミスはセット8の範囲外。本編には入れない。
- 勉強Bot・図Botの会話は SearchTranscripts / ReadTranscript で読めた（勉強Bot `e2be9f4c-6670-4118-8089-a0557b1eceb0`、図Bot `79301ca1-f723-4e48-aba5-b868dae711fb`）。
