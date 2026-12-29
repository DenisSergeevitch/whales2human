"""Every line that says something else with the posture put right, for all commands that the audit tested, not only the number that decides first.

  python3 lines.py run DATA OUT [--tables COPY] [ID ...]    runs the commands as published, with the posture put right in the way the audit
                                                            chose, and as published once more. One file for each command in OUT; those that
                                                            are there are left out, so a run that was broken off goes on
  python3 lines.py find OUT [OUT ...] [--all]               prints lines.csv: the lines that say something else and whose published value
                                                            stands on the page of the study. --all: the others too
  python3 lines.py check [OUT ...]                          sentences.csv, the lines that we read by hand: do the words stand on the page, and,
                                                            with OUT, does every number there come from a stored output?

Run it like run.py, from the top folder of a copy of the repository at bf37bffd4 to which experiments/nose-axis and experiments/posture-audit
have been added. DATA is the folder that run.py --lay makes, COPY the one of tables.py. The commands come from commands.csv, and for those that
the audit had run by hand from hand.csv. They need a few more names in DATA:

  S06_A, S06_NEW               S06 in two folders, 061a, 061c and 115a in the second
  clall_few.txt                the rows of S429C's clall.txt for the tags of 2014 to 2016, and clall_dominica_few.txt those of clall_dominica.txt
  S06_1381, inputs_21bcbbcf1.sha256    S06 without sw15_091 and the two files prh13, and experiments/inputs.sha256 of commit 21bcbbcf1
0454 and 0455 need experiments/inputs.sha256 of commit e058ae1f2 in the copy of the repository.

What counts as saying something else, if both runs as published agree:
  p       a p value on the other side of .05, .025 or .01
  range   an interval that begins or stops to hold zero
  sign    a signed number that turns round
  half    "k of n" or "k/n" on the other side of a half
  order   two numbers with the same count of decimals, two or more, that change places: in one line, or at the same spot of two lines at most
          three apart. Only if one line of the page shows both and neither is more than twice the other
Tables with more than 80 rows and lines that stand there more than 12 times are lists of cases and are left out. A line is known by its words.
Numbers do not count, blanks beside brackets neither, and a verdict in it (PASS, False, inconclusive) is one word whatever it says. Where a run
prints one line more than the other, two lines that do not belong together can be compared. So look at both outputs before you trust a line.
values.py is the same file as in experiments/no-answer (#3587). Needs what run.py needs.
"""
import csv
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import values as V                                                 # finds p values and ranges in an output

LONG, OFTEN = 80, 12


def commands():
    hand = {r["id"]: r["ran"] for r in csv.DictReader(open(HERE / "hand.csv", newline=""))}
    for r in csv.DictReader(open(HERE / "commands.csv", newline="")):
        r["ran"] = r["ran"] or hand.get(r["id"], "")
        if r["tested"] == "yes" and r["ran"]:
            for old in ("$HOME/whales2human-inputs/t358", "$HOME/whales2human-inputs", "DATA"):      # four commands name a folder of their own
                r["ran"] = re.sub(rf"(?<=\s){re.escape(old)}(?=[\s/]|$)", "$D", r["ran"])
            yield r


def run(data, out, copy, ids):
    import run as R
    here = Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    for r in commands():
        goal = out / f"{r['id']}.gz"
        if ids and r["id"] not in ids or goal.exists() or (r["list"] == "3") != (copy is not None):
            continue
        mode = "both" if r["posture"] == "pitch and heading" else "whole"
        raw, flat = R.run(r["ran"], "raw", data, here), False
        if raw[0] not in (0, "time") and not raw[3]:
            other = R.run(r["ran"], "raw", data, here, True)
            if other[3] or other[0] == 0:
                raw, flat = other, True
        got = {"raw": raw}
        if raw[0] == 0:
            got["new"] = R.run(r["ran"], mode, data, copy or here, flat)
            got["again"] = R.run(r["ran"], "raw", data, here, flat)
        with gzip.open(goal, "wt") as f:
            json.dump(dict(id=r["id"], program=r["program"], page=r["page"], ran=r["ran"], mode=mode, runs={k: dict(code=v[0], out=v[1], files=v[2]) for k, v in got.items()}), f)
        print(r["id"], r["program"], mode, {k: v[0] for k, v in got.items()}, flush=True)


def lines(files):
    """{(file, words, which): the line, its numbers as printed} of all outputs that are not lists of cases"""
    out = {}
    for name, text in files.items():
        if "\0" in text:
            continue
        if name.endswith(".json"):
            try:
                stack = [((), json.loads(text))]
            except ValueError:
                continue
            while stack:
                path, x = stack.pop()
                if isinstance(x, dict):
                    stack += [(path + (str(k),), v) for k, v in x.items()]
                elif isinstance(x, list) and len(x) <= LONG:
                    stack += [(path + (str(k),), v) for k, v in enumerate(x)]
                elif isinstance(x, (int, float)) and not isinstance(x, bool):
                    out[name, ".".join(path), 1] = f"{'.'.join(path)}={x}", [repr(x)]
            continue
        rows, seen = text.splitlines(), Counter()
        if name.endswith((".csv", ".tsv")) and len(rows) > LONG:
            continue
        for line in rows[:3000]:
            line = V.DATE.sub(r"D\1_\2_\3", line[:3000])
            words = V.told(line)
            seen[words] += 1
            out[name, words, seen[words]] = line.strip(), [m[0] for m in V.NUMBER.finditer(line)]
    return out


