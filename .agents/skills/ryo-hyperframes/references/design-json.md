# ryo/design.json の書き方

`ryo/design.json` は、台本精査のあとにあなた（りょう）が書く画面の設計です（SKILL.md の手順5）。シーンの id・順番・ナレーションは台本のとおりにし、各シーンで何をどの順に見せるかを決めます。シーン生成スクリプトはこのファイルを読んで HTML を組みます。

```json
{
  "title": "台本のタイトル",
  "scenes": [
    {
      "id": "p05",
      "on_screen_text": ["節タイトル「4. IP アドレスを持つのは ENI」", "p05-02 で ENI の定義カード「ENI ＝ VPC の中のネットワークカード」"],
      "assets": [],
      "notes": "HTML の図: サブネット枠の中に EC2・RDS・ALB を置き、p05-03 で ENI バッジを1つずつ点灯。p05-04 でゲートウェイ型エンドポイントだけ枠の外に出す。"
    },
    {
      "id": "q02d1",
      "on_screen_text": ["実務の構成: 2 AZ のパブリック・プライベート構成"],
      "assets": ["project/assets/diagrams/vpc-network-map.drawio.svg"],
      "notes": "実務パート（台本の印）。draw.io の図を全幅で出し、行ごとに寄せて囲む。",
      "summary_switch_line": "q02d1-02",
      "figure_cues": [
        { "lines": ["q02d1-01"], "figure": "vpc-network-map.drawio.svg", "camera": [70, 465, 1360, 300], "highlight": [70, 465, 1360, 300] },
        { "lines": ["q02d1-02"], "figure": "vpc-network-map.drawio.svg", "camera": null, "highlight": [900, 120, 600, 260] }
      ]
    }
  ]
}
```

| キー | 中身 |
|---|---|
| `id` | 台本のシーン id。全シーンを台本の順に並べる |
| `on_screen_text` | 画面に出す文字と、出す順（行 id で示す）。字幕は台本の「表示用（字幕）」列なのでここには書かない |
| `assets` | 使う draw.io の図（`project/assets/diagrams/*.drawio.svg`）。HTML の図だけなら空 |
| `notes` | HTML の図の部品と出す順、強調のしかた。配置の座標までは書かなくてよい |
| `figure_cues` | draw.io の図を行ごとに寄せる・囲む指定。`camera` が `null` なら全体（1倍）のまま、`highlight` が `null` なら強調枠なし。ズームが 1.2 倍を超えるなら `highlight` を必ず書く |
| `summary_switch_line` | 図から要約スライドへ切り替える行 |

- 画面は、配置（「左に選択肢、右に図」）ではなく、見せたい対象と順序で書きます。
- `figure_cues` の座標は `.drawio.svg` の draw.io のデータ（図形ごとの位置と大きさ）から計算し、`<img>` の width/height で描かれる大きさに合わせます。手で測った座標表は作りません。
- `figure_cues` と `summary_switch_line` は `content_check.py` が検査します。行 id がそのシーンにあるか、図のファイルがあるか、強調枠がカメラの内側か、を確かめます。
