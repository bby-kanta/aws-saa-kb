#!/usr/bin/env python3
"""Make a 1080x1920 YouTube Shorts thumbnail from a JSON spec."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
NAVY = '#232F3E'
DARK = '#17212B'
ORANGE = '#FF9900'
ORANGE2 = '#E8772E'
ORANGE_TEXT = '#C25A12'
RED = '#C0392B'
BG = '#F5F7FA'
WHITE = '#FFFFFF'
MINT = '#7DF9B9'
BLUE = '#8CC8FF'
OFF = '#FFF4EC'

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOGO = ROOT / 'assets' / 'aws-logo-transparent.png'
DEFAULT_JP = Path.home() / 'aws-saa-kb-fonts' / 'NotoSansJP-VF.ttf'
DEFAULT_MONO = Path.home() / '.local' / 'share' / 'fonts' / 'JetBrainsMono-Bold.ttf'


def load_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('spec', type=Path, help='thumbnail spec JSON')
    parser.add_argument('-o', '--out', type=Path, required=True)
    parser.add_argument('--logo', type=Path, default=DEFAULT_LOGO)
    parser.add_argument('--jp-font', type=Path, default=DEFAULT_JP)
    parser.add_argument('--mono-font', type=Path, default=DEFAULT_MONO)
    return parser.parse_args()


def first_usable_font(*paths):
    for path in paths:
        try:
            ImageFont.truetype(str(path), 12)
            return path
        except OSError:
            pass
    raise FileNotFoundError(paths[0])


def main():
    args = load_args()
    spec = json.loads(args.spec.read_text(encoding='utf-8'))
    mono_font = first_usable_font(
        args.mono_font,
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'),
        args.jp_font,
    )

    def font(size, mono=False):
        return ImageFont.truetype(str(mono_font if mono else args.jp_font), int(size))

    def center(draw, xy, text, fnt, fill, stroke=0, stroke_fill=None):
        draw.text(xy, text, font=fnt, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=stroke_fill or fill)

    def left(draw, xy, text, fnt, fill):
        draw.text(xy, text, font=fnt, fill=fill, anchor='la')

    def rounded(draw, box, radius, fill, outline=None, width=1):
        draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

    def text_width(draw, text, fnt):
        return draw.textbbox((0, 0), text, font=fnt)[2]

    def fit_font(draw, text, max_width, start, minimum=42, mono=False):
        size = start
        while size > minimum and text_width(draw, text, font(size, mono)) > max_width:
            size -= 2
        return font(size, mono)

    def code_color(line):
        stripped = line.strip()
        if stripped.startswith(('data ', 'resource ', 'module ', 'locals', 'principals', 'condition')):
            return ORANGE2
        if stripped.startswith(('type', 'identifiers', 'actions', 'resources', 'effect', 'sid', 'vpc_id', 'service_name', 'vpc_endpoint_type', 'subnet_ids', 'security_group_ids', 'private_dns_enabled')):
            return BLUE
        if '"' in line or 'local.' in line:
            return MINT
        return WHITE

    def draw_code(draw, code, x, y, max_width, max_height):
        size = 30
        while size > 20:
            fnt = font(size, True)
            widest = max((text_width(draw, line, fnt) for line in code), default=0)
            leading = round(size * 1.18)
            if widest <= max_width and leading * len(code) <= max_height:
                break
            size -= 1
        leading = round(size * 1.18)
        yy = y + max(0, (max_height - leading * len(code)) // 2)
        for line in code:
            left(draw, (x, yy), line, font(size, True), code_color(line))
            yy += leading

    im = Image.new('RGB', (W, H), BG)
    draw = ImageDraw.Draw(im)
    draw.ellipse((-180, -150, 300, 330), fill='#EAF0F6')
    draw.ellipse((880, 1690, 1220, 2030), fill='#FFF0DF')

    logo = Image.open(args.logo).convert('RGBA')
    logo_width = 360
    logo = logo.resize((logo_width, round(logo_width * logo.height / logo.width)), Image.Resampling.LANCZOS)
    im.paste(logo, (60, 120), logo)
    draw.line((465, 162, 465, 268), fill=ORANGE, width=8)
    left(draw, (505, 171), '1分解説', font(66), NAVY)

    title1 = fit_font(draw, spec['title1'], 950, 82, 54)
    center(draw, (540, 420), spec['title1'], title1, NAVY, stroke=1, stroke_fill=NAVY)
    title2 = fit_font(draw, spec['title2'], 970, 112, 68)
    center(draw, (540, 580), spec['title2'], title2, RED, stroke=2, stroke_fill=RED)

    label_font = fit_font(draw, spec['label'], 460, 38, 26)
    label_width = text_width(draw, spec['label'], label_font) + 80
    label_x = (W - label_width) // 2
    rounded(draw, (label_x, 655, label_x + label_width, 725), 35, WHITE, outline=ORANGE, width=4)
    center(draw, (540, 691), spec['label'], label_font, ORANGE_TEXT)

    rounded(draw, (55, 765, 1025, 1285), 34, WHITE, outline=NAVY, width=6)
    rounded(draw, (82, 792, 998, 1258), 24, DARK)
    code = spec['code']
    if isinstance(code, str):
        code = code.splitlines()
    draw_code(draw, code, 112, 820, 850, 410)

    rounded(draw, (70, 1365, 1010, 1575), 32, OFF, outline=RED, width=8)
    example1 = fit_font(draw, spec['example1'], 860, 58, 40)
    center(draw, (540, 1432), spec['example1'], example1, NAVY)
    example2 = fit_font(draw, spec['example2'], 900, 68, 42)
    center(draw, (540, 1518), spec['example2'], example2, RED, stroke=1, stroke_fill=RED)

    rounded(draw, (140, 1645, 940, 1760), 24, NAVY)
    key_font = fit_font(draw, spec['key'], 740, 41, 24, mono=True)
    center(draw, (540, 1703), spec['key'], key_font, MINT)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    im.save(args.out)


if __name__ == '__main__':
    main()
