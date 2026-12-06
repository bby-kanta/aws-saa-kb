#!/usr/bin/env python3
"""aws-saa.db（SQLite）から Agent-maintained Knowledge Base の自動生成部分を書き出す。

使い方:
  python3 /home/box/study/export_kb.py                # 既定: DB=/home/box/study/aws-saa.db, KB=/home/box/study/aws-saa-kb
  python3 /home/box/study/export_kb.py --check        # 書き込まずに、未分類の問題と片方向リンクを報告する
  python3 /home/box/study/export_kb.py --db X --kb Y

再生成するもの:
  sets/*.md（全体）, log/YYYY-MM.md（全体）, data/due.json, data/stats.json,
  index.md の <!-- AUTO:xxx:start/end --> の中, topics/*.md の <!-- AUTO:history:start/end --> の中
上書きしないもの:
  topics/*.md の手書き部分, rules/, AGENTS.md, README.md, diagrams/, videos/, data/question_topics.json, data/weak_notes.json, data/videos.json, log/manual/
DB は読み取り専用で開き、変更しない。
"""
import sqlite3, json, re, os, sys, glob, argparse, datetime as dt
from collections import defaultdict, OrderedDict

UNKNOWN = {None, "", "?", "？", "不明", "わからない", "分からない"}

def ro(path):
    c = sqlite3.connect(f"file:{path}?mode=ro", uri=True); c.row_factory = sqlite3.Row; return c

def rd(path, default=None):
    if not os.path.exists(path): return default
    with open(path, encoding="utf-8") as f: return f.read()

def wr(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if rd(path) == text: return False
    with open(path, "w", encoding="utf-8") as f: f.write(text)
    return True

def replace_block(text, name, body):
    s, e = f"<!-- AUTO:{name}:start -->", f"<!-- AUTO:{name}:end -->"
    pat = re.compile(re.escape(s) + r".*?" + re.escape(e), re.S)
    new = f"{s}\n{body.rstrip()}\n{e}"
    if pat.search(text): return pat.sub(lambda m: new, text)
    return text.rstrip() + "\n\n" + new + "\n"

def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S); fm = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line: k, v = line.split(":", 1); fm[k.strip()] = v.strip().strip('"')
    return fm

def pct(k, n): return round(100.0 * k / n, 1) if n else None

def load(args):
    c = ro(args.db)
    D = {}
    D["domains"] = [dict(r) for r in c.execute("SELECT * FROM domains ORDER BY id")]
    D["dname"] = {d["id"]: d["name"] for d in D["domains"]}
    D["questions"] = {r["id"]: dict(r) for r in c.execute("SELECT * FROM questions")}
    D["lessons"] = [dict(r) for r in c.execute("SELECT * FROM lessons ORDER BY taught_at")]
    D["sets"] = [dict(r) for r in c.execute("SELECT * FROM quiz_sets ORDER BY id")]
    D["items"] = defaultdict(list)
    for r in c.execute("SELECT * FROM set_items ORDER BY set_id, no"): D["items"][r["set_id"]].append(dict(r))
    D["answers"] = [dict(r) for r in c.execute("SELECT * FROM answers ORDER BY answered_at, id")]
    D["mistakes"] = {r["answer_id"]: dict(r) for r in c.execute("SELECT * FROM mistakes")}
    D["reviews"] = [dict(r) for r in c.execute("SELECT * FROM reviews ORDER BY next_review, question_id")]
    D["mastery"] = [dict(r) for r in c.execute("SELECT * FROM domain_mastery ORDER BY domain_id")]
    c.close()
    D["qt"] = {int(k): v for k, v in json.loads(rd(os.path.join(args.kb, "data/question_topics.json"), "{}")).items() if not k.startswith("_")}
    D["weak_notes"] = json.loads(rd(os.path.join(args.kb, "data/weak_notes.json"), "{}"))
    raw_videos = json.loads(rd(os.path.join(args.kb, "data/videos.json"), "{\"videos\":[]}"))
    D["videos"] = raw_videos if isinstance(raw_videos, list) else (raw_videos.get("videos") or [])
    D["topics"] = OrderedDict()
    for p in sorted(glob.glob(os.path.join(args.kb, "topics/*.md"))):
        slug = os.path.basename(p)[:-3]
        if slug.startswith("_"): continue
        t = rd(p); fm = front_matter(t)
        D["topics"][slug] = {"path": p, "title": fm.get("title", slug), "domain": fm.get("domain", "その他"), "text": t}
    return D

