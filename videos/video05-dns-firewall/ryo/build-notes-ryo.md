# build-notes-ryo

## 台本精査

実装前に `script.md` を全部読み、次を確かめた。

- 章立ては、事前学習、Q1〜Q5、まとめ、クレジットの順で一貫している。各問題は問題、カウントダウン、正解、誤答確認、深掘りの順。
- ナレーション本文にTODO、ダミー、個人名、セット番号、依頼者向けメモはなかった。
- 優先度100と200、CIDR、Terraform名、選択肢A〜Dと正解B/D/A/C/Bは、台本内で矛盾していなかった。
- 実務パートはq01d3とq03d8。指定された2枚の`.drawio.svg`が`project/assets/diagrams/`にあり、NATゲートウェイを足さない条件も依頼と一致していた。
- `diagram-rules.md`と衝突する指定はなかった。台本の「見せたいこと」は内容の指定として読み、配置と出し方はこのプロジェクト側で決めた。

## 画面と図の設計

- `ryo/design.json`に48シーンの`on_screen_text`、使う図、部品の出し順を書いた。
- 事前学習と深掘りの概念図はHTML/CSSで組んだ。実務パートのq01d3とq03d8だけ、届いた`.drawio.svg`を`<img>`で直接使った。
- draw.ioの2シーンでは`figure_cues`を使い、行ごとにカメラ矩形と`.v-hl`を切り替えた。座標はSVG内のdraw.ioデータから計算した。
- 問題シーンは選択肢カードを行の音声に合わせて出し、カウントダウンはoverlayシーンとして重ねた。

## 実装

- 参照プロジェクトは`videos/video04-vpc-network-basics/project/`。ツール構成を写し、video05向けに`tools/make_config.py`、`tools/scenes_v5.py`、`tools/build.py`を調整した。
- 共通CSSとSVG定義は`.agents/skills/ryo-hyperframes/assets/design/`の`common.css`と`defs.svg.txt`を使い、部品は`catalog.html`の系統に合わせた。
- HyperFramesは0.10.15に固定した。
- シーン数は48、ナレーション行数は180、総尺は1917.967秒（31分57.967秒）。台本の見積もりより約18秒長いが、依頼で短くしない指定があり、音声の実尺に合わせた。
- `audio_meta.json`は仮ではなく、VOICEVOX 0.26.2で合成した実音声から作った。話者はずんだもん（speaker 3）、speedScaleは1.32。音声合計は1742.398秒。
- `voice/synth.py`は共有の`videos/tools/synth_voice.py`を同じ話者・速度で呼ぶ互換wrapper。合成の本体は共有ツールにそろえた。
- BGMはOpenTracksの曲をプレイリストで最後まで流し、2.5秒のクロスフェードでつないだ。発話中は0.125、発話のない場面では0.2の音量にした。正解シーン5か所ではRegu『START!!』を16.118秒ずつ入れ、その間はプレイリストを止める。`bed.wav`の長さは1917.967秒。
- サムネイルは`thumbnail-src/thumb.html`からheadless Chromeで作った。1280×720、93,413 bytes。セット番号と個人名は入れていない。

## 再生成コマンド

```bash
cd /Users/user/aws-saa-kb
export AWS_SAA_BGM_DIR=/Users/user/aws-saa-assets/bgm
PY=/Library/Developer/CommandLineTools/usr/bin/python3
$PY videos/tools/synth_voice.py videos/video05-dns-firewall --engine-url http://127.0.0.1:50021 --speaker 3 --speed 1.32
$PY videos/tools/run_audio_pipeline.py videos/video05-dns-firewall --only audio-meta
cd videos/video05-dns-firewall/project
$PY tools/make_config.py
$PY tools/scenes_v5.py
$PY tools/build.py
cd /Users/user/aws-saa-kb
$PY videos/tools/run_audio_pipeline.py videos/video05-dns-firewall --only plan-stings --only make-bed
cd videos/video05-dns-firewall/project
npm run check
```

外部チェックはリポジトリのルートから行う。

```bash
node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/video05-dns-firewall/project
/Library/Developer/CommandLineTools/usr/bin/python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/video05-dns-firewall --review
/Library/Developer/CommandLineTools/usr/bin/python3 .agents/skills/ryo-hyperframes/scripts/layout_check.py videos/video05-dns-firewall/project
```

## チェック結果

最終確認は次のとおり。

- `content_check`: 0 error(s)
- `overflow_check`: 48 scenes、96 samples、0 errors
- `layout_check`: 0 errors
- `time_expr_check`: 0 errors
- `npm run check`: 0 errors、42 warnings

残った警告は次の理由で残した。

- `text_below_floor`: 小さい図内ラベル、表のヘッダ、選択肢カード内のIaC名が中心。主要な見出しと読み替えの本文は大きくし、図の補助ラベルとして残した。
- `line_unread`: 2件は短い補足文、2件はクレジット。クレジットは最後まで読ませる文章ではなく、曲名と音声クレジットを一覧で示すものなので残した。
- `dead_stretch`: タイトル後半とクレジット後半。scan-lineを延長してもチェッカー上は残るが、静止画として破綻はなく、意味のある待ちとして残した。
- lintの4件は生成された`index.html`が大きいこととtopbar/capbandの入れ子。生成物を手で分けると再現性を失うため残した。
- layoutのinfoはq03d8の2.04px overflow。draw.io図のズーム枠に合わせた意図したものとして残した。

