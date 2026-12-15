#!/bin/bash
# video04 をリポジトリ内の決定論的パイプラインで再構築する。
# 既定: 音声合成 → audio_meta → シーン/タイムライン → START/BGM計画 → BGM bed → build → check
# 例: RENDER=1 ./rebuild.sh まで実行すると ../renders/video04_full.mp4 も作る。
set -euo pipefail

VIDEO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$VIDEO_DIR/../.." && pwd)"
PROJECT_DIR="$VIDEO_DIR/project"
export AWS_SAA_BGM_DIR="${AWS_SAA_BGM_DIR:-/opt/aws-saa-assets/bgm}"
if ! command -v npx >/dev/null 2>&1 && [ -x "$HOME/.local/node22latest/bin/npx" ]; then
  export PATH="$HOME/.local/node22latest/bin:$PATH"
fi
if [ -x "$HOME/.local/ffmpeg9/bin/ffmpeg" ]; then
  export PATH="$HOME/.local/ffmpeg9/bin:$PATH"
fi

cd "$REPO_ROOT"
PREFLIGHT_ARGS=(--require-bgm-dir)
if [ "${SKIP_VOICE:-0}" != "1" ]; then
  PREFLIGHT_ARGS+=(--require-voicevox)
fi
python3 videos/tools/preflight_video_env.py "${PREFLIGHT_ARGS[@]}"
python3 videos/tools/check_drawio_blocks.py diagrams/video04-*.drawio.svg

if [ "${SKIP_VOICE:-0}" != "1" ]; then
  python3 videos/tools/run_audio_pipeline.py videos/video04-vpc-network-basics --only voice
fi
python3 videos/tools/run_audio_pipeline.py videos/video04-vpc-network-basics --only audio-meta

cd "$PROJECT_DIR"
python3 tools/make_config.py
python3 tools/scenes_v4.py
python3 tools/build.py

cd "$REPO_ROOT"
python3 videos/tools/run_audio_pipeline.py videos/video04-vpc-network-basics --only plan-stings --only plan-bgm

cd "$PROJECT_DIR"
python3 tools/scenes_v4.py

cd "$REPO_ROOT"
python3 videos/tools/run_audio_pipeline.py videos/video04-vpc-network-basics --only make-bed

cd "$PROJECT_DIR"
python3 tools/build.py
npx --yes hyperframes@0.10.15 check

if [ "${RENDER:-0}" = "1" ]; then
  python3 "$REPO_ROOT/videos/tools/preflight_video_env.py" --strict
  mkdir -p "$VIDEO_DIR/renders"
  HF_SEGMENTED_CAPTURE=true npx --yes hyperframes@0.10.15 render --output "$VIDEO_DIR/renders/video04_full.mp4"
  cd "$REPO_ROOT"
  python3 videos/tools/run_audio_pipeline.py videos/video04-vpc-network-basics --only review-mp4
fi
