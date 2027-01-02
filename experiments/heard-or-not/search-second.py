"""The searches of the second pass, made before review and published after it. The words are unchanged. No score is computed here.
Each prints text with numbers and one of its words. The reader then looked at that text. It decides nothing.

python3 -I experiments/heard-or-not/search-second.py reread 0 40        extracts of the 40 pages of sample 1, not the full pages
python3 -I experiments/heard-or-not/search-second.py first displaced    pages without such a row in codes.csv
python3 -I experiments/heard-or-not/search-second.py first unheard
python3 -I experiments/heard-or-not/search-second.py second displaced
python3 -I experiments/heard-or-not/search-second.py second unheard     `left-out unheard` prints the sentences that LEAVE_OUT drops
python3 -I experiments/heard-or-not/search-second.py last unheard

In the runs of `second` and `last`, pages that were settled by then were skipped. Here they are printed too.
"""
import csv
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST = {
    "unheard": r"\bfuture (?:cue|mark|buzz|coda|flag|label|control|placebo|call|start)|placebo|time[- ]revers|revers\w+ (?:time|direction)|after the (?:forecast|decision|outcome|dive)|(?:before|preced\w+) (?:the |its |A's |any |each |that |even )*(?:first |last )?(?:cue|call|coda|click|buzz|onset|sound|opening|arrival|mark|start|incoming|A\b)|earlier (?:movement|window|minute|moment|motion|period)|already (?:mov|turn|div|ris|slow|under|in |more|high|climb|desc|chang)|sensor windows?|windows? .{0,30}earlier|pre-(?:cue|call|onset|coda)|24 s earlier|before (?:it|them|onset|click)",
    "displaced": r"substitut|\| ?shift|shift a|older (?:mark|buzz|cue|call|opening|change|one)|swap|shuffl|rotat|permut|sham|decoy|placebo|wrong|by chance|expected by|random|matched (?:control|moment|time)|control(?:s)? (?:gave|had|time|moment|rate|window|minute)|circular|cyclic|timing control|stale|previous (?:cue|call|flag)|other date|at other (?:times|moments)",
}
SECOND = {
    "unheard": r"\bfuture\b(?! (?:test|work|data|recording|tag|encounter|date|stud|paired|sample|check|cycle|question|attempt|use|claim))|placebo|backward|reverse[sd]? (?:in )?time|(?:second|minute|window|target|motion|movement|bin|step|outcome)s? (?:earlier|before)\b|ending (?:strictly |just )?before|before (?:the |its |A's |any |each |that |either |A |even |this |B's )*(?:first |possible |second |opening |last )*(?:cue|call|coda|click|buzz|onset|sound|opening|arrival|mark|start|voice|entry)|(?:at|from) (?:five|ten|six|four|three|two|one|\d+) (?:s|seconds|minutes) (?:before|earlier)|preced(?:ing|ed) (?:the )?(?:cue|call|coda|onset|buzz)|same (?:difference|gap|contrast|pattern|excess) .{0,40}(?:before|earlier)|already",
    "displaced": r"substitut|shifted|older|swap|shuffl|rotat|permut|decoy|placebo|by chance|random|matched|stale|previous (?:cue|call|flag)|other (?:date|tag|day)s?|donor|next eligible|unrelated|mispair|re-?pair",
}
LEAVE_OUT = r"ended? .{0,40}(?:before|earlier)|must|require|exclude|at least .{0,20}(?:before|earlier) ?the forecast"
LAST = r"before (?:the |its |A's |any |each |that |either |A |even |this |B's |those |these |both )*(?:first |possible |second |third |opening |last )*(?:cue|call|coda|click|buzz|onset|sound|opening|arrival|mark|start|voice|entry|series|burst|train)|timing check|negative control|diagnostic|backward|too early|time[- ]revers|revers\w+ time|earlier (?:outcome|target|window|horizon)|(?:seconds|minutes?|s|min) earlier"
REREAD = r"shift|rotat|shuffl|permut|swap|sham|decoy|placebo|random|cycl|circular|matched|control|wrong|chance|expected|luck|other date|before|earlier|preced|prior|already|future|later|after|older|stale|previous flag|next flag|tail|did as well|at least as|p =|revers"


def pages():
    return [r["page"] for r in csv.DictReader((HERE / "frame.csv").open())]


def without(kind):
    """Number and page of all pages without a row of this type in the first pass."""
    have = {(r["page"], r["type"]) for r in csv.DictReader((HERE / "codes.csv").open())}
    return [(i, p) for i, p in enumerate(pages(), 1) if (p, kind) not in have]


