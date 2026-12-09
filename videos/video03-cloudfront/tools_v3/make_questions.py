#!/usr/bin/env python3
"""勉強Bot の原文（KB sets/ の 2026-12-07 分）→ voice/questions.json（画面の問題文・選択肢。原文そのまま）"""
import re, json, pathlib
V = pathlib.Path(__file__).resolve().parent.parent
src = open("/home/box/study/aws-saa-kb/sets/2026-12-07-set29.md", encoding="utf-8").read()
TOPIC = {1: "S3 オリジンを CloudFront 経由だけにする", 2: "ALB オリジンへの直接アクセス", 3: "利用者を絞る（署名付き URL／Cookie）",
         4: "国単位の配信制限", 5: "SSE-KMS のバケットと CloudFront"}
out = []
for n in range(1, 6):
    blk = re.search(rf"^## Q{n}\n(.*?)(?=^## Q{n+1}\n|\Z)", src, re.S | re.M).group(1)
    paras = [p.strip() for p in blk.split("\n\n")]
    stem = [p for p in paras if p and not p.startswith("- 問題 ID") and not p.startswith("- 関連トピック") and not p.startswith("- **A.**")][0]
    opts = dict(re.findall(r"^- \*\*([A-D])\.\*\* (.+)$", blk, re.M))
    ans = re.search(r"\*\*正解\*\*: ([A-D])", blk).group(1)
    out.append({"q": f"Q{n}", "topic": TOPIC[n], "stem": stem, "choices": opts, "answer": ans})
json.dump(out, open(V / "voice/questions.json", "w"), ensure_ascii=False, indent=1)
for q in out: print(q["q"], q["answer"], len(q["stem"]), [len(v) for v in q["choices"].values()])
