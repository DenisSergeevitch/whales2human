"""Third pass, after review. Prints every line with numbers and a word for a stand-in, on pages without a row of that type.
A person or agent then reads the lines. It decides nothing. No score is computed here.

python3 -I experiments/heard-or-not/search.py unheard 1 60     pages 1 to 60 of frame.csv
python3 -I experiments/heard-or-not/search.py displaced 1 288
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORDS = {
    "unheard": re.compile(
        r"\b(?:before|earlier|prior|preced\w*|pre-\w+|early|already|backward\w*|future|placebo|retrospective\w*|"
        r"time[- ]revers\w*|revers\w+ time|next (?:hunt|buzz|coda|call|cue|click|start|stop|sound|mark)|"
        r"later|afterwards?|too (?:late|recent|early|soon)|cannot (?:have )?(?:reach|arrive|change|hear|affect)|"
        r"look(?:ed|ing)? back|ahead of|leading up|not yet|anchors?|origin)\b|[−-]\d+(?:\.\d+)? ?(?:s|seconds|min|minutes)\b", re.I),
    "displaced": re.compile(
        r"\b(?:shift\w*|rotat\w*|shuffl\w*|permut\w*|swap\w*|sham|decoy\w*|placebo|random\w*|scrambl\w*|circular\w*|cyclic\w*|"
        r"wrong|other (?:date|day|encounter|tag|whale|pair)s?|unrelated|mispair\w*|donor\w*|substitut\w*|replac\w*|"
        r"earlier|older|stale|later|previous|moved|moving|delayed|by chance|expected|luck|matched|draws|at least as (?:high|large|many|well|good))\b", re.I),
}
NUMBER = re.compile(r"[+−-]?\d*\.\d+|\d+/\d+|\d+%|\d+ (?:of|vs|versus|against) \d+")


def rows():
    """All rows as they stood before the third pass: codes.csv, then added.csv."""
    out = {}
    for name in ("codes.csv", "added.csv"):
        for r in csv.DictReader((HERE / name).open()):
            out[r["page"], r["type"]] = r
    return out


TOTAL = re.compile(r"\b(?:all|equal|mean|overall|pooled|total|both|average)\b", re.I)


def table(rows, kind):
    """The heading and the first and overall rows if the heading has a word, else the heading and the rows that have one."""
    body = [r for r in rows[1:] if not re.match(r"^\|[\s:|-]+$", r)]
    if WORDS[kind].search(rows[0]):
        keep = [r for k, r in enumerate(body) if k == 0 or TOTAL.search(r.split("|")[1]) or WORDS[kind].search(r)]
    else:
        keep = [r for r in body if WORDS[kind].search(r) and len(NUMBER.findall(r)) >= 1]
        keep = body[:1] + [r for r in keep if r != body[0]] if keep else []
    return " // ".join(r[:230] for r in [rows[0]] + keep[:5]) if keep else ""


def lines(page, kind):
    text = re.sub(r"\]\([^)]*\)", "]", (ROOT / page).read_text()).replace("*", "")
    text = re.sub(r"\n(?!\n|\||[-*] |#|>)", " ", text)
    rows = []
    for block in text.split("\n") + [""]:
        if block.startswith("|"):
            rows.append(block)
            continue
        if rows:
            t = table(rows, kind)
            rows = []
            if t:
                yield t
        parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\[(+−])", block)
        for k, s in enumerate(parts):
            near = s + " " + (parts[k + 1] if k + 1 < len(parts) else "")
            if WORDS[kind].search(s) and len(NUMBER.findall(near)) >= 2:
                yield s[:330] if len(NUMBER.findall(s)) >= 2 else near[:420]


if __name__ == "__main__":
    kind, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    pages = [r["page"] for r in csv.DictReader((HERE / "frame.csv").open())]
    have = rows()
    for i, p in enumerate(pages, 1):
        if a <= i <= b and (p, kind) not in have:
            found = list(dict.fromkeys(lines(p, kind)))
            print(f"## {i} {p}: {len(found)}")
            for s in found:
                print("  >", s)
