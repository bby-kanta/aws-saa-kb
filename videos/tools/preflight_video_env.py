#!/usr/bin/env python3
"""Preflight checks for long HyperFrames renders and audio pipelines.

The checks are intentionally small and dependency-free. They verify the tools
that will actually be resolved from PATH, not only tools installed elsewhere on
the machine.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import urllib.request


def parse_version(text: str) -> tuple[int, ...] | None:
    match = re.search(r"(\d+(?:\.\d+)*)", text)
    if not match:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def version_at_least(found: tuple[int, ...], minimum: tuple[int, ...]) -> bool:
    width = max(len(found), len(minimum))
    return found + (0,) * (width - len(found)) >= minimum + (0,) * (width - len(minimum))


def version_output(cmd: list[str]) -> tuple[str | None, str | None]:
    try:
        proc = subprocess.run(cmd, check=False, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"error: {exc}"
    line = (proc.stdout.splitlines() or [""])[0].strip()
    if proc.returncode != 0:
        return None, f"終了コード {proc.returncode}: {line}"
    return line, None


def add(results: list[dict], level: str, name: str, message: str) -> None:
    results.append({"level": level, "name": name, "message": message})


def check_command_version(
    results: list[dict],
    name: str,
    executable: str,
    version_args: list[str],
    minimum: tuple[int, ...],
    fallback: pathlib.Path,
    export_hint: str,
) -> None:
    path = shutil.which(executable)
    if path is None:
        if fallback.is_file():
            add(results, "error", name, f"{executable} が PATH にありません。{export_hint} を先に実行してください。")
        else:
            add(results, "error", name, f"{executable} が見つかりません")
        return

    line, error = version_output([path, *version_args])
    if error is not None or line is None:
        add(results, "error", name, f"バージョン確認コマンドを実行できません: {error}")
        return
    version = parse_version(line)
    if version is None:
        add(results, "error", name, f"バージョンを読めません: {line}")
        return
    if not version_at_least(version, minimum):
        hint = f" {export_hint} を先に実行してください。" if fallback.is_file() else ""
        add(results, "error", name, f"バージョン {'.'.join(map(str, version))} は不足です（{path}）。{'.'.join(map(str, minimum))} 以上が必要です。{hint}")
        return
    add(results, "ok", name, f"{'.'.join(map(str, version))} ({path})")


def read_proc_link(pid: str, name: str) -> str:
    try:
        return os.readlink(f"/proc/{pid}/{name}")
    except OSError:
        return ""


def is_voicevox_process(pid: str, args: str) -> bool:
    lower = args.lower()
    if "preflight_video_env" in lower:
        return False
    if "voicevox" in lower:
        return True
    if "voicevox" in read_proc_link(pid, "exe").lower():
        return True
    if re.search(r"(^|\s)(?:\./)?run(?:\.py)?(?:\s|$)", args) and "voicevox" in read_proc_link(pid, "cwd").lower():
        return True
    return False


def read_proc_cpu_seconds(pid: str) -> float | None:
    try:
        stat = pathlib.Path(f"/proc/{pid}/stat").read_text()
        after_name = stat.rsplit(")", 1)[1].split()
        ticks = int(after_name[11]) + int(after_name[12])
        return ticks / os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, IndexError):
        return None


def current_cpu_percents(pids: list[str], interval: float = 0.4) -> dict[str, float]:
    start = time.monotonic()
    first = {pid: read_proc_cpu_seconds(pid) for pid in pids}
    time.sleep(interval)
    elapsed = time.monotonic() - start
    usage: dict[str, float] = {}
    for pid, first_seconds in first.items():
        if first_seconds is None:
            continue
        second_seconds = read_proc_cpu_seconds(pid)
        if second_seconds is None or elapsed <= 0:
            continue
        usage[pid] = max(0.0, (second_seconds - first_seconds) / elapsed * 100)
    return usage


def check_voicevox(results: list[dict], url: str, required: bool, cpu_threshold: float) -> None:
    if required:
        try:
            with urllib.request.urlopen(url.rstrip("/") + "/version", timeout=3) as resp:
                version = resp.read().decode("utf-8", "replace").strip().strip('"')
            add(results, "ok", "voicevox", f"engine {version} ({url})")
        except Exception as exc:  # urllib raises several exception types depending on the failure
            add(results, "error", "voicevox", f"engine に接続できません: {url} ({exc})")

    try:
        proc = subprocess.run(
            ["ps", "-eo", "pid=,pcpu=,args="],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return
    candidates: list[str] = []
    for line in proc.stdout.splitlines():
        parts = line.split(None, 2)
        if len(parts) >= 3 and is_voicevox_process(parts[0], parts[2]):
            candidates.append(parts[0])

    busy: list[str] = []
    for pid, cpu in current_cpu_percents(candidates).items():
        if cpu >= cpu_threshold:
            busy.append(f"pid {pid} cpu {cpu:.1f}%")
    if busy:
        add(results, "warn", "voicevox-cpu", "合成後の engine が CPU を使い続けています: " + ", ".join(busy))


def check_bgm_dir(results: list[dict], path: pathlib.Path, required: bool) -> None:
    if not required:
        return
    if path.is_dir():
        add(results, "ok", "bgm-dir", str(path))
    else:
        add(results, "error", "bgm-dir", f"BGM音源ディレクトリが見つかりません: {path}")


def check_load(results: list[dict], max_ratio: float) -> None:
    try:
        load1, _, _ = os.getloadavg()
        cpus = os.cpu_count() or 1
    except OSError:
        return
    ratio = load1 / cpus
    if ratio > max_ratio:
        add(results, "warn", "cpu-load", f"load average が高めです: {load1:.2f} / {cpus} CPUs")
    else:
        add(results, "ok", "cpu-load", f"{load1:.2f} / {cpus} CPUs")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="長編HyperFrames renderと音声パイプラインの事前確認")
    ap.add_argument("--min-ffmpeg", default="9.0", help="ffmpeg の最低バージョン（既定: 9.0）")
    ap.add_argument("--min-node", default="22.0", help="Node.js の最低バージョン（既定: 22.0）")
    ap.add_argument("--require-voicevox", action="store_true", help="VOICEVOX engine への接続を必須にする")
    ap.add_argument("--voicevox-url", default="http://127.0.0.1:50021")
    ap.add_argument("--voicevox-cpu-warn", type=float, default=30.0, help="VOICEVOX CPU警告のしきい値（%）")
    ap.add_argument("--require-bgm-dir", action="store_true", help="BGM音源ディレクトリを必須にする")
    ap.add_argument("--bgm-dir", type=pathlib.Path, default=None, help="既定: AWS_SAA_BGM_DIR または /opt/aws-saa-assets/bgm")
    ap.add_argument("--max-load-ratio", type=float, default=1.0, help="load1 / CPU数 の警告しきい値")
    ap.add_argument("--strict", action="store_true", help="警告も失敗として扱う")
    ap.add_argument("--json", action="store_true", help="JSONだけを出力する")
    args = ap.parse_args(argv)

    results: list[dict] = []
    ffmpeg_fallback = pathlib.Path.home() / ".local" / "ffmpeg9" / "bin" / "ffmpeg"
    node_fallback = pathlib.Path.home() / ".local" / "node22latest" / "bin" / "node"
    check_command_version(
        results,
        "ffmpeg",
        "ffmpeg",
        ["-version"],
        parse_version(args.min_ffmpeg) or (9, 0),
        ffmpeg_fallback,
        'export PATH="$HOME/.local/ffmpeg9/bin:$PATH"',
    )
    check_command_version(
        results,
        "node",
        "node",
        ["--version"],
        parse_version(args.min_node) or (22, 0),
        node_fallback,
        'export PATH="$HOME/.local/node22latest/bin:$PATH"',
    )
    check_voicevox(results, args.voicevox_url, args.require_voicevox, args.voicevox_cpu_warn)
    bgm_dir = args.bgm_dir or pathlib.Path(os.environ.get("AWS_SAA_BGM_DIR", "/opt/aws-saa-assets/bgm"))
    check_bgm_dir(results, bgm_dir, args.require_bgm_dir)
    check_load(results, args.max_load_ratio)

    errors = sum(1 for item in results if item["level"] == "error")
    warnings = sum(1 for item in results if item["level"] == "warn")
    failed = errors > 0 or (args.strict and warnings > 0)
    summary = {"ok": not failed, "errors": errors, "warnings": warnings, "checks": results}

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for item in results:
            print(f"[{item['level']}] {item['name']}: {item['message']}")
        state = "failed" if failed else "ok"
        print(f"preflight: {state} ({errors} errors, {warnings} warnings)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