def set_file(s): return f"{s['sent_at'][:10]}-set{s['id']}.md"

def topic_links(D, qid, prefix="../topics/"):
    out = []
    for slug in D["qt"].get(qid, []):
        title = D["topics"].get(slug, {}).get("title", slug)
        out.append(f"[{title}]({prefix}{slug}.md)")
    return "、".join(out) if out else "（未分類）"

def lesson_for_set(D, s):
    t = dt.datetime.fromisoformat(s["sent_at"])
    best = None
    for l in D["lessons"]:
        d = abs((dt.datetime.fromisoformat(l["taught_at"]) - t).total_seconds())
        if d <= 600 and (best is None or d < best[0]): best = (d, l)
    return best[1] if best else None

STATUS = {"open": "未回答（回答待ち）", "graded": "採点済み", "expired": "期限切れ（未回答のまま終了）"}

def answers_by_set(D):
    m = defaultdict(dict)
    for a in D["answers"]: m[a["set_id"]][a["question_id"]] = a
    return m

def gen_sets(D, args):
    abs_ = answers_by_set(D); files = {}
    for s in D["sets"]:
        items = D["items"].get(s["id"], [])
        ans = abs_.get(s["id"], {})
        les = lesson_for_set(D, s)
        n_ok = sum(a["is_correct"] for a in ans.values())
        L = [f"# Set {s['id']}（{s['sent_at'][:10]}）", ""]
        L += ["| 項目 | 内容 |", "|---|---|",
              f"| 送信日時 | {s['sent_at']}（JST） |",
              f"| モード | {s['mode']} |",
              f"| 分野 | {D['dname'].get(s['focus_domain_id'], '複数分野') if s['focus_domain_id'] else '複数分野'} |",
              f"| 状態 | {STATUS.get(s['status'], s['status'])} |"]
        if les: L.append(f"| レッスン | {les['topic']} |")
        if ans: L.append(f"| 結果 | {n_ok}/{len(items)} 正解（回答日 {min(a['answered_at'] for a in ans.values())[:10]}） |")
        L.append("")
        if s["status"] == "open": L += ["> **このセットは未回答です。** 回答が来るまで、定期セッションでは新しいセットを作らず、通知だけを送ります。", ""]
        vids = [v for v in D.get("videos", []) if v.get("set_id") == s["id"]]
        if vids:
            L += ["## 解説動画", ""]
            for v in vids:
                path = v.get("path") or ""
                rel = path if path.startswith("../") else "../" + path
                title = v.get("title") or path
                extras = "、".join(x for x in [
                    f"[YouTube]({v['youtube_url']})" if v.get("youtube_url") else "",
                    v.get("visibility_note") or "",
                    v.get("duration") or "",
                ] if x)
                line = f"- [{title}]({rel})"
                if extras:
                    line += f"（{extras}）"
                L.append(line)
            L.append("")
        for it in items:
            q = D["questions"][it["question_id"]]
            L += [f"## Q{it['no']}", "", f"- 問題 ID: {q['id']} / 種別: {it['kind'] or '-'} / 論点: {q['topic'] or '-'}",
                  f"- 関連トピック: {topic_links(D, q['id'])}", "", q["stem"].strip(), ""]
            for k in "abcd": L.append(f"- **{k.upper()}.** {(q['choice_'+k] or '').strip()}")
            L += ["", f"**正解**: {q['answer']}", ""]
            a = ans.get(q["id"])
            if a:
                mark = "⭕ 正解" if a["is_correct"] else "❌ 不正解"
                ch = a["chosen"] if a["chosen"] not in (None, "") else "未回答"
                L.append(f"**勘太さんの回答**: {ch}（{mark}）")
                mk = D["mistakes"].get(a["id"])
                if mk: L.append(f"**誤答メモ**: {mk['reason_type'] or ''} {('— ' + mk['note']) if mk['note'] else ''}".rstrip())
            else:
                L.append("**勘太さんの回答**: " + ("未回答（回答待ち）" if s["status"] == "open" else "未回答"))
            reply = it.get("reply") or q.get("explanation")
            if reply:
                L += ["", "<details><summary>解説（reply）</summary>", "", reply.strip(), "", "</details>"]
            L.append("")
        files[f"sets/{set_file(s)}"] = "\n".join(L).rstrip() + "\n"
    return files

