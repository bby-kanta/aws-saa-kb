# 企画書：AWS解説動画 第3弾（CloudFront）下書き

- 作成日: 2026-12-09（Asia/Tokyo）
- 段階: **企画の下書き**（勘太さんの OK 後に台本へ進む。この段階では台本・ナレーション・音声・レンダーはしない）
- 根拠メモ: [`sources.md`](sources.md)（勘太さん承認済み。末尾の「追加」を含む）、決定事項は [`build-notes.md`](build-notes.md)
- 形式の例: [`../video02/plan.md`](../video02/plan.md)
- セット番号は、タイトル・ナレーション・画面・概要欄に出さない（このファイル内の図のファイル名にだけ含まれる）。

## 方針

- 構成は **タイトル → 事前学習 → Q1〜Q5（問題文＋画面下端の5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット**。
- 問題は CloudFront の回の新しい問題 Q1〜Q5 をそのまま全部入れる。復習 Q6〜Q8（RDS リードレプリカ、ASG ヘルスチェック、AWS Backup）は入れない（勘太さん「復習は省いて良い」）。
- 事前学習は、勉強Botのレッスン「CloudFront のオリジンを守る、利用者を絞る」を使う。冒頭に、虫眼鏡の「エッジロケーションとは」「オリジンとは」を短く足して、用語の土台を作る（勘太さんが採点後に「オリジンってそもそも何？」と聞いていたため）。
- 軸は「**CloudFront 以外からオリジンに直接来られないようにする**」と「**CloudFront の入口で利用者を絞る**」の2本。
  - オリジンを守る：Q1（S3・OAC）、Q2（ALB・SG のプレフィックスリスト＋カスタムヘッダー）、Q5（SSE-KMS の S3・OAI→OAC）
  - 利用者を絞る：Q3（署名付き Cookie）、Q4（geo_restriction）
- つまづき：Q1（⭕ だが「他がダメな理由が不明」）、Q4（⭕ だが「今回のテストだから選んだ感」）、Q2 ❌（A を選び D と迷った）、Q3 ❌（B）、Q5 ❌（A。「S3 につけるのは違和感」）。
- 深掘りがいちばん厚いのは **Q2**（ALB の前段に CloudFront を置く意味、エッジで止める良さ、費用、WAF の WCU 分散、2回通さない工夫）。次に厚いのは **Q5**（OAI と OAC、SSE-KMS の良さ）。
- 補強問題は足さない（下の「補強問題」参照）。
- オリジナルの構成図には VPC・サブネット・ENI を必ず描く（ゲートウェイ型エンドポイントは ENI なし、インターフェイス型は ENI あり）。概念カード・コードカードは対象外。**既存の図は、目で見て確かめた結果、どれにも ENI が描かれていない**（下の図一覧）。

---

## タイトル案

形式は「主題（原則）｜どんな問題の動画か」。

| # | 案 | メモ |
|---|---|---|
| **1（推奨）** | **オリジンはCloudFront経由だけ、利用者は入口で絞る｜OAC・ALBの直接アクセス対策・署名付きCookieの5問** | レッスンの題「オリジンを守る、利用者を絞る」を原則の形にした。5問の2本の軸がそのまま入る |
| 2 | S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問 | オリジンごとの守り方の違い（Q1・Q2・Q5 と Q2 の誤答）を左に置く案。利用者を絞る Q3・Q4 が副題に埋もれる |
| 3 | CloudFrontを通さないアクセスを止める｜OACとOAI、署名付きURLとCookie、地理的制限の見分け方 | 見分けが主題の案。Q3 は「通さないアクセス」ではなく利用者の絞り込みなので、少しずれる |

---

## 章立てと想定尺

**想定尺は約26〜32分**（中央値およそ30分）。前回（PassRole）は 27:21 だった。今回は Q2 と Q5 の2か所が厚いので、少し長めになる見込み。

前回の実績：事前学習 4:37（レッスン約2,200字）、1問あたり 問題→正解→深掘り で約2〜8分半、まとめ約1分。今回のレッスン本文は見出しを除いて約1,400字なので、事前学習は前回より短め。

