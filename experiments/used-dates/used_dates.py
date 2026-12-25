"""How many merged studies of this repository scored each date of the tagged sperm whales.

python3 -I used_dates.py selftest             made-up studies only, no repository
python3 -I used_dates.py count                needs the full git history up to COMMIT; writes dates.csv and uses.csv
python3 -I used_dates.py sample OUT           draws the studies for reading by hand, without the rule's answer
python3 -I used_dates.py agree                compares the hand readings with the rule
python3 -I used_dates.py errors               false alarms and power of the comparison on made-up answers
python3 -I used_dates.py compare              the comparison of the plan
"""
import csv, datetime as dt, json, os, random, re, subprocess, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COMMIT = "f474e480890b61eda0298780bfada2b39ff5fa79"
SEED = 20261225
# Tag codes that are written without a year on the Dominica pages.
SHORT = {"061": 2015, "078": 2015, "085": 2015, "090": 2015, "091": 2015, "097": 2015, "100": 2015, "103": 2016,
         "106": 2014, "114": 2014, "115": 2016, "119": 2014, "133": 2016, "134": 2016, "140": 2018, "143": 2018}
DOMINICA = {"S01", "S04", "S05", "S06", "S19A"}


def day(year, number):
    return (dt.date(year, 1, 1) + dt.timedelta(int(number) - 1)).isoformat()


FOURTEEN = {day(y, n) for n, y in SHORT.items() if y < 2017}
KNOWN = FOURTEEN | {"2018-05-20", "2018-05-23", "2023-07-08"}
MONTHS = "January February March April May June July August September October November December".split()
ISO = re.compile(r"(?<![\d.])(20[012]\d)[-/_]?(0[1-9]|1[0-2])[-/_]?(0[1-9]|[12]\d|3[01])(?!\d)")
TAG = re.compile(r"(?<![A-Za-z0-9])(?:sw|pm)(\d\d)_?(\d{3})(?![0-9])")
BARE = re.compile(r"(?<![A-Za-z0-9_./-])(" + "|".join(SHORT) + r")([a-d])(?![A-Za-z0-9])")
WORDS = re.compile(r"(?<!\d)((?:\d{1,2}(?:, | and | or |/|–|-| to ))*\d{1,2}) (" + "|".join(MONTHS) + r")(?: (20\d\d))?")
WORDS2 = re.compile(r"(" + "|".join(MONTHS) + r") (\d{1,2})(?!\d)(?:, (20\d\d))?")
OTHER = re.compile(r"\([^)]*\)|#\d+|T-\d+|[0-9a-f]{12,}")
NUMBER = re.compile(r"(?<![\w.])[+\-−]?\d*[.,/]?\d+")
LIST = re.compile(r"(?i)(manifest|inventory|inputs?\b|sources?\b|files?\b|spent|sha256)")
SOURCE = re.compile(r"\bS(?:01|04|05|06|19A|429C)\b")
KINDS = {"codas": r"\bcodas?\b|\bturns?\b|\brhythm|\breply|\brepl(?:y|ies)\b|\banswers?\b",
         "hunting": r"\bbuzz|\bhunt|\bsearch(?:ing)? click|\bregular click|\bforag|\becholocation",
         "movement": r"\bdepth|\bdiv(?:e|es|ing)\b|\bpitch\b|\bheading|\bcourse\b|\bsurfac|\bascen|\bdescen|\bstroke|\bspeed",
         "company": r"\bcompanion|\bpartner|\bother whale|\btwo whales|\bwhales at once|\bpaired?\b|\blistener|\brecipient|\bneighbour|\bboth tags"}
KINDS = {k: re.compile("(?i)" + v) for k, v in KINDS.items()}


def tag_days(text):
    out = {day(2000 + int(k[1]), k[2]) for k in TAG.finditer(text) if 1 <= int(k[2]) <= 366}
    return out | {day(SHORT[k[1]], k[1]) for k in BARE.finditer(text)}


