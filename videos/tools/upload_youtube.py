#!/usr/bin/env python3
"""Upload rendered AWS SAA videos and thumbnails to YouTube via Data API v3.

Uses OAuth 2.0 (client_id, client_secret, refresh_token) and resumable upload
with no dependencies beyond Python stdlib and requests.

Environment variables:
  YOUTUBE_OAUTH_CLIENT_ID      OAuth 2.0 Desktop App client ID
  YOUTUBE_OAUTH_CLIENT_SECRET  OAuth 2.0 Desktop App client secret
  YOUTUBE_OAUTH_REFRESH_TOKEN  OAuth 2.0 refresh token for the target channel
"""

from __future__ import annotations

import argparse
import dataclasses
import hmac
import http.server
import json
import mimetypes
import os
import pathlib
import re
import secrets
import sys
import tempfile
import time
import urllib.parse
from typing import Optional

import requests

OAUTH_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"
YT_CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
YT_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
YT_VIDEOS_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
YT_THUMBNAIL_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"

DEFAULT_SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
DEFAULT_REDIRECT_URI = "http://127.0.0.1:8085"
DEFAULT_CATEGORY_ID = "27"  # Education
DEFAULT_CHUNK_SIZE = 16 * 1024 * 1024  # 16 MiB (multiple of 256 KiB)
MAX_TITLE_CHARS = 100
MAX_DESCRIPTION_BYTES = 5000
MAX_THUMBNAIL_BYTES = 2 * 1024 * 1024
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


@dataclasses.dataclass
class VideoMetadata:
    title: str
    description: str
    video_path: Optional[pathlib.Path] = None
    thumbnail_path: Optional[pathlib.Path] = None
    privacy_status: str = "private"
    made_for_kids: bool = False
    tags: list[str] = dataclasses.field(default_factory=list)


def _strip_md_path(raw: str) -> str:
    value = raw.strip()
    if value.startswith("`") and value.endswith("`") and len(value) >= 2:
        value = value[1:-1].strip()
    return value


def _extract_hashtags(text: str) -> list[str]:
    tags: list[str] = []
    for match in re.finditer(r"(?<!\S)#([^\s#]+)", text):
        tag = match.group(1).strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def parse_youtube_md(md_path: pathlib.Path) -> VideoMetadata:
    """Parse videos/<slug>/youtube.md into structured YouTube metadata."""
    text = md_path.read_text(encoding="utf-8")
    video_dir = md_path.parent

    video_rel: Optional[str] = None
    thumb_rel: Optional[str] = None
    privacy_status = "private"
    made_for_kids = False

    header_part = text.split("\n## ", 1)[0]
    for line in header_part.splitlines():
        m_video = re.match(r"^\s*-\s*動画ファイル\s*[:：]\s*(.+)$", line)
        if m_video:
            video_rel = _strip_md_path(m_video.group(1))
            continue

        m_thumb = re.match(r"^\s*-\s*サムネイル\s*[:：]\s*(.+)$", line)
        if m_thumb:
            candidate = _strip_md_path(m_thumb.group(1))
            # Only treat as a path when it looks like an image file path.
            if re.search(r"\.(png|jpe?g|webp)$", candidate, re.IGNORECASE):
                thumb_rel = candidate
            continue

        m_privacy = re.match(r"^\s*-\s*公開設定\s*[:：]\s*(.+)$", line)
        if m_privacy:
            p_text = m_privacy.group(1)
            if "非公開" in p_text:
                privacy_status = "private"
            elif "限定公開" in p_text:
                privacy_status = "unlisted"
            elif "公開" in p_text:
                privacy_status = "public"
            if "子ども向けではない" in p_text or "子供向けではない" in p_text:
                made_for_kids = False
            elif "子ども向け" in p_text or "子供向け" in p_text:
                made_for_kids = True

    sections: dict[str, str] = {}
    current_heading: Optional[str] = None
    buf: list[str] = []
    for line in text.splitlines():
        if re.match(r"^##\s+", line):
            if current_heading is not None:
                sections[current_heading] = "\n".join(buf)
            current_heading = re.sub(r"^##\s+", "", line).strip()
            buf = []
        elif current_heading is not None:
            buf.append(line)
    if current_heading is not None:
        sections[current_heading] = "\n".join(buf)

    title_section = sections.get("タイトル", "")
    title_lines = [ln.strip() for ln in title_section.splitlines() if ln.strip()]
    title = title_lines[0] if title_lines else ""

    desc_section = sections.get("説明文", "")
    # Stop at a horizontal rule (e.g. memo section in video01/youtube.md).
    desc_lines: list[str] = []
    for ln in desc_section.splitlines():
        if re.match(r"^\s*---+\s*$", ln):
            break
        desc_lines.append(ln)
    description = "\n".join(desc_lines).strip()

    video_path = (video_dir / video_rel).resolve() if video_rel else None
    thumbnail_path = (video_dir / thumb_rel).resolve() if thumb_rel else None
    if thumbnail_path is None:
        default_thumb = video_dir / "thumbnail.png"
        if default_thumb.is_file():
            thumbnail_path = default_thumb.resolve()

    return VideoMetadata(
        title=title,
        description=description,
        video_path=video_path,
        thumbnail_path=thumbnail_path,
        privacy_status=privacy_status,
        made_for_kids=made_for_kids,
        tags=_extract_hashtags(description),
    )


