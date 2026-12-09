import json, re
b = json.load(open("project/timeline.built.json"))
pl = json.load(open("bgm_playlist.json"))
st = json.load(open("sting_plan.json"))
TITLE = "S3はOAC、ALBはSGとカスタムヘッダー｜CloudFrontのオリジン保護とアクセス制限の5問"
ch = "\n".join(f'{c["mmss"]} {c["title"]}' for c in b["chapters"])
credits = pl["credits_text"].strip() + "\n" + st["credit"]
desc = f"""CloudFront に WAF を付けても、オリジンに直接アクセスできてしまえば WAF もキャッシュも通りません。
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
{ch}

▼ クレジット
VOICEVOX:ずんだもん
{credits}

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
"""
assert not re.search(r"(?<![/A-Za-z0-9_])(セット|set)\s*[0-9０-９]+(?![A-Za-z0-9_])", desc + TITLE, re.I)
open("youtube_description.txt", "w").write(desc)
md = f"""# YouTube 公開準備 — video03

- 動画ファイル: renders/video03_full.mp4
- 公開設定: **公開**でアップ。子ども向けではない。再生リストなし
- YouTube: https://youtu.be/NfkFAN2YpBQ（公開、チャンネル: 燕プログラマー）
- アップ日時: 2026-12-09 11:58（JST）。アップ直後は YouTube 側の処理待ちで「保留中」と表示され、処理が終わると公開になる
- アップロードは、勘太さんの OK（2026-12-09「おけです 上げておいて」）のあと

## タイトル

{TITLE}

## 説明文

{desc}"""
open("youtube.md", "w").write(md)
print(ch)
