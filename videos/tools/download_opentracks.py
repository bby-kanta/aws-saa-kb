#!/usr/bin/env python3
"""Download BGM tracks from OpenTracks official download pages.

OpenTracks does not expose the MP3 as a plain static URL. The download page is
a small Django form: fetch it, reuse the CSRF cookie, POST the selected track,
and follow the redirect to the signed official file URL.
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import time

import requests

USER_AGENT = "Mozilla/5.0 (aws-saa-kb video workflow)"


def track_page(track_id: str) -> str:
    return f"https://opentracks.com/bgm/detail/{track_id}"


def download_page(track_id: str) -> str:
    return track_page(track_id) + "/download"


def parse_metadata(page: str, track_id: str) -> tuple[str, str]:
    match = re.search(r'フリーBGM素材「([^」]+)」\s*by\s*([^<\n]+)', page)
    if match:
        return html.unescape(match.group(1).strip()), html.unescape(match.group(2).strip())
    match = re.search(r'素材「([^（]+)（作：([^）]+)）', page)
    if match:
        return html.unescape(match.group(1).strip()), html.unescape(match.group(2).strip())
    return f"OpenTracks track {track_id}", "OpenTracks"


def parse_track_options(page: str) -> dict[str, str]:
    select = re.search(r'<select name="track"[^>]*>(.*?)</select>', page, re.S)
    if not select:
        raise ValueError("download form has no track select")
    return {
        value: re.sub(r"\s+", " ", html.unescape(label)).strip()
        for value, label in re.findall(r'<option value="([^"]+)"[^>]*>(.*?)</option>', select.group(1), re.S)
    }


def download_one(session: requests.Session, track_id: str, track: str | None, out_dir: pathlib.Path) -> dict:
    page_url = download_page(track_id)
    response = session.get(page_url, timeout=30)
    response.raise_for_status()
    page = response.text
    title, composer = parse_metadata(page, track_id)
    options = parse_track_options(page)
    if not options:
        raise ValueError(f"{track_id}: no downloadable tracks found")
    selected = track or ("1" if "1" in options else next(iter(options)))
    if selected not in options:
        raise ValueError(f"{track_id}: track {selected} is not available; options are {', '.join(options)}")

    csrf = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page)
    if not csrf:
        raise ValueError(f"{track_id}: CSRF token not found")
    posted = session.post(
        page_url,
        data={"csrfmiddlewaretoken": csrf.group(1), "track": selected},
        headers={"Referer": page_url},
        timeout=90,
    )
    posted.raise_for_status()
    content_type = posted.headers.get("content-type", "")
    if not content_type.startswith("audio/") or len(posted.content) < 1024:
        raise ValueError(f"{track_id}: download did not return audio ({content_type}, {len(posted.content)} bytes)")

    out = out_dir / f"{track_id}-track{selected}.mp3"
    out.write_bytes(posted.content)
    return {
        "track_id": track_id,
        "track": selected,
        "track_label": options[selected],
        "title": title,
        "composer": composer,
        "page_url": track_page(track_id),
        "download_page_url": page_url,
        "file": str(out),
        "bytes": len(posted.content),
    }


def parse_track_spec(raw: str) -> tuple[str, str | None]:
    track_override = None
    id_part = raw
    if re.fullmatch(r"\d+:\d+", raw):
        id_part, track_override = raw.split(":", 1)
    url_match = re.search(r"/detail/(\d+)", id_part)
    if url_match:
        return url_match.group(1), track_override
    if re.fullmatch(r"\d+", id_part):
        return id_part, track_override
    raise ValueError(f"track id looks invalid: {raw}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="OpenTracks の公式ダウンロードフォームから BGM mp3 を取得する")
    parser.add_argument("track_ids", nargs="+", help="OpenTracks の曲 ID（例: 6371、トラック指定は 9386:2）")
    parser.add_argument("--out-dir", type=pathlib.Path, required=True)
    parser.add_argument("--track", default=None, help="全曲に使うトラック番号（既定: 1、なければ最初のトラック）")
    parser.add_argument("--metadata-out", type=pathlib.Path, help="曲名・作曲者・URL・保存先を書く JSON")
    parser.add_argument("--sleep-s", type=float, default=1.0, help="サーバー負荷を避ける待ち時間")
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    rows = []
    for index, raw_id in enumerate(args.track_ids):
        try:
            track_id, track_override = parse_track_spec(raw_id)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        row = download_one(session, track_id, track_override or args.track, args.out_dir)
        rows.append(row)
        print(f"{track_id}: {row['title']} / {row['composer']} -> {row['file']}")
        if index + 1 < len(args.track_ids) and args.sleep_s > 0:
            time.sleep(args.sleep_s)

    if args.metadata_out:
        args.metadata_out.parent.mkdir(parents=True, exist_ok=True)
        args.metadata_out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