def validate_metadata(meta: VideoMetadata, require_video: bool = True) -> list[str]:
    errors: list[str] = []
    if not meta.title:
        errors.append("タイトルが空です。")
    elif len(meta.title) > MAX_TITLE_CHARS:
        errors.append(f"タイトルが {len(meta.title)} 文字あり、上限 {MAX_TITLE_CHARS} 文字を超えています。")
    if "<" in meta.title or ">" in meta.title:
        errors.append("タイトルに YouTube API が拒否する '<' または '>' が含まれています。")

    desc_bytes = len(meta.description.encode("utf-8"))
    if desc_bytes > MAX_DESCRIPTION_BYTES:
        errors.append(
            f"説明文が {desc_bytes} バイト（{len(meta.description)} 文字）あり、YouTube の上限 {MAX_DESCRIPTION_BYTES} バイトを超えています。"
        )
    if "<" in meta.description or ">" in meta.description:
        errors.append("説明文に YouTube API が拒否する '<' または '>' が含まれています。")

    if meta.privacy_status not in {"private", "unlisted", "public"}:
        errors.append(f"不正な公開設定です: {meta.privacy_status}")

    if require_video:
        if meta.video_path is None:
            errors.append("動画ファイルが指定されていません（--video または youtube.md の動画ファイル欄）。")
        elif not meta.video_path.is_file():
            errors.append(f"動画ファイルが見つかりません: {meta.video_path}")
        elif meta.video_path.stat().st_size == 0:
            errors.append(f"動画ファイルが空です: {meta.video_path}")

    if meta.thumbnail_path is not None:
        if not meta.thumbnail_path.is_file():
            errors.append(f"サムネイルが見つかりません: {meta.thumbnail_path}")
        elif meta.thumbnail_path.stat().st_size > MAX_THUMBNAIL_BYTES:
            errors.append(
                f"サムネイルが {meta.thumbnail_path.stat().st_size} bytes あり、上限 2 MiB を超えています。"
            )
    return errors


def require_env(name: str, override: Optional[str] = None) -> str:
    value = override or os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"環境変数 {name} が設定されていません。")
    return value


def extract_auth_code(raw: str) -> str:
    value = raw.strip()
    if value.startswith("http://") or value.startswith("https://"):
        parsed = urllib.parse.urlparse(value)
        params = urllib.parse.parse_qs(parsed.query)
        codes = params.get("code")
        if not codes:
            raise SystemExit("URL に code パラメータが含まれていません。")
        return codes[0]
    return value


def build_auth_url(
    client_id: str,
    redirect_uri: str,
    scopes: list[str],
    state: Optional[str] = None,
) -> str:
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(scopes),
        "access_type": "offline",
        "prompt": "consent",
    }
    if state is not None:
        params["state"] = state
    return f"{OAUTH_AUTH_URL}?{urllib.parse.urlencode(params)}"


def exchange_code_for_tokens(
    client_id: str,
    client_secret: str,
    code: str,
    redirect_uri: str,
) -> dict:
    resp = requests.post(
        OAUTH_TOKEN_URL,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
        },
        timeout=30,
    )
    if not resp.ok:
        raise SystemExit(f"トークン交換に失敗しました (HTTP {resp.status_code}): {resp.text}")
    return resp.json()


