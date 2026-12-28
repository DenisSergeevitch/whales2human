#!/usr/bin/env python3
"""Search the listener pages and plans for their own words that the result came before the plan.

python3 -I experiments/plan-order/admissions.py      after review, no verdict of the plan depends on it
Prints candidate sentences only. A person or agent has to read them.
"""
import csv, pathlib, re, subprocess

HERE = pathlib.Path(__file__).resolve().parent
BASE = "d829e5e8f"
WORDS = [
    r"after (the )?(local )?(scor|result|first run|seeing|looking|test|analy)\w*",
    r"already (been )?(run|scored|tested|known|seen|computed|calculated|looked|analy[sz]ed|opened)",
    r"(outcomes?|results?|scores?|answers?) (\w+ ){0,3}(were|was|had been|are|is) (already )?(known|seen|visible)",
    r"(not|no|never|neither|without)( \w+){0,4} (pre-?regist\w+|public plan|frozen plan|plan committed|blind)",
    r"plan (\w+ ){0,6}(after|later than|together with|at the same time)",
    r"(written|recorded|committed|published|public|pushed|copied) (\w+ ){0,4}after",
    r"(retrospective|post[- ]?hoc|in hindsight|written down afterwards)",
    r"(local|private)(ly)? (\w+ ){0,4}(before|plan|specified|frozen|scor)\w*",
]
FIND = re.compile("|".join(f"(?:{w})" for w in WORDS), re.I)
PLAN = re.compile(r"\b(plan|planned|prereg\w*|pre-reg\w*|commit\w*|frozen|froze|specified|public)\b", re.I)


def text(path):
    return subprocess.run(["git", "-C", str(HERE), "show", f"{BASE}:{path}"], capture_output=True, text=True,
                          errors="replace").stdout


pages = hits = 0
for r in csv.DictReader(open(HERE / "rows.csv", encoding="utf-8")):
    pages += 1
    body = text(r["page"])
    own = {r["plan"]} if r["plan"] else set()
    stem = pathlib.PurePath(r["page"]).stem
    own |= {"experiments/" + m for m in re.findall(r"experiments/([\w./-]*plan[\w./-]*\.md)", body)
            if stem.replace("-", "") in m.replace("-", "")}
    for path in [r["page"], *sorted(own)]:
        t = re.sub(r"\s+", " ", body if path == r["page"] else text(path))
        for s in re.split(r"(?<=[.!?|])\s", t):
            if FIND.search(s) and PLAN.search(s):
                hits += 1
                print(f"{path}\t{r['order']}\t{s.strip()[:330]}")
print(f"{pages} pages searched, {hits} sentences")
