#!/usr/bin/env python3
"""script.md format check for the video-script skill (references/script-format.md).
Why: the implementer (ryo-hyperframes) and content_check read script.md mechanically: the scene list, one section per scene,
the narration tables and the practical-part marker. A broken row or a missing section only shows up later as a build or
caption error, so the format is checked when the script is written.
Usage: python3 script_check.py videos/<slug>     (folder holding script.md; default: cwd)
Exit: 0 = no errors, 1 = errors, 2 = could not run. Read-only. stdlib only.
Output: one line per finding "ERROR <rule> <where>: <message>", last line "script_check: ...".
"""
import re
import sys
from pathlib import Path

SCENE_ID = re.compile(r"^(ttl|p\d{2}|brg|q\d{2}(?:a|t|b|c|d\d+)|sum|crd)$")
LINE_ROW = re.compile(r"^\|\s*([a-z0-9]+)-(\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")
SECTION = re.compile(r"^###\s+(\S+)\s+(.+?)（推定\s*([\d.]+)\s*秒）\s*$")
PRACTICAL = re.compile(r"^-\s*実務の構成:\s*(.*)$")
SET_NUMBER = re.compile(r"(?<![/A-Za-z0-9_])(?:セット|set)\s*[0-9０-９]+(?![A-Za-z0-9_])", re.IGNORECASE)
PERSON = re.compile(r"勘太|てつや|虫眼鏡|としみつ")
UNFINISHED = re.compile(r"TODO|TBD|FIXME|ダミー|依頼予定|作成予定|未作成|作成中|[（(]仮[）)]")
NO_NARRATION = re.compile(r"^(q\d{2}t|crd)$")

errors = []


def err(rule, where, msg):
    errors.append(f"ERROR {rule} {where}: {msg}")


def main():
    v = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    sm = v / "script.md"
    if not sm.is_file():
        print(f"script_check: {sm} not found", file=sys.stderr)
        return 2
    text = sm.read_text(encoding="utf-8")
    lines = text.splitlines()

    # title
    m = re.search(r"^- タイトル（承認済み）:\s*\*\*(.+?)\*\*", text, re.M)
    if not m:
        err("title", "script.md", "no line 「- タイトル（承認済み）: **…**」")
    else:
        title = m.group(1)
        if "｜" not in title:
            err("title", "script.md", f"title has no ｜: {title}")
        if SET_NUMBER.search(title) or PERSON.search(title):
            err("title", "script.md", f"set number or personal name in the title: {title}")

    # §2 scene list
    try:
        s2 = next(i for i, l in enumerate(lines) if l.startswith("## 2. シーン一覧"))
        s3 = next(i for i, l in enumerate(lines) if l.startswith("## 3. ナレーション全文"))
    except StopIteration:
        err("sections", "script.md", "needs 「## 2. シーン一覧」 and 「## 3. ナレーション全文…」")
        return report(0, 0)
    scenes = []
    for i in range(s2, s3):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")] if lines[i].startswith("|") else []
        if len(cells) < 7 or cells[0] in ("id", "") or set(cells[0]) <= {"-", ":"}:
            continue
        sid, name, chapter, sec, _, reveal = cells[:6]
        where = f"script.md:{i + 1}"
        if not SCENE_ID.match(sid):
            err("scene_id", where, f"「{sid}」 is not ttl / pNN / brg / qNN(a|t|b|c|dN) / sum / crd")
        if not re.fullmatch(r"[\d.]+", sec):
            err("scene_list", where, f"{sid}: 推定秒 must be a number: 「{sec}」")
        is_b = bool(re.fullmatch(r"q\d{2}b", sid))
        if is_b != (reveal == "✔"):
            err("scene_list", where, f"{sid}: answer_reveal must be ✔ on the answer scenes (qNNb) only")
        scenes.append((sid, chapter, where))
    ids = [s for s, _, _ in scenes]
    if len(set(ids)) != len(ids):
        err("scene_list", "script.md §2", f"duplicate scene ids: {sorted({x for x in ids if ids.count(x) > 1})}")
    check_order(scenes)

    # §3 one section per scene, in the same order, each with its narration table
    sections, cur, line_ids = [], None, {}
    for i in range(s3, len(lines)):
        l = lines[i]
        if l.startswith("## ") and i > s3:
            break
        sm_ = SECTION.match(l)
        if l.startswith("### "):
            if not sm_:
                err("section", f"script.md:{i + 1}", "scene heading must be 「### ID 名前（推定 N秒）」")
                cur = None
                continue
            cur = {"id": sm_.group(1).lower(), "where": f"script.md:{i + 1}", "rows": [], "practical": None}
            sections.append(cur)
            continue
        if cur is None:
            continue
        pm = PRACTICAL.match(l)
        if pm:
            cur["practical"] = (pm.group(1).strip(), f"script.md:{i + 1}")
        elif re.match(r"^-\s*(使う図|画面)\s*[:：]", l):
            err("screen_design", f"script.md:{i + 1}", "do not specify figures or layout (「使う図」「画面」); write 「- 見せたいこと: …」, or 「- 実務の構成: …」 for a practical part")
        rm = LINE_ROW.match(l)
        if rm and rm.group(1) != "id":
            cur["rows"].append((rm, f"script.md:{i + 1}"))
    sec_ids = [s["id"] for s in sections]
    if sec_ids != ids:
        missing = [x for x in ids if x not in sec_ids]
        extra = [x for x in sec_ids if x not in ids]
        detail = f"missing {missing}" if missing else ""
        detail += (", " if detail and extra else "") + (f"not in §2 {extra}" if extra else "")
        err("section", "script.md §3", "sections must match §2 one to one, in the same order" + (f": {detail}" if detail else " (order differs)"))
    diagrams = v / "project" / "assets" / "diagrams"
    for s in sections:
        sid, rows = s["id"], s["rows"]
        if NO_NARRATION.match(sid):
            if rows:
                err("narration", s["where"], f"{sid} has no narration (countdown / credits) but has {len(rows)} line(s)")
        elif not rows:
            err("narration", s["where"], f"{sid} has no narration table rows 「| {sid}-01 | 秒 | 表示用（字幕） | VOICEVOX用 |」")
        prev = 0
        for rm, where in rows:
            prefix, num, sec, cap, vox = rm.groups()
            lid = f"{prefix}-{rm.group(2)}"
            if prefix != sid:
                err("line_id", where, f"{lid} is in section {sid}; line ids are 「{sid}-NN」")
            if not re.fullmatch(r"\d{2}", num) or int(num) <= prev:
                err("line_id", where, f"{lid}: use two digits, increasing within the scene")
            prev = int(num) if num.isdigit() else prev
            if lid in line_ids:
                err("line_id", where, f"{lid} is also at {line_ids[lid]}")
            line_ids[lid] = where
            if not re.fullmatch(r"[\d.]+", sec):
                err("narration", where, f"{lid}: 秒目安 must be a number only: 「{sec}」")
            if not cap or not vox:
                err("narration", where, f"{lid}: 表示用（字幕） and VOICEVOX用 must both be filled")
            for col in (cap, vox):
                for rx, rule, what in ((SET_NUMBER, "set_number", "a set number"), (PERSON, "personal_name", "a personal name"), (UNFINISHED, "unfinished", "unfinished text")):
                    hit = rx.search(col)
                    if hit:
                        err(rule, where, f"{lid}: 「{hit.group(0)}」 is {what}; it would be read or shown")
        if s["practical"]:
            body, where = s["practical"]
            fm = re.match(r"`([^`]+)`\s*(.*)$", body)
            name, rest = (fm.group(1), fm.group(2)) if fm else (None, body)
            desc = re.search(r"[（(](.+)[）)]", rest)
            if name and not name.endswith(".drawio.svg"):
                err("practical", where, f"{name}: the diagram must be a .drawio.svg")
            elif name and not (diagrams / name).is_file() and not desc:
                err("practical", where, f"{name} is not in project/assets/diagrams/; describe the architecture in （…） so it can be drawn")
            elif not name and not body:
                err("practical", where, "write the .drawio.svg name and/or the architecture to draw")
    for i, l in enumerate(lines, 1):
        if UNFINISHED.search(l) and not l.startswith("|"):
            hit = UNFINISHED.search(l).group(0)
            err("unfinished", f"script.md:{i}", f"「{hit}」 … {l.strip()[:60]}")
    return report(len(scenes), len(line_ids))