def refresh_access_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    resp = requests.post(
        OAUTH_TOKEN_URL,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        },
        timeout=30,
    )
    if not resp.ok:
        raise SystemExit(f"アクセストークン更新に失敗しました (HTTP {resp.status_code}): {resp.text}")
    token = resp.json().get("access_token")
    if not token:
        raise SystemExit("トークン応答に access_token が含まれていません。")
    return token


def fetch_channel_info(access_token: str) -> list[dict]:
    resp = requests.get(
        YT_CHANNELS_URL,
        params={"part": "snippet,status", "mine": "true"},
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=30,
    )
    if not resp.ok:
        raise SystemExit(f"チャンネル情報取得に失敗しました (HTTP {resp.status_code}): {resp.text}")
    return resp.json().get("items", [])


def fetch_processing_status(access_token: str, video_id: str) -> str:
    resp = requests.get(
        YT_VIDEOS_URL,
        params={"part": "processingDetails", "id": video_id},
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=30,
    )
    if not resp.ok:
        raise SystemExit(f"動画の処理状態取得に失敗しました (HTTP {resp.status_code}): {resp.text}")
    items = resp.json().get("items", [])
    if not items:
        raise SystemExit(f"動画が見つかりません: {video_id}")
    return items[0].get("processingDetails", {}).get("processingStatus", "unknown")


def _initiate_resumable_upload(
    access_token: str,
    meta: VideoMetadata,
    file_size: int,
    mime_type: str,
    category_id: str,
    language: str,
) -> str:
    body = {
        "snippet": {
            "title": meta.title,
            "description": meta.description,
            "categoryId": category_id,
            "defaultLanguage": language,
            "defaultAudioLanguage": language,
        },
        "status": {
            "privacyStatus": meta.privacy_status,
            "selfDeclaredMadeForKids": meta.made_for_kids,
        },
    }
    if meta.tags:
        body["snippet"]["tags"] = meta.tags

    resp = requests.post(
        YT_VIDEOS_UPLOAD_URL,
        params={"uploadType": "resumable", "part": "snippet,status"},
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(file_size),
            "X-Upload-Content-Type": mime_type,
        },
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        timeout=60,
    )
    if not resp.ok:
        raise SystemExit(f"アップロード開始に失敗しました (HTTP {resp.status_code}): {resp.text}")
    upload_url = resp.headers.get("Location")
    if not upload_url:
        raise SystemExit("アップロード開始応答に Location ヘッダがありません。")
    return upload_url


def _parse_range_next_offset(range_hdr: str) -> Optional[int]:
    m = re.match(r"bytes=0-(\d+)", range_hdr)
    return int(m.group(1)) + 1 if m else None


def _query_upload_offset(
    upload_url: str,
    access_token: str,
    file_size: int,
) -> tuple[int, Optional[dict]]:
    resp = requests.put(
        upload_url,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Length": "0",
            "Content-Range": f"bytes */{file_size}",
        },
        timeout=30,
    )
    if resp.status_code == 308:
        next_offset = _parse_range_next_offset(resp.headers.get("Range", ""))
        return (next_offset if next_offset is not None else 0), None
    if resp.status_code in {200, 201}:
        return file_size, resp.json()
    raise RuntimeError(f"再開位置の確認に失敗しました (HTTP {resp.status_code}): {resp.text}")