def all_days(text, inventory):
    out = tag_days(text) | {"-".join(k.groups()) for k in ISO.finditer(text)}
    spoken = [(n, k[2], k[3]) for k in WORDS.finditer(text) for n in re.findall(r"\d+", k[1])]
    spoken += [(k[2], k[1], k[3]) for k in WORDS2.finditer(text)]
    for n, month, year in spoken:
        end = f"-{MONTHS.index(month) + 1:02d}-{int(n):02d}"
        if year:
            out.add(year + end)
        else:  # a day without a year is only read as one of the seventeen Dominica dates
            out |= {d for d in KNOWN if d.endswith(end)}
    return out & inventory


def sort_of(path):
    base = path.rsplit("/", 1)[-1].lower()
    end = base.rsplit(".", 1)[-1]
    if "/" not in path:
        return "record"
    if "sha256" in base or end == "md5":
        return "list"
    if end == "md":
        return "plan" if "plan" in base else "page"
    if end in ("py", "sh"):
        return "program"
    if end in ("csv", "tsv", "txt", "json", "jsonl"):
        return "list" if LIST.search(base) else "result"
    return "other"


def bare_numbers(line):
    for pattern in (ISO, TAG, BARE, WORDS, WORDS2, OTHER):
        line = pattern.sub(" ", line)
    return len(NUMBER.findall(line))


def read_study(files, inventory):
    """files: {path: [added lines]}. Returns the dates named, the dates used with the evidence, the sources."""
    named, tagged, sources, evidence = set(), set(), set(), defaultdict(set)
    hits = []
    for path, lines in files.items():
        sort = sort_of(path)
        for line in lines:
            if path.endswith(".md"):
                sources |= set(SOURCE.findall(line))
            days = all_days(line, inventory)
            if days and sort != "record":
                named |= days
                tagged |= tag_days(line)
                hits.append((sort, line, days))
    for sort, line, days in hits:
        n = bare_numbers(line)
        if sort == "page" and line.lstrip().startswith("|") and n >= 2:
            how = "row on the page"
        elif sort == "result" and n >= 1:
            how = "row of a result file"
        elif sort == "program":
            how = "program"
        else:
            continue
        for d in days:
            if d in tagged or (d in KNOWN and sources & DOMINICA):
                evidence[d].add(how)
    return named, dict(evidence), sources


def git(*args):
    return subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=off", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout


def merged():
    """Yields (number, branch owner, time, {path: added lines}, new paths) for each merged pull request."""
    p = subprocess.Popen(["git", "-C", ROOT, "-c", "core.quotepath=off", "log", "--first-parent", "--merges", "-m", "-p", "-M",
                          "--unified=0", "--no-color", "--format=%x01%cI|%s", COMMIT], stdout=subprocess.PIPE, text=True, errors="replace")
    head = path = None
    files, new, fresh = {}, [], False
    for line in p.stdout:
        line = line.rstrip("\n")
        if line.startswith("\x01"):
            if head:
                yield (*head, files, new)
            m = re.match(r"\x01([^|]+)\|Merge pull request #(\d+) from ([^/]+)/", line)
            head = (int(m[2]), m[3], m[1]) if m else None
            files, new, path, fresh = {}, [], None, False
        elif line.startswith("diff --git"):
            path, fresh = None, False
        elif line.startswith("new file"):
            fresh = True
        elif line.startswith("+++ ") and path is None:
            path = line[6:] if line.startswith("+++ b/") else ""
            if path:
                files[path] = []
                if fresh:
                    new.append(path)
        elif path and line.startswith("+"):
            files[path].append(line[1:20001])
    if head:
        yield (*head, files, new)
    if p.wait():
        raise SystemExit("git log failed")


def inventory():
    with open(os.path.join(HERE, "inventory.csv")) as f:
        return list(csv.DictReader(f))


def kinds_of(files):
    pages = [p for p in files if re.match(r"(theories|discoveries)/", p) and sort_of(p) == "page" and not p.endswith("README.md")]
    text = " ".join(" ".join(files[p])[:1500] for p in pages)
    return sorted(k for k, v in KINDS.items() if v.search(text)) if pages else []