| 章 | 秒数目安 | 内容 | 主な図 |
|---|---:|---|---|
| タイトル | 10 | 採用したタイトル | タイトルカード |
| 事前学習 | 210〜270（約3分半〜4分半） | エッジとオリジン（短く）→ レッスン3節 → まとめ3行 | エッジロケーション、オリジンとは、S3 の OAC、ALB の守り方、利用者を絞る方法の表 |
| つなぎ | 8〜10 | 「では、この内容で5問です」 | なし |
| Q1 S3 を OAC で | 180〜220 | ⭕（自信なし）。ほかの選択肢がダメな理由と、OAC の両側設定 | S3 の OAC、OAC の両側設定 |
| **Q2 ALB への直接アクセス** | **420〜510（約7〜8分半）** | ❌。**いちばん厚い。** 12/09 の虫眼鏡の会話の順 | ALB の守り方、ALB のみ／前段に CloudFront（2枚）、WAF の2か所配置（新規） |
| Q3 有料会員向け HLS | 210〜260 | ❌。署名付き URL と Cookie の違い、S3 の presigned URL | 署名付き URL／Cookie の流れ（2枚）、presigned の迂回 |
| Q4 国単位の制限 | 160〜200 | ⭕（自信なし）。geo_restriction と price_class | 地理的制限、価格クラス |
| **Q5 SSE-KMS と OAI→OAC** | **300〜380（約5〜6分）** | ❌。OAI と OAC の違い、「S3 につける違和感」への答え、SSE-KMS の良さ | OAI では失敗／OAC なら成功（2枚）、SSE-KMS の2段階の権限 |
| まとめ | 60〜80 | レッスンの3行＋5問の一言 | まとめカード |
| クレジット | 8〜12 | VOICEVOX:ずんだもん、使った OpenTracks 曲（作曲者名）、図の出典 | クレジットカード |
| **合計** | **約1,570〜1,950秒（約26〜32分）** | | |

正解パートは、各問とも「START!!」を流し切ってから通常 BGM に戻す。上の秒数に含めている。

---

## 事前学習（タイトルの次、Q1 の前）

本文は勉強Botのレッスン（12/07 23:04）を使う。構成と要点は忠実に残し、ナレーション用に読みを整えるのは台本の段階で行う。

| 節 | 秒数目安 | 内容 | 図 |
|---|---:|---|---|
| 0 エッジとオリジン（追加・短く） | 30〜45 | エッジロケーションは世界中にある拠点。利用者は一番近いエッジへ行き、キャッシュがあればそこで返す。オリジンは、キャッシュに無いものを取りに行く元の場所（S3、ALB など） | エッジロケーションとは → オリジンとは |
| 導入 | 15 | CloudFront に WAF を付けても、オリジンに直接アクセスできれば WAF もキャッシュも通らない | オリジンとは（同じ図） |
| 1 S3 オリジンを CloudFront 経由だけにする | 50〜65 | OAC が SigV4 署名を付ける。バケットポリシーは cloudfront.amazonaws.com＋AWS:SourceArn。パブリックアクセスのブロックは有効のまま。SSE-KMS ならキーポリシーも。OAI は SSE-KMS 非対応。ウェブサイトエンドポイントは守れない | S3 オリジンで OAC を使う仕組み |
| 2 ALB オリジンへの直接アクセスを止める | 40〜55 | OAC は ALB に使えない。SG の送信元を CloudFront 用マネージドプレフィックスリストに。ほかの人の CloudFront も同じ IP 範囲なので、カスタムヘッダーをリスナールールで確認。CloudFront の WAF・地理的制限は直接アクセスには効かない | ALB オリジンを CloudFront 経由だけに絞る仕組み |
| 3 CloudFront の入口で利用者を絞る | 50〜65 | 表：署名付き URL（1ファイル、URL が変わる）／署名付き Cookie（多数のファイル、URL は変わらない）／geo_restriction（国単位）／price_class（制限ではない）。trusted_key_groups。S3 の presigned URL は CloudFront を通らない | レッスンの表をカードで。図は Q3・Q4 で使うので、ここでは出さないか小さく |
| 会社の例・まとめ3行 | 25〜30 | 1つのディストリビューションに S3 オリジンと ALB オリジンを並べる。まとめ3行 | まとめカード |

