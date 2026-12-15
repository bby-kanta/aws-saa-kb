#!/usr/bin/env python3
"""Warn about likely explanation-only text blocks in draw.io diagrams.

This is a heuristic checker, not a semantic proof. It is intended to catch
large prose cards before they are embedded in videos; structural resource
labels, CIDRs and route rows are expected to remain in diagrams.
"""

from __future__ import annotations

import argparse
import base64
import glob
import html
import json
import pathlib
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib

EXPLICIT_EXPLANATION_MARKERS = (
    "実際の会社だと",
    "公式の決まり",
)

EXPLANATION_HEADING = re.compile(
    r"^(?:NG\s*の理由|OK\s*にするには|料金|前提|注記|推奨|使えるのは|名前はそのまま|アクセスの制御|どのサブネットでも同じ)\s*[:：/]"
)

STRUCTURAL_TOKEN_PATTERNS = [
    r"\baws_[A-Za-z0-9_]+\b",
    r"\bAWS::[A-Za-z0-9:]+",
    r"\b(?:\d{1,3}\.){3}\d{1,3}/\d{1,2}\b",
    r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    r"::/\d{1,3}",
    r"\b(?:[0-9A-Fa-f]{0,4}:){2,}[0-9A-Fa-f:]*(?:/\d{1,3})?\b",
    r"→",
]

SERVICE_WORDS = re.compile(
    r"\b(?:VPC|EC2|ENI|IGW|NAT|AZ|S3|DynamoDB|DNS|ACL|SG|ALB|RDS|Lambda|IPv6|CIDR)\b",
    re.IGNORECASE,
)
SNAKE_CASE_TOKEN = re.compile(r"\b[a-z]+_[a-z0-9_]+\b")
ROUTE_OR_CIDR = re.compile(r"→|(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?|::/\d{1,3}")