def studies():
    """The parsed history, kept in studies.jsonl beside this program (not committed, 2 MB)."""
    path = os.path.join(HERE, "studies.jsonl")
    if not os.path.exists(path):
        days = {r["date"] for r in inventory()}
        with open(path, "w") as out:
            for number, owner, when, files, new in merged():
                named, used, sources = read_study(files, days)
                out.write(json.dumps(dict(pr=number, owner=owner, when=when, named=sorted(named), used={d: sorted(v) for d, v in used.items()},
                                          sources=sorted(sources), kinds=kinds_of(files), new=new, work=any(sort_of(p) in ("program", "result") for p in files))) + "\n")
    with open(path) as f:
        return [json.loads(x) for x in f]


def sea_of(study, date):
    if date != "2016-05-13":
        return None
    return "Dominica" if set(study["sources"]) & {"S01", "S06", "S19A"} else "Norway"


def count():
    rows, all_ = inventory(), studies()
    with open(os.path.join(HERE, "dates.csv"), "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("date sea tags studies_that_used_it only_named codas hunting movement company".split())
        out = []
        for r in rows:
            mine = [s for s in all_ if sea_of(s, r["date"]) in (None, r["sea"])]
            used = [s for s in mine if r["date"] in s["used"]]
            named = sum(r["date"] in s["named"] for s in mine) - len(used)
            c = Counter(k for s in used for k in s["kinds"])
            out.append([r["date"], r["sea"], len(r["tags"].split()) if r["tags"][:2] in ("sw", "pm") else 0, len(used), named, *(c[k] for k in KINDS)])
        w.writerows(sorted(out, key=lambda x: (-x[3], x[0])))
    with open(os.path.join(HERE, "uses.csv"), "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pull_request", "dates_used"])
        w.writerows([s["pr"], " ".join(sorted(s["used"]))] for s in sorted(all_, key=lambda s: s["pr"]) if s["used"])
    total = sum(bool(s["used"]) for s in all_)
    tag = [s for s in all_ if s["sources"] or s["named"]]
    print(f"merged studies {len(all_)}, that used a tag date {total}, that name one or cite a tag source {len(tag)}")
    print("cite a tag source, bring a program or result file, and no date found:", sum(bool(s["sources"]) and s["work"] and not s["used"] for s in all_))
    pairs = sum(len(s["used"]) for s in all_)
    top = sum(len(set(s["used"]) & FOURTEEN) for s in all_)
    print(f"uses (study and date) {pairs}, on the fourteen dates {top} ({top / pairs:.0%})")


def sample(out):
    """A: 50 pairs of a study and a named date among the fourteen dates, 50 among the others.
    B: 40 studies that cite a tag source, bring a program or a result file, and have no date by the rule."""
    all_ = sorted(studies(), key=lambda s: s["pr"])
    rng = random.Random(SEED)
    pairs = [(s["pr"], d) for s in all_ for d in s["named"]]
    drawn = rng.sample([p for p in pairs if p[1] in FOURTEEN], 50) + rng.sample([p for p in pairs if p[1] not in FOURTEEN], 50)
    rng.shuffle(drawn)
    hidden = rng.sample([s["pr"] for s in all_ if s["sources"] and s["work"] and not s["used"]], 40)
    with open(os.path.join(out, "sample.json"), "w") as f:
        json.dump(dict(A=drawn, B=hidden), f)
    print("drawn", len(drawn), len(hidden))


