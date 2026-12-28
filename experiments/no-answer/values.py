"""Where does a program say yes or no? Every p value and every range of a difference that it printed or wrote, with a name that is the same in
another run of it.

  python3 -I experiments/no-answer/values.py FILE ...      what is found in stored outputs, to check the reading by eye

A line is known by its words: "turns: 12 of 30, p = 0.04" is "turns: # of #, p = #". Words that change with a verdict, such as pass and fail, count
as one. If two runs print such a line equally often, the lines go together in their order. A cell of a .csv or .tsv is known by its column and by the
words in its row, a value in a .json by its keys. twins() finds the line again if a verdict is told in other words.

  p       a number from 0 to 1 after p, p-value, p two-sided, upper tail and the like, or in a column or under a key of such a name
  range   two numbers in brackets, [a, b] or (a to b), or "a to b" in a line that names an interval, a bootstrap or 95, or the columns lo and hi
          and the like, or a list of two under a key like ci or interval. Ranges over what is left out (drop, omit, leave, without) do not count
"""
import csv
import io
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher

NUMBER = re.compile(r"(?<![\w.])[-+−]?(?:\d+(?:,\d{3})+(?:\.\d+)?|\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?(?![\w])")
GLUED = re.compile(r"(?<![\w.])(?:(x)\d+(?:\.\d+)?|\d+(?:\.\d+)?(s))(?![\w])")     # x1.25 and 14.53s: a number too, when two lines are compared by their words
VERDICT = re.compile(r"(?i)(?<![a-z])(?:(?:pass(?:e[sd])?|fail(?:s|ed|ure)?|inconclusive|undecided|unclear|(?:un)?supported|shown|held|true|false|yes|not?|none)(?![a-z])_?\s*)+")
SIDE = r"(?:upper|lower|one[- ]sided|two[- ]sided|exact|sign|rotation|shift|shuffled?|permutation|left|right)"
WORD = rf"(?:p|p[-_ ]?val(?:ue)?s?|p_[a-z_]+|[a-z_]+_p|{SIDE}[-_ ]tail|tail(?=\s*[=:]))"
LABEL = re.compile(rf"(?i)(?:^|[^a-z_])(?P<word>{WORD})(?![a-z_])[^a-z0-9<≤>]{{0,6}}(?:[a-z][a-z-]*[^a-z0-9<≤>]{{0,3}}){{0,3}}[^a-z0-9<≤>]{{0,4}}$")
LIMIT = re.compile(r"(?i)\b(?:at most|below|under|above|floor|limit|level|needs?|or less|threshold|alpha)\b")
COLUMN = re.compile(rf"(?i)^(?:{WORD}|.*\bp|p\b.{{0,20}}|perm(?:utation)?[ _]p.*|.*{SIDE}[-_ ]tail)$")
SET = re.compile(r"(?:^|[^A-Za-z])P(?![A-Za-z]|[-_ ]?val)")          # a capital P alone is a model, a set or a chance on these pages
ONE = r"([-+−]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*(?:%|pp|s|ms|m|°|points?)?"
BRACKET = re.compile(rf"[\[(]\s*{ONE}\s*(?:,|;|to|\.\.+|–|…|/|\s)\s*{ONE}\s*[\])]")
SPOKEN = re.compile(rf"(?<![\w.]){ONE}\s+to\s+{ONE}(?!\w)")
NAMED = re.compile(r"(?i)\b95|bootstrap|interval|percentile|\bci\b")
LEFT = re.compile(r"(?i)drop|omit|omission|leave|left out|leaving|without|jack|excl|\bloo\b")
PAIRS = (("lo", "hi"), ("low", "high"), ("lower", "upper"), ("2.5", "97.5"), ("025", "975"), ("q05", "q95"), ("min", "max"))
DATE = re.compile(r"\b(\d{4})-(\d\d)-(\d\d)\b")


def told(line):
    """The words of a line without its numbers and without the words that change with a verdict."""
    words = VERDICT.sub("? ", NUMBER.sub("#", GLUED.sub(r"\1#\2", line)))
    return re.sub(r"([\[(]) | ([\])])", r"\1\2", re.sub(r"\s+", " ", words)).strip()


def number(text):
    try:
        return float(text.replace(",", "").replace("−", "-"))
    except ValueError:
        return None


