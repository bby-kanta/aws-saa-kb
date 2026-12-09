# video03 制作ノート（CloudFront）

- 段階: 企画（設計）の下書きまで（2026-12-09 JST）。台本・音声・レンダーは未着手。
- 企画書: [`plan.md`](plan.md)　ソース一覧: [`sources.md`](sources.md)

## 決定事項（引き継ぎ用）
- 問題は CloudFront の回の新しい問題 Q1〜Q5 だけを使う。復習 Q6〜Q8（RDS リードレプリカ、ASG ヘルスチェック、AWS Backup）は入れない（勘太さん「てつやのCloudFront動画化頼んだひとまず復習は省いて良い」）。
- 事前学習パートは、勉強Bot（てつや）のレッスン「CloudFront のオリジンを守る、利用者を絞る」（2026/12/07 23:04）から取る。
- つまづき：Q1 ⭕（「他がダメな理由が不明」）、Q4 ⭕（「今回のテストだから選んだ感」）、Q2 ❌（A、D と迷った）、Q3 ❌（B）、Q5 ❌（A、「S3 につけるのは違和感」）。
- Q2 の深掘りは、虫眼鏡 2026/12/09 の会話を使う：ALB の前段に CloudFront を置く意味、エッジで止める良さ、費用感、WAF は CloudFront と ALB の両方に置ける（WCU 1500 は Web ACL ごと）、WAF を2回通さない工夫。ナレッジは topics/cloudfront.md「ALB の前段に CloudFront を置く理由」。
- Q5 の深掘りは、虫眼鏡 2026/12/09 00:05「SSE-KMSで暗号化すると何が良いの？」を使う。図2枚（sse-kms-two-permission-layers、sse-kms-audit-and-key-control）は 12/09 00:46 に KB へ push 済み（4a8c37f）。topics/s3-encryption.md に解説あり。
- ソース一覧（sources.md、末尾の「追加」を含む）は勘太さん承認済み（2026/12/09、OK）。
- セット番号は、タイトル・ナレーション・画面・概要欄に出さない。

## 企画での提案（勘太さんの OK 待ち）
- タイトル推奨：オリジンはCloudFront経由だけ、利用者は入口で絞る｜OAC・ALBの直接アクセス対策・署名付きCookieの5問
- 想定尺：約26〜32分
- 補強問題：5問とも不要
- 図：虫眼鏡への依頼 15枚（描き直し 14枚、新規 1枚）。依頼文は plan.md の専用の節。まだ送っていない。
- 既存の図は、目で見て確かめた結果、ENI が描かれているものが1枚もない。

## 次の工程
- 勘太さんの企画 OK → 台本（読み方まで）。図の依頼は企画 OK のあと。

## 企画の決定（2026-12-09 10:49 勘太さんOK）
- タイトル：案2「S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問」
- S3・KMS・CloudFrontだけの概念図（#3 S3 OAC、#7 地理的制限、#8 price_class、#9 OAC両側設定、#14 OAI×SSE-KMS、#15 OAC＋両ポリシー、#21）はVPCなしの概念図として既存をそのまま使う。
- ALB・EC2・アプリが出る構成図はVPC・サブネット・ENIを描く（plan.mdの依頼文A 1〜6、B 7 エッジロケーション、B 11 S3署名付きURLのバイパス）。
- #20 SSE-KMSの2層の図は、呼び出し元をCloudFrontに描き直す（VPCは足さない）。
- 事前学習の冒頭に「エッジロケーションとは」「オリジンとは」を30〜45秒足す。
- 想定尺は約26〜32分のまま。補強問題なし。
- 試作は省く（台本OK後、そのまま本制作）。
- 虫眼鏡への図の依頼は10枚（描き直し8、呼び出し元の差し替え1、新規1）。