def is_unknown(a): return (a["chosen"] or "").strip() in UNKNOWN

def compute_stats(D):
    today = dt.date.today()
    tstat = defaultdict(lambda: {"answered": 0, "correct": 0, "unknown": 0, "last_wrong": None, "history": []})
    for a in D["answers"]:
        for slug in D["qt"].get(a["question_id"], ["_unmapped"]):
            t = tstat[slug]; t["answered"] += 1; t["correct"] += a["is_correct"]
            if not a["is_correct"]:
                t["last_wrong"] = max(t["last_wrong"] or "", a["answered_at"][:10])
                if is_unknown(a): t["unknown"] += 1
            t["history"].append(a["is_correct"])
    notes = D["weak_notes"]
    self_rep = defaultdict(list)
    for sr in notes.get("self_reported", []):
        for slug in sr.get("topics", []): self_rep[slug].append(sr["label"])
    confirmed = defaultdict(list)
    for cf in notes.get("confirmed", []):
        if cf.get("active", True): confirmed[cf["topic"]].append(cf["confusion"])
    topics = OrderedDict()
    for slug in list(D["topics"].keys()) + [s for s in tstat if s not in D["topics"]]:
        t = tstat.get(slug, {"answered": 0, "correct": 0, "unknown": 0, "last_wrong": None, "history": []})
        acc = pct(t["correct"], t["answered"])
        last2_ok = len(t["history"]) >= 2 and all(t["history"][-2:])
        reasons = []
        if t["answered"]:
            if acc is not None and acc < 70: reasons.append(f"正答率 {acc}%")
            if not t["history"][-1]: reasons.append("直近の回答が誤答")
            if t["unknown"] and not t["history"][-1]: reasons.append("「不明」で回答")
        if confirmed.get(slug): reasons.append("混同2回以上で確定: " + " / ".join(confirmed[slug]))
        graduated = bool(acc is not None and acc >= 80 and last2_ok and not confirmed.get(slug))
        weak = bool(reasons) and not graduated
        score = 0
        if weak:
            score = (t["answered"] - t["correct"]) + 2 * t["unknown"] + (3 if confirmed.get(slug) else 0) + (2 if self_rep.get(slug) else 0)
            if t["last_wrong"] and (today - dt.date.fromisoformat(t["last_wrong"])).days <= 7: score += 1
        topics[slug] = {"title": D["topics"].get(slug, {}).get("title", slug), "domain": D["topics"].get(slug, {}).get("domain"),
                        "answered": t["answered"], "correct": t["correct"], "accuracy": acc, "unknown_answers": t["unknown"],
                        "last_wrong": t["last_wrong"], "self_reported": self_rep.get(slug, []), "weak": weak,
                        "weak_reasons": reasons if weak else [], "priority": score}
    tot = len(D["answers"]); ok = sum(a["is_correct"] for a in D["answers"])
    doms = []
    for m in D["mastery"]:
        lw = None
        for a in D["answers"]:
            if not a["is_correct"] and D["questions"][a["question_id"]]["domain_id"] == m["domain_id"]: lw = a["answered_at"][:10]
        doms.append({"id": m["domain_id"], "name": m["name"], "weight": m["weight"], "confidence": m["confidence"],
                     "cleared_at": m["cleared_at"], "answered": m["answered"], "correct": m["correct"], "accuracy": m["accuracy"], "last_wrong": lw})
    return {"generated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M") + " JST",
            "overall": {"answered": tot, "correct": ok, "accuracy": pct(ok, tot), "questions": len(D["questions"]),
                        "lessons": len(D["lessons"]), "sets": len(D["sets"]), "open_sets": [s["id"] for s in D["sets"] if s["status"] == "open"]},
            "domains": doms, "topics": topics,
            "unmapped_questions": sorted(q for q in D["questions"] if q not in D["qt"])}

