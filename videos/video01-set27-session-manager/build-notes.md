# video01 制作ノート（試作 S01–S04 → 本番 S05–S17 へ）

最終更新: 2026-12-06 20:30 JST（本制作 S01–S17 完了時点） ／ 2026-12-07: BGM 候補プールとランダム選択のルールを追記（video01 の映像は変更していない） ／ 同日午後: 候補追加・プレイリスト再生・正解発表ジングルのルールを追記（video01 の映像は変更していない）

## 構成（どこに何があるか）
| パス | 役割 |
|---|---|
| `script.md` | 台本（シーン表 / 表示テキスト / 読み替え済み VOICEVOX テキスト §4） |
| `voice/all_lines.json` | script.md §4 から抜いた `[id, VOICEVOX用テキスト]` 全 88 行（s01-01…s16-09） |
| `voice/tts_fixes.json` | 行ごとの追加置換（辞書で直らない読み・間）。`"*"` キーで全行共通 |
| `voice/user_dict.json` | VOICEVOX ユーザー辞書のエクスポート（深掘り→フカボリ、トラフィックミラーリング） |
| `voice/synth.py` | VOICEVOX → `project/assets/voice/src/<id>.wav` と `voice/words/<id>.json`（モーラ長からの語タイミング） |
| `project/timeline.config.json` | **シーンの並び・行・間・字幕（表示テキスト）・BGM 音量**。S05 以降はここに追記 |
| `project/scenes-src/sNN.html` | シーンの元テンプレ。`{{行id}}` = その行の開始秒（シーン内ローカル）、`{{@dur}}` = シーン長 |
| `project/tools/make_audio_request.py` | config の全行 → `audio_request.json`（recording ライン、`audio` フィールド） |
| `project/tools/build.py` | `audio_meta.json` の実尺から `compositions/sNN.html`・`index.html`・`timeline.built.json` を生成 |
| `project/assets/bgm/track.wav` → `bed.wav` | MusicGen 出力 → ループ延長・ラウドネス正規化した BGM |
| `project/assets/fonts/NotoSansJP-VF.ttf` | Noto Sans JP（OFL、`OFL.txt` 同梱） |
| `renders/` | 書き出し mp4 と確認用 PNG（renders は再生成できるものだけ置く） |
| `/workspace/tools/voicevox/linux-cpu-x64/` | VOICEVOX ENGINE 0.26.2（CPU, Linux x64 公式バイナリ） |
| `/workspace/tools/hyperframes-media-use/` | heygen-com/hyperframes `skills/media-use`（commit 9ff5d71）のコピー。音声エンジン `audio/scripts/audio.mjs` |
| `/workspace/tools/musicgen-venv/` | MusicGen 用 Python venv（torch CPU / transformers） |

生成物（手で編集しない）: `project/compositions/*.html`, `project/index.html`, `project/timeline.built.json`, `project/audio_meta.json`, `project/assets/voice/*.wav`。

## S05 以降を足す手順
1. **VOICEVOX を起動**（落ちていたら）
   ```bash
   cd /workspace/tools/voicevox/linux-cpu-x64 && nohup ./run --host 127.0.0.1 --port 50021 --cpu_num_threads 8 > ../engine.log 2>&1 &
   curl -s localhost:50021/version   # "0.26.2"
   ```
   ユーザー辞書はエンジン側に保存済み。箱が作り直された場合は `voice/user_dict.json` を `POST /import_user_dict?override=true`（body に JSON）で戻す。