def upload_video_resumable(
    access_token: str,
    meta: VideoMetadata,
    category_id: str,
    language: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    max_retries: int = 5,
) -> dict:
    assert meta.video_path is not None
    file_size = meta.video_path.stat().st_size
    mime_type = mimetypes.guess_type(str(meta.video_path))[0] or "video/mp4"
    upload_url = _initiate_resumable_upload(
        access_token=access_token,
        meta=meta,
        file_size=file_size,
        mime_type=mime_type,
        category_id=category_id,
        language=language,
    )

    offset = 0
    consecutive_retries = 0
    with meta.video_path.open("rb") as f:
        while offset < file_size:
            f.seek(offset)
            chunk = f.read(chunk_size)
            if not chunk:
                break
            end = offset + len(chunk) - 1
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Length": str(len(chunk)),
                "Content-Type": mime_type,
                "Content-Range": f"bytes {offset}-{end}/{file_size}",
            }

            try:
                resp = requests.put(upload_url, headers=headers, data=chunk, timeout=300)
            except requests.RequestException as exc:
                consecutive_retries += 1
                if consecutive_retries >= max_retries:
                    raise SystemExit(f"アップロード中に通信エラーが続きました: {exc}") from exc
                wait_s = min(2 ** consecutive_retries, 30)
                print(
                    f"[retry {consecutive_retries}/{max_retries}] 通信エラー ({exc})。{wait_s} 秒後に再開します。",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                try:
                    new_offset, completed = _query_upload_offset(upload_url, access_token, file_size)
                except (requests.RequestException, RuntimeError) as query_exc:
                    print(f"[retry {consecutive_retries}/{max_retries}] 再開位置の確認失敗: {query_exc}", file=sys.stderr)
                    continue
                if completed is not None:
                    print(f"[upload] {file_size}/{file_size} bytes (100.0%) 完了（状態確認で取得）", file=sys.stderr)
                    return completed
                if new_offset > offset:
                    consecutive_retries = 0
                offset = new_offset
                continue

            if resp.status_code in {200, 201}:
                print(f"[upload] {file_size}/{file_size} bytes (100.0%) 完了", file=sys.stderr)
                return resp.json()

            if resp.status_code == 308:
                parsed = _parse_range_next_offset(resp.headers.get("Range", ""))
                new_offset = parsed if parsed is not None else 0
                if new_offset > offset:
                    consecutive_retries = 0
                    offset = new_offset
                    pct = (offset / file_size) * 100.0
                    print(f"[upload] {offset}/{file_size} bytes ({pct:.1f}%)", file=sys.stderr)
                    continue
                consecutive_retries += 1
                if consecutive_retries >= max_retries:
                    raise SystemExit(
                        f"HTTP 308 の応答でアップロード位置が進みませんでした (offset={offset}, Range={resp.headers.get('Range', '')!r})。"
                    )
                wait_s = min(2 ** consecutive_retries, 30)
                print(
                    f"[retry {consecutive_retries}/{max_retries}] HTTP 308 で未受領のため offset={new_offset} から再送します（{wait_s} 秒後）。",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                offset = new_offset
                continue

            if resp.status_code in RETRYABLE_STATUS_CODES:
                consecutive_retries += 1
                if consecutive_retries >= max_retries:
                    raise SystemExit(f"動画アップロードに失敗しました (HTTP {resp.status_code}): {resp.text}")
                wait_s = min(2 ** consecutive_retries, 30)
                print(
                    f"[retry {consecutive_retries}/{max_retries}] HTTP {resp.status_code}。{wait_s} 秒後に再開します。",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                try:
                    new_offset, completed = _query_upload_offset(upload_url, access_token, file_size)
                except (requests.RequestException, RuntimeError) as query_exc:
                    print(f"[retry {consecutive_retries}/{max_retries}] 再開位置の確認失敗: {query_exc}", file=sys.stderr)
                    continue
                if completed is not None:
                    print(f"[upload] {file_size}/{file_size} bytes (100.0%) 完了（状態確認で取得）", file=sys.stderr)
                    return completed
                if new_offset > offset:
                    consecutive_retries = 0
                offset = new_offset
                continue

            raise SystemExit(f"動画アップロードに失敗しました (HTTP {resp.status_code}): {resp.text}")

    raise SystemExit("動画アップロードが完了応答を受け取らずに終了しました。")


def upload_thumbnail(access_token: str, video_id: str, thumbnail_path: pathlib.Path) -> dict:
    mime_type = mimetypes.guess_type(str(thumbnail_path))[0] or "image/png"
    resp = requests.post(
        YT_THUMBNAIL_UPLOAD_URL,
        params={"videoId": video_id, "uploadType": "media"},
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": mime_type,
        },
        data=thumbnail_path.read_bytes(),
        timeout=60,
    )
    if not resp.ok:
        raise SystemExit(f"サムネイル設定に失敗しました (HTTP {resp.status_code}): {resp.text}")
    return resp.json()


def cmd_auth_url(args: argparse.Namespace) -> int:
    client_id = require_env("YOUTUBE_OAUTH_CLIENT_ID", args.client_id)
    scopes = args.scope or DEFAULT_SCOPES
    print(build_auth_url(client_id, args.redirect_uri, scopes))
    return 0


def cmd_exchange_code(args: argparse.Namespace) -> int:
    client_id = require_env("YOUTUBE_OAUTH_CLIENT_ID", args.client_id)
    client_secret = require_env("YOUTUBE_OAUTH_CLIENT_SECRET", args.client_secret)
    code = extract_auth_code(args.code)
    tokens = exchange_code_for_tokens(client_id, client_secret, code, args.redirect_uri)
    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        raise SystemExit(
            "応答に refresh_token が含まれていません。認可 URL に prompt=consent&access_type=offline があるか確認してください。"
        )
    if args.out:
        out_path = pathlib.Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(tokens, ensure_ascii=False, indent=2) + "\n"
        fd, tmp_name = tempfile.mkstemp(prefix=".yt_token_", dir=out_path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
            os.replace(tmp_name, out_path)
        except BaseException:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
        print(f"トークンを {out_path} に保存しました（パーミッション 600）。")
    else:
        print(json.dumps({"refresh_token": refresh_token, "scope": tokens.get("scope")}, ensure_ascii=False, indent=2))
    return 0


def cmd_auth_local(args: argparse.Namespace) -> int:
    client_id = require_env("YOUTUBE_OAUTH_CLIENT_ID", args.client_id)
    client_secret = require_env("YOUTUBE_OAUTH_CLIENT_SECRET", args.client_secret)
    scopes = args.scope or DEFAULT_SCOPES
    redirect_uri = f"http://127.0.0.1:{args.port}"
    expected_state = secrets.token_urlsafe(32)
    received: dict[str, str] = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            cb_state = params.get("state", [""])[0]
            if not cb_state or not hmac.compare_digest(cb_state, expected_state):
                received["error"] = "state_mismatch"
                body = "Authorization failed: state mismatch."
                self.send_response(400)
            elif "code" in params:
                received["code"] = params["code"][0]
                body = "Authorization received. You can close this tab."
                self.send_response(200)
            else:
                received["error"] = params.get("error", ["unknown"])[0]
                body = f"Authorization failed: {received['error']}"
                self.send_response(400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(body.encode("utf-8"))

        def log_message(self, format, *a):  # noqa: A002
            return

    server = http.server.HTTPServer(("127.0.0.1", args.port), Handler)
    print("次の URL をブラウザで開いて認可してください:")
    print(build_auth_url(client_id, redirect_uri, scopes, state=expected_state))
    server.handle_request()
    server.server_close()

    if "code" not in received:
        raise SystemExit(f"認可コードを取得できませんでした: {received.get('error', 'unknown')}")
    tokens = exchange_code_for_tokens(client_id, client_secret, received["code"], redirect_uri)
    print(json.dumps({"refresh_token": tokens.get("refresh_token"), "scope": tokens.get("scope")}, ensure_ascii=False, indent=2))
    return 0


def cmd_whoami(args: argparse.Namespace) -> int:
    client_id = require_env("YOUTUBE_OAUTH_CLIENT_ID", args.client_id)
    client_secret = require_env("YOUTUBE_OAUTH_CLIENT_SECRET", args.client_secret)
    refresh_token = require_env("YOUTUBE_OAUTH_REFRESH_TOKEN", args.refresh_token)
    access_token = refresh_access_token(client_id, client_secret, refresh_token)
    items = fetch_channel_info(access_token)
    summary = [
        {
            "id": ch.get("id"),
            "title": ch.get("snippet", {}).get("title"),
            "customUrl": ch.get("snippet", {}).get("customUrl"),
        }
        for ch in items
    ]
    print(json.dumps({"channels": summary}, ensure_ascii=False, indent=2))
    return 0


def cmd_upload(args: argparse.Namespace) -> int:
    if args.video_dir:
        md_path = (args.video_dir / args.youtube_md).resolve()
        if not md_path.is_file():
            raise SystemExit(f"{md_path} が見つかりません。")
        meta = parse_youtube_md(md_path)
    else:
        meta = VideoMetadata(title="", description="")

    if args.title is not None:
        meta.title = args.title
    if args.description_file is not None:
        meta.description = args.description_file.read_text(encoding="utf-8").strip()
        meta.tags = _extract_hashtags(meta.description)
    if args.video is not None:
        meta.video_path = args.video.resolve()
    if args.no_thumbnail:
        meta.thumbnail_path = None
    elif args.thumbnail is not None:
        meta.thumbnail_path = args.thumbnail.resolve()

    # Safe default: stay private unless --privacy or --use-md-privacy is explicitly given.
    if args.privacy is not None:
        meta.privacy_status = args.privacy
    elif not args.use_md_privacy:
        meta.privacy_status = "private"

    if args.made_for_kids is not None:
        meta.made_for_kids = args.made_for_kids

    errors = validate_metadata(meta, require_video=not args.skip_video_check)
    summary = {
        "title": meta.title,
        "title_chars": len(meta.title),
        "description_chars": len(meta.description),
        "description_bytes": len(meta.description.encode("utf-8")),
        "privacy_status": meta.privacy_status,
        "made_for_kids": meta.made_for_kids,
        "category_id": args.category_id,
        "language": args.language,
        "tags": meta.tags,
        "video_path": str(meta.video_path) if meta.video_path else None,
        "video_bytes": meta.video_path.stat().st_size if (meta.video_path and meta.video_path.is_file()) else None,
        "thumbnail_path": str(meta.thumbnail_path) if meta.thumbnail_path else None,
        "thumbnail_bytes": (
            meta.thumbnail_path.stat().st_size if (meta.thumbnail_path and meta.thumbnail_path.is_file()) else None
        ),
        "validation_errors": errors,
    }

    if args.dry_run:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 1 if errors else 0

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    client_id = require_env("YOUTUBE_OAUTH_CLIENT_ID", args.client_id)
    client_secret = require_env("YOUTUBE_OAUTH_CLIENT_SECRET", args.client_secret)
    refresh_token = require_env("YOUTUBE_OAUTH_REFRESH_TOKEN", args.refresh_token)
    access_token = refresh_access_token(client_id, client_secret, refresh_token)

    result = upload_video_resumable(
        access_token=access_token,
        meta=meta,
        category_id=args.category_id,
        language=args.language,
        chunk_size=args.chunk_mb * 1024 * 1024,
    )
    video_id = result["id"]

    thumbnail_uploaded = False
    if meta.thumbnail_path is not None:
        upload_thumbnail(access_token, video_id, meta.thumbnail_path)
        thumbnail_uploaded = True

    out = {
        "video_id": video_id,
        "url": f"https://youtu.be/{video_id}",
        "studio_url": f"https://studio.youtube.com/video/{video_id}/edit",
        "privacy_status": result.get("status", {}).get("privacyStatus", meta.privacy_status),
        "thumbnail_uploaded": thumbnail_uploaded,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_set_shorts_thumbnail(args: argparse.Namespace) -> int:
    thumbnail_path = args.thumbnail.resolve()
    if not thumbnail_path.is_file():
        raise SystemExit(f"サムネイルが見つかりません: {thumbnail_path}")

    client_id = require_env("YOUTUBE_OAUTH_CLIENT_ID", args.client_id)
    client_secret = require_env("YOUTUBE_OAUTH_CLIENT_SECRET", args.client_secret)
    refresh_token = require_env("YOUTUBE_OAUTH_REFRESH_TOKEN", args.refresh_token)
    access_token = refresh_access_token(client_id, client_secret, refresh_token)
    processing_status = fetch_processing_status(access_token, args.video_id)
    if processing_status != "succeeded" and not args.force:
        print(json.dumps({
            "video_id": args.video_id,
            "processing_status": processing_status,
            "thumbnail_uploaded": False,
        }, ensure_ascii=False, indent=2))
        return 1

    upload_thumbnail(access_token, args.video_id, thumbnail_path)
    print(json.dumps({
        "video_id": args.video_id,
        "processing_status": processing_status,
        "thumbnail_uploaded": True,
    }, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="AWS SAA 解説動画の YouTube アップロードツール")
    sub = ap.add_subparsers(dest="command", required=True)

    p_url = sub.add_parser("auth-url", help="初回認可用の Google OAuth URL を出力する")
    p_url.add_argument("--client-id", default=None)
    p_url.add_argument("--redirect-uri", default=DEFAULT_REDIRECT_URI)
    p_url.add_argument("--scope", action="append", default=None)
    p_url.set_defaults(func=cmd_auth_url)

    p_ex = sub.add_parser("exchange-code", help="認可コード（またはリダイレクト先 URL）を refresh_token に交換する")
    p_ex.add_argument("--code", required=True, help="認可コード、またはリダイレクト後の URL 全体")
    p_ex.add_argument("--client-id", default=None)
    p_ex.add_argument("--client-secret", default=None)
    p_ex.add_argument("--redirect-uri", default=DEFAULT_REDIRECT_URI)
    p_ex.add_argument("--out", default=None, help="トークン JSON の保存先パス（任意）")
    p_ex.set_defaults(func=cmd_exchange_code)

    p_loc = sub.add_parser("auth-local", help="ローカルのブラウザ認可フローを実行して refresh_token を取得する")
    p_loc.add_argument("--port", type=int, default=8085)
    p_loc.add_argument("--client-id", default=None)
    p_loc.add_argument("--client-secret", default=None)
    p_loc.add_argument("--scope", action="append", default=None)
    p_loc.set_defaults(func=cmd_auth_local)

    p_who = sub.add_parser("whoami", help="認証済み YouTube チャンネルを確認する")
    p_who.add_argument("--client-id", default=None)
    p_who.add_argument("--client-secret", default=None)
    p_who.add_argument("--refresh-token", default=None)
    p_who.set_defaults(func=cmd_whoami)

    p_up = sub.add_parser("upload", help="動画とサムネイルを YouTube にアップロードする")
    p_up.add_argument("video_dir", nargs="?", type=pathlib.Path, default=None, help="例: videos/video04-vpc-network-basics")
    p_up.add_argument("--youtube-md", default="youtube.md", help="video_dir 内のメタデータ Markdown")
    p_up.add_argument("--video", type=pathlib.Path, default=None, help="アップロードする MP4 ファイル")
    p_up.add_argument("--thumbnail", type=pathlib.Path, default=None, help="アップロードするサムネイル画像")
    p_up.add_argument("--no-thumbnail", action="store_true", help="サムネイルを設定しない")
    p_up.add_argument("--title", default=None, help="タイトルを上書きする")
    p_up.add_argument("--description-file", type=pathlib.Path, default=None, help="説明文テキストファイルを指定する")
    p_up.add_argument("--privacy", choices=["private", "unlisted", "public"], default=None, help="公開設定（既定: private）")
    p_up.add_argument("--use-md-privacy", action="store_true", help="youtube.md の公開設定を使う")
    p_up.add_argument("--made-for-kids", action=argparse.BooleanOptionalAction, default=None)
    p_up.add_argument("--category-id", default=DEFAULT_CATEGORY_ID, help="YouTube カテゴリ ID（既定: 27=Education）")
    p_up.add_argument("--language", default="ja", help="動画の言語コード（既定: ja）")
    p_up.add_argument("--chunk-mb", type=int, default=16, help="チャンクサイズ（MiB、既定: 16）")
    p_up.add_argument("--dry-run", action="store_true", help="API を呼ばずメタデータと検証結果だけ表示する")
    p_up.add_argument("--skip-video-check", action="store_true", help="dry-run 時に MP4 存在チェックを省く")
    p_up.add_argument("--client-id", default=None)
    p_up.add_argument("--client-secret", default=None)
    p_up.add_argument("--refresh-token", default=None)
    p_up.set_defaults(func=cmd_upload)

    p_short_thumb = sub.add_parser("set-shorts-thumbnail", help="処理済みの Shorts にカスタムサムネイルを設定する")
    p_short_thumb.add_argument("--video-id", required=True)
    p_short_thumb.add_argument("--thumbnail", type=pathlib.Path, required=True)
    p_short_thumb.add_argument("--force", action="store_true", help="processingStatus を確かめずに送る")
    p_short_thumb.add_argument("--client-id", default=None)
    p_short_thumb.add_argument("--client-secret", default=None)
    p_short_thumb.add_argument("--refresh-token", default=None)
    p_short_thumb.set_defaults(func=cmd_set_shorts_thumbnail)

    return ap


def main(argv: Optional[list[str]] = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
