# video04 ソース調査メモ（VPCネットワーク基礎・特別回）

調査日: 2026-12-13（Asia/Tokyo）
範囲: 読み取りのみ。企画（設計）まで。台本・音声・図の依頼・レンダーは未着手。他Botへの連絡と KB への commit/push はしていない。
リポジトリ: `/home/box/study/aws-saa-kb`（最新は ecae35d、読み取りのみ）。勉強DB: `/home/box/study/aws-saa.db`（読み取り専用で開いた）。

---

## A. 勘太さんの依頼と、虫眼鏡の会話（勘太さんが OK したリソース）

ReadTranscript / SearchTranscripts は使えた（in = 虫眼鏡の id 79301ca1-f723-4e48-aba5-b868dae711fb）。位置は 266〜297。素材は /workspace/hyperframes-aws/video04/_mushimegane_excerpt.md に抜き出してある（作業用。台本の段階で使う）。

| 位置 | 日時（JST） | 内容 | 使う場所 |
|---|---|---|---|
| 277・280 | 12/13 0:50 ごろ | VPC エンドポイントと Client VPN のエンドポイントは別物。どちらもサブネットに ENI。ゲートウェイ型はサブネットに入らずルートテーブルの行を足すだけ | Q3、Q9 の深掘り |
| 285 | 12/13 1:05 ごろ | 勘太さん：「ルートテーブルってサブネットごとにあるの？ vpcにipはあるの？サイダーだけ？」 | 全体の問い |
| 286 | 同上 | サブネットごとに必ず1つ紐づく。共有できる。紐づけなしはメイン。パブリックは 0.0.0.0/0→IGW を共有。プライベートは AZ ごと。VPC は IP を持たず CIDR だけ。IP を持つのは ENI。予約5個（.0 .1 .2 .3 最後）、/24 は 251 個 | 事前学習2〜4、Q1、Q4 |
| 287 | 12/13 1:25 | 勘太さん本人の依頼（上の plan.md 冒頭に引用） | 企画の出発点 |
| 292〜294 | 12/13 1:28 | 勘太さん：「OKでサイダーの重複というのもよく分からないので、何と何だったら良くて何がダメなのか具体例の数値を出しながら比べて解説して欲しい。」（リソースの一覧は OK） | Q5 |
| 295〜297 | 12/13 1:28 ごろ | 数値つきの重複の解説：範囲の読み方（/16、/22、/24、/25）、①サブネット同士、②VPC 同士、③VPC と本社、④Client VPN のクライアント CIDR、実務の台帳 | Q5、Q6 |
| 270〜272 | 12/12〜13 | set31 の深掘り（Client VPN と Transit Gateway、client_cidr_block の条件、関連付けたサブネットごとに ENI） | Q6 |

KB の topics/client-vpn.md、nat-gateway.md、vpc-endpoints.md、egress-only-igw.md にも関連の解説がある。

---

## B. オリジナル問題の根拠（AWS 公式ドキュメント。2026-12-13 に開いて確認）

