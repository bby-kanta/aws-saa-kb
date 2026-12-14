# build notes — video04 v3proto

## 実装した内容

- `videos/video04-vpc-network-basics/v3proto/project/` に、事前学習（p01〜p08）、橋渡し、Q1（問題・カウントダウン・正解・罠・深掘り3本）の17シーンを実装。
- 既存102シーン版の `timeline.config.json` と `audio_meta.json` から対象行・字幕・行尺を抽出し、シーン構成とタイミングを再利用。
- 解説図はdrawio PNGではなく、HTML/CSSのVPC・AZ・サブネット・ENI・RT・CIDR・予約アドレス帳で構成。
- Q1カウントダウンは既存プロジェクトの実績テンプレートを流用。

## 再生成コマンド

```bash
cd videos/video04-vpc-network-basics/v3proto/project
python3 tools/make_proto.py
python3 tools/build.py
```

検証はリポジトリルートから:

```bash
cd videos/video04-vpc-network-basics/v3proto/project
PATH=/home/ubuntu/.local/node22latest/bin:$PATH npm run check
cd /home/ubuntu/repos/aws-saa-kb
PATH=/home/ubuntu/.local/node22latest/bin:$PATH node .agents/skills/ryo-hyperframes/scripts/overflow_check.mjs videos/video04-vpc-network-basics/v3proto/project
python3 .agents/skills/ryo-hyperframes/scripts/content_check.py videos/video04-vpc-network-basics/v3proto --review
```

## audio_meta.json の扱い

- 行ID・行尺・字幕は本物の`audio_meta.json`由来。
- ただし`assets/voice/*.wav`と`assets/bgm/bed.wav`は、この試作用にローカル生成した無音WAV。実音声・実BGMではない。

## シーン・行・尺

- シーン数: 17（ttl, p01〜p08, brg, q01a, q01t, q01b, q01c, q01d1〜q01d3）
- 総尺: 518.667秒
- Q1の選択肢は A=256台 / B=254台 / C=251台 / D=252台、正解はC。
- `timeline.built.json` と `index.html` の配置は `content_check.py` で照合済み。

## check結果と警告

- `hyperframes check`: エラー0件。警告は無音音声、静止区間、23〜24px相当の図ラベル、先頭構成に関するもの。無音は試作の仕様、静止区間は元の音声行尺由来、文字サイズはスキルの23px基準に合わせた図ラベル。
- `overflow_check`: エラー0件。
- `content_check --review`: エラー0件。

## 見た目確認

- 確認したコンタクトシート: 42枚。
- 個別に開いたコマ: 3枚。
- 詳細は `ryo/review.md`。

## 逸脱・残作業

- Q2以降、クレジット、本番BGM、START!!、実音声合成、YouTube向け metadata は未実装。
- 無音試作では一部シーン入口が間延びして見える。本番音声を入れる際に、画面先行表示へ調整するか判断する。
- MP4はコミットしない。