def agree():
    """readings_a.csv: pull_request,date,read (used, not, open),second (the later reading, where made), note."""
    used = {s["pr"]: s["used"] for s in studies()}
    with open(os.path.join(HERE, "readings_a.csv")) as f:
        rows = list(csv.DictReader(f))
    for name, part in (("fourteen dates", [r for r in rows if r["date"] in FOURTEEN]), ("other dates", [r for r in rows if r["date"] not in FOURTEEN]), ("all", rows)):
        t = Counter((r["read"], r["date"] in used[int(r["pull_request"])]) for r in part)
        good = t["used", True] + t["not", False]
        print(f"{name}: rule and reading agree on {good} of {len(part)}; read used, rule yes/no {t['used', True]}/{t['used', False]}; "
              f"read not used {t['not', True]}/{t['not', False]}; cannot be told {t['open', True] + t['open', False]}")
    twice = [r for r in rows if r["second"]]
    if twice:
        print(f"read twice: {sum(r['read'] == r['second'] for r in twice)} of {len(twice)} alike")
    with open(os.path.join(HERE, "readings_b.csv")) as f:
        t = Counter(r["read"] for r in csv.DictReader(f))
    print("studies without a date by the rule:", dict(t))


def pages():
    """One row per page that a merged pull request added and that still exists: owner, group, yes, order."""
    now = {}
    for p in git("ls-tree", "-r", "--name-only", COMMIT, "discoveries", "theories").split("\n"):
        if p.endswith(".md") and not p.endswith("README.md"):
            now.setdefault(p.rsplit("/", 1)[-1], []).append(p)
    out, seen = [], set()
    for s in sorted(studies(), key=lambda s: s["when"]):
        for p in s["new"]:
            base = p.rsplit("/", 1)[-1]
            if not re.match(r"(discoveries|theories)/.*\.md$", p) or base not in now:
                continue
            at = p if p in now[base] else now[base][0]
            if at in seen:
                continue
            seen.add(at)
            used = set(s["used"])
            if used:
                group = "A" if 2 * len(used & FOURTEEN) >= len(used) else "B"
            else:
                group = "U" if set(s["sources"]) & {"S01", "S06", "S19A"} else "B"
            out.append(dict(page=at, owner=s["owner"], group=group, yes=at.startswith("discoveries/"), pr=s["pr"]))
    return out


def ratio(rows):
    n = Counter(r["group"] for r in rows)
    y = Counter(r["group"] for r in rows if r["yes"])
    if not (n["A"] and n["B"] and y["B"]):
        return None
    return y["A"] / n["A"] / (y["B"] / n["B"])


def interval(rows, rng, draws=2000):
    by = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if r["group"] in "AB":
            i = 0 if r["group"] == "A" else 2
            by[r["owner"]][i] += 1
            by[r["owner"]][i + 1] += r["yes"]
    cells, got = list(by.values()), []
    for _ in range(draws):
        a = [sum(x) for x in zip(*rng.choices(cells, k=len(cells)))]
        if a[0] and a[2]:
            got.append((a[1] / a[0]) / (a[3] / a[2]) if a[3] else float("inf"))
    got.sort()
    return got[int(.01 * len(got))], got[int(.99 * len(got)) - 1]  # 98%: with 95% the verdict was wrong in 7 to 10% of worlds without a link


def within_owners(rows):
    """Mantel-Haenszel ratio of shares, each owner compared with himself only."""
    by = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if r["group"] in "AB":
            i = 0 if r["group"] == "A" else 2
            by[r["owner"]][i] += 1
            by[r["owner"]][i + 1] += r["yes"]
    up = sum(a1 * n2 / (n1 + n2) for n1, a1, n2, a2 in by.values())
    down = sum(a2 * n1 / (n1 + n2) for n1, a1, n2, a2 in by.values())
    return up / down if down else float("inf")


def verdict(low, high):
    if high < 1:
        return "rarer"
    if low > 1:
        return "commoner"
    return "alike within a factor of two" if low >= .5 and high <= 2 else "undecided"