def strip_html(value: str) -> str:
    text = html.unescape(value or "")
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</div\s*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def parse_style(style: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for part in (style or "").split(";"):
        if "=" in part:
            key, value = part.split("=", 1)
            result[key] = value
    return result


def load_mxfile(path: pathlib.Path) -> ET.Element:
    tree = ET.parse(path)
    root = tree.getroot()
    if root.tag == "mxfile":
        return root
    content = root.attrib.get("content")
    if not content:
        raise ValueError(f"{path}: embedded draw.io content が見つかりません")
    return ET.fromstring(content)


def decode_compressed_diagram(data: str) -> ET.Element | None:
    try:
        encoded = data.strip()
        encoded += "=" * (-len(encoded) % 4)
        compressed = base64.b64decode(encoded)
        inflated = zlib.decompress(compressed, -15).decode("utf-8")
        return ET.fromstring(urllib.parse.unquote(inflated))
    except Exception:
        return None


def model_roots(mx: ET.Element) -> list[ET.Element]:
    roots: list[ET.Element] = []
    for diagram in mx.findall("./diagram"):
        model = diagram.find("mxGraphModel")
        if model is None and diagram.text and diagram.text.strip():
            model = decode_compressed_diagram(diagram.text)
        if model is not None:
            root = model.find("root")
            if root is not None:
                roots.append(root)
    return roots


def geometry(cell: ET.Element) -> tuple[float, float, float, float]:
    geo = cell.find("mxGeometry")
    if geo is None:
        return 0.0, 0.0, 0.0, 0.0

    def number(name: str) -> float:
        try:
            return float(geo.attrib.get(name, "0"))
        except ValueError:
            return 0.0

    return number("x"), number("y"), number("width"), number("height")


def is_visible_block(cell: ET.Element, width: float, y: float) -> bool:
    style = cell.attrib.get("style", "")
    style_map = parse_style(style)
    fill = style_map.get("fillColor", "")
    stroke = style_map.get("strokeColor", "")
    has_paint = fill.lower() not in {"", "none", "transparent"} or stroke.lower() not in {"", "none", "transparent"}
    if has_paint and not style.startswith("text;"):
        return True
    # タイトル直下ではない独立テキストも、説明だけの置き場になり得るので候補にする。
    return style.startswith("text;") and not (y < 100 and width >= 1500)


def residual_prose(text: str) -> str:
    residual = text
    for pattern in STRUCTURAL_TOKEN_PATTERNS:
        residual = re.sub(pattern, " ", residual)
    residual = SERVICE_WORDS.sub(" ", residual)
    residual = re.sub(r"\b\d+(?:\.\d+)?\b", " ", residual)
    residual = re.sub(r"[\s\n/・＝=（）()「」『』:：,，。!！?？+\-]", "", residual)
    return residual


def structural_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    if SNAKE_CASE_TOKEN.search(stripped) or ROUTE_OR_CIDR.search(stripped):
        return True
    return bool(SERVICE_WORDS.search(stripped)) and len(residual_prose(stripped)) <= 12


def mostly_structural(text: str) -> bool:
    lines = [line for line in re.split(r"[\n/]", text) if line.strip()]
    if not lines:
        return False
    return sum(1 for line in lines if structural_line(line)) / len(lines) >= 0.6


def edge_counts(cells: list[ET.Element]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for cell in cells:
        if cell.attrib.get("edge") != "1":
            continue
        for key in ("source", "target"):
            target = cell.attrib.get(key)
            if target:
                counts[target] = counts.get(target, 0) + 1
    return counts


def inspect_file(path: pathlib.Path) -> tuple[list[dict], str | None]:
    try:
        mx = load_mxfile(path)
    except Exception as exc:
        return [], f"{path}: {exc}"

    roots = model_roots(mx)
    if not roots:
        return [], f"{path}: mxGraphModel を読めません"

    findings: list[dict] = []
    for model_root in roots:
        cells = list(model_root)
        connections = edge_counts(cells)
        for cell in cells:
            if cell.tag != "mxCell" or cell.attrib.get("edge") == "1":
                continue
            text = strip_html(cell.attrib.get("value", ""))
            if not text:
                continue
            x, y, width, height = geometry(cell)
            if not is_visible_block(cell, width, y):
                continue

            excerpt = re.sub(r"\s+", " ", text)[:110]
            base = {
                "file": str(path),
                "cell_id": cell.attrib.get("id", ""),
                "text": excerpt,
                "x": x,
                "y": y,
                "width": width,
                "height": height,
            }
            for marker in EXPLICIT_EXPLANATION_MARKERS:
                if marker in text:
                    findings.append({**base, "level": "error", "reason": f"説明専用ブロックの例（{marker}）が図に残っています"})
                    break
            else:
                normalized = re.sub(r"\s+", "", text)
                residual = residual_prose(text)
                sentence_count = len(re.findall(r"[。！？]", text))
                likely_long_prose = len(text) >= 50 and len(residual) >= 30
                likely_sentence = sentence_count > 0 and len(text) >= 45 and len(residual) >= 25
                has_explanation_heading = bool(EXPLANATION_HEADING.search(normalized))
                structural_without_prose = mostly_structural(text) and sentence_count == 0 and not has_explanation_heading
                if not structural_without_prose and (has_explanation_heading or likely_long_prose or likely_sentence):
                    reasons = []
                    if has_explanation_heading:
                        reasons.append("説明見出し")
                    if likely_long_prose:
                        reasons.append("長い本文")
                    if likely_sentence:
                        reasons.append("句点のある説明文")
                    if connections.get(cell.attrib.get("id", ""), 0) == 0:
                        reasons.append("線で結ばれていない")
                    findings.append({**base, "level": "warning", "reason": "説明専用ブロックの可能性: " + "、".join(reasons)})
    return findings, None


def collect_files(args: argparse.Namespace) -> tuple[list[pathlib.Path], list[str]]:
    files: list[pathlib.Path] = []
    missing: list[str] = []
    for raw in args.files:
        path = pathlib.Path(raw)
        if path.is_dir():
            files.extend(sorted(path.glob("*.drawio.svg")))
            files.extend(sorted(path.glob("*.drawio")))
        elif path.exists():
            files.append(path)
        else:
            matches = sorted(glob.glob(raw))
            if matches:
                files.extend(pathlib.Path(match) for match in matches)
            else:
                missing.append(raw)
    if not files and not args.files:
        files = sorted(pathlib.Path("diagrams").glob("*.drawio.svg"))
    return sorted(dict.fromkeys(files)), missing


def main() -> int:
    parser = argparse.ArgumentParser(description="draw.io図の説明専用ブロック候補を検出する")
    parser.add_argument("files", nargs="*", help=".drawio.svg、.drawio、またはそれらを含むディレクトリ。省略時は diagrams/*.drawio.svg")
    parser.add_argument("--strict", action="store_true", help="warning も失敗扱いにする")
    parser.add_argument("--json", action="store_true", help="JSONで出力する")
    args = parser.parse_args()

    files, missing = collect_files(args)
    errors = [f"指定ファイルが見つかりません: {raw}" for raw in missing]
    if not files:
        message = "対象の .drawio.svg が見つかりません"
        errors.append(message)
        if args.json:
            print(json.dumps({"ok": False, "files": 0, "errors": len(errors), "warnings": 0, "findings": [], "parse_errors": errors}, ensure_ascii=False, indent=2))
        else:
            for error in errors:
                print(f"[error] {error}")
        return 1

    findings: list[dict] = []
    for path in files:
        file_findings, error = inspect_file(path)
        findings.extend(file_findings)
        if error:
            errors.append(error)

    error_count = sum(1 for item in findings if item["level"] == "error") + len(errors)
    warning_count = sum(1 for item in findings if item["level"] == "warning")
    result = {
        "ok": error_count == 0 and (warning_count == 0 or not args.strict),
        "files": len(files),
        "errors": error_count,
        "warnings": warning_count,
        "findings": findings,
        "parse_errors": errors,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for error in errors:
            print(f"[error] {error}")
        for item in findings:
            print(f"[{item['level']}] {item['file']}:{item['cell_id']} {item['reason']} -- {item['text']}")
        print(f"drawio-blocks: files={len(files)} errors={error_count} warnings={warning_count}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