| 問題 | 確かめたこと | 公式 URL |
|---|---|---|
| Q1 | サブネットのサイズは /28〜/16。各サブネットの先頭4つと最後の1つが予約で使えない。10.0.0.0/24 の例（.0 ネットワーク、.1 VPC ルーター、.2 DNS、.3 予約、最後 ブロードキャスト）。DNS は VPC の CIDR の先頭 +2 | https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html |
| Q1、Q2 | VPC に複数のサブネットを作る場合、サブネットの CIDR は重なってはいけない（10.0.0.0/24 を /25 の 2 つに分ける例） | https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html |
| Q2 | 各サブネットは 1 つの AZ の中に完全に収まる。AZ をまたげない | https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html |
| Q2 | VPC の CIDR のサイズは /28〜/16。既存の CIDR のサイズは変更できない | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html |
| Q3 | ゲートウェイ型エンドポイントは S3 と DynamoDB 向け。追加料金なし。ルートで使う（PrivateLink ではない） | https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html |
| Q3 | NAT ゲートウェイは requester-managed のネットワークインターフェイスを作る | https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html |
| Q3 | ELB は、設定したサブネットにネットワークインターフェイスを作る | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html |
| Q3 | インターフェイス型エンドポイント（Endpoint network interfaces の節）。VPC 接続 Lambda は Hyperplane ENI | https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html 、 https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html |
| Q4 | 各サブネットは 1 つのルートテーブルに紐づく必要がある。明示しなければメインルートテーブルに暗黙で紐づく。1 つのサブネットが同時に紐づけられるのは 1 つ。複数のサブネットが同じルートテーブルを共有できる | https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html |
| Q4 | ルート優先順位は longest prefix（最も細かい範囲）が最優先 | https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html |
| Q5 | VPC ピアリング：一致または重複する IPv4／IPv6 CIDR の VPC 同士では作成できない。複数 CIDR のうち 1 つでも重なると作れない（重ならない部分だけを使う意図でも不可） | https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html |
| Q5 | Transit Gateway：同一または重複する CIDR の VPC 間のルーティングに対応しない。後からアタッチした VPC のルートは伝播されない | https://docs.aws.amazon.com/vpc/latest/tgw/tgw-vpc-attachments.html |
| Q6 | Client VPN のクライアント CIDR：対象ネットワーク・VPC・エンドポイントに関連付けるルートの範囲と重ならない。/22 以上 /12 以下の大きさ。作成後は変更できない | https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-getting-started.html |

### 未確認（公式の文言を見つけていない、または推定を含む点）
- **VPC と本社の CIDR の重複**（Site-to-Site VPN／Direct Connect）：虫眼鏡は「区別できなくなる」と説明。公式では、ルート優先順位（longest prefix）と local ルートの記述は確認できたが、VPN／DX の重複を明文で禁じる記述は見つけていない。台本では「VPC の中の 10.0.x.x 宛ては local ルートが優先され、本社の同じ範囲には届かない」とし、「作れない」とは言わない。
- **RDS・EFS のマウントターゲットが ENI を持つ**こと：虫眼鏡の説明と一般知識によるもので、今回は公式ページを開いていない。台本の前に公式で確認する（Q3 の選択肢には使っていないので、問題の正解には影響しない）。
- **Client VPN が関連付けたサブネットごとに ENI を作る**：KB（topics/client-vpn.md）と虫眼鏡の説明による。公式ページでの確認は台本の前に行う。

---

## C. 勉強DBから使う問題（問題文と選択肢は DB のものをそのまま使う）

DB の問題ID と KB のセットページ（セット番号は勘太さん個人の管理用。タイトル・ナレーション・画面・概要欄には出さない）。

| 動画の問 | DB の問題ID | セット | 論点 | 正解 | 勘太さんの結果 |
|---|---|---|---|---|---|
| Q6 | 133 | set31 Q4（lesson） | Client VPN のクライアント CIDR の決め方（大きさと重複） | C | 不明（❌）「わからない」 |
| Q7 | 92 | set22 Q4（review-topic） | NAT ゲートウェイの配置とルート（AZ ごと） | B | B（⭕） |
| Q8 | 65 | set17 Q1（coverage）、set27 Q5（review） | S3 向けゲートウェイ型 VPC エンドポイント | A | A（⭕）2 回とも |
| Q9 | 106 | set25 Q3（coverage） | インターフェイス型エンドポイントの SG とプライベート DNS | A | B（❌） |

問題文・選択肢の全文の保存先（読み取りで確認済み）：
- q133：`/home/box/study/aws-saa-kb/sets/2026-12-10-set31.md` の「Q4」
- q92：`/home/box/study/aws-saa-kb/sets/2026-11-29-set22.md` の「Q4」（DB の explanation 欄は空。解説は KB のセットページにある）
- q106：`/home/box/study/aws-saa-kb/sets/2026-12-01-set25.md` の「Q3」
- q65：DB の questions.id = 65（set17・set27 のページ。DB から全文を取得済み）

