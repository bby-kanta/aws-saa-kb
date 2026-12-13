#!/usr/bin/env bash
# Render a .drawio file to PNG or editable .drawio.svg with official AWS4 icons
# and a white background (transparent looks bad on GitHub, especially dark mode).
# Works on Linux (headless, via xvfb-run when needed) and macOS.
# Usage: render-drawio.sh input.drawio [output.png|output.drawio.svg|output.svg]
#
# Environment:
#   DRAWIO              draw.io desktop CLI binary (overrides auto-detection)
#   DRAWIO_USE_XVFB     auto (default) | always | never
#                       auto: Linux uses xvfb-run when there is no DISPLAY, or when the
#                       binary is an AppImage (Electron AppImages need it on the Grok Bot box).
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 input.drawio [output.png|output.drawio.svg|output.svg]" >&2
  exit 2
fi

IN="$1"
if [[ ! -f "$IN" ]]; then
  echo "File not found: $IN" >&2
  exit 1
fi

if [[ $# -ge 2 ]]; then
  OUT="$2"
else
  OUT="${IN%.drawio}.png"
fi

# Resolve this script's real location (follow symlinks), and the directory it was invoked from.
INVOKED_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="${BASH_SOURCE[0]}"
while [[ -L "$SELF" ]]; do
  LINK="$(readlink "$SELF")"
  if [[ "$LINK" == /* ]]; then SELF="$LINK"; else SELF="$(dirname "$SELF")/$LINK"; fi
done
REAL_DIR="$(cd -P "$(dirname "$SELF")" && pwd)"
# REAL_DIR = <kb>/.agents/skills/ryo-aws-diagram/scripts ; KB_ROOT = <kb>
KB_ROOT="$(cd -P "$REAL_DIR/../../../.." && pwd)"

OS="$(uname -s)"

find_drawio() {
  local c
  if [[ -n "${DRAWIO:-}" ]]; then
    if [[ -x "$DRAWIO" ]]; then echo "$DRAWIO"; return 0; fi
    echo "DRAWIO is set but not executable: $DRAWIO" >&2; return 1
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
  # AppImage locations (Linux): next to the invoked script (on the Grok Bot box:
  # /home/box/tools/drawio/drawio.AppImage), next to the real script, beside the KB clone.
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
  echo "draw.io desktop CLI not found. Install draw.io desktop (macOS: brew install --cask drawio; Linux: AppImage) or set DRAWIO=/path/to/drawio" >&2
  exit 1
fi

# Infer format from the output extension. .drawio.svg is the repo convention
# (editable SVG with embedded diagram XML).
case "$OUT" in
  *.drawio.svg|*.svg) FORMAT=svg ;;
  *.png) FORMAT=png ;;
  *.jpg|*.jpeg) FORMAT=jpg ;;
  *)
    echo "Unsupported output extension: $OUT (use .png or .drawio.svg)" >&2
    exit 2
    ;;
esac

# draw.io has no --background CLI flag. PNG without -t is already opaque white,
# but SVG is transparent unless mxGraphModel has background="#ffffff".
# Copy to a temp file and ensure that attribute so every export is white.
# Never pass -t / --transparent.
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
    sys.exit(f"expected 1 mxGraphModel in {src}, got {n}")
open(dest, "w", encoding="utf-8").write(new)
PY

# --theme light bakes light-dark() fills for a readable light export.
# -s 2 = 2x scale (sharp PNG in chat). -b 10 = 10px border (skill default).
# For SVG, --embed-diagram keeps the diagram XML so draw.io can reopen the file.
# --no-sandbox and --disable-gpu are needed in headless Linux environments.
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
      echo "warning: xvfb-run not found; running draw.io directly" >&2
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