def errors(tries=500):
    """Yes answers dealt to the real pages by chance. Each owner has his own rate; the group changes it by the factor planted."""
    rows, rng = pages(), random.Random(SEED)
    owners = sorted({r["owner"] for r in rows})
    print("pages by group", dict(Counter(r["group"] for r in rows)), "owners", len(owners), "yes in all", sum(r["yes"] for r in rows))
    mean = sum(r["yes"] for r in rows) / len(rows)
    for spread in (3, 20):
        for factor in (1, .5, .33, 2, 3):
            t = Counter()
            for _ in range(tries):
                rate = {o: rng.betavariate(mean * spread, (1 - mean) * spread) for o in owners}
                made = [dict(r, yes=rng.random() < min(1, rate[r["owner"]] * (factor if r["group"] == "A" else 1))) for r in rows]
                if ratio(made) is None:
                    t["undecided"] += 1
                else:
                    t[verdict(*interval(made, rng, 600))] += 1
            print(f"owners' rates as {spread} pages, planted {factor}:", {k: round(v / tries, 3) for k, v in t.most_common()}, flush=True)


def compare():
    rows, rng = pages(), random.Random(SEED)
    for name, change in (("PLANNED, unclear pages left out", None), ("unclear pages with the fourteen dates", "A"), ("unclear pages with the others", "B")):
        now = [dict(r, group=change if change and r["group"] == "U" else r["group"]) for r in rows]
        n, y = Counter(r["group"] for r in now), Counter(r["group"] for r in now if r["yes"])
        low, high = interval(now, rng, 4000)
        print(f"{name}: fourteen dates {y['A']} yes of {n['A']}, others {y['B']} of {n['B']}, unclear {y['U']} of {n['U']}; "
              f"ratio {ratio(now):.2f} ({low:.2f} to {high:.2f}): {verdict(low, high)}; each owner with himself {within_owners(now):.2f}")
    settled = [r for r in rows if not r["page"].startswith("theories/current/")]
    low, high = interval(settled, rng, 4000)
    print(f"without pages still open: ratio {ratio(settled):.2f} ({low:.2f} to {high:.2f})")


def selftest():
    days = {"2015-03-31", "2015-03-19", "2018-05-23", "2019-03-29", "2017-07-01", "2010-08-10", "2016-05-13"}
    def used(files):
        return set(read_study(files, days)[1])
    page = "theories/failed/x.md"
    cite = "Reuse [S01](y)"
    # planted uses
    assert used({page: [cite, "| 2015-03-31 | 12 | .41 |"]}) == {"2015-03-31"}
    assert used({page: ["| sw17_182a | 5 | 7 |"]}) == {"2017-07-01"}
    assert used({"experiments/x.py": ["DEV = ('078a', '090b')"], page: [cite]}) == {"2015-03-19", "2015-03-31"}
    assert used({"experiments/out.txt": ["pm10_222b 0.31"]}) == {"2010-08-10"}
    assert used({page: [cite, "| 31 March | 4/9 | .2 |"]}) == {"2015-03-31"}
    # planted artefacts: named, not scored
    assert used({page: [cite, "The 23 May 2018 sheets were left out."]}) == set()
    assert used({"experiments/x-plan.md": [cite, "| 2015-03-31 | 12 | 13 |"]}) == set()
    assert used({"experiments/files.csv": ["sw15_090a.wav,123"], page: [cite]}) == set()
    assert used({"experiments/x.sha256": ["12 sw15_090a"], page: [cite]}) == set()
    assert used({"SOURCES.md": [cite, "| 2015-03-31 | 12 | 13 |"]}) == set()
    assert used({"experiments/adeon/days.csv": ["hat20190329,40,3.5"]}) == set(), "a seabed recorder on the same calendar day"
    assert used({page: ["| 2010-08-10 | 40 | 3.5 |"]}) == set(), "no tag named, so perhaps another collection"
    # planted ratio
    rng = random.Random(1)
    def world(a, b):
        return [dict(owner=str(rng.randrange(60)), group=g, yes=rng.random() < p) for g, p in (("A", a), ("B", b)) for _ in range(900)]
    assert verdict(*interval(world(.02, .12), rng, 500)) == "rarer"
    assert verdict(*interval(world(.12, .02), rng, 500)) == "commoner"
    assert abs(within_owners(world(.1, .1)) - 1) < .5
    print("self-test passed")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "sample":
        sample(sys.argv[2])
    elif what in ("selftest", "count", "agree", "errors", "compare"):
        globals()[what]()
    else:
        raise SystemExit(__doc__)