入れない問題（q79、q80、q83、q134、q78）の理由は plan.md の「入れない問題とその理由」。

---

## D. 勉強Bot（てつや）のレッスン（事前学習用）

ReadTranscript / SearchTranscripts は使えた（in = てつやの id e2be9f4c-6670-4118-8089-a0557b1eceb0）。

- **VPC・サブネット・CIDR・ENI・メインルートテーブルを扱ったレッスンはない**（DB の lessons 表 28 件を確認。一番近いのは下の 2 件）。
  - レッスン「VPC の外部接続と VPC 間接続の使い分け」（2026/11/25 8:59、DB lessons.id 17）：1節「経路は aws_route_table で決まる」、パブリックサブネットの定義、NAT／送信専用 IGW／ゲートウェイ型・インターフェイス型エンドポイント／ピアリング（CIDR 重複不可）／Transit Gateway の表。抜き出しは /workspace/hyperframes-aws/video04/_tetsuya_lesson17.md（作業用）。
  - レッスン「AWS Client VPN」（2026/12/10 22:58、lessons.id 28）：client_cidr_block。
- 推奨：てつやに「VPC ネットワーク基礎」の新しいレッスンを作ってもらう（plan.md の確認点 1）。

---

## E. KB の関連トピック（相互リンク先の候補。読み取りのみ）

- [VPC エンドポイント（ゲートウェイ型・インターフェイス型）](../../topics/vpc-endpoints.md)（Q3、Q8、Q9）
- [NAT ゲートウェイ](../../topics/nat-gateway.md)（Q7）
- [AWS Client VPN](../../topics/client-vpn.md)（Q6、ENI）
- [送信専用インターネットゲートウェイ](../../topics/egress-only-igw.md)（入れない q83 の関連）
- [AWS PrivateLink](../../topics/privatelink.md)（重複しても使える例外）
- [Transit Gateway](../../topics/transit-gateway.md)（Q5）
- [Site-to-Site VPN](../../topics/site-to-site-vpn.md)、[Direct Connect](../../topics/direct-connect.md)（VPC と本社）
- [セキュリティグループとネットワーク ACL](../../topics/security-groups-nacl.md)（Q9 の SG、q78）
- [VPC DHCP オプションセット](../../topics/vpc-dhcp-options.md)（プライベート DNS）
- [VPC Reachability Analyzer](../../topics/reachability-analyzer.md)（ENI → SG → NACL → ルートテーブルの順）
- KB に「VPC・サブネット・CIDR・メインルートテーブル」の専用トピックはない。**新しいトピック（例：topics/vpc-subnet-routing.md）を作って、この動画から相互リンクする案**（動画完成後。作るのは虫眼鏡）。

---

## F. 既存の図（目で確認したもの）

- set31 の q4-client-cidr.png（/home/box/study/diagrams/set31/）：VPC 10.0.0.0/16、サブネット 10.0.1.0/24 に ENI、EC2、RDS、クライアント CIDR 172.16.0.0/22、本社 192.168.0.0/16、3 範囲が重ならない。**VPC・サブネット・ENI あり**。Q6 の OK 側として使える（NG 側は新規）。
- s3-gateway-endpoint-l3-l4-vs-policy.png：VPC の枠ありだが、サブネット・ENI なし、文字が多く密。Q8 には使わず、新規に頼む。
- NAT ゲートウェイ・ゲートウェイ型エンドポイント・インターフェイス型エンドポイントの図は /workspace/diagrams にも KB にもない（ファイル名で確認）→ 新規。

---

## G. 台本の段階で公式ドキュメントを開いて確認したこと（2026-12-13）

企画の段階で「未確認」だった3点を確かめた。