def under(a, *others):
    """a, and the others with the names that a gives to a line, where only the verdict in it is told in other words"""
    count = lambda x: Counter(k[:2] for k in x)
    yield a
    for b in others:
        back = {v: k for k, v in V.twins(count(a), count(b)).items()}
        yield {(*back.get(k[:2], k[:2]), *k[2:]): v for k, v in b.items()}


def of_page(page, sections):
    """the numbers of the page and of the sections that show the program: all of them, and those with a sign"""
    texts = ([Path(page).read_text(errors="replace")] if page and Path(page).exists() else []) + sections
    t = re.sub(r"\]\([^)]*\)", " ", "\n".join(texts)).replace("−", "-").replace("–", " ").replace("%", " ").replace("×", " ")
    found = [m.replace(",", "") for m in re.findall(r"(?<![\w.])[-+]?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)?(?:\.\d+)?(?![\w])", t) if re.search(r"\d", m)]
    return {abs(float(m)) for m in found}, {float(m) for m in found if m[0] in "+-"}


def rows_of(page, sections):
    """for each line of the page the numbers it shows, without a sign"""
    texts = ([Path(page).read_text(errors="replace")] if page and Path(page).exists() else []) + sections
    out = [{abs(float(m)) for m in re.findall(r"(?<![\w.])\d*\.\d+(?!\w)", line.replace("%", " "))} for t in texts for line in re.sub(r"\]\([^)]*\)", " ", t).split("\n" if "|" in t else "\n\n")]
    return [r for r in out if len(r) > 1]


def stands(x, have, p_value=False):
    """does the page show this value, in some rounding with two digits or more, as it is or in percent or thousandths?"""
    for f in (1, 100, 1000):
        for d in range(7):
            r = round(abs(x) * f, d)
            n = len(re.sub(r"\D", "", f"{r:.{d}f}").lstrip("0"))
            if r in have[0] and (n >= 3 or p_value and (n >= 2 or d >= 2 and r)) or n >= (1 if d >= 2 else 2) and r and (r if x > 0 else -r) in have[1]:
                return True
    return False


def places(raw, new, again, rows):
    """like other(), for two numbers that change places"""
    near = lambda x, have: any(round(abs(x) * f, d) in have for f in (1, 100) for d in range(2, 7) if round(abs(x) * f, d) >= 10 ** (1 - d))
    a, b, c = under(*(lines(f) for f in (raw, new, again)))
    often = Counter(k[:2] for k in a)
    a = [(k, line, x) for k, (line, x) in a.items() if often[k[:2]] <= OFTEN and len(x) <= 14 and k in b and k in c and c[k][1] == x and len(b[k][1]) == len(x)]
    for i, (k, line, x) in enumerate(a):
        y = b[k][1]
        pairs = [(x[s], x[t], y[s], y[t], k[1]) for s in range(len(x)) for t in range(s)]
        for l, _, x2 in a[i + 1:i + 4]:
            if l[0] == k[0] and len(x2) == len(x):
                pairs += [(p, q, u, v, f"{k[1]} / {l[1]}") for p, q, u, v in zip(x, x2, y, b[l][1])]
        for p, q, u, v, words in pairs:
            d = [len(z.split(".")[1]) if re.fullmatch(r"[-+−]?\d*\.\d+", z) else 0 for z in (p, q, u, v)]
            m = [V.number(z) for z in (p, q, u, v)]
            if min(d) >= 2 and len(set(d)) == 1 and (m[0] < m[1]) != (m[2] < m[3]) and min(m[0] * m[1], m[2] * m[3]) > 0 and \
                    m[0] != m[1] and max(abs(m[0] / m[1]), abs(m[1] / m[0])) <= 2 and any(near(m[0], r) and near(m[1], r) for r in rows):
                yield "order", True, f"{p} and {q}", f"{u} and {v}", words