## 台本の段階で決めたこと（2026-12-09）
- 成果物: `script.md`（台本。画面・ナレーション・使う図・想定秒数・読み方表・読みの確認結果 §9）。元データは `script_gen/scenes_pre.py`・`scenes_q.py`、生成は `python3 script_gen/gen_script.py` → `python3 voice/yomi_check.py` → `python3 script_gen/yomi_section.py`（この順。gen が script.md を作り直し、最後に §9 を差し込む）。`voice/new_lines.json`・`lines_order.json`・`scenes_meta.json` も出力済み（音声はまだ作っていない）。
- 想定尺 約30分25秒（1825秒）。事前学習 281、Q1 203、Q2 463（深掘り 326）、Q3 257、Q4 184、Q5 354（深掘り 211）、まとめ 57。video02 は推定より実測が約7％長かったので、実測は 32分前後になる恐れがある。
- 台本のシーン分けは、Q2 の深掘りを7シーン（①ほかの選択肢 ②CloudFront なし ③あり＋利点4つ ④エッジで止める良さ・費用感 ⑤WAF の WCU 分散 ⑥2回通さない工夫 ⑦着地）、Q5 を4シーンにした。補強問題なし。
- 問題文・選択肢・正解は、勉強Bot の原文を `script.md` の各問題文シーンに全文載せた（KB の `sets/` の該当ファイルから機械的に抽出。正解 Q1 B／Q2 D／Q3 A／Q4 C／Q5 B）。ナレーションは話し言葉に直した版で、原文のコピーではない。
- 事前学習の署名付き URL・Cookie は図を使わず、レッスンの表を4行のカードで出す（Q3 で #10・#11 を使うため）。
- Q5 の陥りやすいポイントは、勘太さんの誤答メモを直接出さず、「S3 に権限を付けるのは違和感がある」という一般的な引っかかりとして書いた。
- 図の番号は plan.md の図の一覧（#1〜#22）。使うのは #1・#2・#3・#4・#7・#8・#9・#10・#11・#12・#14・#15・#18・#19・#20・#21・#22。パスは虫眼鏡の図ができてから差し込む。**#20 は呼び出し元を CloudFront にした版が前提**（q5d3-04 の文言）。見た目が違ったら直す。
- 読みの決定: 話し言葉は「第三者・です・ます調・比喩なし」。選択肢 C は「シイ」。403→ヨンマルサン、443→ヨンヨンサン、L3/L4→レイヤースリー／フォー。長いドット名 `com.amazonaws.global.cloudfront.origin-facing` は事前学習（l03-03）で1回だけ全部読み、あとは「CloudFront 用のマネージドプレフィックスリスト」と言う。`/static/*`・`/api/*`・`/videos/*` のパスは、ナレーションでは「スタティック以下」「エーピーアイ以下」などに言い換え（字幕はそのまま）。
- **VOICEVOX のユーザー辞書に4語を追加**（エンジンの辞書は共有）: ブイピーシー（accent 3）、ダブリューシーユー（0）、トラステッド（0）、ディードス（0）。エンジンを入れ替えたら `python3 voice/register_dict.py` で登録し直す。現在の辞書の写しは `voice/user_dict.json`。video02 の `tts_fixes.json` の「ブイピーシー→ブイピーシイ」は今回は使わない（辞書で直したため）。
- 読みの確認: 全207行を `audio_query` でカナにして確認（`voice/kana_all.json`）。カタカナ語943個すべて意図どおり。**耳では1行も聴いていない**。懸念は script.md §9-3。
- 本制作のとき、`voice/tts_fixes.json` は未作成（試聴で直す箇所が出たら作る）。`gen_script.py` は `tts_fixes.json` があれば読む。
- 深掘りの数字（WCU 上限、料金、無料枠など）は KB の記述（虫眼鏡の会話）のまま。AWS 公式での再確認はしていない。
- 次の工程: 勘太さんの台本 OK → 虫眼鏡の図の完成待ち → 本制作（試作なし）。フルレンダー前に `python3 /workspace/bot-ci/toshimitsu_check.py --stage pre-render`。前の動画（video02）の project/assets は空で確認済み。

## 虫眼鏡の図（2026-12-09 11:01 受領、/workspace/diagrams/video-cloudfront/）
- 01 origin-basics / 02 pre-alb-origin-protect（EC2なし、ENIはALBのみ）/ 03 signed-url-flow / 04 signed-cookie-flow / 05 alb-only / 06 cloudfront-in-front-of-alb / 07 edge-location-basics / 08 s3-presigned-bypass（アプリEC2はパブリックサブネット）/ 09 sse-kms-cloudfront-two-permission-layers / 10 waf-cloudfront-and-alb（「キャッシュヒットはALB側のWAFを通らない」一文あり）
- 03・04・09 の下段の小さいボックスは縮小時に読みにくい恐れ。本制作で画面で確認する。