| 点 | 結果 | 出典（ページ名） |
|---|---|---|
| RDS が ENI を持つ | 確認できた（VPC 内の DB インスタンスはサブネットにネットワークインターフェイスを持つ）。Q3 の選択肢には使っていない | Amazon RDS ユーザーガイド「Amazon VPC と Amazon RDS」（USER_VPC） |
| EFS のマウントターゲットが ENI を持つ | 確認できた（マウントターゲットはサブネットにネットワークインターフェイスを作る） | Amazon EFS ユーザーガイド「Amazon EFS のネットワーク」（efs-networking） |
| Client VPN は関連付けたサブネットごとに ENI を作る | 確認できた。複数のサブネットを関連付けるときは別々の AZ（2つ以上を推奨）。/22 以上 /12 以下のクライアント CIDR、作成後は変更できない | Client VPN 管理者ガイド（what-is、cvpn-getting-started、cvpn-working-target） |
| VPC と本社（VPN／Direct Connect）の CIDR 重複 | 公式は「重ならない CIDR を使うことを推奨」と書く。重なるとどうなるかの明文は見つからなかった。台本は「公式が勧める」「VPC 内宛ては local が優先されて本社の同じ範囲には届かない」と言い、「作れない」とは言わない | Site-to-Site VPN ユーザーガイド（vpn-connection-requirements）、VPC ユーザーガイド（route-tables-priority） |
| 送信専用 IGW | IPv6 専用、外から始まる接続は拒否、ステートフル、セキュリティグループは付けられない（サブネットのネットワーク ACL で制御）、追加料金なし | VPC ユーザーガイド（egress-only-internet-gateway）、DB q83 の解説 |
| インターフェイス型エンドポイント | サブネットごとに ENI、時間とデータ処理の料金。プライベート DNS には VPC の DNS ホスト名と DNS 解決が必要。ゲートウェイ型は S3 と DynamoDB、追加料金なし、ルートテーブルにプレフィックスリスト宛ての行 | PrivateLink ガイド（gateway-endpoints、vpce-interface） |

### 公式で確認できなかった点（台本は断定しない）

- Client VPN と Transit Gateway を直接つなげない（つなげる先は VPC のサブネットだけ）：虫眼鏡の12/12の説明による。公式の明文は未確認。
- PrivateLink は CIDR が重なっていても使える：公式で確認できなかったので、台本に入れていない。
- 「重なる VPC は NAT で別の範囲に変換する」「IPAM で重ならない範囲を自動で割り当てる」：レッスンの記述による。公式ページでは確認していない。台本は「追加の構成が必要」と断定しない言い方。
- Client VPN の関連付けサブネットの空き IP の数：虫眼鏡は 8 個、現在の公式は 20 個以上（/27 以上）と読める。食い違いなので、ナレーションに数字を出さない。

---

## H. てつやの特別レッスン（事前学習に使う）

- /home/box/study/special/vpc-basics-lesson.md（KB では topics/vpc-basics.md、コミット bed7ed8）。1〜5 節（CIDR・サブネット・ENI・ルートテーブル・重複）を事前学習に使う。Terraform のコード例と確認問題は省略。
- 食い違い：/8・/16・/24 の方針で、レッスンの /17・/20・/22・/25・/26・/28 の表と「プレフィックス長が1大きいと半分」の説明、/26・/28 の使える数（59・11）、サブネットの大きさの範囲（/28〜/16）は台本に入れない（「/16 より大きい範囲は使えない」とだけ言う）。事実の誤りは見つからなかった。
- 「DB の lessons 表に VPC 基礎のレッスンがない」（D 節）は、このレッスンで解消した。

## I. 虫眼鏡の図（完成分）

- /workspace/diagrams/cidr-fixed-digits.png、cidr-inside-is-ok.png、cidr-overlap-ok.png、cidr-overlap-ng.png（ソースは cidr-src/）。概念図のため ENI は描かれていない（構成図ではないので問題なし）。
- 足りないケース：サブネット同士のかぶり（D21 を依頼）。
- 動画では細い帯・小さい文字があるので、ズームは最大 2 倍までとし、拡大カードを重ねる。


---

## J. 未確認点の追加調査（2026-12-13、勘太さんの指示「可能な限りドキュメント調べて欲しい」）