def other(raw, new, again, have):
    """(kind, on the page, published, repaired, words of the line) for each line that says something else"""
    a, b, c = under(*(V.of(f)[0] for f in (raw, new, again)))
    for k, (kind, v, line, *_, sign) in a.items():
        if k not in b or k not in c or c[k][1] != v:
            continue
        u, words = b[k][1], V.told(line)
        if kind == "p" and any((v <= x) != (u <= x) for x in (.05, .025, .01)):
            yield kind, stands(v, have, True), str(v), str(u), words
        if kind == "range" and (V.yes(kind, v), v[0] > 0) != (V.yes(kind, u), u[0] > 0) and (sign or b[k][4] or v[0] < 0 or u[0] < 0):
            yield kind, stands(v[0], have) or stands(v[1], have), f"{v[0]} to {v[1]}", f"{u[0]} to {u[1]}", words
    a, b, c = under(*(lines(f) for f in (raw, new, again)))
    often = Counter(k[:2] for k in a)
    for k, (line, x) in a.items():
        if often[k[:2]] > OFTEN or len(x) > 14 or k not in b or k not in c or c[k][1] != x or len(b[k][1]) != len(x):
            continue
        for p, q in zip(x, b[k][1]):
            m, n = V.number(p), V.number(q)
            if None not in (m, n) and m != n and (m > 0) != (n > 0) and (m < 0 or n < 0 or p[0] in "+-−" or q[0] in "+-−"):
                yield "sign", stands(m, have) if m else 0 in have[0], p, q, k[1]
        for (s, t), (s2, t2) in zip(*(re.findall(r"(\d+)\s*(?:of|/)\s*(\d+)", y) for y in (line, b[k][0]))):
            if int(t) >= 3 and int(t2) and (int(s) / int(t) > .5) != (int(s2) / int(t2) > .5):
                yield "half", int(s) in have[0] and int(t) in have[0], f"{s} of {t}", f"{s2} of {t2}", k[1]


def find(folders, every):
    show, total = defaultdict(list), Counter()
    for f in Path().rglob("*.md"):
        if f.name not in ("LOG.md", "SOURCES.md", "DISCOVERY_REVIEWS.md"):
            for s in re.split(r"(?m)^(?=#{1,4} )", f.read_text(errors="replace")):
                for p in set(re.findall(r"experiments/[\w./-]+\.py", s)):
                    show[p].append(s)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["id", "page", "kind", *(["on_page"] if every else []), "published", "repaired", "line"])
    for g in sorted((g for f in folders for g in Path(f).glob("*.gz")), key=lambda g: g.name):
        d = json.load(gzip.open(g, "rt"))
        r = {k: {"": v["out"], **v["files"]} for k, v in d["runs"].items() if v["code"] == 0}
        total["commands"] += 1
        if len(r) < 3:
            total["without a second run"] += 1
            continue
        three = r["raw"], r["new"], r["again"]
        got = list(dict.fromkeys([*other(*three, of_page(d["page"], show[d["program"]])), *places(*three, rows_of(d["page"], show[d["program"]]))]))
        total["with another output"] += r["raw"] != r["new"]
        total["with such a line"] += bool(got)
        total["with such a line on the page"] += any(x[1] for x in got)
        for kind, on, a, b, words in got:
            total[f"{kind}{' on the page' if on else ' elsewhere'}"] += 1
            if on or every:
                w.writerow([d["id"], d["page"], kind, *([on] if every else []), a, b, words[:160]])
    print(", ".join(f"{k}: {v}" for k, v in total.items()), file=sys.stderr)


def check(folders):
    faults, rows = 0, list(csv.DictReader(open(HERE / "sentences.csv", newline="")))
    short = lambda t: " ".join(t.split())
    for r in rows:
        if short(r["words"]) not in short(Path(r["page"]).read_text()):
            faults += 1
            print("not on the page:", r["id"], r["page"], "|", r["words"])
        kept = [g for f in folders for g in Path(f).glob(f"{r['id']}.gz")]
        if not kept:
            if folders:
                faults += 1
                print("no stored output:", r["id"])
            continue
        runs = json.load(gzip.open(kept[0], "rt"))["runs"]
        for side, column in (("raw", "published"), ("new", "repaired")):
            have = [abs(float(x)) for t in (runs[side]["out"], *runs[side]["files"].values()) for x in re.findall(r"(?<![\w.])(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", t)]
            for x in re.findall(r"(?<![\w.])[-+]?(\d*\.\d+)(?!\w)", re.sub(r"\S+%? asked", " ", r[column])):
                d = len(x.split(".")[1])
                if not any(abs(y * f - float(x)) <= .5001 * 10 ** -d for y in have for f in (1, 100)):
                    faults += 1
                    print("no such number:", r["id"], column, x)
    print(f"{len(rows)} rows, {faults} faults:", ", ".join(f"{n} {k}" for k, n in Counter(r["kind"] for r in rows).items()))
    return faults


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("--help", "-h"):
        sys.exit(print(__doc__) if a else __doc__)
    if a[0] == "run":
        copy = Path(a.pop(a.index("--tables") + 1)).resolve() if "--tables" in a else None
        a = [x for x in a if x != "--tables"]
        run(Path(a[1]).resolve(), Path(a[2]).resolve(), copy, a[3:])
    elif a[0] == "find":
        find([x for x in a[1:] if x != "--all"], "--all" in a)
    elif a[0] == "check":
        sys.exit(bool(check(a[1:])))
    else:
        sys.exit(__doc__)