2. **合成**: `cd /workspace/hyperframes-aws/video01 && python3 voice/synth.py s05 s06 …`
   - 設定: speaker 3（ずんだもん ノーマル）、speedScale 1.32（試作 1.1 の 1.2 倍）、prePhonemeLength 0.12、postPhonemeLength 0.18、44.1 kHz mono、各行 −16 LUFS に線形ゲイン（alimiter 0.89）。
   - 読みを耳で確認（`voice/words/<id>.json` の `kana` でも確認できる）。誤読は
     - 固有名詞・用語 → ユーザー辞書（`POST /user_dict_word?surface=…&pronunciation=カタカナ&accent_type=N&word_type=PROPER_NOUN`）→ `GET /user_dict` を `voice/user_dict.json` に保存し直す
     - 一行だけの癖 → `voice/tts_fixes.json` に `[before, after]` を追加
   - 既知: 「シー」は文脈で「スィー」になるので「シイ」に置換（s03-07, s06-01, s14-05 の「ブイピーシーの」）。
   - ユーザー辞書（voice/user_dict.json）: 深掘り→フカボリ、トラフィックミラーリング、送り手→オクリテ、ワフ（WAF）、ティーエルエス（TLS、1語・アクセント5）、エイチティーティーピー／エイチティーティーピーエス、ポストグレエスキューエル。
3. **config に追記**: `timeline.config.json` の `scenes` にシーン（`id`, `src`, `lead`, `tail`, `chrome`, `lines`, 必要なら `gaps` / `fixed` / `overlay` / `extend_under`）と、`captions` に各行の表示テキスト（script.md の表示テキスト列）を追加。
4. **scenes-src/sNN.html を作る**: 既存 s02/s03 を雛形に。ルートは `id="root" data-composition-id="sNN"`、タイムラインは `window.__timelines["sNN"]`、アニメは `tl.fromTo(…, {{行id}} + オフセット)`。字幕帯（下 120px）と上部バー（56px）を避けて 1920×1080 内の y=72〜940 にレイアウト。文字は 28px 以上。
5. **audio_request / 音声エンジン**:
   ```bash
   cd project
   python3 tools/make_audio_request.py
   DO_NOT_TRACK=1 node /workspace/tools/hyperframes-media-use/audio/scripts/audio.mjs --hyperframes . --request ./audio_request.json --out ./audio_meta.json --only tts
   ```
   （recording ラインなので TTS プロバイダ・API キー不要。`assets/voice/<id>.wav` と実尺が `audio_meta.json` に入る）
6. **BGM を全尺に延長**（下記）→ `python3 tools/build.py`（TOTAL 秒が出る）
7. **確認と書き出し**
   ```bash
   npx --yes hyperframes@0.10.15 check          # errors 0 を確認（warning は下記の既知分）
   npx --yes hyperframes@0.10.15 snapshot --at 6,30,50   # .hyperframes/artifacts/snapshots/… に PNG
   DO_NOT_TRACK=1 npx --yes hyperframes@0.10.15 render -o ../renders/video01_full.mp4 -f 30 -q looks
   ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,sample_rate,channels ../renders/video01_full.mp4
   ffmpeg -ss 30 -i ../renders/video01_full.mp4 -frames:v 1 ../renders/frame_30s.png
   ```
   レンダー時間の目安: 95 秒の動画で 3 ワーカー・screenshot モードで数分〜十数分。

## BGM（本制作: OpenTracks に差し替え済み）
- 曲: 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』 OpenTracks https://opentracks.com/bgm/detail/2591
- 入手: 公式ダウンロードページ https://opentracks.com/bgm/detail/2591/download の「DOWNLOAD FILE」フォーム（POST, `track=2` = 再Mix版・ラウドネス調整版、非ループ）→ 公式の署名付き URL を GET。詳細とハッシュは `project/assets/bgm/opentracks/SOURCE.md`。試聴プレーヤーの src や YouTube からは取っていない。
  - curl 手順: ① `curl -c jar -b jar …/2591/download` で csrfmiddlewaretoken を取る → ② `curl -c jar -b jar -e …/2591/download --data-urlencode csrfmiddlewaretoken=… -d track=2 -D hdr …/2591/download`（`-X POST` を付けない。付けると 302 先も POST になり 401）→ ③ hdr の `location:` を GET。
  - 「同じファイルの連続ダウンロードは出来ません」とあるので、再取得は間をあける。
