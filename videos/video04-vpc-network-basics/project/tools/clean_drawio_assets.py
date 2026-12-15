#!/usr/bin/env python3
"""video04 の draw.io 図から説明専用ブロックを取り除き、PNG/SVG を更新する。

構造を読むための短い注記（CIDR、ENI、ルート、OK/NG）は残し、
「実際の会社だと」「公式の決まり」や独立した説明カードは HyperFrames 側へ移す。
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from PIL import Image

PROJECT = pathlib.Path(__file__).resolve().parent.parent
REPO = PROJECT.parents[2]
SRC_DIR = REPO / "diagrams"
OUT_DIR = PROJECT / "assets" / "diagrams"
PAGE_W = 1920
PAGE_H = 1080

# cell id は各図の draw.io ソースに対応する。長文の説明カードだけを対象にし、
# ルート表・リソース名・CIDR・ENI など構造そのものは消さない。
REMOVE = {
    "video04-cidr-overlap-ng-subnets": {"c56", "c57", "c58"},
    "video04-client-cidr-ng-cases": {"c26", "c33", "c34"},
    "video04-client-vpn-two-az": {"c51", "c52", "c53"},
    "video04-egress-only-igw-ipv6": {"c31", "c32", "c33", "c34", "c35", "c36"},
    "video04-eni-owners": {"c41", "c42", "c43"},
    "video04-gateway-vs-interface-endpoint": {"c40", "c41", "c42"},
    "video04-interface-endpoint-ssm": {"c21", "c22", "c23", "c24", "c25"},
    "video04-main-route-table-trap": {"c35", "c36"},
    "video04-nat-per-az": {"c59", "c60", "c61"},
    "video04-overlap-vpc-onprem": {"c36", "c37", "c38"},
    "video04-overlap-vpc-peering": {"c39", "c54"},
    "video04-route-tables-per-subnet": {"c36", "c37"},
    "video04-s3-gateway-endpoint-routes": {"c19", "c20", "c21", "c22", "c23"},
    "video04-subnet-reserved-5": {"c19", "c20", "c21", "c22"},
    "video04-vpc-network-map": {"c38", "c39", "c40"},
}

# 説明文を、構造を読むために必要な短い注記へ縮める。
REPLACE = {
    "video04-client-cidr-ng-cases": {
        "c22": "<b>OK：172.16.0.0/22</b><br>VPC・本社と重ならない",
        "c23": "<b>NG：10.0.0.0/22</b><br>VPC の中",
        "c24": "<b>NG：192.168.0.0/22</b><br>本社の中",
        "c25": "<b>NG：172.16.0.0/24</b><br>/22 より小さい",
    },
    "video04-interface-endpoint-ssm": {
        "c16": "<b>ルートテーブル</b><br>10.0.0.0/16 → local",
    },
    "video04-main-route-table-trap": {
        "c21": "<b>結果：パブリックになる</b>",
        "c34": "<b>結果：プライベートのまま</b>",
    },
    "video04-overlap-vpc-peering": {
        "c34": "<b>× 作れない</b>",
    },
}

RESIZE = {
    "video04-interface-endpoint-ssm": {"c16": {"height": "80"}},
    "video04-main-route-table-trap": {"c21": {"height": "70"}, "c34": {"height": "70"}},
    "video04-overlap-vpc-peering": {"c34": {"height": "70"}},
}


def drawio_command():
    exe = os.environ.get("DRAWIO_BIN", "drawio")
    if pathlib.Path(exe).exists() or shutil.which(exe):
        cmd = [exe]
    else:
        raise SystemExit(f"drawio executable not found: {exe}")
    if os.environ.get("DRAWIO_NO_XVFB") != "1" and shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a"] + cmd
    return cmd


def load_mxfile(svg_path):
    tree = ET.parse(svg_path)
    content = tree.getroot().attrib.get("content")
    if not content:
        raise ValueError(f"{svg_path}: missing embedded drawio content")
    return ET.fromstring(content)


def edit_mxfile(mx, stem):
    root = mx.find("./diagram/mxGraphModel/root")
    if root is None:
        raise ValueError(f"{stem}: mxGraphModel/root not found")
    remove = REMOVE.get(stem, set())
    replace = REPLACE.get(stem, {})
    resize = RESIZE.get(stem, {})
    removed = set()
    replaced = set()

    for cell in list(root):
        cid = cell.attrib.get("id")
        if cid in remove:
            root.remove(cell)
            removed.add(cid)
            continue
        if cid in replace:
            cell.set("value", replace[cid])
            replaced.add(cid)
        if cid in resize:
            geo = cell.find("mxGeometry")
            if geo is not None:
                for key, value in resize[cid].items():
                    geo.set(key, value)

    # 万が一取り除いた cell に接続していた線があれば、孤立線も取り除く。
    for cell in list(root):
        if cell.attrib.get("edge") == "1" and (
            cell.attrib.get("source") in removed or cell.attrib.get("target") in removed
        ):
            root.remove(cell)

    missing = set(replace) - replaced
    if missing:
        raise ValueError(f"{stem}: target cells not found: {sorted(missing)}")
    return removed


def export(drawio, input_path, output_path):
    cmd = drawio + [
        "--no-sandbox",
        "-x",
        "--size",
        "page",
        "-o",
        str(output_path),
        str(input_path),
    ]
    result = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode != 0 or not output_path.exists():
        raise RuntimeError(f"drawio export failed for {input_path.name}: {result.stdout[-2000:]}")


def crop_png(path):
    im = Image.open(path).convert("RGB")
    # drawio の page PNG は 1922x1082 になることがある。1px の外側を落として
    # draw.io の座標と 1920x1080 のキャンバスをそろえる。
    if im.size[0] >= PAGE_W + 2 and im.size[1] >= PAGE_H + 2:
        im = im.crop((1, 1, PAGE_W + 1, PAGE_H + 1))
    elif im.size != (PAGE_W, PAGE_H):
        im = im.resize((PAGE_W, PAGE_H))

    # 下端の空白だけを落とす。左右と上は切らず、既存の targets.json の座標を保つ。
    small = im.convert("L")
    pix = small.load()
    max_y = 0
    step = 2
    for y in range(im.height - 1, 0, -1):
        found = False
        for x in range(0, im.width, step):
            if pix[x, y] < 250:
                found = True
                break
        if found:
            max_y = y
            break
    bottom = min(PAGE_H, max_y + 22)
    if bottom < 500:
        bottom = PAGE_H
    return im.crop((0, 0, PAGE_W, bottom))


def finish_svg(svg_path, mxfile_xml, crop_h, out_path):
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    tree = ET.parse(svg_path)
    root = tree.getroot()
    root.set("width", f"{PAGE_W}px")
    root.set("height", f"{crop_h}px")
    root.set("viewBox", f"0 0 {PAGE_W} {crop_h}")
    root.set("style", "background: #ffffff; background-color: #ffffff; color-scheme: light;")
    root.set("content", mxfile_xml)
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def clean_one(svg_path, drawio, workdir):
    stem = svg_path.name[: -len(".drawio.svg")]
    mx = load_mxfile(svg_path)
    removed = edit_mxfile(mx, stem)
    if stem not in set(REMOVE) | set(REPLACE):
        return None

    edited_drawio = workdir / f"{stem}.drawio"
    plain_svg = workdir / f"{stem}-plain.svg"
    exported_png = workdir / f"{stem}-page.png"
    mxfile_xml = ET.tostring(mx, encoding="unicode")
    ET.ElementTree(mx).write(edited_drawio, encoding="utf-8", xml_declaration=True)

    export(drawio, edited_drawio, plain_svg)
    export(drawio, edited_drawio, exported_png)
    png = crop_png(exported_png)
    png_out = OUT_DIR / f"{stem[len('video04-'):]}.png"
    png.save(png_out, optimize=True)
    finish_svg(plain_svg, mxfile_xml, png.height, svg_path)
    return stem, len(removed), png.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="対象と drawio 実行可能確認だけ行う")
    args = ap.parse_args()
    drawio = drawio_command()
    targets = sorted(SRC_DIR.glob("video04-*.drawio.svg"))
    if len(targets) != 16:
        raise SystemExit(f"expected 16 video04 drawio sources, got {len(targets)}")
    if args.check:
        print(f"targets: {len(targets)}")
        return 0
    results = []
    with tempfile.TemporaryDirectory(prefix="video04-drawio-") as td:
        for path in targets:
            result = clean_one(path, drawio, pathlib.Path(td))
            if result:
                results.append(result)
                print(f"{result[0]}: removed={result[1]} png={result[2][0]}x{result[2][1]}")
    print(f"updated {len(results)} diagrams")
    return 0


if __name__ == "__main__":
    sys.exit(main())
