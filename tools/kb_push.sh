#!/usr/bin/env bash
# 使い方: bash /home/box/study/kb_push.sh "コミットメッセージ"
# export_kb.py を実行 → tools/ に控えをコピー → コミット → main に push。
# トークン（GITHUB_AWS_SAA_KB_TOKEN）は一時ヘッダーとしてだけ使い、表示・保存しない。
set -euo pipefail
KB=/home/box/study/aws-saa-kb
MSG="${1:-update: $(date '+%Y-%m-%d %H:%M') JST}"
python3 /home/box/study/export_kb.py > /tmp/export_kb_last.json
python3 - <<'PY'
import json; r = json.load(open("/tmp/export_kb_last.json"))
bad = {k: r[k] for k in ("unmapped_questions", "one_way_links", "links_to_missing_topics", "unknown_topic_slugs_in_map") if r.get(k)}
if bad: print("警告:", json.dumps(bad, ensure_ascii=False))
PY
mkdir -p "$KB/tools" && cp /home/box/study/export_kb.py "$KB/tools/export_kb.py" && cp /home/box/study/kb_push.sh "$KB/tools/kb_push.sh"
cd "$KB"
git add -A
if git diff --cached --quiet; then echo "変更なし"; else
  git -c user.name="AWS SAA勉強Bot" -c user.email="bot@localhost" commit -q -m "$MSG"; fi
: "${GITHUB_AWS_SAA_KB_TOKEN:?GITHUB_AWS_SAA_KB_TOKEN が未設定です}"
AUTH=$(printf 'x-access-token:%s' "$GITHUB_AWS_SAA_KB_TOKEN" | base64 -w0)
git -c credential.helper= -c "http.extraheader=AUTHORIZATION: basic $AUTH" push -q origin main 2>&1 | sed 's/x-access-token[^ ]*/***/g'
unset AUTH
git log -1 --format='pushed %H %s'