def check_order(scenes):
    ids = [s for s, _, _ in scenes]
    if not ids:
        err("scene_list", "script.md §2", "no scene rows")
        return
    if ids[0] != "ttl":
        err("structure", "script.md §2", "the first scene must be ttl")
    if ids[-1] != "crd" or "sum" not in ids or ids.index("sum") != len(ids) - 2:
        err("structure", "script.md §2", "end with sum (まとめ) then crd (クレジット)")
    first_q = next((i for i, s in enumerate(ids) if s.startswith("q")), None)
    pre = ids[1:first_q] if first_q is not None else []
    if not any(s.startswith("p") for s in pre):
        err("structure", "script.md §2", "事前学習 scenes (pNN) come between ttl and Q1")
    qs = [s for s in ids if s.startswith("q") and SCENE_ID.match(s)]
    nums = sorted({int(s[1:3]) for s in qs})
    if len(nums) < 5:
        err("structure", "script.md §2", f"at least 5 questions (found {len(nums)})")
    if nums and nums != list(range(1, nums[-1] + 1)):
        err("structure", "script.md §2", f"question numbers must run 1..N without gaps: {nums}")
    order = [int(s[1:3]) for s in qs]
    if order != sorted(order):
        err("structure", "script.md §2", "question scenes are out of order")
    for n in nums:
        block = [s[3:] for s in qs if int(s[1:3]) == n]
        if block[:4] != ["a", "t", "b", "c"] or any(not re.fullmatch(r"d\d+", x) for x in block[4:]):
            err("structure", "script.md §2", f"Q{n} must be q{n:02d}a, q{n:02d}t, q{n:02d}b, q{n:02d}c, then q{n:02d}d1…: {block}")
    chapters = {s: (c, w) for s, c, w in scenes}
    if "タイトル" not in chapters.get("ttl", ("", ""))[0]:
        err("chapter", "script.md §2", "ttl's chapter must contain タイトル")
    if pre and "事前学習" not in chapters[pre[0]][0]:
        err("chapter", chapters[pre[0]][1], "the first 事前学習 scene's chapter must contain 事前学習")
    if "まとめ" not in chapters.get("sum", ("", ""))[0]:
        err("chapter", "script.md §2", "sum's chapter must contain まとめ")
    for n in nums:
        a, b = chapters.get(f"q{n:02d}a"), chapters.get(f"q{n:02d}b")
        if a and not a[0].startswith(f"Q{n}："):
            err("chapter", a[1], f"q{n:02d}a's chapter must start with 「Q{n}：」")
        if b and not b[0].startswith(f"Q{n} 正解"):
            err("chapter", b[1], f"q{n:02d}b's chapter must start with 「Q{n} 正解」")


def report(n_scenes, n_lines):
    for e in errors:
        print(e)
    print(f"script_check: {n_scenes} scenes, {n_lines} narration lines, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
