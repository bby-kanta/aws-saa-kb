#!/usr/bin/env bash
# .drawio ファイルを、AWS4 公式アイコン入り・白背景の PNG または編集できる .drawio.svg に描画する
# （透明背景は GitHub、特にダークモードで見づらい）。
# Linux（headless。必要なら xvfb-run 経由）と macOS で動く。
# 使い方: render-drawio.sh input.drawio [output.png|output.drawio.svg|output.svg]
#
# 環境変数:
#   DRAWIO              draw.io desktop CLI の実行ファイル（自動検出を上書き）
#   DRAWIO_USE_XVFB     auto（既定） | always | never
#                       auto: Linux では DISPLAY がないとき、または実行ファイルが AppImage のときに
#                       xvfb-run を使う（Grok Bot box では Electron AppImage に必要）。
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "使い方: $0 input.drawio [output.png|output.drawio.svg|output.svg]" >&2
  exit 2
fi

IN="$1"
if [[ ! -f "$IN" ]]; then
  echo "ファイルが見つかりません: $IN" >&2
  exit 1
fi

if [[ $# -ge 2 ]]; then
  OUT="$2"
else
  OUT="${IN%.drawio}.png"
fi

# このスクリプトの実際の場所（シンボリックリンクをたどった先）と、呼び出しに使われたディレクトリを解決する。
INVOKED_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="${BASH_SOURCE[0]}"
while [[ -L "$SELF" ]]; do
  LINK="$(readlink "$SELF")"
  if [[ "$LINK" == /* ]]; then SELF="$LINK"; else SELF="$(dirname "$SELF")/$LINK"; fi
done
REAL_DIR="$(cd -P "$(dirname "$SELF")" && pwd)"
# REAL_DIR = <kb>/.agents/skills/ryo-aws-diagram/scripts、KB_ROOT = <kb>
KB_ROOT="$(cd -P "$REAL_DIR/../../../.." && pwd)"

OS="$(uname -s)"

find_drawio() {
  local c
  if [[ -n "${DRAWIO:-}" ]]; then
    if [[ -x "$DRAWIO" ]]; then echo "$DRAWIO"; return 0; fi
    echo "DRAWIO が設定されていますが実行できません: $DRAWIO" >&2; return 1
  fi
  for c in drawio draw.io; do
    if c="$(command -v "$c" 2>/dev/null)" && [[ -n "$c" ]]; then echo "$c"; return 0; fi
  done
  local candidates=()
  if [[ "$OS" == "Darwin" ]]; then
    candidates+=(
      "/Applications/draw.io.app/Contents/MacOS/draw.io"
      "$HOME/Applications/draw.io.app/Contents/MacOS/draw.io"
    )
  fi
  # AppImage の場所（Linux）: 呼び出されたスクリプトの隣（Grok Bot box では
  # /home/box/tools/drawio/drawio.AppImage）、実体スクリプトの隣、KB clone の隣。
  local d f
  for d in "$INVOKED_DIR" "$REAL_DIR" "$REAL_DIR/.." "$KB_ROOT" "$KB_ROOT/.." "$HOME/tools" "$HOME/.local/bin"; do
    candidates+=("$d/drawio/drawio.AppImage" "$d/drawio.AppImage")
    for f in "$d"/drawio/*.AppImage "$d"/drawio-*.AppImage; do
      [[ -e "$f" ]] && candidates+=("$f")
    done
  done
  for c in "${candidates[@]}"; do
    if [[ -x "$c" ]]; then echo "$c"; return 0; fi
  done
  return 1
}

if ! DRAWIO_BIN="$(find_drawio)"; then
  echo "draw.io desktop CLI が見つかりません。draw.io desktop をインストールするか（macOS: brew install --cask drawio、Linux: AppImage）、DRAWIO=/path/to/drawio を設定してください" >&2
  exit 1
fi

# 出力拡張子から形式を判断する。.drawio.svg はこのリポジトリの慣習
# （diagram XML を埋め込んだ編集できる SVG）。
case "$OUT" in
  *.drawio.svg|*.svg) FORMAT=svg ;;
  *.png) FORMAT=png ;;
  *.jpg|*.jpeg) FORMAT=jpg ;;
  *)
    echo "対応していない出力拡張子です: $OUT（.png または .drawio.svg を使ってください）" >&2
    exit 2
    ;;
esac

# draw.io には --background CLI フラグがない。-t を付けない PNG はすでに不透明の白だが、
# SVG は mxGraphModel に background="#ffffff" がないと透明になる。
# 一時ファイルにコピーしてこの属性を確実に付け、すべての書き出しを白背景にする。
# -t / --transparent は絶対に渡さない。
TMPDIR_R=$(mktemp -d)
trap 'rm -rf "$TMPDIR_R"' EXIT
TMPIN="$TMPDIR_R/input.drawio"
python3 - "$IN" "$TMPIN" << 'PY'
import re, sys
src, dest = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()

def add_bg(m):
    tag = m.group(0)
    if re.search(r"\bbackground=", tag):
        return re.sub(r'background="[^"]*"', 'background="#ffffff"', tag)
    if tag.endswith("/>"):
        return tag[:-2] + ' background="#ffffff"/>'
    return tag[:-1] + ' background="#ffffff">'

new, n = re.subn(r"<mxGraphModel\b[^>]*/?>", add_bg, text, count=1)
if n != 1:
    sys.exit(f"{src} では mxGraphModel が1つだけ必要ですが、{n} 個あります")
open(dest, "w", encoding="utf-8").write(new)
PY

# --theme light は light-dark() の fill を light 側に固定し、読みやすい light export にする。
# -s 2 = 2倍 scale（チャットでシャープな PNG）。-b 10 = 10px border（スキルの既定）。
# SVG では --embed-diagram が diagram XML を残し、draw.io で開き直せるようにする。
# --no-sandbox と --disable-gpu は headless Linux 環境で必要。
COMMON=( -x --theme light -b 10 )
RUNNER=()
if [[ "$OS" != "Darwin" ]]; then
  COMMON+=( --no-sandbox --disable-gpu )
  USE_XVFB="${DRAWIO_USE_XVFB:-auto}"
  if [[ "$USE_XVFB" == "auto" ]]; then
    if [[ -z "${DISPLAY:-}" || "$DRAWIO_BIN" == *.AppImage ]]; then USE_XVFB=always; else USE_XVFB=never; fi
  fi
  if [[ "$USE_XVFB" == "always" ]]; then
    if command -v xvfb-run >/dev/null 2>&1; then
      RUNNER=( xvfb-run -a )
    else
      echo "警告: xvfb-run が見つかりません。draw.io を直接実行します" >&2
    fi
  fi
fi

if [[ "$FORMAT" == "svg" ]]; then
  if [[ ${#RUNNER[@]} -gt 0 ]]; then
    "${RUNNER[@]}" "$DRAWIO_BIN" "${COMMON[@]}" -f svg --embed-diagram -o "$OUT" "$TMPIN"
  else
    "$DRAWIO_BIN" "${COMMON[@]}" -f svg --embed-diagram -o "$OUT" "$TMPIN"
  fi
else
  if [[ ${#RUNNER[@]} -gt 0 ]]; then
    "${RUNNER[@]}" "$DRAWIO_BIN" "${COMMON[@]}" -f "$FORMAT" -s 2 -o "$OUT" "$TMPIN"
  else
    "$DRAWIO_BIN" "${COMMON[@]}" -f "$FORMAT" -s 2 -o "$OUT" "$TMPIN"
  fi
fi