def span(a, b, words):
    """Two ends as numbers, if they can be a range of a difference."""
    x, y = number(a), number(b)
    return None if None in (x, y) or x >= y or "." not in a + b and "e" not in a + b or LEFT.search(words) else (x, y)


def labelled(before):
    """Do these words in front of a number call it a p?"""
    m = LABEL.search(before)
    while m and m["word"] == "P":
        m = LABEL.search(before, m.end("word"))
    return bool(m)


def cells(line):
    """Cells of a line of a table in plain text: parted by |, tabs or at least two blanks."""
    parts = re.split(r"\s*\|\s*|\t+|\s{2,}", line.strip().strip("|").strip())
    return parts if len(parts) > 2 else []


def of_text(text):
    out, seen, head = {}, Counter(), None
    lines = [DATE.sub(r"D\1_\2_\3", x[:5000]) for x in text.splitlines()]
    for n, line in enumerate(lines):
        if not line.strip():
            head = None
            continue
        words = told(line)
        seen[words] += 1
        near = "\n".join(x.strip()[:400] for x in lines[max(0, n - 1):n + 2])
        shown = lambda a, b: line.strip() if len(line) < 220 else "… " + line[max(0, a - 140):b + 40].strip()
        for m in [*BRACKET.finditer(line), *(SPOKEN.finditer(line) if NAMED.search(line) else ())]:
            r = span(m[1], m[2], line[max(0, m.start() - 60):m.start()])
            if r:
                out[words, seen[words], f"range {len(NUMBER.findall(line[:m.start(1)]))}"] = "range", r, shown(m.start(), m.end()), near, any(c in m[1][0] + m[2][0] for c in "+-−")
        parts = cells(line) if head or "p" in line or "P" in line or "tail" in line else []
        if not head and not re.search(r"(?i)p|tail", line):
            continue
        names = [k for k, c in enumerate(parts) if COLUMN.match(c) and not NUMBER.search(c) and not SET.search(c)]
        if names and sum(number(c) is not None for c in parts) == 0:
            head = len(parts), names
            continue
        spans, at = [], 0
        if head and len(parts) == head[0]:
            for c in parts:                                        # where each cell begins, to say which number stands in the column of p
                at = line.index(c, at) if c else at
                spans.append((at, max(at + len(c), at + 1)))
                at += len(c)
            spans = [spans[k] for k in head[1]]
        end = 0
        for k, m in enumerate(NUMBER.finditer(line)):
            before, end = line[max(end, m.start() - 60):m.start()], m.end()
            if len(before) == 60:
                before = "x" + before
            if any(a <= m.start() < b for a, b in spans) or re.search(r"(?i)p|tail", before) and labelled(before) and not LIMIT.search(before[-24:]):
                v = number(m[0])
                if v is not None and 0 <= v <= 1:
                    out[words, seen[words], f"p {k}"] = "p", v, shown(m.start(), m.end()), near, False
    return out, seen


def pairs(names):
    """The pairs of columns or keys that hold the two ends of a range."""
    out, low = [], {n.lower(): n for n in names}
    for name in low:
        for a, b in PAIRS:
            if re.search(rf"(?:^|[^a-z0-9]){re.escape(a)}(?:$|[^a-z0-9])", name) and (other := re.sub(rf"(^|[^a-z0-9]){re.escape(a)}($|[^a-z0-9])", rf"\g<1>{b}\g<2>", name)) in low:
                out.append((low[name], low[other]))
    return out


def of_table(text, tab):
    rows = [r for r in csv.reader(io.StringIO(text), delimiter=tab) if r]
    if len(rows) < 2 or any(number(c) is not None for c in rows[0]):
        return of_text(text)
    out, seen, head = {}, Counter(), rows[0]
    columns, ends = [k for k, c in enumerate(head) if COLUMN.match(c) and not SET.search(c)], [(head.index(a), head.index(b)) for a, b in pairs(head) if not LEFT.search(a)]
    for r in rows[1:] if columns or ends else ():
        words, near = " ".join(c for c in r if number(c) is None)[:300], ",".join(r)[:600]
        name = VERDICT.sub("? ", words)
        seen[name] += 1
        for k in columns:
            v = number(r[k]) if k < len(r) else None
            if v is not None and 0 <= v <= 1:
                out[name, seen[name], head[k]] = "p", v, f"{words[:80]} {head[k]}={r[k]}", near, False
        for a, b in ends:
            if max(a, b) < len(r) and (s := span(r[a], r[b], words)):
                out[name, seen[name], f"{head[a]} {head[b]}"] = "range", s, f"{words[:80]} {head[a]}={r[a]} {head[b]}={r[b]}", near, s[0] < 0
    return out, seen


