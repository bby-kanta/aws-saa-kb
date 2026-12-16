#!/usr/bin/env python3
"""Self-test for script_check.py: a minimal valid script must pass, and each broken variant must fail with the expected rule.
Usage: python3 script_check_selftest.py     Exit: 0 = all as expected, 1 = a case did not behave as expected.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

CHECK = Path(__file__).with_name("script_check.py")


def build(n_questions=5):
    rows = [("ttl", "タイトル", "タイトル", ""), ("p01", "事前学習0：地図", "事前学習：VPC", ""), ("brg", "橋渡し", "", "")]
    for n in range(1, n_questions + 1):
        q = f"q{n:02d}"
        rows += [(f"{q}a", f"Q{n} 問題文", f"Q{n}：問い", ""), (f"{q}t", f"Q{n} カウントダウン", "", ""),
                 (f"{q}b", f"Q{n} 正解 C", f"Q{n} 正解：C", "✔"), (f"{q}c", f"Q{n} 陥りやすいポイント", "", ""),
                 (f"{q}d1", f"Q{n} 深掘り①：構成", "", "")]
    rows += [("sum", "まとめ", "まとめ", ""), ("crd", "クレジット", "", "")]
    out = ["# 台本 v1：テスト", "", "- タイトル（承認済み）: **VPC の基本｜サブネットの切り方**", "",
           "## 1. 読み方表", "", "## 2. シーン一覧", "",
           "| id | シーン | 章（YouTube チャプター） | 推定秒 | 開始（推定） | answer_reveal | 備考 |",
           "|---|---|---|---:|---:|:---:|---|"]
    out += [f"| {i} | {name} | {ch} | 10 | 0:00 | {rv} |  |" for i, name, ch, rv in rows]
    out += ["", "## 3. ナレーション全文と画面", ""]
    for i, name, _, _ in rows:
        out += [f"### {i.upper()} {name}（推定 10秒）", ""]
        if i == "q01d1":
            out += ["- 実務の構成: `vpc-two-az.drawio.svg`（届いていなければ、描いてほしい構成: 2 AZ のサブネット）", ""]
        if i in ("crd",) or i.endswith("t") and i.startswith("q"):
            continue
        out += ["| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |", "|---|---:|---|---|",
                f"| {i}-01 | 4.0 | 字幕です。 | じまくです。 |", f"| {i}-02 | 3.5 | 二行目です。 | にぎょうめです。 |", ""]
    out += ["## 4. VOICEVOX に渡すテキスト", ""]
    return "\n".join(out) + "\n"


def build_short(cuts=None):
    cuts = cuts or [("hook", "テーマ", 3, "テーマを大きく", "`hit` 頭")] + [
        (f"c{n:02d}", f"説明{n}", 5, "図を見せる", f"`whoosh` 頭、`pop` @c{n:02d}-01") for n in range(1, 11)] + [
        ("end", "まとめ", 5, "要点", "`hit` 頭、`ding` @end-01.end")]
    out = ["# ショート台本 v1：テスト", "", "- タイトル（承認済み）: **VPC の CIDR は重ねたら戻せない**",
           "- 元動画: video04-vpc-network-basics（q01c）", "- 想定尺: 58 秒", "", "## 1. 読み方表", "", "## 2. カット一覧", "",
           "| id | カット | 推定秒 | 見せたいこと | 効果音 |", "|---|---|---:|---|---|"]
    out += [f"| {i} | {name} | {sec} | {show} | {sfx} |" for i, name, sec, show, sfx in cuts]
    out += ["", "## 3. ナレーション", ""]
    for i, name, sec, _, _ in cuts:
        out += [f"### {i.upper()} {name}（推定 {sec}秒）", "", "| id | 秒目安 | 表示用（字幕） | VOICEVOX用 |", "|---|---:|---|---|",
                f"| {i}-01 | 2.0 | 字幕です。 | じまくです。 |", f"| {i}-02 | 2.0 | 二行目です。 | にぎょうめです。 |", ""]
    out += ["## 4. 事実確認のメモ", ""]
    return "\n".join(out) + "\n"


def replace(old, new, count=1):
    return lambda s: s.replace(old, new, count)


CASES = [
    ("valid", lambda s: s, None),
    ("title without ｜", replace("VPC の基本｜サブネットの切り方", "VPC の基本"), "title"),
    ("set number in title", replace("VPC の基本｜", "セット12 VPC の基本｜"), "title"),
    ("no title line", replace("- タイトル（承認済み）:", "- タイトル:"), "title"),
    ("bad scene id", replace("| q01d1 |", "| q1d1 |"), "scene_id"),
    ("seconds with note", replace("| ttl | タイトル | タイトル | 10 |", "| ttl | タイトル | タイトル | 10（実測） |"), "scene_list"),
    ("✔ on a non-answer scene", replace("| q01c | Q1 陥りやすいポイント |  | 10 | 0:00 |  |", "| q01c | Q1 陥りやすいポイント |  | 10 | 0:00 | ✔ |"), "scene_list"),
    ("only 4 questions", lambda s: build(4), "structure"),
    ("sum not before crd", lambda s: s.replace("| sum | まとめ | まとめ | 10 | 0:00 |  |  |\n", "").replace("| p01 |", "| sum | まとめ | まとめ | 10 | 0:00 |  |  |\n| p01 |", 1), "structure"),
    ("Q chapter wrong", replace("| Q1：問い |", "| 問い |"), "chapter"),
    ("answer chapter wrong", replace("| Q2 正解：C |", "| 正解：C |"), "chapter"),
    ("section heading malformed", replace("### Q01C Q1 陥りやすいポイント（推定 10秒）", "### Q01C Q1 陥りやすいポイント"), "section"),
    ("section missing", replace("### BRG 橋渡し（推定 10秒）", "#### BRG 橋渡し"), "section"),
    ("legacy figure line", replace("- 実務の構成:", "- 使う図: D1.png\n- 実務の構成:"), "screen_design"),
    ("line id of another scene", replace("| p01-02 |", "| ttl-03 |"), "line_id"),
    ("line id not increasing", replace("| p01-02 |", "| p01-01 |"), "line_id"),
    ("empty VOICEVOX column", replace("| ttl-01 | 4.0 | 字幕です。 | じまくです。 |", "| ttl-01 | 4.0 | 字幕です。 |  |"), "narration"),
    ("narration on countdown", replace("### Q01T Q1 カウントダウン（推定 10秒）\n", "### Q01T Q1 カウントダウン（推定 10秒）\n\n| q01t-01 | 5 | あ | あ |\n"), "narration"),
    ("scene without narration", lambda s: s.replace("| brg-01 | 4.0 | 字幕です。 | じまくです。 |\n| brg-02 | 3.5 | 二行目です。 | にぎょうめです。 |\n", ""), "narration"),
    ("personal name in caption", replace("| ttl-01 | 4.0 | 字幕です。", "| ttl-01 | 4.0 | 勘太さんの字幕です。"), "personal_name"),
    ("practical not drawio", replace("`vpc-two-az.drawio.svg`", "`vpc-two-az.png`"), "practical"),
    ("practical missing without description", replace("`vpc-two-az.drawio.svg`（届いていなければ、描いてほしい構成: 2 AZ のサブネット）", "`vpc-two-az.drawio.svg`"), "practical"),
    ("unfinished word", replace("## 4. VOICEVOX に渡すテキスト", "## 4. VOICEVOX に渡すテキスト\n\nTODO: 読みを確かめる"), "unfinished"),
]


SHORT_CASES = [
    ("short: valid (no ｜ needed in the title)", lambda s: s, None),
    ("short: no 元動画 line", replace("- 元動画: video04-vpc-network-basics（q01c）\n", ""), "source"),
    ("short: too short in total", lambda s: s.replace("| c01 | 説明1 | 5 |", "| c01 | 説明1 | 2 |").replace("| c02 | 説明2 | 5 |", "| c02 | 説明2 | 2 |"), "length"),
    ("short: too long in total", lambda s: s.replace("| c01 | 説明1 | 5 |", "| c01 | 説明1 | 6 |").replace("| c02 | 説明2 | 5 |", "| c02 | 説明2 | 6 |"), "length"),
    ("short: hook over 4s", lambda s: s.replace("| hook | テーマ | 3 |", "| hook | テーマ | 5 |").replace("| end | まとめ | 5 |", "| end | まとめ | 3 |"), "cut_length"),
    ("short: cut over 8s", lambda s: s.replace("| c01 | 説明1 | 5 |", "| c01 | 説明1 | 9 |").replace("| c02 | 説明2 | 5 |", "| c02 | 説明2 | 1.5 |").replace("| c03 | 説明3 | 5 |", "| c03 | 説明3 | 4.5 |"), "cut_length"),
    ("short: 7s cut without → in 見せたいこと", lambda s: s.replace("| c01 | 説明1 | 5 |", "| c01 | 説明1 | 7 |").replace("| c02 | 説明2 | 5 |", "| c02 | 説明2 | 3 |"), "cut_length"),
    ("short: no end cut", lambda s: s.replace("| end | まとめ |", "| c11 | まとめ |").replace("### END まとめ", "### C11 まとめ").replace("| end-0", "| c11-0").replace("@end-01.end", "@c11-01.end"), "structure"),
    ("short: gap in cut numbers", lambda s: s.replace("| c05 |", "| c12 |").replace("### C05", "### C12").replace("| c05-0", "| c12-0").replace("@c05-01", "@c12-01"), "structure"),
    ("short: bad cut id", lambda s: s.replace("| c03 |", "| x03 |"), "cut_id"),
    ("short: unknown sound kind", replace("`hit` 頭 |", "`boom` 頭 |"), "sfx"),
    ("short: cue on a missing line", replace("`pop` @c01-01", "`pop` @c01-09"), "sfx"),
    ("short: unreadable cue", replace("`pop` @c01-01", "pop at start"), "sfx"),
    ("short: cut without a sound effect", replace("| `whoosh` 頭、`pop` @c02-01 |", "|  |"), "sfx"),
    ("short: too few sound effects", lambda s: build_short([("hook", "テーマ", 3, "テーマ", "`hit` 頭")] + [(f"c{n:02d}", f"説明{n}", 6, "図", "`whoosh` 頭") for n in range(1, 9)] + [("end", "まとめ", 5, "要点", "`hit` 頭")]), "sfx"),
    ("short: cut without a narration section", lambda s: s.replace("### C04 説明4（推定 5秒）", "#### C04 説明4"), "section"),
    ("short: wrong columns", replace("| id | カット | 推定秒 | 見せたいこと | 効果音 |", "| id | カット | 推定秒 | 効果音 |"), "cut_list"),
]


def run_cases(tmp, cases, base):
    failed = 0
    for name, mutate, rule in cases:
        text = mutate(base)
        if text == base and rule:
            print(f"NG  {name}: mutation did not change the script")
            failed += 1
            continue
        Path(tmp, "script.md").write_text(text, encoding="utf-8")
        r = subprocess.run([sys.executable, str(CHECK), tmp], capture_output=True, text=True)
        rules = {l.split()[1] for l in r.stdout.splitlines() if l.startswith("ERROR ")}
        ok = (r.returncode == 0 and not rules) if rule is None else (r.returncode == 1 and rule in rules)
        print(f"{'ok' if ok else 'NG'}  {name}: exit {r.returncode}, rules {sorted(rules) or '-'}")
        if not ok:
            failed += 1
            print("    " + r.stdout.strip().replace("\n", "\n    "))
    return failed


def grammar_matches_plan_sfx():
    """script_check and videos/tools/plan_sfx.py must read 効果音 cues the same way."""
    tool = Path(__file__).resolve().parents[4] / "videos" / "tools" / "plan_sfx.py"
    if not tool.is_file():
        print("--  sound-effect grammar vs plan_sfx.py: plan_sfx.py not in this checkout, skipped")
        return 0
    import importlib.util
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(CHECK.parent))
    spec = importlib.util.spec_from_file_location("plan_sfx", tool)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import script_check
    ok = mod.ENTRY.pattern == script_check.SFX_ENTRY.pattern and tuple(mod.KINDS) == tuple(script_check.SFX_KINDS)
    print(f"{'ok' if ok else 'NG'}  sound-effect grammar and kinds match plan_sfx.py")
    return 0 if ok else 1


def main():
    failed = 0
    base = build()
    with tempfile.TemporaryDirectory() as tmp:
        failed += run_cases(tmp, SHORT_CASES, build_short())
        failed += grammar_matches_plan_sfx()
        for name, mutate, rule in CASES:
            text = mutate(base)
            if text == base and rule:
                print(f"NG  {name}: mutation did not change the script")
                failed += 1
                continue
            Path(tmp, "script.md").write_text(text, encoding="utf-8")
            r = subprocess.run([sys.executable, str(CHECK), tmp], capture_output=True, text=True)
            rules = {l.split()[1] for l in r.stdout.splitlines() if l.startswith("ERROR ")}
            ok = (r.returncode == 0 and not rules) if rule is None else (r.returncode == 1 and rule in rules)
            print(f"{'ok' if ok else 'NG'}  {name}: exit {r.returncode}, rules {sorted(rules) or '-'}")
            if not ok:
                failed += 1
                print("    " + r.stdout.strip().replace("\n", "\n    "))
    n = len(CASES) + len(SHORT_CASES) + 1
    print(f"script_check_selftest: {n - failed}/{n} as expected")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