- ライセンス: OpenTracks 音源利用ライセンス https://opentracks.com/help/articles/license/ 。背景音楽として営利・非営利問わず無償利用可、表記は原則不要（本動画は任意で S17・説明欄に表記）。Content ID 等への登録や、音源単体・ループ版としての配信は禁止。
- 加工: `python3 project/tools/make_bgm.py`（build.py を先に1回実行して total_s を確定させる）
  - 前後の無音を除去（1周 55.0 秒）→ 3 秒の三角クロスフェードで全尺 + 1 秒までループ → 最後 5 秒フェードアウト → −16 LUFS に正規化 → `assets/bgm/bed.wav`
- 音量: 声・BGM とも −16 LUFS。BGM は発話中 0.125（約 −18 dB）、無音区間 0.2（約 −14 dB）。`scripts/audio-duck.mjs` で各行の区間から volume オートメーションを作る（ダッキング）。index 側でも fade-in 1.5 秒・fade-out 2.5 秒。
- 旧 MusicGen 版（`assets/bgm/track.wav`、重みが CC-BY-NC 4.0）は使っていない。残してあるだけ。

## フォント
- `assets/fonts/NotoSansJP-VF.ttf`（google/fonts、SIL OFL 1.1）を index.html の `@font-face` で読み込み。2 MB 超のため check で「インライン化されていない」警告が出るが、ローカルレンダーでは問題なし（hyperframes 内蔵の Noto Sans JP にもフォールバック）。

## check の既知 warning（許容しているもの）
- `timeline_track_too_dense`, `nested_structure_needs_subcomposition`（#topbar / #capband / 字幕を index 直下に置いているため）— 尺が伸びたら字幕・バーを 1 つのサブコンポジションに移すと解消できる。
- `dead_stretch`（解説動画として静止で読ませる区間）
- `text_below_floor`: S02 図の小ラベル（運用者 等 26px）
- `line_unread`: S03 選択肢・S04 の数字（読み上げはしない表示）

## 試作で決めたこと（本番でも踏襲）
- 字幕は画面下 120px の白帯（ナレーションの表示テキスト）。テロップは場面内のチップ/バナーにした（字幕と同じ位置に出さない）。
- S04 カウントダウンは S03 の上に重ねるオーバーレイ（問題文が見えたまま）。カウント中は字幕なし。
- 問題文のキーワードは読み上げに合わせてマーカーで強調。

## 本制作（2026-12-06）の構成メモ
- コンポジション（=ホスト）は 12 個。台本のシーンと対応:
  | ホスト | 台本シーン | 備考 |
  |---|---|---|
  | s01 | S01 | タイトル |
  | s02 | S02 | 概要 |
  | s03 | S03（S04 の下まで延長） | 問題文 |
  | s04 | S04 | カウントダウン。**下端の字幕帯に小さく**（z 40、問題文・選択肢を隠さない） |
  | s05 | S05 | 正解 D |
  | s06 | S06+S07+S08 | 比較表を引き継ぐため1つに。最後に **draw.io「監査ログ：それぞれ何が記録されるか」** のまとめ（s08-04 の後に 5 秒の間を取り、全体→4つの仕組みの行→s08-05 で Traffic Mirroring の箱へズーム） |
  | s09 | S09 | TLS とは |
  | s10 | S10+S11 | 図を引き継ぐ |
  | s12 | S12 | 残すならセッションログ |
  | s13 | S13+S14+S15 | 原則バナーを S15 まで残すため1つに。s13-01 で **draw.io「TLS：どこで中身が取れるか」** の全体像を一瞬→上段へ寄る。S15 は同じ図で 全体→例2右端（EC2/ECS→任意TLS→RDS）→force_ssl の箱→例1（Session Manager）を左→右へパン→全体に戻して静止 |
  | s16 | S16 | まとめ |
  | s17 | S17 | クレジット（上バー・字幕帯なし） |