---

## Q1　S3 を CloudFront 経由だけで読ませる（正解 B、⭕ ただし理由に自信なし）

- 問題の要点: 公開している S3 バケットを、パブリックアクセスのブロックを全部有効にしたうえで、CloudFront を通したリクエストだけが読めるようにする。
- カウントダウン: 画面下端に5秒。
- 正解: B。OAC をオリジンに指定し、バケットポリシーで cloudfront.amazonaws.com に、AWS:SourceArn でこのディストリビューションに限って s3:GetObject を許可する。
- 勘太さんのつまづき: 「B。でも他がダメな理由が不明。」→ **深掘りは、ほかの選択肢を1つずつ切ること**を主役にする。

### 深掘り
1. **A（ウェブサイトエンドポイント＋Referer）**: ウェブサイトエンドポイントは公開が前提で、パブリックアクセスのブロックと両立しない。Referer は書き換えられる。
2. **C（CloudFront の IP 範囲を列挙）**: IP 範囲は変わる。IP で許可するバケットポリシーは公開ポリシー扱いになり、パブリックアクセスのブロックと両立しない。ほかの人の CloudFront からも読める。
3. **D（S3 のゲートウェイ型 VPC エンドポイント＋aws:SourceVpce）**: CloudFront のエッジは自社の VPC の中にないので、VPC エンドポイントは通らない。
4. **OAC は両側で設定する**（虫眼鏡 12/08 21:36）: CloudFront 側は OAC を作って origin_access_control_id で参照し、署名を付ける。S3 側はバケットポリシーで受け入れる。片方だけだと 403。作る順番は、ディストリビューション → その ARN をバケットポリシーへ。

- 補強問題: **不要**（ほかの選択肢の理由と両側設定で、深掘りは十分厚くなる）。
- 秒数: 問題＋CD 約45、正解＋START!! 約25、ポイント 約25、深掘り 約85〜125。合計 180〜220秒。

---

## Q2　ALB への直接アクセスを止める（正解 D、❌ A を選び D と迷った）　※最も厚い

- 問題の要点: CloudFront に WAF を付けているのに、攻撃者が ALB の DNS 名を見つけて直接アクセスし、WAF を通らずに来ている。ALB を CloudFront からの通信だけに絞る。
- カウントダウン: 5秒。
- 正解: D。ALB の SG の送信元を `com.amazonaws.global.cloudfront.origin-facing` にし、CloudFront が付けるカスタムヘッダーを ALB のリスナールールで確認する。
- 勘太さんのつまづき: 「Aを選んだ。Dと迷った」。A は OAC を ALB に使う案。**OAC は S3 などのオリジン用で、ALB は対象外。** S3 と ALB で守り方が違うことが核心。

