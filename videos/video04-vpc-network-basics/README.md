# CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の11問

- YouTube: https://youtu.be/-AvFs24zhHA（非公開、draw.io 修正版、チャンネル: 燕プログラマー）
- 前回の再構築版: https://youtu.be/HuEUIFI-ukQ（非公開、2026-12-15 アップ）
- 旧公開版: https://youtu.be/xxKSO-Z9ggE（公開、2026-12-14 アップ）
- 尺: 46:52（1920×1080、30 fps）。VPC ネットワーク基礎の特別回（出題セットに紐づかない。オリジナル問題 Q1〜Q5 と、過去の出題から Q6〜Q11）
- 元にした素材: 勉強 Bot（てつや）の特別レッスン「VPC ネットワーク基礎」（[topics/vpc-basics.md](../../topics/vpc-basics.md)）、図 Bot（虫眼鏡）の 2026-12-12〜13 の会話。出典の一覧は [sources.md](sources.md)
- 初版制作日: 2026-12-13（JST）、再構築版アップ日時: 2026-12-15 08:26（JST）、draw.io 修正版アップ日: 2026-12-15（JST）。サムネイルは [thumbnail.png](thumbnail.png)
- 説明欄: YouTube の上限（5000 バイト）に収めるため、[youtube_description.txt](youtube_description.txt) から「この動画で分かること」を短くし、参考リンクを1行にした版 [youtube_description_upload.txt](youtube_description_upload.txt) を実際にアップしました。チャプターとクレジットは同じです

「10.0.0.0/16 から 10.0.10.0/24 を切り出す」「CIDR が重なると NG」と言われても、数字の何がかぶっているのか分からない、という疑問から始めた特別回です。CIDR の例は /8・/16・/24 だけに絞り、数値を並べて OK と NG を比べます。IP を持つのは VPC ではなく ENI、ルートテーブルはサブネットごとに1つ、サブネット同士・VPC 同士・本社・Client VPN のクライアント CIDR の重なり、NAT ゲートウェイ、送信専用 IGW、VPC エンドポイントまでを 11 問で通して整理しています。

## 構成

タイトル → 事前学習（IP の読み方、サブネット、ENI、ルートテーブル、重なり）→ Q1〜Q11（問題文 + 画面下端の5秒カウントダウン → 正解 → 陥りやすいポイント → 深掘り）→ まとめ → クレジット

いちばん厚いのは Q5 の深掘り（何と何なら OK、何が NG か。数値で比べる）です。オリジナルの構成図には、VPC・サブネット・ENI を入れています（ゲートウェイ型エンドポイントには ENI なし、インターフェイス型には ENI あり）。図の .drawio.svg は [diagrams/](../../diagrams/) の video04-* です。

代表フレーム:

| 場面 | フレーム |
|---|---|
| タイトル | ![タイトル](renders/frames/at-5s.jpg) |
| Q1 正解：C | ![Q1正解](renders/frames/at-390s.jpg) |
| Q5 深掘り：数値で比べる | ![Q5深掘り](renders/frames/at-1236s.jpg) |
| Q5 深掘り：VPC 同士の OK と NG | ![Q5深掘り](renders/frames/at-1320s.jpg) |
| Q8 深掘り：NAT ゲートウェイは AZ ごと | ![Q8深掘り](renders/frames/at-2030s.jpg) |
| まとめ | ![まとめ](renders/frames/at-2735s.jpg) |

## チャプター

時刻は書き出し時の実測です。

- 0:00 タイトル
- 0:11 事前学習：IPの読み方、サブネット、ENI、ルートテーブル、重なり
- 5:41 Q1：/24 のサブネットに EC2 は何台入る？
- 6:30 Q1 正解：C
- 7:13 Q1 深掘り：サイダーの3つの大きさと、予約の5つ
- 8:38 Q2：サブネットはどう切る？
- 9:58 Q2 正解：B
- 10:43 Q2 深掘り：VPCの範囲を、重ならないように、AZごとに切る
- 12:12 Q3：ENIを作らないのはどれ？
- 12:58 Q3 正解：C
- 13:47 Q3 深掘り：ENIを持つもの、持たないもの
- 15:12 Q4：新しいサブネットのルートテーブルは？
- 16:29 Q4 正解：B
- 17:10 Q4 深掘り：ルートテーブルは、サブネットごとに作らなくてよい
- 18:33 Q5：つなぐVPC同士のCIDRが同じだったら？
- 19:43 Q5 正解：C
- 20:34 Q5 深掘り：何と何ならOK、何がNGか。数値で比べる
- 25:25 Q6：Client VPNのクライアントCIDRはどれ？
- 26:35 Q6 正解：C
- 27:05 Q6 深掘り：クライアントの範囲は、VPCとも本社とも、重ねない
- 28:47 Q7：Client VPNを、AZ障害でも使い続けるには？
- 29:47 Q7 正解：D
- 30:29 Q7 深掘り：入口はサブネットのENI、AZごとに1つ
- 32:12 Q8：NATゲートウェイは、AZごとに置く？
- 33:09 Q8 正解：B
- 33:48 Q8 深掘り：NATはパブリックに置き、ルートテーブルはAZごと
- 35:11 Q9：IPv6の外向きだけを許可するには？
- 36:11 Q9 正解：C
- 36:58 Q9 深掘り：IPv6は公開が基本。外向きだけにするのが送信専用IGW
- 38:47 Q10：S3へは、どの経路で行く？
- 39:50 Q10 正解：A
- 40:30 Q10 深掘り：ゲートウェイ型はENIなし。ルートテーブルの行を足す
- 41:49 Q11：インターフェイス型エンドポイントがつながらない
- 42:50 Q11 正解：A
- 43:36 Q11 深掘り：ENIにセキュリティグループ、名前はプライベートDNS
- 45:22 まとめ