def plain(page):
    return re.sub(r"\]\([^)]*\)", "]", (ROOT / page).read_text())


def show(i, page, out):
    if out:
        print(f"## {i} {page.split('/')[-1][:-3]}")
        for o in out:
            print("  >", o)


def first(kind):
    """Up to four stretches of text a page, 300 characters for displaced and 260 for unheard."""
    cap = 300 if kind == "displaced" else 260
    for i, p in without(kind):
        t, last, out = re.sub(r"\s+", " ", plain(p)), -999, []
        for m in re.finditer(FIRST[kind], t, re.I):
            w = t[max(0, m.start() - 70):m.start() + cap - 70]
            if m.start() - last < cap * .8 or len(re.findall(r"\d*\.\d+|\d+/\d+|\d+ (?:of|vs|against|versus) \d+|\d+%", w)) < 2:
                continue
            last = m.start()
            out.append(w)
            if len(out) == 4:
                break
        show(i, p, out)


def sentences(text, start):
    """Table rows and sentences, each with the sentence after it."""
    for ln in re.sub(r"\n(?!\n|\||[-*] |#)", " ", text).split("\n"):
        parts = [ln] if ln.startswith("|") else re.split(r"(?<=[.!?])\s+(?=" + start + ")", ln)
        for k, s in enumerate(parts):
            yield s, s + " " + (parts[k + 1] if k + 1 < len(parts) else "")


def second(kind, dropped=False):
    """Up to seven sentences or table rows a page."""
    for i, p in without(kind):
        out = []
        for s, both in sentences(plain(p), r"[A-Z*\[(]"):
            if re.search(SECOND[kind], s, re.I) and len(re.findall(r"\d*\.\d+|\d+/\d+|\d+%|\d+ (?:vs|of|versus|against) \d+", both)) >= 2:
                if (kind == "unheard" and bool(re.search(LEAVE_OUT, s, re.I))) == dropped:
                    out.append(s.strip()[:240])
        show(i, p, out[:7])


def last(kind):
    """Up to eight sentences or table rows a page, bold marks taken off, clock moves left out."""
    for i, p in without(kind):
        out = []
        for s, both in sentences(plain(p).replace("*", ""), r"[A-Z\[(]"):
            if (re.search(LAST, s, re.I) and len(re.findall(r"[+−-]?\d*\.\d+|\d+/\d+|\d+%|\d+ (?:vs|of|versus|against) \d+", both)) >= 2
                    and re.search(r"predict|error|gain|sav|lost|cost|loss|rate|same|differ|\bvs\b|versus|against|score|\d+/\d+|%", both)
                    and not re.search(r"ended? [\d.–\- to]+ ?(?:s|seconds)|shift(?:ing|ed)? .{0,30}clock|[−±]\d+ ?s\b", s)):
                out.append(both.strip()[:260])
        show(i, p, out[:8])


def reread(a, b):
    """Of each page the first paragraphs, table rows, and sentences with a word and a number, up to about 4,200 characters."""
    every = pages()
    for p in random.Random(2).sample(every, 40)[a:b]:
        paras = [re.sub(r"\s*\n(?!\||[-*] |#)", " ", x) for x in re.split(r"\n\s*\n", plain(p))]
        print(f"\n##### {every.index(p) + 1} {p.split('/')[-1]}")
        n = 0
        for i, x in enumerate(paras):
            x = x.strip()
            if x.startswith("|") or "\n|" in x:
                if re.search(REREAD, x, re.I) and re.search(r"\d", x):
                    out = [r for k, r in enumerate(x.split("\n")) if k < 5 or re.search(
                        r"all|overall|equal|mean|total|pooled|rotat|shift|before|earlier|future|control", r, re.I)][:9]
                    y = "\n".join(r[:230] for r in out if not re.match(r"^\|[\s:|-]+$", r))
                    print(y)
                    n += len(y)
            elif i < 4:
                print(x[:700])
                n += len(x[:700])
            else:
                for q in re.split(r"(?<=[.!?])\s+(?=[A-Z*\[(])", x):
                    if re.search(REREAD, q, re.I) and re.search(r"\d", q) and n < 4200:
                        print("-", q[:330])
                        n += min(len(q), 330)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "reread":
        reread(int(sys.argv[2]), int(sys.argv[3]))
    elif what == "left-out":
        second(sys.argv[2], dropped=True)
    else:
        {"first": first, "second": second, "last": last}[what](sys.argv[2])
