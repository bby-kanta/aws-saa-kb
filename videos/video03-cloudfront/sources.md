# video03 ソース調査メモ（CloudFront）

調査日: 2026-12-09 00:20〜（Asia/Tokyo）
範囲: 読み取りのみ。企画・台本・音声・レンダーは未着手。他Botへの連絡と git push はしていない。
リポジトリ: `/home/box/study/aws-saa-kb` を `git pull origin main` 済み。最新（`827b4ca`）。
図Botでは、勘太さんの 2026/12/09 00:18「ALBの前段にCloudFront置く意味がわからないです。」への図2枚と、00:05「SSE-KMSで暗号化すると何が良いの？」への図2枚が**作成中**（まだKBに無い）。

---

## 候補のセット

- **本命: set 29（2026/12/07 23:00 出題、2026/12/08 21:22 採点）**。レッスン「CloudFront のオリジン保護とアクセス制限」。新しい問題 Q1〜Q5 がすべて CloudFront。結果は 8問中4問正解、新しい問題5問のうち **2/5**。
- Q6〜Q8 は「種別: review」（復習）で、CloudFront とは関係ない（Q6 RDS リードレプリカ ⭕、Q7 ASG ヘルスチェック ⭕、Q8 AWS Backup ❌）。
- ほかに CloudFront に触れるセット: set 18 Q2（オリジングループ、⭕）、set 21 Q5（CloudFront と WAF のスコープ、❌）、set 28 Q1（CloudFront 用 ACM のリージョン us-east-1、⭕）。どれもセットの主題ではないので、本編候補は set 29 だけ。

| # | 問題ID | 種別 | 論点（1行） | 正解 | 勘太さんの回答 |
|---|---|---|---|---|---|
| Q1 | 120 | lesson | CloudFront 経由だけで S3 を読ませる（OAC とバケットポリシー） | B | B ⭕。本人「B。でも他がダメな理由が不明。」（正解だが理由に自信なし） |
| Q2 | 121 | lesson | CloudFront を迂回した ALB への直接アクセスを防ぐ（マネージドプレフィックスリストとカスタムヘッダー） | D | A ❌。誤答メモ「Aを選んだ。Dと迷った」（A は OAC を ALB に使う案） |
| Q3 | 122 | lesson | 有料会員だけに配信する（署名付き Cookie と trusted_key_groups） | A | B ❌。誤答メモなし（B は各ファイルの署名付き URL） |
| Q4 | 123 | lesson | 国単位で配信を止める（geo_restriction と price_class の違い） | C | C ⭕。本人「C。でも、今回のテストだから選んだ感ある。」（正解だが自信なし） |
| Q5 | 124 | lesson | SSE-KMS のバケットを CloudFront から読む（OAI から OAC への移行と KMS キーポリシー） | B | A ❌。誤答メモ「CloudFrontにデクリプトの権限をつけると予想。S3につけるのは違和感があるが他も違いそう」（A は OAI に kms:Decrypt を許可する案） |

### つまづいた点（動画と宣伝ツイートの軸の候補）

1. **Q2**: OAC は ALB には使えない。ALB は SG の CloudFront 用マネージドプレフィックスリスト＋カスタムヘッダーで守る。図Botは「Q1、Q2、Q5 は全部『オリジンに CloudFront 以外から直接来られないようにする』問題で、S3 と ALB で守り方が違う」と整理している。
2. **Q3**: 「URL を変えたくない」なら署名付き Cookie。署名付き URL はファイルごとに URL が変わる。S3 の presigned URL は CloudFront を通らない。
3. **Q5**: OAI は SSE-KMS に対応しない。OAC に切り替え、バケットポリシー（s3:GetObject）とキーポリシー（kms:Decrypt）の両方で cloudfront.amazonaws.com を許可する。本人は「S3 につけるのは違和感」と言っていた。勉強Botは「復号は S3 がサーバー側でするが、許可する相手はどちらのポリシーでも CloudFront」と補足している。
4. **採点後の図Botでの質問（本人の言葉）**:
   - 2026/12/08 21:25「オリジンってそもそも何？」
   - 2026/12/08 21:36「aws_cloudfront_origin_access_control はCloudFrontから設定する？s3から設定する？」→ 両方で設定する
   - 2026/12/08 21:50「署名付きurlのインフラのフローがわからないのでurlとクッキーそれぞれ作って」
   - 2026/12/08 21:56「OAI とaws_cloudfront_origin_access_controlの違いが全然わからない」
   - 2026/12/09 00:05「SSE-KMSで暗号化すると何が良いの？」
   - 2026/12/09 00:18「ALBの前段にCloudFront置く意味がわからないです。」
5. Q1 と Q4 は正解だが、本人は自信がないと書いている。

---

## 「ひとまず復習は省いて良い」について

