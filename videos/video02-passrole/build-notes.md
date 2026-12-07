# video02 制作ノート（本制作 2026-12-07）

タイトル: サービスにロールを渡すのはPassRole｜AssumeRoleとの違いと権限の書き場所（セット番号はどこにも出さない）

## 手順（再ビルド）
1. 台本 `script_gen/scenes_data.py` → `python3 script_gen/gen_script.py`（script.md・voice/new_lines.json）→ `cp voice/new_lines.json voice/all_lines.json`
2. VOICEVOX（0.26.2, :50021）: `python3 -u voice/synth.py [行id…]`（speaker 3, speedScale 1.32, 各行 −16 LUFS）。ユーザー辞書は voice/user_dict.json（今回 アシュームロール／パスロール／ランインスタンシズ／ターミネートインスタンシズ／リクエステッドリージョン を追加）。行ごとの修正は voice/tts_fixes.json（`*`: ブイピーシー→ブイピーシイ、ttl-01: 書き場所→かきばしょ）
3. `cd project && python3 tools/make_config.py && python3 tools/scenes_v3.py && python3 tools/make_audio_request.py`
4. `DO_NOT_TRACK=1 node /workspace/tools/hyperframes-media-use/audio/scripts/audio.mjs --hyperframes . --request ./audio_request.json --out ./audio_meta.json --only tts`
5. `python3 tools/build.py` → `python3 ../../tools/pick_bgm.py --video ..`（bgm_playlist.json があれば再利用）→ `python3 tools/scenes_v3.py`（クレジットを曲名で更新）→ `python3 ../../tools/place_stings.py --video ..` → `python3 ../../tools/make_bgm.py --video ..` → `python3 tools/build.py`
6. `npx --yes hyperframes@0.10.15 check` → `render -o ../renders/video02_full.mp4 -f 30 -q looks`
7. `python3 verify.py`、`python3 make_youtube.py`（youtube_description.txt・youtube.md）

## video01 からの変更
- build.py: 上バーの文言を config の `topbar` に。長い字幕（56字超）を文末・読点で分割して時間を按分
- scenes_v3.py: 構成図はすべて VPC → サブネット → EC2/Lambda ＋ ENI（S3 はゲートウェイ型＝ENI なし、STS はインターフェイス型＝ENI あり。Q4 は図bot の PNG 2枚をズームのみ）
- Q4 の図は /workspace/diagrams/externalid-without.png → externalid-with.png を project/assets/diagrams にコピーして使用（編集なし）
- フォントは KB リポジトリの videos/video01…/project/assets/fonts からコピー
- 読みの文字起こし確認: stt/stt.py（openai/whisper-small, transformers CPU。無料）

## 後片付けの対象（アップ完了後）
- renders/video02_full.mp4（完成動画）は YouTube アップ完了後すぐ削除
- project/assets（voice・bgm・diagrams・fonts）は作り直し用に残し、次の動画の前に削除