def of_json(data):
    out, stack = {}, [((), data, "", "")]
    simple = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    while stack:
        path, x, name, near = stack.pop()
        shown = ".".join(map(str, path))
        if isinstance(x, dict):
            near = json.dumps({k: v for k, v in x.items() if not isinstance(v, (dict, list))})[:600]
            stack += [(path + (str(k),), v, str(k), near) for k, v in x.items()]
            for a, b in pairs(list(x)):
                if simple(x[a]) and simple(x[b]) and x[a] < x[b] and not LEFT.search(f"{shown} {a}"):
                    out[path + (a, b), 1, "range"] = "range", (float(x[a]), float(x[b])), f"{shown} {a}={x[a]} {b}={x[b]}", near, x[a] < 0
        elif isinstance(x, list):
            if len(x) == 2 and all(map(simple, x)) and x[0] < x[1] and re.search(r"(?i)\bci|ci\b|_ci|interval|range|95|boot|bounds?$", name) and not LEFT.search(shown):
                out[path, 1, "range"] = "range", (float(x[0]), float(x[1])), f"{shown}={x}", near, x[0] < 0
            stack += [(path + (k,), v, name, near) for k, v in enumerate(x)] if len(x) <= 5000 else []
        elif COLUMN.match(name) and not SET.search(name) and simple(x) and 0 <= x <= 1:
            out[path, 1, "p"] = "p", float(x), f"{shown}={x}", near, False
    return out, Counter(k[0] for k in out)


def of(files):
    """{(file, words, which, place): (kind, p or range, the line, the lines around it, printed with a sign?)} for {name: text}, and how often
    each kind of line stands there."""
    out, often = {}, Counter()
    for name, text in files.items():
        if text.startswith("sha256 ") or "\0" in text:              # too long to be kept, or a picture
            continue
        try:
            if name.endswith((".csv", ".tsv")):
                got = of_table(text, "\t" if name.endswith(".tsv") else ",")
            elif name.endswith(".json") or text.lstrip()[:1] in ("{", "["):
                got = of_json(json.loads(text))
            else:
                got = of_text(text)
        except (ValueError, csv.Error, RecursionError):
            got = of_text(text)
        out.update({(name, *k): v for k, v in got[0].items()})
        often.update({(name, k): n for k, n in got[1].items()})
    return out, often


def twins(often, other):
    """{line: line} for lines of the published output that another table does not print in the same words, because a verdict in them is another one.
    The twin stands in the same file, equally often, shares three quarters of the words, and no word with a number in it differs."""
    cut = lambda t: re.findall(r"[^\s\[\](){},;:=|/]+|[\[\](){},;:=|/]", t)
    lost, more = ([k for k in a if k not in b and isinstance(k[1], str)] for a, b in ((often, other), (other, often)))
    out, near = {}, []
    for name in {k[0] for k in lost}:
        old, new = ([(k, cut(k[1])) for k in x if k[0] == name] for x in (lost, more))
        if max(len(old), len(new)) > 100:                          # a list of cases, not of results
            continue
        for x, u in old:
            for y, v in new:
                m = SequenceMatcher(None, u, v, False)
                if often[x] == other[y] and m.real_quick_ratio() >= .75 and m.ratio() >= .75 and not any(
                        re.search(r"[\d#]", w) for op, i, j, k, l in m.get_opcodes() if op != "equal" for w in u[i:j] + v[k:l]):
                    near.append((-m.ratio(), str(x), str(y), x, y))
    for *_, x, y in sorted(near, key=lambda n: n[:3]):
        if x not in out and y not in out.values():
            out[x] = y
    return out


def yes(kind, value):
    return value <= .05 if kind == "p" else value[0] > 0 or value[1] < 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "--help":
        sys.exit(__doc__ if len(sys.argv) < 2 else print(__doc__))
    for f in sys.argv[1:]:
        for kind, value, line, *_ in of({f: open(f, encoding="utf-8", errors="replace").read()})[0].values():
            print("yes" if yes(kind, value) else "no ", kind, value, "|", line)
