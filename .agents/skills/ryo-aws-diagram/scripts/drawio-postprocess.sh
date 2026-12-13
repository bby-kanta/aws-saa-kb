#!/usr/bin/env bash
# aws-architecture-diagram の後処理パイプラインを実行し、そのあと検証する。
# 使い方: drawio-postprocess.sh file.drawio
#
# 環境変数:
#   PLUGIN_LIB          <agent-plugins>/plugins/deploy-on-aws/scripts/lib へのパス（最優先）
#   AGENT_PLUGINS_DIR   https://github.com/awslabs/agent-plugins の clone へのパス
# どちらも設定されていないときは、次の場所を順に試す（最初に存在したものを使う）:
#   <スクリプトの呼び出し元ディレクトリ>/agent-plugins（Grok Bot box では /home/box/tools/agent-plugins）
#   <kb>/agent-plugins、<kb>/../agent-plugins、<kb>/../../agent-plugins、
#   <kb>/../../tools/agent-plugins（Grok Bot box では /home/box/tools/agent-plugins）、~/tools/agent-plugins、
#   ~/agent-plugins
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "使い方: $0 file.drawio" >&2
  exit 2
fi

FILE="$1"

INVOKED_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="${BASH_SOURCE[0]}"
while [[ -L "$SELF" ]]; do
  LINK="$(readlink "$SELF")"
  if [[ "$LINK" == /* ]]; then SELF="$LINK"; else SELF="$(dirname "$SELF")/$LINK"; fi
done
REAL_DIR="$(cd -P "$(dirname "$SELF")" && pwd)"
KB_ROOT="$(cd -P "$REAL_DIR/../../../.." && pwd)"

if [[ -z "${PLUGIN_LIB:-}" ]]; then
  for d in "${AGENT_PLUGINS_DIR:-}" "$INVOKED_DIR/agent-plugins" "$KB_ROOT/agent-plugins" \
           "$KB_ROOT/../agent-plugins" "$KB_ROOT/../../agent-plugins"            "$KB_ROOT/../../tools/agent-plugins" "$HOME/tools/agent-plugins" "$HOME/agent-plugins"; do
    [[ -n "$d" ]] || continue
    if [[ -f "$d/plugins/deploy-on-aws/scripts/lib/post_process_drawio.py" ]]; then
      PLUGIN_LIB="$d/plugins/deploy-on-aws/scripts/lib"
      break
    fi
  done
fi
if [[ -z "${PLUGIN_LIB:-}" || ! -f "$PLUGIN_LIB/post_process_drawio.py" ]]; then
  echo "agent-plugins が見つかりません。https://github.com/awslabs/agent-plugins を clone して AGENT_PLUGINS_DIR=/path/to/agent-plugins を設定してください" >&2
  exit 1
fi

# defusedxml 0.7.1 は Element / ElementTree を export しない。公式の
# fixer はこれらの名前で型注釈を付けており、Python 3.13 は import 時に注釈を評価する。
# スクリプトを読み込む前に alias を入れて回避する（upstream リポジトリは編集しない）。
python3 - "$PLUGIN_LIB" "$FILE" << 'PY'
import sys
import xml.etree.ElementTree as XET
import defusedxml.ElementTree as ET

ET.Element = getattr(ET, "Element", XET.Element)
ET.ElementTree = getattr(ET, "ElementTree", XET.ElementTree)

plugin_lib, path = sys.argv[1], sys.argv[2]
sys.argv = ["post_process_drawio.py", path]
import runpy
runpy.run_path(f"{plugin_lib}/post_process_drawio.py", run_name="__main__")
PY

python3 "$PLUGIN_LIB/validate_drawio.py" "$FILE"