## スナップショットと文章レビュー

- 全48シーンについて、各5コマ、計240コマを撮り、シーン別コンタクトシート48枚を見た。
- シーン頭・中間のレビューシート7枚、360px幅シート7枚、切り替わりシート47枚を見た。
- `<br>`が画面に文字として出る問題を、p02、p03、p06、q01d2、q02d1、q02d2、q02d3、sumで直し、同じシーンを撮り直して確認した。
- 修正シーンの切り替わり13か所について、前0.2秒から後0.2秒まで各5コマ、計65コマを確認した。
- 個別に開いたのはp02、q01d3、q03d8の3コマ。draw.ioのズームと強調枠、HTML図の文字を拡大して見た。
- 詳細は`ryo/review.md`に書いた。

## 音声の確認

- VOICEVOX 0.25.0で一度合成したあと、台本§1の確認条件に合わせて0.26.2を入れ、180行すべてを0.26.2で再合成した。
- audio_queryのカナではアラウ、ディセーブルド、オーバーライド、あたい、ぎょう、リゾルブなどが台本の読み方どおりであることを確かめた。
- mlx-whisper smallで180行全部を文字起こしし、台本の読み方と比べた。大型モデルとして`mlx-community/whisper-large-v3-turbo`で重点20行も文字起こしした。
- ASRでは多くの重点語を確認できたが、`フェイル`に問題があった。VOICEVOX 0.26.2は台本どおりの`フェイル`を入力してもaudio_queryのカナが`フェエル`になり、ASRも`フェール`系と認識した。`フェィル`なら`フェイル`のカナになることを確かめ、報告したうえで、合成用テキストだけを変える`voice/tts_fixes.json`を追加した。該当12行を再合成し、audio_queryのカナが`フェイル`になることと、mlx-whisper smallが12行すべてを`フェイル`系と認識することを確かめた。台本本文と画面の文字は`フェイル`のまま。`nameserverのぎょう`はカナどおりだが速く聞こえる可能性がある。耳では未確認なので、最終判断は未実施として報告する。

## MP4とサムネイル

- サムネイルは作成済み。目視で、題名、副題、ミニ構成図、バッジ、文字切れを確認した。
- MP4は`renders/video05_dns_firewall_full.mp4`。1918.000秒、129,609,448 bytes（123.6 MiB）、h264 1920×1080 30fps、AAC 48kHz stereo。タイムライン1917.967秒との差は0.033秒で、許容差0.5秒の中にある。レンダー時間は17分5.8秒だった。
- `ffmpeg -v error`相当のdecode確認はエラー0件。`review_rendered_mp4.py`のwarnings/errorsはともに0件で、95コマすべてを抽出できた。
- 音量はintegrated -13.2 LUFS、LRA 3.9 LU、true peak -1.0 dBFS。-45dB・1秒以上の無音は0か所。
- START!!は5/5か所で`windowed_coverage_ok=true`。0.5秒窓の最大相関は0.9539〜0.9692、窓の符号付き平均は0.2278〜0.2727、発話間隔でのbed相関の最小値は0.9847〜0.9994、bedとの参照相関は0.977だった。
- 映像は30秒間隔に、タイトル、事前学習、問題、カウントダウン、正解、深掘り、まとめ、クレジット、長いシーンの中間、シーン境界を足した95コマを抽出し、6枚のコンタクトシートで確認した。真っ暗なコマ、前のシーンの残り、字幕帯との重なりはなかった。シーン境界の直後は既知のフェードイン中の明るい画面が出る。
- 個別にはq03d8の1419.932秒、q04bの1515.033秒・1515.5秒・1516.0秒の4コマを開いた。q04bは開始直後の0.4秒では本文がまだ出ないが、1515.5秒には正解カードと字幕が出ていた。
- `preflight_video_env.py`は`AWS_SAA_BGM_DIR=/Users/user/aws-saa-assets/bgm`を指定すると0 errors。レンダー中の再確認ではcpu-loadの警告だけだった。
- 耳での最終試聴は未実施。

## 逸脱、懸念、残した作業

- 台本の総尺の見積もりは約1900秒、実際は1917.967秒。音声の実尺に合わせたため、依頼の「短くしなくてよい」の範囲と判断した。
- シーン切り替わり直後にはフェードインに伴う短い白場がある。異常な残像ではないが、気になる場合は共通のフェード時間を短くする必要がある。
- 360px幅ではポイントカードの本文は読みにくい。主線は字幕と音声なので許容したが、スマホだけで読む資料としては向かない。
- 読み修正前のMP4を一度完成させたが、`フェイル`の修正後に同じファイル名で作り直した。残っている本番MP4は1本だけ。
- `content_check --stage pre-render`はboxの作業フォルダ前提のため、この環境では21 errorsが残る。`voice/synth.py`不足は互換wrapperで直した。セット番号の指摘は実務図のファイル名と根拠表の記録への一致で、字幕・画面・音声にはセット番号がない。古い動画の素材、共有BGMの置き場、`build-notes.md`、render_countはbox側の配置と運用に関する指摘なので、このブランチでは直していない。
- アップロード、mainへのマージ、宣伝は実施していない。