def compute_due(D):
    last_item = {}
    for sid, its in D["items"].items():
        for it in its: last_item[it["question_id"]] = (sid, it["no"]) if it["question_id"] not in last_item or sid > last_item[it["question_id"]][0] else last_item[it["question_id"]]
    today = dt.date.today().isoformat(); out = []
    for r in D["reviews"]:
        q = D["questions"][r["question_id"]]; sid, no = last_item.get(r["question_id"], (None, None))
        s = next((x for x in D["sets"] if x["id"] == sid), None)
        out.append({"due": r["next_review"], "overdue": r["next_review"] < today, "question_id": r["question_id"],
                    "set_id": sid, "no": no, "set_file": f"sets/{set_file(s)}" if s else None,
                    "topics": D["qt"].get(r["question_id"], []), "domain": D["dname"].get(q["domain_id"]),
                    "point": q["topic"], "interval_days": r["interval_days"], "streak": r["streak"]})
    return {"generated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M") + " JST", "today": today,
            "note": "due（期日）順。overdue=true は期日を過ぎた復習。set_id/no はその問題が最後に出たセットと問題番号。",
            "items": out}

def gen_index_blocks(D, stats, due):
    o = stats["overall"]
    S = [f"_自動生成: {stats['generated_at']}（`export_kb.py`）_", "",
         f"- 全体の正答率: **{o['accuracy']}%**（{o['correct']}/{o['answered']} 問）",
         f"- 問題数 {o['questions']}、レッスン {o['lessons']} 回、セット {o['sets']} 個",
         "- 未回答のセット: " + ("、".join(f"[Set {sid}](sets/{set_file(next(s for s in D['sets'] if s['id']==sid))})" for sid in o["open_sets"]) or "なし"), "",
         "### 分野ごとの正答率", "", "| 分野 | 重み | 自信度 | 正答率 | 回答数 | 直近の誤答 | 卒業 |", "|---|---|---|---|---|---|---|"]
    for d in stats["domains"]:
        if d["name"] == "5" and not d["answered"]: continue
        S.append(f"| {d['name']} | {d['weight']} | {d['confidence']} | {d['accuracy'] if d['accuracy'] is not None else '-'}{'%' if d['accuracy'] is not None else ''} | {d['answered']} | {d['last_wrong'] or '-'} | {(d['cleared_at'] or '')[:10] or '-'} |")
    W = ["_判定ルール: [rules/weak-topic-detection.md](rules/weak-topic-detection.md)。優先度の高い順。_", "",
         "| 優先度 | トピック | 正答率 | 直近の誤答 | 理由 | 自己申告 |", "|---|---|---|---|---|---|"]
    weak = sorted([(k, v) for k, v in stats["topics"].items() if v["weak"]], key=lambda x: (-x[1]["priority"], -(dt.date.fromisoformat(x[1]["last_wrong"]).toordinal() if x[1]["last_wrong"] else 0)))
    for k, v in weak:
        link = f"[{v['title']}](topics/{k}.md)" if k in D["topics"] else k
        W.append(f"| {v['priority']} | {link} | {v['accuracy']}%（{v['correct']}/{v['answered']}） | {v['last_wrong'] or '-'} | {'；'.join(v['weak_reasons'])} | {'、'.join(v['self_reported']) or '-'} |")
    sr = D["weak_notes"].get("self_reported", [])
    if sr:
        W += ["", "自己申告の苦手: " + "、".join(f"{x['label']}（{x.get('date','')}）" for x in sr)]
    R = ["_期日順。全件は [data/due.json](data/due.json)。_", "", "| 期日 | 状態 | トピック | 論点 | 出題元 |", "|---|---|---|---|---|"]
    items = due["items"]; overdue = [x for x in items if x["overdue"]]; upcoming = [x for x in items if not x["overdue"]][:12]
    for x in upcoming:
        tl = "、".join(f"[{D['topics'].get(s,{}).get('title',s)}](topics/{s}.md)" for s in x["topics"]) or "-"
        R.append(f"| {x['due']} | 予定 | {tl} | {x['point']} | [Set {x['set_id']} Q{x['no']}]({x['set_file']}) |")
    R += ["", f"期日を過ぎた復習: {len(overdue)} 問（古い順の内訳は data/due.json）"]
    T = []
    bydom = OrderedDict((d["name"], []) for d in D["domains"])
    for slug, t in D["topics"].items(): bydom.setdefault(t["domain"], []).append((slug, t))
    for dom, lst in bydom.items():
        if not lst: continue
        T += [f"### {dom}", ""]
        for slug, t in lst:
            st = stats["topics"].get(slug, {})
            acc = f"{st.get('accuracy')}%（{st.get('correct')}/{st.get('answered')}）" if st.get("answered") else "回答なし"
            T.append(f"- [{t['title']}](topics/{slug}.md) — {acc}{' ⚠️苦手' if st.get('weak') else ''}")
        T.append("")
    return {"summary": "\n".join(S), "weak": "\n".join(W), "due": "\n".join(R), "topics": "\n".join(T)}