## 本制作（2026-12-09、制作Go [pt53u]、試作は省略）
### 図番号 → ファイル（project/assets/diagrams/）
- #1 07-edge-location-basics / #2 01-cloudfront-origin-basics / #4 02-pre-alb-origin-protect
- #10 03-cloudfront-signed-url-flow / #11 04-cloudfront-signed-cookie-flow / #12 08-s3-presigned-bypass
- #18 05-alb-only / #19 06-cloudfront-in-front-of-alb / #20 09-sse-kms-cloudfront-two-permission-layers / #22 10-waf-cloudfront-and-alb
- KB の SVG を tools_v3/svg2png.sh で 2倍 PNG 化（ファイル名からセット番号を外した）:
  #3 c03-s3-oac（set29-pre-s3-oac）/ #7 c07-geo-restriction / #8 c08-price-class / #9 c09-oac-two-sided /
  #14 c14-oai-sse-kms-ng / #15 c15-oac-sse-kms-ok / #21 c21-sse-kms-audit
- c* 図は自前のタイトルが上にあるので、右上の「図：…」ラベルは付けない（重なるため）。
- 図03/04のコード枠の日本語は小さすぎるので、ズームではなく大きいコードカード（URL_CODE / COOKIE_CODE）を重ねる（q3b, q3d2, q3d3）。
- 図09の小さい箱はズームで読める（q5d3）。

### 手順（project/ で）
make_config.py → make_audio_request.py → audio.mjs --only tts → scenes_v4.py → build.py →
../../tools/place_stings.py --video .. → ../../tools/make_bgm.py --video .. → build.py → hyperframes check
→ toshimitsu_check --stage pre-render → render（1回だけ）→ verify.py / verify_sting_mp4.py → make_youtube.py → toshimitsu_check（pre-upload）

### 読み方の修正（voice/tts_fixes.json、意味は変えない・字幕は台本のまま）
- 全行: 「コム 」→「コム」（に/で/を/の の前の不自然な間）、「フェーシング にします」の間、「日本」→「にほん」（ニッポンと読むため）
- l03-04, q2b-03: 値→あたい（「ネ」と読むため）
- q2d4-05: 1テラバイト→イチテラバイト / q2d6-06: 100万件→百万けん / q5d3-04: アクセスデナイド→アクセスディナイド
- q4a-04: にひゃくに→ニヒャクに（「ニ／ヒャクニ」と切れるため）
- q5d2-01/02/03: 「」+「の」で「ノ」が孤立するので括弧を外す
- q5d4-04: 「…暗号化」を必須 →「…暗号化する」ことを必須（「オ」が孤立するため）
- STT（whisper-small）とかなで全行を確認。上記以外の漢字の読み（効く・分ける・良さ・静的・遅延・常時・各 など）は正しい。
- 耳ではまだ聴いていない。承認済みの懸念（us-east-1 / X-Forwarded-For が3句、l03-03 の長い名前、PDF、SYNフラッド、kms:GenerateDataKey）はそのまま。
- 2026-12-09 11:41 JST: toshimitsu_check --stage pre-render → 終了コード0（R6 用に script.md 3行目の表記を「タイトル（承認済み）:」に揃えた）。フルレンダー1回目を開始（renders/video03_full.mp4）。
- 11:50 JST フルレンダー完了（1回、9分58秒）: renders/video03_full.mp4、1920x1080 30fps、32:22.3（1942.33秒 = タイムラインと一致）、183 MB、デコードエラーなし、-13.3 LUFS / 真のピーク -1.3 dBFS。
- START!!: bed では5か所とも 16.118 秒を切らずに配置（相関 0.91〜1.00、最後の1秒も一致）。mp4 ではナレーションの下でダッキングされるため、0.5秒窓の一致はナレーションの無い数窓だけ（各3窓）。耳では未確認。
- youtube_description.txt / youtube.md を作成（チャプター18個、VOICEVOX:ずんだもん、BGM 10曲＋START!!、OpenTracks）。
- toshimitsu_check（pre-upload）→ 終了コード0（R1 1/1、R4〜R9 PASS）。アップはまだしていない（勘太さんの OK 待ち）。
- 最終フレーム確認: frames-final/（at-387s 等）。