- draw.io 図の見せ方: `.k-dv` ビューアの `<img>` を SVG の **2 倍サイズ**で置き、GSAP で `.cam` の x/y/scale を動かす。`cam([x,y,w,h])` は SVG 座標（audit: 2356×1256、tls: 2433×1652）の矩形を枠いっぱいに収める関数（scene 内 script）。SVG 内の文字は 4 倍解像度の PNG 埋め込みなので、2 倍ズームでも潰れない。元ファイル（/workspace/diagrams/）は編集せず `project/assets/diagrams/` にコピーして使用。
- 共通部品: `scenes-src/_common.css`（色・箱・チップ・帯・図ビューア）を `/*@common*/` で、`scenes-src/_defs.svg.txt`（矢印マーカー）を `{{>defs}}` で各シーンに展開。`{{行id.end}}` で行の終わり時刻も使える。
- チャプター: `timeline.config.json` の `chapters` → build.py が `timeline.built.json` の `chapters` に実時刻を出す → youtube.md。
- サムネイル: `thumbnail-src/thumb.html` を `google-chrome --headless=new --window-size=1280,720 --screenshot=renders/thumbnail.png file://…/thumb.html` で書き出し。

## 台本から変えた点（画面側のみ。ナレーション文面は不変）
1. S04: 中央の暗いオーバーレイと大きな数字をやめ、下端の字幕帯に「5秒考えてみてください」＋小さな数字（5→1）、帯の上に減っていく進行バー。
2. S06〜S08 の最後に図bot の audit-logging 図を「まとめ」として追加（s08-04 と s08-05 の間に 5 秒の間）。
3. S13 冒頭（s13-01）は図bot の tls 図の全体像。問いかけ「では、中身はどこで取ればよいのか？」はその上に重ねて表示。
4. S15: 台本の「S14 の図に RDS を足す＋2行の対比表」の代わりに、図bot の tls 図をズーム／パンして見せる（RDS・force_ssl・例1の一本道・下の比較表を含む全体像で着地）。尺は s15-01 前 2.4 秒・終わり 4 秒の間を追加。
5. S13: 「✓ セッションログ」は Session Manager サービスの下、「✓ OS のログ」は EC2 の下に置いた（図bot の図と同じ位置関係）。✕ は中間の4か所を2段に。
6. S11: 暗号文パケット（🔒）が ENI の外を流れるアニメを追加。
7. テロップは試作と同じく、字幕帯（下端）と重ならないよう場面内のチップ／バナーで表示。

## v2（台本 v5・2026-12-06 制作）
- 新規シーンは `project/tools/scenes_v2.py`（`tools/scenekit.py` の DSL）で `scenes-src/` に生成: `python3 tools/scenes_v2.py`。
  - ENI を箱の端に置くと、箱の文字を反対側へ自動で寄せる（Scene サブクラス）。
  - 矢印は描画開始まで非表示（inline opacity:0 → draw で set）。