## クレジット

- ナレーション: VOICEVOX:ずんだもん（話速 約 1.32）
- BGM（プレイリスト。1曲を最後まで流してから次へ）:
  - ハヤシユウ『一緒に遊ぼう』（[OpenTracks 1731](https://opentracks.com/bgm/detail/1731)）
  - 鷹尾まさき『森の小さな楽団的なBGM01』（[OpenTracks 4925](https://opentracks.com/bgm/detail/4925)）
  - シンシンワダ『サーカスがやってきた！街のBGM』（[OpenTracks 2138](https://opentracks.com/bgm/detail/2138)）
  - 稿屋 隆『WILD BOYS』（[OpenTracks 351](https://opentracks.com/bgm/detail/351)）
  - Tenkichi『たんさくにっき』（[OpenTracks 5705](https://opentracks.com/bgm/detail/5705)）
  - Make a field Music『ちゅーとりある！』（[OpenTracks 5560](https://opentracks.com/bgm/detail/5560)）
  - 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（[OpenTracks 2591](https://opentracks.com/bgm/detail/2591)）
  - いまたく『やる気がでまへん』（[OpenTracks 9386](https://opentracks.com/bgm/detail/9386)）
  - 鷹尾まさき『探偵は喫茶にいる的なBGM』（[OpenTracks 2513](https://opentracks.com/bgm/detail/2513)）
  - ゆうり『かんがえごと』（[OpenTracks 8794](https://opentracks.com/bgm/detail/8794)）
  - Regu『START!!』（正解パート）（[OpenTracks 2355](https://opentracks.com/bgm/detail/2355)）

音源ファイルは OpenTracks の規約で再配布できないため、このリポジトリには置いていません。並びと連続プレイリスト上の開始時刻は [bgm_playlist.json](bgm_playlist.json) にあります。完成動画での開始時刻は同ファイルの `output_start_s` / `output_end_s` と [sting_plan.json](sting_plan.json) を見てください。候補の一覧は [../README.md](../README.md#bgm-候補) です。

## 関連トピック・図

- [VPC ネットワーク基礎（CIDR・サブネット・ENI・ルートテーブル・CIDR の重複）](../../topics/vpc-basics.md)
- [VPC エンドポイント（ゲートウェイ型とインターフェイス型）](../../topics/vpc-endpoints.md)
- [AWS Client VPN](../../topics/client-vpn.md)
- [NAT ゲートウェイ](../../topics/nat-gateway.md)
- [送信専用インターネットゲートウェイ](../../topics/egress-only-igw.md)
- 図の一覧: [diagrams/index.md](../../diagrams/index.md)（video04-* の 16 枚）

## このディレクトリの中身

| パス | 内容 |
|---|---|
| [sources.md](sources.md) | ソース一覧（承認済み） |
| [plan.md](plan.md) | 企画書 |
| [script.md](script.md) | 台本（読み方まで含む） |
| [build-notes.md](build-notes.md) | 制作時の手順メモ（パスは元の作業箱の絶対パスのまま） |
| [youtube.md](youtube.md) / [youtube_description.txt](youtube_description.txt) / [youtube_description_upload.txt](youtube_description_upload.txt) | YouTube 用のタイトル・説明文・チャプター |
| [make_youtube.py](make_youtube.py) | youtube.md と youtube_description.txt の生成 |
| [bgm_playlist.json](bgm_playlist.json) / [sting_plan.json](sting_plan.json) | BGM の並びと、正解パートの START!! の配置 |
| [voice/](voice/) | 行 JSON、synth.py、読み確認用のスクリプト、モーラタイミング（words/） |
| [script_gen/](script_gen/) | 台本生成スクリプト |
| [stt/](stt/) | 読みの文字起こし確認 |
| [project/](project/) | HyperFrames プロジェクト（シーンソース、compositions、タイムライン、ツール、図） |
| [ryo_request.md](ryo_request.md) / [ryo/](ryo/) | 実装の依頼文と、りょうの実装メモ |
| [renders/frames/](renders/frames/) | 代表フレーム（mp4 は含まない） |

含めていないもの: レンダー済み mp4、生成した音声 wav、BGM のミックスと mp3、フォント（Noto Sans JP、OFL。[video02 の fonts](../video02-passrole/project/assets/fonts/) と同じもの）、`node_modules`、キャッシュ、ログ。

## 再ビルドの手順（概要）

詳細は [build-notes.md](build-notes.md) と [rebuild.sh](rebuild.sh) を見てください。台本生成 → 読みの確認 → VOICEVOX（speaker 3、speedScale 1.32）で音声 → BGM とフォントを用意 → `project/tools` でタイムラインとコンポジションを作り → `npx hyperframes check` → レンダー前のチェックスクリプト → `render` の順です。