| 点 | 結果 | 出典 |
|---|---|---|
| VPN／Direct Connect で本社と VPC の CIDR が重なったときの挙動 | **一部確定**。Site-to-Site VPN ユーザーガイド（VPC_VPN.html）は「共通のオンプレミスネットワークに VPC をつなぐときは、重ならない CIDR を使うことを推奨」。re:Post の公式トラブルシューティング（knowledge-center/vpn-subnets-not-reaching-aws-resources）は「本社のサブネットが VPC の CIDR と重なると、経路の衝突（routing conflicts）が起きることがある」と書き、重なりを確認するよう案内している。IPAM ユーザーガイドも「重なる IP 範囲は経路の衝突や接続の問題を起こしうる」と書く。**重なったときに何が起きるかの細かい明文（接続が作れないのか、届かないのか）は見つからなかった**。台本 q05d5-04 は「VPC 内宛ては local が優先されて本社の同じ範囲には届かない」「公式も重ならない CIDR を勧めている」のままで、断定しない言い方を残した | https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html 、 https://repost.aws/knowledge-center/vpn-subnets-not-reaching-aws-resources 、 https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html 、 https://docs.aws.amazon.com/vpc/latest/ipam/allocate-cidrs-ipam.html |
| Client VPN を Transit Gateway に直接つなげないこと | **誤りだった（逆が正しい）**。Client VPN 管理者ガイド「Transit Gateway integration with Client VPN」に、Client VPN エンドポイントを Transit Gateway に直接つなぐ方法がある（AZ を指定、指定しなければ AWS が 2 つの AZ を選ぶ。サブネットの関連付けと Transit Gateway の関連付けは 1 つのエンドポイントで混ぜられない）。what-is にも「direct Transit Gateway attachments」とある。台本 q07c-02 の「Client VPN は Transit Gateway に直接つなげるものではなく」を削除し、「この問題のエンドポイントは VPC のサブネットに関連付けています。その場合の入口は、関連付けたサブネットの ENI なので、Transit Gateway を足しても、入口の数は増えません」に直した。正解 D は変わらない。虫眼鏡の 12/12 の説明（つなげられる先は VPC のサブネットだけ）は、現在の公式とは合わない | https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-tgw.html 、 https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/what-is.html |
| NAT 変換 | **確定**。VPC ユーザーガイド「NAT gateway use cases」の「Enable communication between overlapping networks」：プライベート NAT ゲートウェイで、CIDR が重なるネットワーク同士でも通信できる。ホワイトペーパー「Building a Scalable and Secure Multi-VPC AWS Network Infrastructure」の Private NAT Gateway の節も同じ（VPC ピアリングや Transit Gateway では重なる CIDR 同士はつなげない）。台本 q05d7-04 を「プライベート NAT ゲートウェイなどで、別の範囲に変換する構成が使えます」に直した | https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-scenarios.html 、 https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/private-nat-gateway.html |
| IPAM | **確定**。IPAM ユーザーガイド：IP アドレス空間の割り当ては「重なる IP 範囲がないようにする」ために重要で、重なりは経路の衝突や接続の問題を起こしうる。台本 q05d7-03「AWS の IPAM で、重ならない範囲を、自動で割り当てることもできます」はそのままでよい | https://docs.aws.amazon.com/vpc/latest/ipam/allocate-cidrs-ipam.html |
| Client VPN 関連付けサブネットの空き IP 数 | **公式は 20 個以上が正しい**。cvpn-working-target.html：「The subnet must have a CIDR block with at least a /27 bitmask」「The subnet must also have at least 20 available IP addresses at all times」。re:Post の回答にも同じ文言がある。虫眼鏡の「空き 8 個」は公式では見つからなかった。台本は数字を出していないので変更なし | https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-working-target.html |
| PrivateLink は CIDR が重なっていても使える | 今回の対象外（台本に入れていない）。AWS ブログ「Connecting Networks with Overlapping IP Ranges」に、PrivateLink を使って重なる範囲のネットワークをつなぐ例がある | https://aws.amazon.com/blogs/networking-and-content-delivery/connecting-networks-with-overlapping-ip-ranges/ |
