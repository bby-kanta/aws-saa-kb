#!/usr/bin/env bash
# Run the aws-architecture-diagram post-process pipeline, then validate.
# Usage: drawio-postprocess.sh file.drawio
#
# Environment:
#   PLUGIN_LIB          path to <agent-plugins>/plugins/deploy-on-aws/scripts/lib (highest priority)
#   AGENT_PLUGINS_DIR   path to a clone of https://github.com/awslabs/agent-plugins
# If neither is set, these locations are tried (first existing wins):
#   <dir the script was invoked from>/agent-plugins   (on the Grok Bot box: /home/box/tools/agent-plugins)
#   <kb>/agent-plugins, <kb>/../agent-plugins, <kb>/../../agent-plugins,
#   <kb>/../../tools/agent-plugins (on the Grok Bot box: /home/box/tools/agent-plugins), ~/tools/agent-plugins
#   ~/agent-plugins
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 file.drawio" >&2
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
  echo "agent-plugins not found. Clone https://github.com/awslabs/agent-plugins and set AGENT_PLUGINS_DIR=/path/to/agent-plugins" >&2
  exit 1
fi

# defusedxml 0.7.1 does not export Element / ElementTree. The official
# fixers annotate with those names, which Python 3.13 evaluates at import.
# Patch the aliases before loading the scripts (do not edit the upstream repo).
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