- 2026/12/07 20:46、勘太さんが勉強Botに「次のセットから 新しい問題5問＋復習3問（計8問）」を選び、「復習は復習と分かるようなページのデザインにはしておいて」と指示している。set 29 がこの形式の最初のセット。
- set 29 の出題文では、Q6 の前に「ここからは復習の問題です。」と入っている。問題ページも「新しい問題（Q1〜Q5）」と「復習（Q6〜Q8）」に分けてあり、復習の問題には「復習：初出は set ○○」の注記が付いている。
- set 29 の復習3問は RDS・ASG・AWS Backup で、CloudFront ではない。
- てつやとの会話に、CloudFront だけを扱う別の復習回や復習セットは見当たらない。復習の予定データ（data/due.json）では、set 29 Q2 と Q5 が 2026/12/09 期限の復習になっているが、まだ出題されていない（set 30 は 12/8 23:02 出題、未回答）。
- → **いちばんありそうなのは、set 29 の Q6〜Q8（復習パート）を動画に入れない、という意味**。ただし、勘太さん本人に確認していない。

---

## 提案するソース一覧（確認用）

URL は `https://github.com/bby-kanta/aws-saa-kb/blob/main/...`。

### セット本体（全問の問題文・正解・解説）と事前学習

- AWS SAA勉強Bot 2026/12/07 23:04 CloudFront の回（set 29）の事前学習「CloudFront のオリジンを守る、利用者を絞る」と、新しい問題5問＋復習3問の出題
  → 事前学習パート（冒頭）。1. S3 オリジンを OAC で、2. ALB オリジンを SG＋カスタムヘッダーで、3. 利用者を絞る方法の表（署名付き URL／Cookie／geo_restriction／price_class）
- AWS SAA勉強Bot 2026/12/08 21:22 セットの採点と Q1〜Q5 の即時解説、Q5 の補足（21:24）
  → 全問の正解 / 陥りやすいポイント
- GitHub [sets/2026-12-07-set29.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-12-07-set29.md)
  → 上と同じ内容の正本（問題・選択肢・正解・回答・誤答メモ・解説）
  - Q1: OAC で S3 を CloudFront 経由だけにする — B ⭕（他の選択肢がダメな理由は不明、と本人）
  - Q2: ALB への直接アクセスを SG のプレフィックスリスト＋カスタムヘッダーで止める — A ❌
  - Q3: 有料会員向け HLS は署名付き Cookie — B ❌
  - Q4: 国単位の制限は geo_restriction — C ⭕（自信なし）
  - Q5: SSE-KMS なら OAI → OAC、バケットポリシーとキーポリシーの両方 — A ❌
