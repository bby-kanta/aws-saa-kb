# aws-saa-kb

勘太の AWS 認定ソリューションアーキテクト – アソシエイト（SAA）の学習記録です。AI（勉強 bot と「AWSの質問窓口」bot）が読み書きする **Agent-maintained Knowledge Base** として運用しています。

- 現状のサマリーと目次: [index.md](index.md)
- AI 向けの読み方・書き方: [AGENTS.md](AGENTS.md)
- サービス・論点ごとの知識ページ: [topics/](topics/)
- 出題セットの記録: [sets/](sets/)、学習ログ: [log/](log/)、図: [diagrams/](diagrams/)、解説動画: [videos/](videos/README.md)
- AWS 構成図の決まり（正本）: [.agents/skills/ryo-aws-diagram/references/RULES.md](.agents/skills/ryo-aws-diagram/references/RULES.md)（環境の準備は同じフォルダの README.md）

`sets/`・`log/`・`data/due.json`・`data/stats.json`・`index.md` の集計部分は、学習用 DB から `export_kb.py` で自動生成しています。
