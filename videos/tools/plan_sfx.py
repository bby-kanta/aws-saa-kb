#!/usr/bin/env python3
"""Create sfx_plan.json for a short: when each sound effect plays, from the script's cut table.

Inputs (short folder, e.g. videos/shorts/s01-xxx/):
  script.md                    §2 カット一覧 with an 「id」 column and an 「効果音」 column
  project/timeline.built.json  scene starts and absolute line starts (written by the project's build.py)
  voice/words/<line_id>.json   word timings from synth_voice.py (for 「カナ」 anchors)
  sfx_extra.json (optional)    {"c01": "`ding` @c01-02+0.45", ...}: cues added during implementation, same syntax;
                               the script's cues are the minimum and the script itself is not edited

効果音 cell: entries separated by 、 or ,  Each entry is `kind` then where:
  頭              start of the cut          尾             end of the cut
  @c02-01         start of that line        @c02-01.end    end of that line
  @c02-01「デキマセン」  start of the first word of that line whose kana starts with デキマセン
  any of these may end with +0.3 / -0.2 (seconds)
Kinds: whoosh pop hit ding buzz zoom (the files for each kind are in the sfx kit, see make_sfx_bed.py).

Output: sfx_plan.json {"total_s", "placements": [{"t", "scene", "scene_t", "kind", "anchor"}]} sorted by t.
Exit: 0 = written, 1 = errors in the cues (nothing written), 2 = could not run.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

KINDS = ("whoosh", "pop", "hit", "ding", "buzz", "zoom")
ENTRY = re.compile(
    r"^`?(?P<kind>[a-z]+)`?\s*"
    r"(?:(?P<edge>頭|尾)|@(?P<line>[a-z0-9]+-\d+)(?P<end>\.end)?(?:「(?P<word>[^」]+)」)?)"
    r"\s*(?P<off>[+-]\d+(?:\.\d+)?)?$"
)


def load_json(path: pathlib.Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def cut_table(script: str) -> list[tuple[str, str, int]]:
    """Rows of §2 as (cut id, 効果音 cell, line number)."""
    lines = script.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"^##\s*2\.", l)), None)
    if start is None:
        raise ValueError("script.md has no 「## 2. カット一覧」")
    header, rows = None, []
    for i in range(start + 1, len(lines)):
        l = lines[i]
        if l.startswith("## "):
            break
        if not l.startswith("|"):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if set("".join(cells)) <= {"-", ":", " "}:
            continue
        row = dict(zip(header, cells))
        rows.append((row.get("id", ""), row.get("効果音", ""), i + 1))
    if header is None or "id" not in header or "効果音" not in header:
        raise ValueError("§2 table needs 「id」 and 「効果音」 columns")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir", type=pathlib.Path)
    ap.add_argument("--script", default="script.md")
    ap.add_argument("--timeline", default="project/timeline.built.json")
    ap.add_argument("--words", default="voice/words")
    ap.add_argument("--extra", default="sfx_extra.json")
    ap.add_argument("--out", default="sfx_plan.json")
    args = ap.parse_args(argv)

    d = args.video_dir.resolve()
    try:
        rows = cut_table((d / args.script).read_text(encoding="utf-8"))
        timeline = load_json(d / args.timeline)
    except (OSError, ValueError) as e:
        print(f"plan_sfx: {e}", file=sys.stderr)
        return 2
    extra_path = d / args.extra
    if extra_path.is_file():
        extra = load_json(extra_path)
        rows += [(cut, cell, f"{args.extra}:{cut}") for cut, cell in extra.items()]
    scenes = {s["id"]: s for s in timeline["scenes"]}
    line_abs = timeline["lines"]
    total = float(timeline["total_s"])

    errors, placements = [], []
    for cut, cell, ln in rows:
        where = ln if isinstance(ln, str) else f"script.md:{ln}"
        if cut not in scenes:
            errors.append(f"{where}: cut {cut} is not in {args.timeline}")
            continue
        sc_start, sc_dur = float(scenes[cut]["start"]), float(scenes[cut]["dur"])
        for raw in filter(None, (x.strip() for x in re.split(r"[、,]", cell))):
            m = ENTRY.match(raw)
            if not m:
                errors.append(f"{where}: cannot read 「{raw}」 (`kind` 頭 / 尾 / @line / @line.end / @line「カナ」, optional +0.3)")
                continue
            kind = m["kind"]
            if kind not in KINDS:
                errors.append(f"{where}: {kind} is not one of {' '.join(KINDS)}")
                continue
            if m["edge"]:
                t = sc_start if m["edge"] == "頭" else sc_start + sc_dur
            else:
                lid = m["line"]
                if lid not in line_abs:
                    errors.append(f"{where}: line {lid} is not in {args.timeline}")
                    continue
                st, dur = float(line_abs[lid]["start"]), float(line_abs[lid]["dur"])
                if m["word"]:
                    wpath = d / args.words / f"{lid}.json"
                    if not wpath.is_file():
                        errors.append(f"{where}: {wpath.relative_to(d)} not found (synthesize the voice first)")
                        continue
                    words = load_json(wpath)["words"]
                    hit = next((w for w in words if w["text"].startswith(m["word"])), None)
                    if hit is None:
                        errors.append(f"{where}: {lid} has no word starting with 「{m['word']}」; words: {' '.join(w['text'] for w in words)}")
                        continue
                    t = st + float(hit["start"])
                else:
                    t = st + dur if m["end"] else st
            t += float(m["off"] or 0)
            if not 0 <= t <= total:
                errors.append(f"{where}: 「{raw}」 falls at {t:.3f}s, outside 0..{total:.3f}s")
                continue
            placements.append({"t": round(t, 3), "scene": cut, "scene_t": round(t - sc_start, 3), "kind": kind, "anchor": raw})

    for e in errors:
        print(f"ERROR {e}")
    if errors:
        print(f"plan_sfx: {len(errors)} error(s); sfx_plan.json not written")
        return 1
    placements.sort(key=lambda p: (p["t"], p["kind"]))
    out = d / args.out
    out.write_text(json.dumps({"version": 1, "total_s": total, "placements": placements}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sparse = [f"{int(s)}-{int(s) + 10}s" for s in range(0, int(total), 10)
              if s + 10 <= total and sum(1 for p in placements if s <= p["t"] < s + 10) < 2]
    print(f"plan_sfx: {len(placements)} sound effect(s) in {total:.1f}s -> {out.name}")
    if sparse:
        print(f"note: fewer than 2 sound effects in {', '.join(sparse)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