- [問題ページ（set 29）](https://cursor.com/canvas/store-b599d013-0b6d-46fd-8846-2769e83fbbe5/e0c4b6b3-f70a-449a-b510-05ebfeeeb5f6)（勉強Bot のページ。事前学習の図6枚、Q3・Q5 の解説用の図4枚）
  → 事前学習 / 解説の図の配置の参考

### 図Botの深掘り（採点後の質問）

- AWSの質問受付&図作成Bot 2026/12/08 21:25「オリジンってそもそも何？」の会話と図「オリジンとは」（21:32）
  → 事前学習の補強 / Q1・Q2・Q5 の土台（キャッシュヒット／ミス、複数オリジンの path_pattern）
- AWSの質問受付&図作成Bot 2026/12/08 21:36「OAC はCloudFrontから設定する？s3から設定する？」の会話と図「OAC は CloudFront 側と S3 側の両方で設定する」（21:38、属性名の修正 22:18）
  → Q1・Q5 深掘り（CloudFront 側は署名を付ける、S3 側は受け入れる）
- AWSの質問受付&図作成Bot 2026/12/08 21:50「署名付きurlのインフラのフローがわからない」の会話と、署名付き URL／Cookie のインフラの流れ図2枚（22:08、修正 22:06〜）
  → Q3 深掘り（①〜⑥ の手順、署名を確かめるのは CloudFront）
- AWSの質問受付&図作成Bot 2026/12/08 21:56「OAI と OAC の違いが全然わからない」の会話と、OAI／OAC の図2枚（22:09）
  → Q5 深掘り（旧方式と推奨、SSE-KMS などの違い）
- AWSの質問受付&図作成Bot 2026/12/09 00:05「SSE-KMSで暗号化すると何が良いの？」の会話（図2枚は作成中）
  → Q5 深掘りの補強（鍵の権限の層、CloudTrail の監査）
- AWSの質問受付&図作成Bot 2026/12/09 00:18「ALBの前段にCloudFront置く意味がわからないです。」の会話（図2枚は作成中）
  → Q2 深掘り／事前学習の補強（キャッシュ、エッジの TLS、WAF・Shield、パスでの振り分け、ALB 直接アクセスの遮断）
- AWSの質問受付&図作成Bot 2026/12/07 18:46「エッジロケーションってなに？」の会話と図（18:51）
  → 事前学習の補強（エッジとオリジン・リージョンの違い）

### ナレッジリポジトリ

- GitHub [topics/cloudfront-origin-protection.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/cloudfront-origin-protection.md)
  → 深掘りの中心（OAC の両側設定、署名付き URL／Cookie の流れ、OAI と OAC の比較表、図）。「よく混同する点・勘太さんの誤答傾向」は「まだ回答がありません」のまま（採点後の追記なし）
- GitHub [topics/cloudfront.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/topics/cloudfront.md)
  → エッジロケーションとは・オリジンとは。「ALB の前段に CloudFront を置く理由」は図Botが追記中
- GitHub [log/manual/2026-12-08.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/log/manual/2026-12-08.md)、[log/manual/2026-12-07.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/log/manual/2026-12-07.md)
  → 深掘りの経緯の要約
- GitHub 図（topics ページに掲載）:
  - 事前学習用6枚（2026/12/07、図Bot作）: [set29-pre-s3-oac](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-pre-s3-oac.drawio.svg)、[set29-pre-alb-origin-protect](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-pre-alb-origin-protect.drawio.svg)、[set29-pre-signed-url](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-pre-signed-url.drawio.svg)、[set29-pre-signed-cookie](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-pre-signed-cookie.drawio.svg)、[set29-pre-geo-restriction](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-pre-geo-restriction.drawio.svg)、[set29-pre-price-class](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-pre-price-class.drawio.svg)
  - 解説用4枚（2026/12/07、図Bot作）: [set29-explain-oai-sse-kms-ng](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-explain-oai-sse-kms-ng.drawio.svg)、[set29-explain-oac-sse-kms-ok](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-explain-oac-sse-kms-ok.drawio.svg)、[set29-explain-s3-presigned-bypass](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-explain-s3-presigned-bypass.drawio.svg)、[set29-explain-cloudfront-signed-cookie-path](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/set29-explain-cloudfront-signed-cookie-path.drawio.svg)
  - 深掘り用（2026/12/08、図Bot作）: [cloudfront-origin-basics](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/cloudfront-origin-basics.drawio.svg)、[oac-two-sided-setup](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/oac-two-sided-setup.drawio.svg)、[cloudfront-signed-url-flow](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/cloudfront-signed-url-flow.drawio.svg)、[cloudfront-signed-cookie-flow](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/cloudfront-signed-cookie-flow.drawio.svg)、[oai-basics](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/oai-basics.drawio.svg)、[oac-basics](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/oac-basics.drawio.svg)、[edge-location-basics](https://github.com/bby-kanta/aws-saa-kb/blob/main/diagrams/edge-location-basics.drawio.svg)（2026/12/07）

### 参考（本編の5問には含めない）

- GitHub [sets/2026-11-21-set18.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-11-21-set18.md)（Q2 オリジングループ ⭕）、[sets/2026-11-26-set21.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-11-26-set21.md)（Q5 CloudFront と WAF のスコープ ❌）、[sets/2026-12-06-set28.md](https://github.com/bby-kanta/aws-saa-kb/blob/main/sets/2026-12-06-set28.md)（Q1 CloudFront 用 ACM は us-east-1 ⭕）
  → 補強問題の候補にするならここから（深掘りが薄いときだけ）

---

## ギャップ・注意

- 事前学習レッスンは勉強Botの会話とページに本文がある。video02 のときに作ったナレーション用レッスンファイル（/home/box/study/narration/set08_passrole_lesson.md）のような CloudFront 版は無い。
- 図の VPC・サブネット・ENI（文字列で数えただけ。図は目で確認していない）:
  - サブネットのラベルがある: cloudfront-origin-basics、cloudfront-signed-url-flow、cloudfront-signed-cookie-flow、set29-pre-alb-origin-protect
  - サブネットのラベルが無い: set29-pre の残り（s3-oac、signed-url、signed-cookie、geo、price）、set29-explain 4枚、oac-two-sided-setup、oai-basics、oac-basics、edge-location-basics
  - 動画用に使う図は、企画段階で図Botに確認・描き直しを頼む候補。
- topics/cloudfront-origin-protection.md の「よく混同する点・勘太さんの誤答傾向」が未記入。
- 前の動画の後片付け: `/workspace/hyperframes-aws/video02/project/assets` は空（4KB）。完成 mp4・音声ファイルは video01・video02 に残っていない。video01（45MB）と video02（14MB）の renders/ に確認用フレーム・サムネ・ログ・コンタクトシートは残っている。

## 追加（2026/12/09 00:37 確認・虫眼鏡の更新分）
- AWSの質問受付&図作成Bot 2026/12/09 00:05「SSE-KMSで暗号化すると何が良いの？」（S3権限とは別に鍵の権限が増える、CloudTrailに復号記録 など。図は作成中）
- AWSの質問受付&図作成Bot 2026/12/09 00:18〜00:33「ALBの前段にCloudFront置く意味」→ 図2枚完成（/workspace/diagrams/alb-only.png、cloudfront-in-front-of-alb.png）、cloudfront.md に push（0028804, 4dea0b5）
  - 00:21 エッジで止める良さ（ALB・EC2に攻撃が届かない、DDoSをエッジで分散、オリジンを隠す）／CloudFrontの費用感
  - 00:26 WAFはCloudFront（グローバル）とALB（リージョナル）の両方に置ける。WCU 1500はWeb ACLごとなので分散できる
  - 00:31 WAFを2回通さない工夫（ルールのスコープダウン、ビヘイビアでS3とALBに振り分け など）