### 深掘りの流れ（12/09 の虫眼鏡の会話の順）
| 段 | 秒数目安 | 内容 | 図 |
|---|---:|---|---|
| ① 正解の仕組みと、ほかの選択肢 | 60〜80 | プレフィックスリスト（AWS が自動更新）＋カスタムヘッダー（ほかの人の CloudFront を弾く）。A：OAC は ALB を対象にしない。B：日本の IP から直接来れば通る。C：地理的制限は CloudFront を通るリクエストにしか効かない | ALB オリジンを CloudFront 経由だけに絞る仕組み |
| ② そもそも、なぜ ALB の前段に CloudFront を置くのか | 60〜80 | 勘太さんの質問（12/09 00:18）。CloudFront なし：日本も海外も東京の ALB へ直接、TLS は東京で終端、攻撃は ALB に届いてから止まる。あり：近くのエッジで TLS 終端、キャッシュ、エッジから東京は AWS のネットワーク。利点4つ（キャッシュ、遅延の短縮、エッジでの WAF・Shield・地理的制限、パスでの振り分け） | CloudFront なし：ALB に直接 → CloudFront あり：前段に CloudFront |
| ③ エッジで止める良さ・費用感 | 50〜70 | 攻撃が ALB・EC2 に届かない（Auto Scaling の費用も増えない）。DDoS を多数のエッジで分散（Shield Standard）。オリジンを隠せる。費用：AWS オリジンから CloudFront への転送は無料、常時無料枠は月 1TB・1,000万リクエスト | ② の2枚目を再掲 |
| ④ WAF は CloudFront と ALB の両方に置ける（WCU の分散） | 60〜80 | CloudFront は CLOUDFRONT スコープ（us-east-1）、ALB は REGIONAL スコープ。WCU 1500 は Web ACL ごとなので、分ければ合計 3000。分け方の例。注意点3つ（ALB 側からは送信元が CloudFront の IP に見える → X-Forwarded-For、キャッシュヒットは ALB 側の WAF を通らない、両方通ると料金2回） | **新規**：WAF を2か所に置く図 |
| ⑤ WAF を2回通さない工夫 | 50〜70 | オリジンの設定だけでは避けられない（WAF は ALB に紐づく）。3つ：ルールのスコープダウン／ビヘイビアで S3 と ALB に振り分け／ALB の Web ACL をやめて CloudFront の1つにまとめ、直アクセスはプレフィックスリストとカスタムヘッダーで塞ぐ。会社では、まず CloudFront 側1つで始める | ④ の図を再掲、またはカード |
| ⑥ 着地 | 15〜20 | 前段に置いた CloudFront の WAF を効かせるには、ALB への直接アクセスを塞ぐ必要がある。それが Q2 の D | ALB の守り方 |

- 補強問題: **不要**（厚い）。
- 秒数: 問題＋CD 約45、正解＋START!! 約25、ポイント 約35〜45、深掘り 約295〜400。合計 **420〜510秒**。

---

## Q3　有料会員向け HLS は署名付き Cookie（正解 A、❌ B）

- 問題の要点: HLS（数百個の .ts と .m3u8）を、ログインした有料会員だけに一定時間配信する。各ファイルの URL は変えたくない。
- カウントダウン: 5秒。
- 正解: A。公開鍵とキーグループを trusted_key_groups に指定し、ログイン後にアプリが有効期限付きの署名付き Cookie を発行する。
- 勘太さんのつまづき: B（各ファイルの署名付き URL）を選んだ。誤答メモなし。