def gen_topic_history(D):
    abs_ = answers_by_set(D); out = {}
    q2items = defaultdict(list)
    for sid, its in D["items"].items():
        for it in its: q2items[it["question_id"]].append((sid, it["no"]))
    sets = {s["id"]: s for s in D["sets"]}
    for slug in D["topics"]:
        rows = []
        for qid in sorted(q for q, ts in D["qt"].items() if slug in ts):
            for sid, no in sorted(q2items.get(qid, [])):
                s = sets[sid]; a = abs_.get(sid, {}).get(qid)
                res = ("⭕" if a["is_correct"] else f"❌（{a['chosen'] or '未回答'}→{D['questions'][qid]['answer']}）") if a else ("未回答" if s["status"] == "open" else "期限切れ")
                rows.append((s["sent_at"], f"| {s['sent_at'][:10]} | [Set {sid} Q{no}](../sets/{set_file(s)}) | {D['questions'][qid]['topic']} | {res} |"))
        body = ["| 日付 | 問題 | 論点 | 結果 |", "|---|---|---|---|"] + [r for _, r in sorted(rows)] if rows else ["（まだ出題されていません）"]
        out[slug] = "\n".join(body)
    return out

def gen_logs(D):
    ev = defaultdict(list)
    for l in D["lessons"]:
        ev[l["taught_at"][:10]].append((l["taught_at"], f"- {l['taught_at'][11:16]} レッスン: {l['topic']}（{D['dname'].get(l['domain_id'],'-')}）"))
    for s in D["sets"]:
        ev[s["sent_at"][:10]].append((s["sent_at"], f"- {s['sent_at'][11:16]} セット送信: [Set {s['id']}](../sets/{set_file(s)})（{s['mode']}、{STATUS.get(s['status'], s['status'])}）"))
    abs_ = answers_by_set(D)
    for sid, ans in abs_.items():
        s = next(x for x in D["sets"] if x["id"] == sid); first = min(a["answered_at"] for a in ans.values())
        wrong = [f"Q{it['no']}" for it in D["items"][sid] if it["question_id"] in ans and not ans[it["question_id"]]["is_correct"]]
        ok = sum(a["is_correct"] for a in ans.values())
        ev[first[:10]].append((first, f"- {first[11:16]} 採点: [Set {sid}](../sets/{set_file(s)}) {ok}/{len(D['items'][sid])}" + (f"（誤答 {'、'.join(wrong)}）" if wrong else "（全問正解）")))
    return ev