- Q3（s03〜s13）は音声・タイミングそのまま。図だけ VPC → サブネット → EC2 + ENI を追加（s05 / s06 下段 / s09 / s10・s11 / s13）。
  - 図bot の全画面表示（s06-dv・s13-dv）は補助パネルに縮小（上段の表や左のカード・RDS 図と並べる）。バックアップは /tmp/kana/*.html（一時）。
- 旧設定は `project/timeline.config.v1.json`、旧まとめは `scenes-src/s16_v1.html`。
- 手順: scenes_v2.py → make_audio_request → audio.mjs --only tts → build → make_bgm → build → check → snapshot → render -o ../renders/video01_v2_full.mp4。
- サムネイル: `thumbnail-src/thumb_v2.html` → renders/thumbnail_v2.png。
- 説明文: youtube.md の「## 説明文」〜「---」を youtube_description.txt に書き出し（チャプターは timeline.built.json の実測）。

## BGM 候補プールとプレイリスト（2026-12-07 以降のルール）

今後の動画では、1 曲をループせず、共通プール `/workspace/hyperframes-aws/bgm/` からプレイリストを組む。

- 候補と入手記録: `bgm/candidates.json`、`bgm/SOURCE.md`
- 選ぶ: `python3 /workspace/hyperframes-aws/tools/pick_bgm.py --video <動画フォルダ>`（`--seed` で再現。既存の `bgm_playlist.json` があればそれを使う）
- 再生: 各曲を最後まで流し、2.5 秒クロスフェードで次へ。プールを使い切るまで同じ曲を繰り返さない。尺が足りなければ同じ曲が連続しないよう再シャッフルする
- 正解パート: `python3 /workspace/hyperframes-aws/tools/place_stings.py --video <動画フォルダ>`（`timeline.built.json` のあと）
- ベッド: `python3 /workspace/hyperframes-aws/tools/make_bgm.py --video <動画フォルダ>`（無音除去、クロスフェード、START!! の挿し込みとプレイリストの一時停止、−16 LUFS）
- YouTube 説明欄の BGM クレジットは `bgm_playlist.json` の `credits_text`（実際に使った曲をすべて）
- ダッキングは従来どおり発話中 0.125（約 −18 dB）、無音区間 0.2
- 音源は OpenTracks から公式ダウンロードする（YouTube からは取らない）。公開リポジトリには音源を置かない

候補（2026-12-07 時点）:

1. 鷹尾まさき『ちょっと忘れ物をしちゃった的なBGM』（[2591](https://opentracks.com/bgm/detail/2591)）
2. Tenkichi『たんさくにっき』（[5705](https://opentracks.com/bgm/detail/5705)）
3. ゆうり『かんがえごと』（[8794](https://opentracks.com/bgm/detail/8794)）
4. シンシンワダ『サーカスがやってきた！街のBGM』（[2138](https://opentracks.com/bgm/detail/2138)）
5. Make a field Music『ちゅーとりある！』（[5560](https://opentracks.com/bgm/detail/5560)）
6. ハヤシユウ『一緒に遊ぼう』（[1731](https://opentracks.com/bgm/detail/1731)）
7. いまたく『やる気がでまへん』（[9386](https://opentracks.com/bgm/detail/9386)、声と重なりにくいトラック2）
8. 鷹尾まさき『探偵は喫茶にいる的なBGM』（[2513](https://opentracks.com/bgm/detail/2513)、2021 ReMIX の非ループ）
9. 鷹尾まさき『森の小さな楽団的なBGM01』（[4925](https://opentracks.com/bgm/detail/4925)）
10. 稿屋 隆『WILD BOYS』（[351](https://opentracks.com/bgm/detail/351)、再ミックス。ループ素材だが 1 回だけ流す）

スキップ: Rainy Day Games / The Green Orbs（https://youtu.be/ZcoMqIQfbPA）。公式は YouTube Audio Library でログインが必要なため未収録。

### 正解パートの BGM（START!!）

- Regu『START!!』（[OpenTracks 2355](https://opentracks.com/bgm/detail/2355)、参考動画 https://youtu.be/yPbs__l4aZM）
- 問題文＋カウントダウンから正解発表へ切った瞬間に、正解パートの BGM として **約 16.12 秒を全部** 流す（途中で切らない）。`tools/place_stings.py` → `sting_plan.json`、`make_bgm.py` がベッドに挿む
- 通常のプレイリストはその瞬間に 0.4 秒でフェードアウトして一時停止し、START!! の自然な終わりのあと、停止位置から 0.4 秒のフェードインで再開する（曲の再生位置は進まない）
- START!! も −16 LUFS。ダッキングは通常 BGM と同じ（発話中 0.125、無音 0.2）
- ナレーションの追加遅延はしない。測定では既存 lead（0.8 秒、ヒット 0.70 秒の直後）のまま「正解は、Cです。」の発話区間は −15.2 LUFS（声単体 −15.0）
- 正解パートが 16 秒より短くても次のシーンにはみ出してよい。次の問題の START!! と重なるときだけ切り詰める
- 対象シーン: `answer_reveal: true`、または最初の字幕が「正解は」で始まるもの

60 秒の試験ミックス（曲間クロスフェード＋START!! フル尺＋再開＋既存ナレーション）は `bgm/samples/mix_playlist_60s.wav` と `bgm/samples/levels_playlist_60s.txt`。

**video01 はこのルールの対象外（再レンダーしない）。** アップ済みの曲は 2591 の 1 曲ループのまま。選択は `video01/bgm_choice.json` に記録してある。本動画のベッド作成は従来どおり `project/tools/make_bgm.py`。
