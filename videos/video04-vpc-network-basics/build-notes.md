# video04 制作ノート（VPCネットワーク基礎・特別回）

- 段階: 企画（設計）の下書きまで（2026-12-13 JST）。台本・音声・図の依頼・レンダーは未着手。
- 企画書: [plan.md](plan.md)　ソース一覧: [sources.md](sources.md)
- フォルダ slug 案: video04-vpc-network-basics（KB の videos/ もこの名前を想定）

## 決定事項（引き継ぎ用）
- 勘太さん本人の依頼を確認済み（虫眼鏡のチャット 2026/12/13 1:25、1:28。ReadTranscript で位置 287・293 を確認）。
- リソース一覧は 12/13 1:28 に勘太さん OK（虫眼鏡経由。位置 292・293）。追加：「CIDR の重複」を論点に入れ、OK／NG を具体的な数値で比べる。
- 論点は 5 つ：CIDR の読み方（予約5個、251）／サブネットで切り分ける意味／ENI を持つサービス／ルートテーブル（メインを含む）／CIDR の重複。
- 全体で 8〜9 問を想定。企画の案は 9 問（オリジナル 5 ＋ DB 4：q133、q92、q65、q106）。並びは CIDR → サブネット → ENI → ルートテーブル → 重複 → Client VPN／NAT／エンドポイント。
- 今回は「セット単位」ではないので、セット番号は出さない。DB の set 番号は sources.md の記録のみ。

## 企画での提案（勘太さんの OK 待ち。plan.md の末尾に確認点7つ）
- タイトル推奨：CIDRは重ねない、IPを持つのはENI｜VPCのCIDR・サブネット・ルートテーブル基礎の9問
- 想定尺：約36〜42分（長めの懸念）
- 事前学習：てつやに新しい「VPC ネットワーク基礎」のレッスンを作ってもらう案が推奨（DB の 28 レッスンに該当なし）
- 入れない問題：q79、q80、q78（論点が重なる／今回の外）。q83（2 回不正解）と q134 は入れるか確認
- 図：虫眼鏡に 16 枚（新規。既存の q4-client-cidr は Q6 の OK 側に流用）。依頼文は企画 OK のあと
- 試作は省くか確認、補強問題は不要

## 未確認・注意
- sources.md の「未確認」（VPC と本社の重複の公式文言、RDS・EFS の ENI、Client VPN の ENI の公式確認）は台本の前に確かめる。
- q92 の DB の explanation 欄は空。解説は KB のセットページから取る。
- オリジナル問題 Q1〜Q5 は、勘太さんの OK 前なので、勉強DBには入れていない（入れるかは確認点に含めていない。台本のあとで、てつやと相談）。

## 次の工程
- 勘太さんの企画 OK → てつやへのレッスン依頼（採用の場合）→ 台本（読み方まで）。図の依頼は企画 OK のあと。

## 画面確認の記録（RULES.md の記録用。今回は企画のみで画面確認なし）
- 既存の図を目で開いた枚数：個別 2 枚（q4-client-cidr、s3-gateway-endpoint-l3-l4-vs-policy）、一覧 0 枚。

## 後片付け・補足
- 作業用の抜き出し：_mushimegane_excerpt.md、_tetsuya_lesson17.md、_tetsuya_lessons_excerpt.md（先頭の _ は作業用。台本の段階で不要なら消す。_tetsuya_lessons_excerpt.md は 12/10 の別の問題が混ざっていて不要）。
- 前の動画の project/assets の残りを確認した（2026-12-13）：video02・video03 の project 配下に assets フォルダは残っていない。フォントは共有の /workspace/hyperframes-aws/fonts にある。次の動画の作業前の確認は済み。

## 台本の段階での決定・結果（2026-12-13、追記）