def log_months(ev, kb):
    for mp in glob.glob(os.path.join(kb, "log/manual/*.md")): ev[os.path.basename(mp)[:-3]]
    months = defaultdict(list)
    for day in sorted(ev): months[day[:7]].append(day)
    return months

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="/home/box/study/aws-saa.db")
    ap.add_argument("--kb", default="/home/box/study/aws-saa-kb")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    D = load(args)
    stats = compute_stats(D); due = compute_due(D)
    # 片方向リンクの検査
    links = {}
    for slug, t in D["topics"].items():
        sec = t["text"].split("## 関連トピック", 1)[1] if "## 関連トピック" in t["text"] else ""
        links[slug] = set(re.findall(r"\]\(([a-z0-9\-]+)\.md\)", sec))
    oneway = [(a, b) for a, bs in links.items() for b in bs if b in links and a not in links[b]]
    missing = [(a, b) for a, bs in links.items() for b in bs if b not in links]
    unknown_slugs = sorted({s for v in D["qt"].values() for s in v if s not in D["topics"]})
    report = {"unmapped_questions": stats["unmapped_questions"], "one_way_links": oneway, "links_to_missing_topics": missing, "unknown_topic_slugs_in_map": unknown_slugs}
    if args.check:
        print(json.dumps(report, ensure_ascii=False, indent=1)); return
    changed = []
    for p, txt in gen_sets(D, args).items():
        if wr(os.path.join(args.kb, p), txt): changed.append(p)
    if wr(os.path.join(args.kb, "data/stats.json"), json.dumps(stats, ensure_ascii=False, indent=1) + "\n"): changed.append("data/stats.json")
    if wr(os.path.join(args.kb, "data/due.json"), json.dumps(due, ensure_ascii=False, indent=1) + "\n"): changed.append("data/due.json")
    ip = os.path.join(args.kb, "index.md"); itxt = rd(ip, "# index\n")
    for name, body in gen_index_blocks(D, stats, due).items(): itxt = replace_block(itxt, name, body)
    if wr(ip, itxt): changed.append("index.md")
    for slug, body in gen_topic_history(D).items():
        t = D["topics"][slug]; nt = replace_block(t["text"], "history", body)
        if wr(t["path"], nt): changed.append(f"topics/{slug}.md")
    ev = gen_logs(D); months = log_months(ev, args.kb)
    for m, days in months.items():
        L = [f"# 学習ログ {m}", "", "_自動生成（`export_kb.py`）。手書きのメモは `log/manual/YYYY-MM-DD.md` に置くと、その日の下に取り込まれます。_", ""]
        for day in days:
            evs = [x for _, x in sorted(ev[day])]
            L += [f"## {day}", ""] + evs + ([""] if evs else [])
            man = rd(os.path.join(args.kb, f"log/manual/{day}.md"))
            if man: L += ["**メモ**", "", man.strip()]
            L.append("")
        if wr(os.path.join(args.kb, f"log/{m}.md"), "\n".join(L).rstrip() + "\n"): changed.append(f"log/{m}.md")
    print(json.dumps({"changed": changed, **report}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
