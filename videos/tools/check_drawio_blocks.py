#!/usr/bin/env python3
"""Warn about likely explanation-only text blocks and suspicious orange lines in draw.io diagrams.

This is a heuristic checker, not a semantic proof. It is intended to catch
large prose cards before they are embedded in videos; structural resource
labels, CIDRs and route rows are expected to remain in diagrams. Orange-line
checks are conservative warnings for geometry patterns that often cause
visible misalignment.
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

ORANGE_STROKE_COLORS = {"#FF9900", "#ED7100", "#F58534"}
BOUNDARY_EPSILON = 0.02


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


def absolute_geometry(cell: ET.Element, cells_by_id: dict[str, ET.Element]) -> tuple[float, float, float, float]:
    x, y, width, height = geometry(cell)
    parent_id = cell.attrib.get("parent", "")
    seen: set[str] = set()
    while parent_id and parent_id not in seen:
        seen.add(parent_id)
        parent = cells_by_id.get(parent_id)
        if parent is None:
            break
        parent_x, parent_y, _, _ = geometry(parent)
        x += parent_x
        y += parent_y
        parent_id = parent.attrib.get("parent", "")
    return x, y, width, height


def stroke_color(cell: ET.Element) -> str:
    return parse_style(cell.attrib.get("style", "")).get("strokeColor", "").upper()


def orange_stroke(cell: ET.Element) -> bool:
    return stroke_color(cell) in ORANGE_STROKE_COLORS


def float_or_none(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def contains_with_padding(outer: tuple[float, float, float, float], inner: tuple[float, float, float, float]) -> tuple[list[float], bool]:
    ox, oy, ow, oh = outer
    ix, iy, iw, ih = inner
    pads = [ix - ox, (ox + ow) - (ix + iw), iy - oy, (oy + oh) - (iy + ih)]
    return pads, all(pad >= -2 for pad in pads)


def finding_base(path: pathlib.Path, cell: ET.Element, text: str, geom: tuple[float, float, float, float] | None = None) -> dict:
    x, y, width, height = geom if geom is not None else geometry(cell)
    return {
        "file": str(path),
        "cell_id": cell.attrib.get("id", ""),
        "text": re.sub(r"\s+", " ", text)[:110] or "オレンジ線",
        "x": x,
        "y": y,
        "width": width,
        "height": height,
    }


def inspect_orange_geometry(path: pathlib.Path, cells: list[ET.Element]) -> list[dict]:
    findings: list[dict] = []
    vertices = [
        cell
        for cell in cells
        if cell.tag == "mxCell" and cell.attrib.get("edge") != "1" and cell.attrib.get("vertex") == "1"
    ]

    cells_by_id = {cell.attrib.get("id", ""): cell for cell in cells}
    cell_ids = set(cells_by_id)
    edge_adjacency: dict[str, set[str]] = {}
    for edge_cell in cells:
        if edge_cell.tag != "mxCell" or edge_cell.attrib.get("edge") != "1":
            continue
        source = edge_cell.attrib.get("source")
        target = edge_cell.attrib.get("target")
        if source and target:
            edge_adjacency.setdefault(source, set()).add(target)
            edge_adjacency.setdefault(target, set()).add(source)
    for cell in cells:
        if cell.tag != "mxCell" or not orange_stroke(cell):
            continue

        if cell.attrib.get("edge") == "1":
            style = parse_style(cell.attrib.get("style", ""))
            text = strip_html(cell.attrib.get("value", "")) or f"{cell.attrib.get('source', '?')} → {cell.attrib.get('target', '?')}"
            if not cell.attrib.get("source") or not cell.attrib.get("target"):
                findings.append({
                    **finding_base(path, cell, text),
                    "level": "warning",
                    "reason": "オレンジ線が source/target に接続されていません。図形を動かすと線だけずれる可能性があります",
                })
            else:
                missing_endpoints = [
                    key
                    for key in ("source", "target")
                    if cell.attrib.get(key) not in cell_ids
                ]
                if missing_endpoints:
                    findings.append({
                        **finding_base(path, cell, text),
                        "level": "warning",
                        "reason": "オレンジ線の接続先 cell が図の中にありません: " + ",".join(missing_endpoints),
                    })

            for prefix in ("exit", "entry"):
                x = float_or_none(style.get(f"{prefix}X"))
                y = float_or_none(style.get(f"{prefix}Y"))
                values = [value for value in (x, y) if value is not None]
                if any(value < -BOUNDARY_EPSILON or value > 1 + BOUNDARY_EPSILON for value in values):
                    findings.append({
                        **finding_base(path, cell, text),
                        "level": "warning",
                        "reason": f"オレンジ線の {prefix} 接続位置が図形の外に出ています",
                    })
                elif x is not None and y is not None:
                    distance_to_boundary = min(x, 1 - x, y, 1 - y)
                    if distance_to_boundary > BOUNDARY_EPSILON:
                        findings.append({
                            **finding_base(path, cell, text),
                            "level": "warning",
                            "reason": f"オレンジ線の {prefix} 接続位置が図形の辺ではなく内側を指しています",
                        })

                for axis in ("X", "Y"):
                    offset = float_or_none(style.get(f"{prefix}D{axis.lower()}"))
                    if offset is not None and abs(offset) > 0.5:
                        findings.append({
                            **finding_base(path, cell, text),
                            "level": "warning",
                            "reason": f"オレンジ線の {prefix} 接続位置に {offset:.0f}px の補正があります。ずれて見えないか確認してください",
                        })
            continue

        style = cell.attrib.get("style", "")
        x, y, width, height = absolute_geometry(cell, cells_by_id)
        if style.startswith("line;") and width >= 500 and height <= 20 and y < 130:
            line_right = x + width
            vertex_rects = {other: absolute_geometry(other, cells_by_id) for other in vertices}
            content_cells = []
            for other in vertices:
                if other is cell:
                    continue
                ox, oy, ow, _ = vertex_rects[other]
                if oy >= 110 and ow > 0 and ox < line_right + 24:
                    content_cells.append(other)

            content_ids = {other.attrib.get("id", "") for other in content_cells if other.attrib.get("id", "")}
            stack = list(content_ids)
            while stack:
                current = stack.pop()
                for connected_id in edge_adjacency.get(current, set()):
                    if connected_id in content_ids:
                        continue
                    connected = cells_by_id.get(connected_id)
                    if connected is None or connected.attrib.get("vertex") != "1":
                        continue
                    content_ids.add(connected_id)
                    content_cells.append(connected)
                    stack.append(connected_id)

            attached_cells = []
            for other in vertices:
                if other is cell or other in content_cells:
                    continue
                ox, oy, ow, oh = vertex_rects[other]
                if oy < 110 or ow <= 0:
                    continue
                for content in content_cells:
                    cx, cy, cw, ch = vertex_rects[content]
                    horizontal_overlap = min(ox + ow, cx + cw) - max(ox, cx)
                    vertical_gap = max(oy - (cy + ch), cy - (oy + oh), 0)
                    if horizontal_overlap > 0 and vertical_gap <= 40:
                        attached_cells.append(other)
                        break
            content_cells.extend(attached_cells)

            baseline_right = 0.0
            for content in content_cells:
                ox, oy, ow, _ = vertex_rects[content]
                if oy >= 110 and ow > 0:
                    baseline_right = max(baseline_right, ox + ow)

            shortfall = baseline_right - line_right
            if baseline_right and shortfall > 24 and shortfall / max(baseline_right, 1) > 0.015:
                findings.append({
                    **finding_base(path, cell, "タイトル下のオレンジ線", (x, y, width, height)),
                    "level": "warning",
                    "reason": f"タイトル下のオレンジ線が本文の右端より約 {shortfall:.0f}px 短く、右側だけ余白が大きく見える可能性があります",
                })

    orange_outlines = []
    for cell in vertices:
        if not orange_stroke(cell):
            continue
        style_map = parse_style(cell.attrib.get("style", ""))
        fill = style_map.get("fillColor", "").lower()
        x, y, width, height = absolute_geometry(cell, cells_by_id)
        is_aws_group = "shape=mxgraph.aws4.group" in cell.attrib.get("style", "")
        if width >= 20 and height >= 10 and fill in {"", "none", "transparent"} and not is_aws_group and not cell.attrib.get("style", "").startswith("line;"):
            orange_outlines.append(cell)

    candidate_inners = [cell for cell in vertices if not orange_stroke(cell) and not cell.attrib.get("style", "").startswith("line;")]
    for outer in orange_outlines:
        outer_rect = absolute_geometry(outer, cells_by_id)
        ox, oy, ow, oh = outer_rect
        outer_area = max(ow * oh, 1)
        uneven_inners: list[ET.Element] = []
        for inner in candidate_inners:
            if inner is outer:
                continue
            inner_rect = absolute_geometry(inner, cells_by_id)
            ix, iy, iw, ih = inner_rect
            if iw * ih / outer_area < 0.2:
                continue
            pads, contained = contains_with_padding(outer_rect, inner_rect)
            if not contained:
                continue
            if max(pads) - min(pads) > 10:
                uneven_inners.append(inner)

        if uneven_inners:
            inner = uneven_inners[0]
            text = strip_html(outer.attrib.get("value", "")) or strip_html(inner.attrib.get("value", "")) or "オレンジの強調枠"
            reason = "オレンジの強調枠と内側の図形の余白が上下左右で不均等で、枠がずれて見える可能性があります"
            if len(uneven_inners) > 1:
                reason += f"（{len(uneven_inners)}個の内側図形で不均等）"
            findings.append({
                **finding_base(path, outer, text, outer_rect),
                "level": "warning",
                "reason": reason,
            })

    return findings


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
        findings.extend(inspect_orange_geometry(path, cells))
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
    parser = argparse.ArgumentParser(description="draw.io図の説明専用ブロック候補とオレンジ線のずれ候補を検出する")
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