- 勘太さんの決定（12/13 1:42）：企画 OK、尺は約36〜42分のままでよい（伸びても可）、q83・q134 を追加して全11問、試作は省く。事前学習はてつやの特別レッスン、CIDR の図は虫眼鏡の4枚。
- 問題の並び：Q1〜Q5 オリジナル → Q6 q133 → Q7 q134（Client VPN を隣に）→ Q8 q92（NAT）→ Q9 q83（送信専用 IGW。NAT と対）→ Q10 q65（S3 ゲートウェイ型）→ Q11 q106（インターフェイス型）。正解は C・B・C・B・C・C・D・B・C・A・A。
- **CIDR は /8・/16・/24 だけ**（Q6 の /22 のみ例外）。オリジナル問題の数値を直した（Q2 選択肢 A は 1a・1c に同じ 10.0.1.0/24、Q3 は 10.0.10.0/24）。
- 台本: video04/script.md（シーン 102、ナレーション 285 行、約19千字）。**推定尺 2789 秒（46分29秒）**（audio_query の mora 長。最初の草稿は 61 分で、事前学習の「実際の会社だと」、選択肢の読み上げ、深掘りの一部を削って約15分短くした。削った内容は script_gen/patch_trim.py に残る）。
- 台本の作り方：video04/script_gen/（common.py、questions.py、scenes_*.py、gen_script.py、yomi_section.py）。生成物は script.md と voice/*.json。
- 読み方：voice/yomi_check.py で全 285 行のカナを取り、不一致 18 個は「インターフェイス」の表記違いだけ。IP・CIDR は数字を全部カナにして渡す（ドット＝「テン」、/ ＝「スラッシュ」）。「1c」は「ワンシー」だと「ワン/スィイ」と割れたので「ワンシイ」にした。**耳では聴いていない**（script.md §9）。
- 公式確認：RDS・EFS・Client VPN の ENI は確認できた。VPN／DX の CIDR 重複の明文、PrivateLink の例外、Client VPN の空き IP 数（8 か 20 か）は確認できず、台本は断定しない／数字を出さない（sources.md G）。
- 図：虫眼鏡の4枚（D2・D9・D10・D11）は完成。新規で 16 枚＋表カード1つ（D1・D3〜D8・D12・D13・D15〜D21。D14 は HyperFrames のカード）。plan.md v2 に一覧。D21（サブネット同士のかぶり）は新規。
- 要対応：チェックスクリプト R6 は Q1〜Q5 だけを想定しているので、11問だと本編のタイムライン作成後に FAIL になる見込み（スクリプト側の調整が必要）。
- 次の工程：台本の確認 → 図の依頼（虫眼鏡）→ りょうへの実装依頼（ryo_request）。りょうへの依頼文は、台本と図が決まってから作る。
- 画面確認の記録（今回の追記分）：台本のみで画面確認なし。個別 0 枚、一覧 0 枚。
- 後片付け：自分で起動した VOICEVOX エンジン（:50021、video04/engine_toshimitsu.log）が動いている。音声は合成していない。作業用抜き出しの _*.md は残してある。


## 未確認点の追加調査と R6 の修正（2026-12-13 2:08 以降、追記）

- 勘太さんの回答（2:08）：尺 46 分のまま OK、読み方は提示どおり OK、チェックスクリプトの修正 OK。未確認点は「可能な限りドキュメント調べて欲しい。それでも不明ならいいよ」。
- 確定：Client VPN は Transit Gateway に直接つなげる（公式 cvpn-tgw）。以前の台本の「直接つなげるものではない」は誤りだったので q07c-02 を修正（正解 D は変わらない）。
- 確定：プライベート NAT ゲートウェイで、重なるネットワーク同士を別の範囲に変換して通信できる（公式・ホワイトペーパー）。q05d7-04 を断定に直した。IPAM は公式どおりで変更なし。
- 確定：Client VPN 関連付けサブネットの空き IP は公式 20 個以上（/27 以上）。虫眼鏡の 8 個は公式に見つからず。台本は数字なしのまま。
- 不明のまま：VPN／DX で本社と VPC の CIDR が重なったときの細かい挙動（公式は推奨、re:Post は「経路の衝突が起きることがある」まで）。q05d5-04 は断定しない言い方のまま。
- 詳細は sources.md の J。
- 尺：2789 秒（46分29秒）のまま（変更は 2 行だけで、ほぼ同じ長さ）。
- 読み方：全 285 行のカナを取り直し。不一致は「インターフェイス」の表記違いだけ（前回と同じ）。耳では聴いていない。
- R6：/workspace/bot-ci/toshimitsu_check.py を修正。Q6 以降があると FAIL にしていた条件を外し、Q1〜QN（N は最後の問題番号、N≧5）の各問と各「正解」があること、番号が飛ばないこと、問題の順番が戻らないことを確かめる形にした。ほかの項目は変更なし。video01〜03 は --all の pre-render／pre-upload とも出力が修正前と同一。仮のタイムラインで、5問・6問・11問は PASS、4問・番号飛び・正解なし・順番の逆転・事前学習なし・まとめなしは FAIL を確認。
- VOICEVOX エンジン（:50021）は、この作業の最後に止める。



## りょうへの実装依頼（2026-12-13 02:50 JST ごろ、追記）

- ブランチ: **ryo/video04-vpc-network-basics**（origin/main 248ce9b から）。依頼文: videos/video04-vpc-network-basics/ryo_request.md。commit 6a0e07f（ryo_request.md・script.md・ryo/design.json）、bcd103f（入力: 図 PNG 20 枚・script_gen の台本データ 6 ファイル・voice の推定尺 4 ファイル・plan.md。計 8.5MB。音源・動画なし、videos/video04-vpc-network-basics/ の外の変更 0）。**りょうへの SendToAgent はまだ送っていない（勘太さん側で送る）。**
- 作り方: ryo_gen/gen_design.py（script.md → シーン 102 個）と ryo_gen/asm.py（図の説明・受け入れ条件・brief）で ryo_design.json を作り、ryo_request.py で push。**ryo_request.py に design の任意キー "brief"（依頼文の「2a. この動画の固有の指示」）を追加**（ryo_design_format.md にも追記）。push は GITHUB_AWS_SAA_KB_TOKEN を GIT_CONFIG_*（extraheader）で渡して実行（スクリプトの git push は素のままだと認証できないため。トークンは表示していない）。2 つ目の commit は ryo_request.build_commit を使った別スクリプト（一時 index、作業ツリー・main は不変）。
- 役割分担（video03 の流れに合わせた）: **りょう** = project/（scenes-src、tools、timeline.config.json、build.py で index・compositions 生成。仮の audio_meta.json は voice/dur_all.json の推定秒から）、npx hyperframes check 0 件まで。**box** = VOICEVOX 合成（assets/voice、words）、audio_meta.json の実尺差し替え、place_stings／make_bgm、BGM ダッキング、toshimitsu_check、フルレンダー、サムネイル、アップ。動きの時刻は build.py の式（{{行id}}+秒）で書かせ、秒数の直書きを禁止（実音声に差し替えても合うように）。
- 図の割り当て（script.md §8・各シーンの「使う図」・script_gen・plan.md を図 20 枚の実物に合わせて直した）: 「新規・虫眼鏡に依頼予定」→「完成」。D15 の NG 例は図の値（10.0.0.0/22・192.168.0.0/22・172.16.0.0/24）、Q6 の値（10.0.252.0/22・192.168.252.0/22・172.16.0.0/28）は表カード（q06d3）。D8・D16・D17 は左右 1 枚の図。リージョンのサービスは VPC 枠の外。script.md の元データ（script_gen）にも同じ置換をした（gen_script.py は再実行していない。再生成する場合は同じ文言が残るか確認）。
- 図ごとの枠線・ズーム: 全体（1 倍）から始め、枠線（v-hl）が主役、ズームは最大 2 倍・0.8 秒以上・場面の終わりの前に全体へ戻す、小さい文字（「実際の会社だと」「公式の決まり」の箱、aws_* ラベル、ルートテーブルの行、CIDR の細い帯）は拡大カード。各図の枠線の目印は依頼文の「全体で使う素材」に図ごとに書いた。**座標は書かず、りょうが PNG から測る**（project/assets/diagrams/targets.json に集める案）。
- 画面確認の記録（今回の追記分）: 一覧 1 枚（contact-sheet-all.png）。個別は虫眼鏡の図 16 枚をすべて開いて確認（D15・D8 を先に、続けて D1・D3〜D7・D12、D13・D16〜D21）。CIDR の 4 枚（D2・D9〜D11）は開いていない（説明は plan.md・台本からで、依頼文の図の説明はその範囲）。
- 要注意: ryo_request.md が約 476KB（付録に台本と設計の全文が入るため）。brief に「付録は読み飛ばしてよい」と書いた。りょうの Mac に NotoSansJP が無いと check が警告を出すかもしれない（フォントは commit しない）。package.json の hyperframes ピン止めは video03 の 0.10.15（Mac は 0.10.28）。
- 取り込み後の手順: 仮の audio_meta.json のまま取り込み → box で実音声の合成 → audio_meta.json 差し替え → build.py → place_stings → make_bgm → build.py → check（video03 の手順）。VOICEVOX エンジン（:50021）は今回の作業では使っていない（起動中のものはそのまま）。

## 本制作（2026-12-13 03:16〜 JST、試作なし）

### 取り込みとレビュー
- ryo_import.py でコミット 1ded907 を取り込み（追加 226、更新 0、保護対象 script.md は box 版を維持）。取り込み後の hyperframes check はエラー 0。
- 受け入れ条件の確認（スクリプト）：シーン 102 個が design と同じ順、q??b 11 個すべて answer_reveal、ttl/crd は chrome なし、CIDR は /8・/16・/24（/22 は Q5 深掘りの D15 の値と Q6、/28 は Q6 のみ）、セット番号・個人名なし、動きの時刻は {{行id}} の式。ズームは使わず全部 1 倍（camP 172 回、最大 1.00 倍）、強調は v-hl 113 か所。図は 20 枚をそのまま使用、VPC・サブネット・ENI は図側で描画済み。
- **直した問題**：
  1. 右レールの要点カードが高さ 110px 固定で、文字がはみ出して次のカードと重なっていた（q01d1・q01d2・q03d4・q09d2 など多数）。scenes_v4.py の rail_cards を、折り返し行数から高さを出し、入らなければ文字を小さくする形に直した（全 100 枚 25px、下端超え 0）。要点カードの強制改行もやめた。
  2. クレジット（crd）の曲名が仮文だった → bgm_playlist.json から作曲者名『曲名』を自動で入れる（読み仮名の括弧は外す）。
  3. timeline.config.json に bgm（bed.wav、ダッキング）が無かった → make_config.py に追加。
  4. 台本の古い「虫眼鏡に依頼予定」「作成中」表記（script.md の p04、script_gen/gen_script.py・common.py・scenes_pre.py）を「完成」に直した。
- 上記の修正と実音声のタイムラインを ryo/video04-vpc-network-basics に commit a5b79a5 で push（テキストのみ、videos/video04-vpc-network-basics/ の中だけ、--no-verify・force なし）。main には触っていない。
- 残った見た目の懸念（直していない）：つまずきシーン（q??c）は下半分に余白が大きい。図は 1220px 幅に縮小表示なので図中の小さい文字は読めない（要点は右レールのカードで出している）。

### 音声・BGM
- VOICEVOX 0.26.2（:50021、自分で起動）、speaker 3、speedScale 1.32、各行 -16 LUFS。voice/synth.py（入力 voice/all_lines.json＝new_lines.json の写し。R10 が all_lines.json を求めるため）。
- 合成した 285 行のカナは、勘太さん OK 済みの kana_all.json と全行一致。
- 「パブリック」が「パブ／リック」の2句に割れる3行（q02a-05・q04a-05・q04d3-01）は、synth.py で1句にまとめて「パ'ブリック」にした（音素は同じ、アクセントだけ）。ユーザー辞書への登録は他の19行のアクセントまで変わったので取り消した。
- STT（whisper-small）で全 285 行を確認。平均一致 0.895。低いものは ENI→「家の愛」、ゲートウェイ→「ゲートA」など STT 側の聞き取り違いで、カナは正しい。**耳では聴いていない**。
- 音声の合計 2497.6 秒、タイムライン 2812.467 秒（46:52）。
- BGM：pick_bgm.py でランダム順プレイリスト 23 曲分（10 曲、流し切りで切替、2.5 秒クロスフェード）。place_stings.py で START!! 11 か所（各 16.1 秒、切らない）。make_bgm.py で bed.wav（2813.5 秒）。

### チェックスクリプトの修正（勘太さん OK の範囲：問題数5超でも通す、ほかはゆるめない）
- R7 は START!! の配置数を 5 固定で見ていた → 期待数を動画の問題数（timeline のチャプター QN の最大、5 未満は 5）にした。修正前の写しは toshimitsu_check.before-r7.py。video01〜03 の --all（pre-render・pre-upload）の出力は修正前と同じ。

### 画面確認
- hyperframes check：エラー 0（警告 4＋209 は dead_stretch・text_below_floor など、video03 と同種）。
- snapshot --review を2回（修正前・修正後）。コマは各 206（各シーンの頭＋中間）＋カット前後 101 か所×5。
- 開いた枚数：**一覧 36 枚**（修正前のビート一覧 13、修正後のビート一覧 13、カット前後の帯を最大11本ずつまとめた一覧 10）、**個別 4 枚**（修正前の 448.9s・481.25s・905.334s・2680.967s）、ほかにサムネイル 2 枚。phone 幅の一覧 13 枚は開いていない。
- pre-render チェック：04:03 と再確認で終了コード 0（FAIL なし。R1 は 0 回／上限内）。

### フルレンダー
- 1 回目の起動（04:04 ごろ）は box.shell の親プロセス終了で 5% で止まった（render_cancelled_parent_exited、mp4 なし。render_cancelled_1.log・_2.log）。完了していないので 1 回目の扱いのまま、rerender_ok.txt は追記していない。
- setsid nohup で切り離して再起動（04:08 ごろ）。
- 04:25 JST フルレンダー完了（1回）：renders/video04_full.mp4、1920x1080 30fps、46:52.5（2812.5 秒＝タイムラインと一致）、192.7MB、デコードエラーなし、-13.2 LUFS／真のピーク -1.3 dBFS。所要 16 分 54 秒。
- START!!：bed では 11 か所とも計画どおりの時刻に 16.1 秒を全部配置（どの1秒窓も同じ音量 -7.2dB、切れなし）。相関は q01〜q05・q08 で 0.96〜1.00、q06・q07・q09〜q11 は 0.68〜0.88（配置の端数による位相ずれと見ている。音量は最後まで一定）。mp4 ではナレーションの下でダッキングされるので、一致はナレーションのない窓だけ（各1〜3窓）。**耳では未確認**。
- 3秒ごとの音量（START!! 3か所、深掘り2か所）は -12.4〜-13.6 LUFS で揃っている。
- youtube_description.txt・youtube.md を作成（チャプター 36 個、VOICEVOX:ずんだもん、BGM 10 曲＋START!!、OpenTracks、公式ドキュメント13件。3877 字）。
- toshimitsu_check（pre-upload）→ 終了コード 0（video04 は R1 1/1、R2・R4〜R8・R11〜R15 PASS）。アップはしていない（勘太さんの OK 待ち）。
- サムネイル：thumbnail.png（1280×720・98KB）。見出し「CIDRは重ねない／IPを持つのはENI」、右上 Q1〜Q11、VPC 10.0.0.0/16・パブリック／プライベートのサブネット・NAT GW／EC2／RDS に ENI、ルートテーブルのバッジ。最後の位置調整（EC2・RDS の幅）後の画像は開いていない（チェックは PASS）。
- 後片付け待ち：VOICEVOX エンジン（:50021）は起動したまま。snap-review/・snap-seams/ は確認用（再生成できる）。
