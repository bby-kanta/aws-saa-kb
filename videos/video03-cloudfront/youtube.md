# YouTube 公開準備 — video03

- 動画ファイル: renders/video03_full.mp4
- 公開設定: **公開**でアップ。子ども向けではない。再生リストなし
- YouTube: https://youtu.be/NfkFAN2YpBQ（公開、チャンネル: 燕プログラマー）
- アップ日時: 2026-12-09 11:58（JST）。アップ直後は YouTube 側の処理待ちで「保留中」と表示され、処理が終わると公開になる
- アップロードは、勘太さんの OK（2026-12-09「おけです 上げておいて」）のあと

## タイトル

S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問

## 説明文

CloudFront に WAF を付けても、オリジンに直接アクセスできてしまえば WAF もキャッシュも通りません。
AWS SAA レベルの 5 問を解きながら、S3 オリジンと ALB オリジンの守り方の違い、CloudFront の入口で利用者を絞る方法を、事前学習から順に整理します。

この動画で分かること
・エッジロケーションとオリジン、キャッシュヒットとキャッシュミス
・S3 オリジンは OAC ＋ バケットポリシー（cloudfront.amazonaws.com と AWS:SourceArn）。SSE-KMS ならキーポリシーにも kms:Decrypt
・ALB に OAC は使えない。SG の送信元を CloudFront 用マネージドプレフィックスリストにして、カスタムヘッダーをリスナールールで確認する
・ALB の前段に CloudFront を置く意味（キャッシュ・遅延・エッジでの WAF／Shield／地理的制限・パスでの振り分け）と費用感
・WAF は CloudFront と ALB の両方に置ける（WCU は Web ACL ごと）。WAF を2回通さない工夫
・署名付き URL と署名付き Cookie の流れの違い（HLS の動画は Cookie）
・geo_restriction と price_class の違い（price_class は制限ではない）
・OAI と OAC の違い、SSE-KMS で何が良くなるか

ALB・EC2・アプリが出る構成図は、VPC → サブネット → ENI まで描いています（S3・KMS・CloudFront だけの図は概念図）。

▼ チャプター
0:00 タイトル
0:11 事前学習：エッジとオリジン、オリジンを守る、利用者を絞る
5:12 Q1：S3を CloudFront 経由だけで読ませる方法は？
6:29 Q1 正解：B OAC とバケットポリシー
7:12 Q1 深掘り：ほかの選択肢を1つずつ切る
8:43 Q2：ALB への直接アクセスを止めるには？
9:56 Q2 正解：D プレフィックスリストとカスタムヘッダー
11:02 Q2 深掘り：ALB の前段に CloudFront を置く意味から、WAF の二重通過まで
16:57 Q3：有料会員だけに HLS 動画を配信するには？
18:08 Q3 正解：A 署名付き Cookie
18:55 Q3 深掘り：URL と Cookie の流れを比べる
21:34 Q4：国単位で配信を止めるには？
22:48 Q4 正解：C geo_restriction
23:34 Q4 深掘り：price_class・Route 53・ALB との違い
24:48 Q5：SSE-KMS のバケットを CloudFront から読むには？
26:10 Q5 正解：B OAC に切り替え、2つのポリシーで許可
27:20 Q5 深掘り：OAI と OAC、SSE-KMS で良くなること
31:11 まとめ

▼ クレジット
VOICEVOX:ずんだもん
BGM：Make a field Music『ちゅーとりある！』（OpenTracks） https://opentracks.com/bgm/detail/5560
BGM：鷹尾まさき『探偵は喫茶にいる的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2513
BGM：ゆうり『かんがえごと』（OpenTracks） https://opentracks.com/bgm/detail/8794
BGM：稿屋 隆『WILD BOYS』（OpenTracks） https://opentracks.com/bgm/detail/351
BGM：いまたく『やる気がでまへん』（OpenTracks） https://opentracks.com/bgm/detail/9386
BGM：鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（OpenTracks） https://opentracks.com/bgm/detail/2591
BGM：鷹尾まさき『森の小さな楽団的なBGM01』（OpenTracks） https://opentracks.com/bgm/detail/4925
BGM：Tenkichi『たんさくにっき』（OpenTracks） https://opentracks.com/bgm/detail/5705
BGM：ハヤシユウ『一緒に遊ぼう』（OpenTracks） https://opentracks.com/bgm/detail/1731
BGM：シンシンワダ『サーカスがやってきた！街のBGM』（OpenTracks） https://opentracks.com/bgm/detail/2138
BGM（正解パート）：Regu『START!!』（OpenTracks） https://opentracks.com/bgm/detail/2355

▼ 参考（AWS 公式ドキュメント）
・S3 オリジンへのアクセス制限（OAC）: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html
・ALB へのアクセス制限（カスタムヘッダー）: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/restrict-access-to-load-balancer.html
・CloudFront のマネージドプレフィックスリスト: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/LocationsOfEdgeServers.html
・署名付き URL と署名付き Cookie: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html
・署名付き Cookie: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-cookies.html
・地理的制限: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/georestrictions.html
・価格クラス: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PriceClass.html
・AWS WAF: https://docs.aws.amazon.com/waf/latest/developerguide/waf-chapter.html
・SSE-KMS: https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html

#AWS #SAA #CloudFront #OAC #WAF #AWS認定