### 深掘り
1. **B がダメな理由**: 署名付き URL はファイルごとに URL が変わる。.m3u8 の中の数百個の .ts の URL も書き換えが要る。1つのファイル（PDF など）向き。
2. **流れで比べる**（虫眼鏡 12/08 21:50、図2枚）: ①〜⑥ は共通。違うのは ② アプリが返すもの（署名付き URL 1本／Set-Cookie 3つ）と ③ リクエストの仕方（署名付き URL／通常の URL＋Cookie 自動送信）。**署名を確かめるのは CloudFront。**
3. **C（S3 の presigned URL）**: S3 に直接届くので、CloudFront のキャッシュも WAF も使えない。URL も変わる。
4. **D（geo_restriction）**: 国単位で、会員かどうかは判別できない。
5. 会社の例: 動画の /videos/* だけに trusted_key_groups。Cookie のドメインは CloudFront のドメインと合わせる（app.example.com と cdn.example.com）。

- 補強問題: **不要**（流れ図2枚と presigned の比較で厚い）。
- 秒数: 問題＋CD 約45、正解＋START!! 約25、ポイント 約30、深掘り 約110〜160。合計 210〜260秒。

---

## Q4　国単位の制限は geo_restriction（正解 C、⭕ ただし自信なし）

- 問題の要点: 配信権の契約で、日本国内だけに配信する。日本以外にはエラー。追加のサービスや費用なし、設定だけで。
- カウントダウン: 5秒。
- 正解: C。restrictions の geo_restriction を whitelist、locations = JP にして、ほかの国には 403。
- 勘太さんのつまづき: 「C。でも、今回のテストだから選んだ感ある。」→ **price_class との違い**をはっきりさせる。

### 深掘り
1. **geo_restriction**: 利用者の IP から国を判定し、whitelist／blacklist で 403。追加料金なし。
2. **A（price_class）**: 使うエッジの範囲と費用の設定。範囲外の地域の利用者も、選んだ範囲の遠いエッジから配信されるので止まらない。
3. **B（Route 53 の位置情報ルーティング）**: 名前解決を変えるだけ。xxxx.cloudfront.net を直接使われると止められない。DNS リゾルバーの場所で判定するので正確でない。
4. **D（ALB の SG で日本の IP に絞る）**: ALB に届くのはエッジからの通信で、利用者の IP ではない。
5. 補足: パスごとの国制限やログを残したいなら WAF の地理一致ルール。

- 補強問題: **不要**（price_class との対比と、B・D を切る理由で足りる）。
- 秒数: 問題＋CD 約40、正解＋START!! 約25、ポイント 約25、深掘り 約70〜110。合計 160〜200秒。

---

## Q5　SSE-KMS のバケットを CloudFront から読む（正解 B、❌ A）　※2番目に厚い

- 問題の要点: OAI で S3 を読んでいる。既定の暗号化をカスタマー管理キーの SSE-KMS に変えたら、CloudFront 経由がすべて 403。SSE-KMS は続ける必要がある。
- カウントダウン: 5秒。
- 正解: B。OAI をやめて OAC に切り替え、バケットポリシー（s3:GetObject）とキーポリシー（kms:Decrypt）の両方で cloudfront.amazonaws.com を許可する（どちらも AWS:SourceArn で絞る）。
- 勘太さんのつまづき: 「CloudFrontにデクリプトの権限をつけると予想。S3につけるのは違和感があるが他も違いそう」。
  - 勉強Botの補足（12/08 21:24）：復号は S3 がサーバー側で行うが、**許可する相手はどちらのポリシーでも CloudFront**。「S3 につける」のではなく「S3 のバケットポリシーにも CloudFront を許可する」。

### 深掘り
1. **A がダメな理由**: OAI は SSE-KMS の復号に対応していない。キーポリシーに OAI を書いても読めない。C（origin shield）は復号と無関係。D（viewer_protocol_policy）は利用者と CloudFront の間の通信の設定で、復号はブラウザではしない。
2. **OAI と OAC の違い**（虫眼鏡 12/08 21:56）: 違いは、S3 から見て「誰がアクセスしてきたか」の表し方。OAI は専用ユーザー（Principal は "AWS"）、OAC はサービス（"Service": "cloudfront.amazonaws.com"＋AWS:SourceArn、SigV4 署名）。OAI ではできず OAC ならできること：SSE-KMS、2022年12月以降のリージョン、PUT/DELETE。
3. **SSE-KMS で何が良くなるか**（虫眼鏡 12/09 00:05）: S3 は既定で SSE-S3 で暗号化しているので、理由は暗号化そのものではない。S3 の権限とは別に**鍵の権限がもう1枚増える**。読むには s3:GetObject と kms:Decrypt の両方。CloudTrail に Decrypt の記録。鍵のローテーション、無効化、クロスアカウント制御。注意点：KMS の料金と上限（S3 バケットキーで減らせる）、OAI は非対応。
4. **「S3 につけるのは違和感」への答え**: 2段階の確認を図で見せる。① バケットポリシーで CloudFront に s3:GetObject → ② S3 が KMS にデータキーの復号を頼む → キーポリシーで CloudFront に kms:Decrypt。許可する相手はどちらも CloudFront。
5. 会社の例: セキュリティ部門が「カスタマー管理キーで暗号化」を必須にしたときに、OAI → OAC の移行が起きる。同じ apply でバケットポリシーとキーポリシーの両方に足す。

- 補強問題: **不要**（厚い）。
- 秒数: 問題＋CD 約45、正解＋START!! 約25、ポイント 約40、深掘り 約190〜270。合計 300〜380秒。

---

## 補強問題

| 問 | 深掘りの厚さ | 補強問題 |
|---|---|---|
| Q1 | ほかの選択肢の理由＋OAC の両側設定 | 不要 |
| Q2 | 12/09 の会話（前段に置く意味、エッジ、費用、WCU、2回通さない） | 不要 |
| Q3 | URL と Cookie の流れ2枚＋presigned | 不要 |
| Q4 | geo_restriction と price_class の対比＋B・D を切る理由 | 不要 |
| Q5 | OAI と OAC＋SSE-KMS の良さ | 不要 |

Q4 がいちばん薄いが、price_class の図と対比で深掘りの主役は作れる。足りないと判断したら、台本の段階で再提案する。

---

## まとめ

- レッスンのまとめ3行を先に唱える。
  - S3 オリジンは OAC と、cloudfront.amazonaws.com＋AWS:SourceArn のバケットポリシーで守る（SSE-KMS ならキーポリシーも）。
  - ALB オリジンは、SG の CloudFront 用プレフィックスリストと、カスタムヘッダーの確認で守る。
  - 利用者を絞るのは署名付き URL（1ファイル）／署名付き Cookie（多数のファイル）、国単位なら geo_restriction。price_class は制限ではない。
- つまづきへの一言ずつ：
  - Q1：Referer・IP 列挙・VPC エンドポイントでは「CloudFront 経由だけ」にならない。
  - Q2：OAC は ALB に使えない。前段に CloudFront を置いたら、直接アクセスを塞ぐ。
  - Q3：URL を変えたくないなら署名付き Cookie。
  - Q4：price_class は制限ではなく、使うエッジの範囲。
  - Q5：許可する相手はどちらのポリシーでも CloudFront。OAI は OAC に切り替える。
- クレジット：VOICEVOX:ずんだもん、実際に使った OpenTracks 曲（作曲者名）、図の出典。

---

## 図の一覧

すべて画像ファイルを目で見て確認した（文字列の検索ではない）。KB の SVG と /workspace/diagrams の元ファイルは、下の全図で同一だった。SSE-KMS の2枚は 12/09 00:46 に KB に push 済み（4a8c37f）。

| # | 図 | パス | 使う場面 | VPC | サブネット | ENI | 判断 |
|---|---|---|---|---|---|---|---|
| 1 | エッジロケーションとは | KB `diagrams/edge-location-basics.drawio.svg` | 事前学習0 | なし（リージョン枠のみ） | なし | なし | 描き直し（VPC・サブネット・ALB の ENI を足す） |
| 2 | オリジンとは | KB `diagrams/cloudfront-origin-basics.drawio.svg` | 事前学習0・導入 | あり | あり（パブリック・プライベート） | **なし** | 描き直し（ALB・EC2 に ENI） |
| 3 | S3 オリジンで OAC を使う仕組み | KB `diagrams/set29-pre-s3-oac.drawio.svg` | 事前学習1、Q1 | なし | なし | なし | 描き直し（自社 VPC を背景に描く。S3 は VPC の外）→ 確認点 |
| 4 | ALB オリジンを CloudFront 経由だけに絞る | KB `diagrams/set29-pre-alb-origin-protect.drawio.svg` | 事前学習2、Q2①⑥ | あり | あり（パブリック） | **なし** | 描き直し（ALB に ENI） |
| 5 | 署名付き URL の仕組み | KB `diagrams/set29-pre-signed-url.drawio.svg` | （使わない案） | なし | なし | なし | 流れ図（#10）で代える |
| 6 | 署名付き Cookie の仕組み | KB `diagrams/set29-pre-signed-cookie.drawio.svg` | （使わない案） | なし | なし | なし | 流れ図（#11）で代える |
| 7 | 地理的制限（geo_restriction） | KB `diagrams/set29-pre-geo-restriction.drawio.svg` | Q4 | なし | なし | なし | 描き直し（自社 VPC を背景に）→ 確認点 |
| 8 | price_class は使うエッジの範囲 | KB `diagrams/set29-pre-price-class.drawio.svg` | Q4 | なし | なし | なし | 概念図（エッジの範囲の説明）として流用可 |
| 9 | OAC は両側で設定する | KB `diagrams/oac-two-sided-setup.drawio.svg` | Q1 | なし | なし | なし | コード中心の図。描き直し（自社 VPC を背景に）→ 確認点 |
| 10 | 署名付き URL のインフラの流れ | KB `diagrams/cloudfront-signed-url-flow.drawio.svg` | Q3 | あり | あり（パブリック・プライベート） | **なし** | 描き直し（ALB・EC2 に ENI） |
| 11 | 署名付き Cookie のインフラの流れ | KB `diagrams/cloudfront-signed-cookie-flow.drawio.svg` | Q3 | あり | あり（パブリック・プライベート） | **なし** | 描き直し（ALB・EC2 に ENI） |
| 12 | S3 の署名付き URL は CloudFront を通らない | KB `diagrams/set29-explain-s3-presigned-bypass.drawio.svg` | Q3 | なし | なし | なし | 描き直し（アプリを VPC のサブネットに置き ENI）→ 確認点 |
| 13 | 署名付き Cookie なら CloudFront を通る | KB `diagrams/set29-explain-cloudfront-signed-cookie-path.drawio.svg` | （Q3 の予備） | なし | なし | なし | 流れ図（#11）と重複するので使わない案 |
| 14 | OAI では SSE-KMS を読めない | KB `diagrams/set29-explain-oai-sse-kms-ng.drawio.svg` | Q5 | なし | なし | なし | 描き直し（自社 VPC を背景に）→ 確認点 |
| 15 | OAC に切り替え、両方のポリシーで許可 | KB `diagrams/set29-explain-oac-sse-kms-ok.drawio.svg` | Q5 | なし | なし | なし | 描き直し（自社 VPC を背景に）→ 確認点 |
| 16 | OAI：旧方式 | KB `diagrams/oai-basics.drawio.svg` | Q5 | なし | なし | なし | コード中心。#14 と内容が重なるので使わない案 |
| 17 | OAC：推奨 | KB `diagrams/oac-basics.drawio.svg` | Q5 | なし | なし | なし | コード中心。#15 と内容が重なるので使わない案 |
| 18 | CloudFront なし：ALB に直接アクセス | KB `diagrams/alb-only.drawio.svg`（/workspace/diagrams/alb-only.png） | Q2② | あり | あり（パブリック・プライベート） | **なし** | 描き直し（ALB・EC2 に ENI） |
| 19 | CloudFront あり：ALB の前段に CloudFront | KB `diagrams/cloudfront-in-front-of-alb.drawio.svg`（/workspace/diagrams/cloudfront-in-front-of-alb.png） | Q2②③ | あり | あり（パブリック・プライベート） | **なし** | 描き直し（ALB・EC2 に ENI） |
| 20 | SSE-KMS：S3 の権限と鍵の権限 | KB `diagrams/sse-kms-two-permission-layers.drawio.svg` | Q5③④ | なし | なし | なし | 描き直し（自社 VPC を背景に）。呼び出し元を CloudFront にするかは確認点。上下2段（成功・失敗）を1枚にしている |
| 21 | SSE-KMS：鍵の利用記録と鍵の管理 | KB `diagrams/sse-kms-audit-and-key-control.drawio.svg` | Q5③（軽く） | なし | なし | なし | 概念図（記録と管理の説明）として流用可 |
| 22 | WAF を CloudFront と ALB の両方に置く | なし | Q2④⑤ | — | — | — | **新規** |

動画で使う図は、#1〜4、#7〜11、#12、#14〜15、#18〜20、#22 の **16枚**を想定（#5・6・13・16・17・21 は予備または不使用）。

---

## 虫眼鏡への依頼文（旧案。実際に送った版は build-notes.md の決定どおり10枚に絞った）

> としみつです。CloudFront の解説動画（HyperFrames）の企画で、図のお願いです。動画ルールで、オリジナルの構成図には VPC・サブネット・ENI を必ず描くことになっています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。前回の PassRole 動画と同じく、ENI は小さなバッジでリソースの横に付けてください。KB の元ファイルは編集せず、動画用のコピーとして作ってください。1画像1図、文字は大きく、ラベルは IaC 名入りでお願いします。
>
> **A. 描き直し（VPC とサブネットはあるが、ENI がない）** — ALB と EC2 の横に ENI バッジを足してください。
> 1. diagrams/cloudfront-origin-basics.drawio.svg（オリジンとは）：パブリックサブネットの ALB、プライベートサブネットの EC2 に ENI
> 2. diagrams/set29-pre-alb-origin-protect.drawio.svg（ALB オリジンを CloudFront 経由だけに絞る）：パブリックサブネットの ALB に ENI
> 3. diagrams/cloudfront-signed-url-flow.drawio.svg（署名付き URL のインフラの流れ）：ALB・アプリ（EC2/ECS）に ENI
> 4. diagrams/cloudfront-signed-cookie-flow.drawio.svg（署名付き Cookie のインフラの流れ）：ALB・アプリ（EC2/ECS）に ENI
> 5. diagrams/alb-only.drawio.svg（CloudFront なし：ALB に直接アクセス）：ALB・EC2 に ENI
> 6. diagrams/cloudfront-in-front-of-alb.drawio.svg（CloudFront あり：ALB の前段に CloudFront）：ALB・EC2 に ENI
>
> **B. 描き直し（VPC が描かれていない構成図）** — 東京リージョンの自社 VPC（パブリックサブネットに ALB、プライベートサブネットにアプリ EC2、それぞれ ENI 付き）を背景として足し、CloudFront のエッジロケーションと S3・KMS は VPC の外に置いてください。内容と矢印は変えないでください。
> 7. diagrams/edge-location-basics.drawio.svg（エッジロケーションとは）：リージョンの中のオリジンを、VPC 内の ALB にする
> 8. diagrams/set29-pre-s3-oac.drawio.svg（S3 オリジンで OAC を使う仕組み）
> 9. diagrams/oac-two-sided-setup.drawio.svg（OAC は CloudFront 側と S3 側の両方で設定する）
> 10. diagrams/set29-pre-geo-restriction.drawio.svg（地理的制限）
> 11. diagrams/set29-explain-s3-presigned-bypass.drawio.svg（S3 の署名付き URL は CloudFront を通らない）：アプリを VPC のサブネットに置き、ENI を付ける
> 12. diagrams/set29-explain-oai-sse-kms-ng.drawio.svg（OAI では SSE-KMS を読めない）
> 13. diagrams/set29-explain-oac-sse-kms-ok.drawio.svg（OAC に切り替え、両方のポリシーで許可）
> 14. diagrams/sse-kms-two-permission-layers.drawio.svg（SSE-KMS：S3 の権限と鍵の権限）：VPC を背景に足す。呼び出し元を CloudFront にするかどうかは、勘太さんの判断待ちです
>
> **C. 新規**
> 15. WAF を CloudFront と ALB の両方に置く図：左に利用者、真ん中にエッジロケーション（aws_cloudfront_distribution に CLOUDFRONT スコープの aws_wafv2_web_acl、us-east-1 で作成、WCU 上限 1500）、右に東京リージョンの VPC（パブリックサブネットの ALB に ENI、REGIONAL スコープの aws_wafv2_web_acl、WCU 上限 1500、プライベートサブネットの EC2 に ENI）。ALB への直接アクセスは、SG のプレフィックスリスト com.amazonaws.global.cloudfront.origin-facing とカスタムヘッダーで止める、と下に一言。
>
> 合計 15枚（描き直し 14枚、新規 1枚）です。

---

## 勘太さんに確認してほしいこと

1. **タイトル**：推奨は案1「オリジンはCloudFront経由だけ、利用者は入口で絞る｜OAC・ALBの直接アクセス対策・署名付きCookieの5問」。
2. **VPC が無い図の扱い**：S3・KMS・CloudFront だけの図（#3、#7、#9、#14、#15、#20）に、自社 VPC（ALB・EC2）を背景として足すか。足すとルールは満たすが、図が混み、話と関係のない ALB・EC2 が出る。足さない場合は「概念図」として既存をそのまま使う。
3. **SSE-KMS の図の呼び出し元**：#20 は「呼び出し元 A/B（IAM ユーザー／ロール）」になっている。Q5 に合わせて CloudFront に置き換えた版を頼むか。
4. **事前学習の冒頭に「エッジロケーションとは」「オリジンとは」を短く足すか**（レッスン本文には無い）。
5. **想定尺 約26〜32分**でよいか。長ければ、Q2 の④⑤（WAF の WCU 分散と2回通さない工夫）を短くする。
6. **試作を省くか**（前回どおり省くならそう進める）。
7. 補強問題は5問とも不要、でよいか。
