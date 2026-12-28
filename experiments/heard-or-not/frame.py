"""T-heard-or-not. Which pages are read, and what is shown of them. No score is computed here.

python3 -I experiments/heard-or-not/frame.py            counts
python3 -I experiments/heard-or-not/frame.py --write    writes frame.csv
python3 -I experiments/heard-or-not/frame.py --show 1 20   text shown to the reader for rows 1 to 20 of frame.csv
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAGES = ROOT / "experiments/listener-summary/pages.csv"
LOG = (ROOT / "LOG.md").read_text().split("\n")
UNHEARD = re.compile(
    r"future|unheard|not (?:have |yet )?hear|could not have|impossible|pre-?cue|time.revers|revers\w+ time"
    r"|before (?:the|each|a|any|its|that|it|them)\b|the minute before|already (?:before|under way|visible|begun|started)"
    r"|(?:next|later) (?:hunt|buzz|coda|call|cue|click|start|stop|sound)|earlier (?:window|difference|minute|change)", re.I)
CONTROL = re.compile(
    r"placebo|shift|rotat|shuffl|permut|decoy|sham|wrong|unrelated|other dates?|stranger|random|matched|control"
    r"|expected|chance|displac|borrow|quiet|null|" + UNHEARD.pattern, re.I)
SKIP = re.compile(r"^#+ .*(source|replay|credit|reproduc|input)", re.I)


def owner(text, page):
    """First @handle on the page, else on the first row of LOG.md that links it. Lower case."""
    m = re.search(r"@([A-Za-z0-9-]+)", text)
    if not m:
        row = next((x for x in LOG if page in x and "@" in x), "")
        m = re.search(r"@([A-Za-z0-9-]+)", row)
    return m.group(1).lower() if m else "unknown:" + Path(page).stem


def frame():
    rows = [r for r in csv.DictReader(PAGES.open()) if r["in_scope"] == "yes"]
    for r in rows:
        text = (ROOT / r["page"]).read_text()
        r["owner"] = owner(text, r["page"])
        r["unheard_word"] = "yes" if UNHEARD.search(text) else "no"
    return rows


def show(page):
    lines, out, used, skip, n = (ROOT / page).read_text().split("\n"), [], 0, False, 0
    for line in lines:
        if line.startswith("#"):
            skip = bool(SKIP.match(line))
        if skip or not line.strip():
            continue
        s = re.sub(r"\]\([^)]*\)", "]", line)
        if used < 420:
            out.append(s[:420])
            used += len(s)
        elif re.search(r"\d", s) and CONTROL.search(s) and n < 9:
            out.append(s[:380])
            n += 1
    return "\n".join(out)


if __name__ == "__main__":
    if "--show" in sys.argv:
        a, b = int(sys.argv[-2]), int(sys.argv[-1])
        rows = list(csv.DictReader((HERE / "frame.csv").open()))
        for i in range(a, min(b, len(rows)) + 1):
            print(f"===== {i} {rows[i - 1]['page']}\n{show(rows[i - 1]['page'])}")
        sys.exit()
    chosen = frame()
    print(f"in scope {len(chosen)}, with a word for an unheard cue {sum(r['unheard_word'] == 'yes' for r in chosen)}")
    print("owners", len({r['owner'] for r in chosen}), Counter(r["owner"] for r in chosen).most_common(8))
    print("recordings", Counter(r["recordings"] for r in chosen).most_common())
    print("characters shown", sum(len(show(r["page"])) for r in chosen))
    if "--write" in sys.argv:
        with (HERE / "frame.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, ["page", "cue", "recordings", "owner", "unheard_word"], extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(chosen)
