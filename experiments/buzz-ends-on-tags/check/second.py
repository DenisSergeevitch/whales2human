#!/usr/bin/env python3
"""The second program for plan.md: do 17 whales with a tag slow down less steadily at the end of a hunting buzz
than whales do at the end of a long call?

Three agents, all Claude, wrote it one after the other from the words of the plan alone. None saw ends.py, more of its
outputs than the plan quotes, or how one of the 17 whales ends a buzz. Needs Python 3.12, NumPy and cover.py of T-2716.
Where the words leave a choice that can change a number, a comment begins with "Choice".

python3 -I second.py count TABLE
    How many buzzes each of the 17 whales has, beside the numbers of the plan. Nothing else.
python3 -I second.py try TABLE CALLS
    The whole reading, but on the whales off Norway of 2005 to 2017, whose ends were read before.
    It skips the lines of all other tags. So it can show no end of a new whale, whatever the table holds.
python3 -I second.py read TABLE CALLS --i-have-published-the-plan
    The whole reading on the 17 whales. Without the last word it refuses before it opens a file.

TABLE is clall.txt of S429C. CALLS is a folder with sperm-whale-dialogues.csv, pacific_coda_data.csv and
41598_2025_27438_MOESM1_ESM.xlsx."""
import csv, functools, hashlib, importlib.util, itertools, math, pathlib, re, statistics, sys, zipfile
import xml.etree.ElementTree as ET
from array import array
from collections import defaultdict, namedtuple
import numpy as np

sys.dont_write_bytecode = True                         # so that loading cover.py leaves no folder behind


# ---------------------------------------------------------------- What the plan names

WORD = "--i-have-published-the-plan"
DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"                       # SHA-256 of clall.txt
NEW = {                                                # sea: its whales, and their buzzes as the plan counts them
    "Norway, 2019": ("sw19_241a sw19_248b sw19_250a sw19_253b+c sw19_254a sw19_255b sw19_255c sw19_259a", 2145),
    "Mediterranean, 2003": ("sw03_247a sw03_249a sw03_249c sw03_253c", 225),
    "Azores, 2021": ("sw21_196a sw21_209a sw21_211a sw21_215a", 359),
    "New Zealand, 2013": ("pm13_061a", 37)}
GOING_ON = 1755                                        # more buzzes of these whales, after which they click on within a second
OLD = {                                                # all tags in the table of the whales read before
    "Norway, 2005 to 2017": ("""sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_153a sw09_160a
        sw10_147a sw10_149a sw10_150a sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_180a
        sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a""", None)}
LONG_GAP = .2785                                       # s. A series ends at the first gap as long as this
SLOWEST = .060                                         # s. The slowest pace of a buzz, and of a call that is measured like a buzz
SEED = 20261226                                        # for the draws. Choice: another seed moves the end of a range by up to half a point


def tags_of(whale):
    """sw19_253b+c is one whale with two tags, sw19_253b and sw19_253c"""
    return [whale[:8] + letter for letter in whale[8:].split("+")]


# ---------------------------------------------------------------- Buzzes. This part never looks at an end

def click_lists(path, seas):
    """tag: its click times in order, and the depth at each click. A time that stands twice counts once"""
    raw = {tag: (array("d"), array("d")) for names, _ in seas.values() for whale in names.split() for tag in tags_of(whale)}
    number = lambda word: math.nan if word == "NA" else float(word)
    with open(path) as f:
        if f.readline().split() != ['"sss"', '"tag"', '"z"']:
            raise SystemExit(f"{path} is not a click table like that of S429C")
        for line in f:
            _, seconds, tag, metres = line.split()     # the first word is the number of the line
            tag = tag.strip('"')
            if tag in raw:
                raw[tag][0].append(number(seconds))
                raw[tag][1].append(number(metres))
    lists = {}
    for tag, (t, depth) in raw.items():
        t, depth = np.array(t), np.array(depth)
        known = ~np.isnan(t)
        t, once = np.unique(t[known], return_index=True)
        lists[tag] = t, depth[known][once]
    return lists


def pace(gaps):
    """The median gap in the middle third of a series"""
    n = len(gaps)
    return round(statistics.median(gaps[n // 3:2 * n // 3]), 9)


Buzz = namedtuple("Buzz", "first last pace pause")     # number of the first and of the last click, pace, gap after the last click


def buzzes(t, depth):
    """The buzzes of one list, also those after which the whale clicks on within a second.
    Of the last third of a buzz this uses only that no gap in it is long, how many clicks it has, their depth, and the pause after them"""
    gap, first = np.round(np.diff(t), 9), 0            # gap number i follows click number i
    for last in np.flatnonzero(gap >= LONG_GAP).tolist():                 # the last series of a list has no such gap, so it is left out
        if last - first + 1 >= 60:
            speed = pace(gap[first:last].tolist())
            known = depth[first:last + 1]
            known = known[~np.isnan(known)]
            if speed <= SLOWEST and len(known) and np.median(known) >= 100:
                yield Buzz(first, last, speed, gap[last])
        first = last + 1


def count(path):
    """To compare with the plan before it is public. Prints numbers of buzzes and calls nothing from the parts below"""
    print("How many buzzes the 17 whales have. Nothing else")
    is_it_the_table(path)
    lists, silent, going_on = click_lists(path, NEW), {}, 0
    for sea, (names, _) in NEW.items():
        silent[sea] = {}
        for whale in names.split():
            pauses = [b.pause for tag in tags_of(whale) for b in buzzes(*lists[tag])]
            silent[sea][whale] = sum(p >= 1 for p in pauses)
            going_on += sum(p < 1 for p in pauses)
    beside_the_plan({sea: sum(whales.values()) for sea, whales in silent.items()}, going_on)
    for whales in silent.values():
        print("  " + ", ".join(f"{whale} {n}" for whale, n in whales.items()))


def is_it_the_table(path):
    with open(path, "rb") as f:
        same = hashlib.file_digest(f, "sha256").hexdigest() == DIGEST
    print(f"  The table is {'the one' if same else 'NOT THE ONE'} that the plan names by its SHA-256")


def beside_the_plan(seas, going_on):
    """seas: the number of buzzes for each sea. going_on: how many more there are after which the whale clicks on within a second"""
    lines = [(sea, seas[sea], planned) for sea, (_, planned) in NEW.items()]
    lines += [("Together", sum(seas.values()), sum(planned for _, planned in NEW.values())),
              ("Left out, because the whale clicks on within a second", going_on, GOING_ON)]
    for what, n, planned in lines:
        print(f"  {what}: {n:,} buzzes, " + ("as in the plan" if n == planned else f"NOT AS IN THE PLAN, which has {planned:,}"))


# ---------------------------------------------------------------- Ends. g holds the gaps of a series

def rises(gaps):
    """Is every gap longer than the one before it, after rounding to a billionth of a second?"""
    r = [round(x, 9) for x in gaps]
    return all(a < b for a, b in zip(r, r[1:]))


def steady(g):
    """Four steps up, read from the last five gaps"""
    return rises(g[-5:])


def repairs(g):
    """The gaps after one repair, for every repair that the Settings allow"""
    n = len(g)
    for i in range(n - 7, n - 1):                      # a lost click: gap i is cut in two
        a, b = g[i - 1], g[i + 1]
        if 1.6 <= g[i] / math.sqrt(a * b) <= 2.6:
            q = (b / a) ** (1 / 3)
            yield g[:i] + [g[i] / (1 + q), g[i] * q / (1 + q)] + g[i + 1:]
    for i in range(n - 7, n - 2):                      # an extra click: gaps i and i + 1 are joined
        both = g[i] + g[i + 1]
        if .8 <= both / math.sqrt(g[i - 1] * g[i + 2]) <= 1.25:
            yield g[:i] + [both] + g[i + 2:]
    f, before, x, y = g[-4:]                           # an extra click between the last two gaps
    if .8 <= (x + y) / (before ** 2 / f) <= 1.25:
        yield g[:-2] + [x + y]


def forgiven(g):
    return steady(g) or any(steady(repaired) for repaired in repairs(g))


def traits(g):
    """What we note of a finished end. First yes or no: steady, steady with one mistake forgiven, the last two steps up, the two steps
    before them up, a step back of more than 16 ms among the last four steps. Then how many of the second to fifth last gaps are 1.5 to
    1.8, 1.8 to 2.2, 2.2 to 2.5 and more than 2.5 times as long as the geometric mean of their two neighbours. Last, how many of the four
    pairs of gaps, from the second and third last to the fifth and sixth last, are together shorter than that mean of their neighbours"""
    deep = any(round(a - b, 9) > .016 for a, b in zip(g[-5:], g[-4:]))
    times = [g[-k] / math.sqrt(g[-k - 1] * g[-k + 1]) for k in (2, 3, 4, 5)]
    split = [g[-k - 1] + g[-k] < math.sqrt(g[-k - 2] * g[-k + 1]) for k in (2, 3, 4, 5)]
    return [steady(g), forgiven(g), rises(g[-3:]), rises(g[-5:-2]), deep,
            sum(1.5 <= x < 1.8 for x in times), sum(1.8 <= x <= 2.2 for x in times), sum(2.2 < x <= 2.5 for x in times),
            sum(x > 2.5 for x in times), sum(split)]


# A voter is a whale in a sea, or a date in a table of calls. series: how many buzzes or long calls. ends: the traits of the finished ones
Voter = namedtuple("Voter", "name place series ends")


def voter(name, place, series):
    """series: gaps and pace of each. Finished means that the last gap is at least 2.5 times the pace"""
    return Voter(name, place, len(series), [traits(g) for g, p in series if round(g[-1] - 2.5 * p, 9) >= 0])


def whales(path, seas):
    """Every whale twice: with its buzzes by the rules of the plan, and with those after which it clicks on within a second"""
    lists, quiet, going_on = click_lists(path, seas), [], []
    for sea, (names, _) in seas.items():
        for name in names.split():
            with_pause, without = [], []
            for tag in tags_of(name):
                t, depth = lists[tag]
                gap = np.round(np.diff(t), 9)
                for b in buzzes(t, depth):
                    (with_pause if b.pause >= 1 else without).append((gap[b.first:b.last].tolist(), b.pace))
            quiet.append(voter(name, sea, with_pause))
            going_on.append(voter(name, sea, without))
    return quiet, going_on


# ---------------------------------------------------------------- Calls. Each table gives the date and the gaps of its rows

def s01(path):
    """Dominica. In a name like sw061b001_124 the day is 061 and the tag sw061b. Of a call that stands on two tags the first row stays"""
    def same_call(x, y):
        return (x[0] == y[0] and x[1] != y[1] and len(x[2]) == len(y[2])
                and all(round(abs(a - b), 9) <= .020 for a, b in zip(x[2], y[2])))
    kept = []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            row = r["REC"][2:5], r["REC"][:6], [float(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
            if len(row[2]) >= 15 and not any(same_call(row, k) for k in kept):
                kept.append(row)
    return [(day, gaps) for day, _, gaps in kept]


def s02(path):
    """The Pacific"""
    with open(path, encoding="utf-8-sig") as f:
        return [(r["date"], [float(r[f"ICI{j}"]) for j in range(1, int(r["nclicks"]))]) for r in csv.DictReader(f)]


def s05(path):
    """Dominica, 8 July 2023. Only calls that share no moment with another row of the same recording.
    Choice: three calls have 40 to 48 gaps, but the table has names for 39 only, ICI1 to ICI39. The rest stands in the columns behind
    them, called Var44 to Var52 after their place in the table. We read these too, because a call ends with its last click. Without
    them there would be 84 long calls instead of 83. Both ways 72 of them are finished and 62 of these steady"""
    ns, book = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}", zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in s.iter(ns + "t"))
             for s in ET.fromstring(book.read("xl/sharedStrings.xml")).iter(ns + "si")]
    sheet = []
    for line in ET.fromstring(book.read("xl/worksheets/sheet1.xml")).iter(ns + "row"):
        cells = {re.match("[A-Z]+", c.get("r"))[0]: (c.find(ns + "v"), c.get("t")) for c in line.iter(ns + "c")}
        sheet.append({k: words[int(v.text)] if kind == "s" else v.text for k, (v, kind) in cells.items() if v is not None})
    column = {name: k for k, name in sheet[1].items()}                    # the first line is a title, the second names the columns
    names, rows = [f"ICI{j}" for j in range(1, 40)] + [f"Var{j}" for j in range(44, 53)], []
    for r in sheet[2:]:
        gaps, start = [float(r[column[name]]) for name in names], float(r[column["TfS"]])
        gaps = [g for g in gaps if g > 0]              # the table fills up short calls with 0, and with NaN behind ICI39
        rows.append((r[column["Recording"]], start, start + sum(gaps), gaps))
    def alone(tape, start, end):
        return sum(t == tape and a <= end and b >= start for t, a, b, _ in rows) == 1         # only itself
    return [("2023-07-08", gaps) for tape, start, end, gaps in rows if len(gaps) >= 15 and alone(tape, start, end)]


def dates(folder):
    """The dates of all three tables with their long calls, measured like the buzzes: cut at the first long gap, then 16 clicks or more,
    and a pace of 60 ms or faster. The rest of a cut call is dropped. We do not ask how deep the whale was, or if it was silent after"""
    folder, voters = pathlib.Path(folder), []
    for source, rows in (("S01", s01(folder / "sperm-whale-dialogues.csv")),
                         ("S02", s02(folder / "pacific_coda_data.csv")),
                         ("S05", s05(folder / "41598_2025_27438_MOESM1_ESM.xlsx"))):
        calls = defaultdict(list)
        for date, gaps in rows:
            gaps = [g for g in (round(x, 9) for x in gaps) if g > 0]      # no gap: a time that stands twice
            gaps = list(itertools.takewhile(lambda g: g < LONG_GAP, gaps))
            if len(gaps) >= 15 and pace(gaps) <= SLOWEST:
                calls[date].append((gaps, pace(gaps)))
        voters += [voter(date, source, series) for date, series in sorted(calls.items())]
    return voters


# ---------------------------------------------------------------- Shares, ranges and differences

Range = namedtuple("Range", "mean low high")
FIGURES = "steady", "forgiven", "last two", "two before", "two before less last two", "double", "long", "split", "deep"


def shares(v):
    """The traits of a voter as shares of its finished ends. The last five traits were looked for at four places of each end"""
    return np.mean(v.ends, 0) / [1, 1, 1, 1, 1, 4, 4, 4, 4, 4]


def figures(mean):
    """FIGURES of a group, from the mean shares of its voters. Also for many drawn groups at once, one in each row.
    "double" is the share of double gaps less the share that a smooth curve gives, worked out from the gaps a little shorter and a little
    longer. The averages come first and then the smooth curve, for every drawn group too"""
    plain, mended, last, before, deep, under, double, over, long, split = np.moveaxis(mean, -1, 0)
    smooth = np.sqrt(under / math.log(1.8 / 1.5) * over / math.log(2.5 / 2.2)) * math.log(2.2 / 1.8)
    return np.stack([plain, mended, last, before, before - last, double - smooth, long, split, deep], -1)


@functools.cache
def factor(n):
    """How far T-2716 widens the range of n whales or dates of the same weight"""
    here = pathlib.Path(__file__).resolve().parent
    places = here / "cover.py", here.parents[1] / "day-intervals" / "cover.py"                # beside this file, or where T-2716 has it
    path = next((p for p in places if p.exists()), None)
    if path is None:
        raise SystemExit("cover.py of T-2716 is missing. It belongs beside this file")
    spec = importlib.util.spec_from_file_location("cover", path)
    cover = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cover)
    return float(cover.factor(np.ones(n)))


def group(votes):
    """FIGURES of a group with their 95% ranges. votes: shares, one row for each vote. A single vote has no range"""
    votes, n = np.array(votes), len(votes)
    mean = figures(votes.mean(0))
    if n == 1:
        return {name: Range(m, math.nan, math.nan) for name, m in zip(FIGURES, mean)}
    drawn = figures(votes[np.random.default_rng(SEED).integers(0, n, (20_000, n))].mean(1))
    low, high = np.percentile(drawn, [2.5, 97.5], axis=0)
    return {name: Range(m, m - factor(n) * (m - a), m + factor(n) * (b - m)) for name, m, a, b in zip(FIGURES, mean, low, high)}


def less(x, y):
    """x less y. The two ranges join like independent errors"""
    d = x.mean - y.mean
    return Range(d, d - math.hypot(x.mean - x.low, y.high - y.mean), d + math.hypot(x.high - x.mean, y.mean - y.low))


# ---------------------------------------------------------------- The answers

# What can be wrong in a list, what it leaves behind near the end, and the side of the line where the whole range must lie to exclude it
Mistake = namedtuple("Mistake", "name trace figure side line")
MISTAKES = (Mistake("One click lost now and then", "Double gaps", "double", "below", .02),
            Mistake("Several clicks in a row lost", "Long gaps", "long", "below", .04),
            Mistake("Extra clicks", "Split gaps", "split", "below", .06),
            Mistake("Clicks marked at a wrong pulse", "Deep steps back", "deep", "above", .15))
PROBABLY = "Less steady, probably the whales"


def excluded(mistake, buzz):
    """Does the whole range lie on the right side of the line? A single vote has no range, so it excludes nothing"""
    r = buzz[mistake.figure]
    return r.high < mistake.line if mistake.side == "below" else r.low > mistake.line


def first_answer(calls, buzz, n):
    """calls and buzz: their FIGURES. n: how many whales have a vote"""
    if n < 5:
        return "Open, because fewer than five whales have a vote"
    behind = less(calls["steady"], buzz["forgiven"])
    if behind.low > 0:
        left = [m.name.lower() for m in MISTAKES if not excluded(m, buzz)]
        return "Less steady, but not excluded: " + ", ".join(left) if left else PROBABLY
    return "Not less steady" if behind.mean <= 0 else "Open"


def second_answer(first, calls, buzz):
    """Where do the buzzes fall behind? "The same here" as on the sea floor is mostly in the two steps before the last two"""
    if first != PROBABLY:
        return 'No answer, because the first one is not "probably the whales"'
    extra = less(calls["two before less last two"], buzz["two before less last two"])
    return "The same here" if extra.low > 0 else "The other way round" if extra.high < 0 else "We cannot say"


# ---------------------------------------------------------------- Everything the plan promises

def percent(r):
    a, b, c = (round(100 * x, 1) + 0. for x in r)      # + 0. makes 0.0 of -0.0
    return f"{a:.1f}%" + ("" if math.isnan(b) else f" ({b:.1f}% to {c:.1f}%)")


def points(r):
    a, b, c = (round(100 * x, 1) + 0. for x in r)
    return f"{a:+.1f} points" + ("" if math.isnan(b) else f" ({b:+.1f} to {c:+.1f})")


def table(voters, series, has_vote):
    """Counts, and three shares made from them. Everything below can be worked out again from the counts"""
    def line(name, cells, remark=""):
        widths = 7, 10, 7, 8, 5, 10, 5, 10, 12, 6, 10, 10, 10, 11, 7
        print(f"  {name:12s}" + "".join(f"{cell!s:>{width}}" for cell, width in zip(cells, widths)) + remark)
    def share(part, whole, form=".0%"):
        return format(part / whole, form) if whole else ""
    line("", (series, "finished", "", "steady", "", "forgiven", "", "last two", "two before", "deep",
              "x1.5-1.8", "x1.8-2.2", "x2.2-2.5", "over x2.5", "split"))
    for v in voters:
        n, k = len(v.ends), np.sum(v.ends, 0) if v.ends else [0] * 10
        line(v.name, (v.series, n, share(n, v.series, ".1%"), k[0], share(k[0], n), k[1], share(k[1], n), *k[2:]),
             "" if has_vote(v) else "   no vote")


def show(name, voters, calls=None, votes=None):
    """One group. calls: the FIGURES of the calls, for the difference. votes: if not every voter has one of its own"""
    if not voters:
        print(f"  {name}: none")
        return None
    votes = votes or [shares(v) for v in voters]
    g = group(votes)
    print(f"  {name}: {len(votes)} vote{'s'[:len(votes) != 1]}, {sum(len(v.ends) for v in voters):,} finished ends")
    print(f"      steady {percent(g['steady'])}, one mistake forgiven {percent(g['forgiven'])}", end="")
    print(f", steady calls less forgiven buzzes {points(less(calls['steady'], g['forgiven']))}" if calls else "")
    print(f"      last two steps up {percent(g['last two'])}, the two before them up {percent(g['two before'])}")
    print(f"      double gaps {points(g['double'])}, long gaps {percent(g['long'])}, split gaps {percent(g['split'])}, "
          f"deep steps back {percent(g['deep'])}")
    return g


def counts(date):
    """A date counts with three or more finished calls"""
    return len(date.ends) >= 3


def has_vote(whale):
    """A whale has a vote with a finished end in at least 60% of its buzzes"""
    return 10 * len(whale.ends) >= 6 * whale.series


def the_calls(voters):
    print("\nTHE CALLS")
    table(voters, "long", counts)
    for name in ("S01", "S02", "S05"):
        ends = [v.ends for v in voters if v.place == name and counts(v)]
        print(f"  {name}: long calls {sum(v.series for v in voters if v.place == name)}, dates that count {len(ends)}, "
              f"finished calls on them {sum(map(len, ends))}, steady {np.mean(sum(ends, []), 0)[0]:.1%}")
    return show("Together, each date one vote", [v for v in voters if counts(v)])


def the_whales(quiet, enough, voting, calls):
    print("\nTHE WHALES")
    table(enough, "buzzes", has_vote)
    print("  Left out, fewer than 20 buzzes: " + (", ".join(f"{v.name} {v.series}" for v in quiet if v not in enough) or "none"))
    return show("All whales with a vote", voting, calls)


def the_answers(calls, buzz, n):
    first = first_answer(calls, buzz, n)
    print(f"\nTHE ANSWER: {first}")
    if n == 0:
        print("  No whale has a vote, so there is nothing to compare. No mistake is excluded, and the second question has no answer")
        return
    print(f"  Steady calls {percent(calls['steady'])}, buzzes with one mistake forgiven {percent(buzz['forgiven'])}")
    print(f"  Difference {points(less(calls['steady'], buzz['forgiven']))}. Less steady if the whole range lies above 0")
    print("\nTHE FOUR MISTAKES OF A LIST")
    for m in MISTAKES:
        form, unit = (points, " points") if m.figure == "double" else (percent, "%")
        print(f"  {m.name}: {'excluded' if excluded(m, buzz) else 'NOT EXCLUDED'}. "
              f"{m.trace} {form(buzz[m.figure])}, the whole range must lie {m.side} {100 * m.line:.0f}{unit}")
    print(f"\nTHE SECOND QUESTION, where do the buzzes fall behind? {second_answer(first, calls, buzz)}")
    print(f"  Calls less buzzes in the two steps before the last two: {points(less(calls['two before'], buzz['two before']))}")
    print(f"  Calls less buzzes in the last two steps: {points(less(calls['last two'], buzz['last two']))}")
    print(f"  The first less the second: {points(less(calls['two before less last two'], buzz['two before less last two']))}. "
          "The same here as on the sea floor if the whole range lies above 0, the other way round if below")
    print("\nIf the two programs of the plan disagree about the answer, a mistake or the second question, that part is open")


def without_a_say(quiet, going_on, enough, voting, calls):
    print("\nWITHOUT A SAY")
    groups = [(sea, [v for v in voting if v.place == sea]) for sea in dict.fromkeys(v.place for v in quiet)]
    groups += [("All whales but those off Norway", [v for v in voting if not v.place.startswith("Norway")]),
               ("All whales but sw21_211a", [v for v in voting if v.name != "sw21_211a"])]
    for name, members in groups:
        if members and members == voting:
            print(f"  {name}: these are all whales with a vote, see above")
        else:
            show(name, members, calls)
    days = defaultdict(list)                           # whales tagged on one day share its vote, each the same part of it
    for v in voting:
        days[v.name[:8]].append(shares(v))
    if voting and len(days) == len(voting):
        print("  Days with one vote each: no two whales with a vote were tagged on one day, see above")
    else:
        show("Days with one vote each", voting, calls, [np.mean(day, 0) for day in days.values()])
    # Choice: of the whales with 20 buzzes or more. All 17 have them, but not all old ones
    show("All whales with five finished ends or more, vote or not", [v for v in enough if len(v.ends) >= 5], calls)
    print("  Buzzes after which the whale clicks on within a second")
    names = {v.name for v in voting}                   # Choice: a whale votes with these buzzes if it has a vote with those above
    table([v for v in going_on if v.name in {e.name for e in enough}], "buzzes", lambda v: v.name in names)
    show("These buzzes of the whales with a vote", [v for v in going_on if v.name in names and v.ends], calls)


def report(quiet, going_on, all_dates):
    print("""
In the tables the columns from "steady" to "deep" count finished ends, "deep" those with a step back of more than 16 ms among the last
four steps. The next four count gaps: the second to fifth last ones that are so many times as long as the geometric mean of their two
neighbours. "split" counts pairs of gaps, from the second and third last to the fifth and sixth last, that are together shorter than
the geometric mean of their two neighbours. In brackets stands the 95% range. Widened by T-2716, it can pass 0% or 100%. A single
vote has no range""")
    enough = [v for v in quiet if v.series >= 20]
    voting = [v for v in enough if has_vote(v)]
    calls = the_calls(all_dates)
    buzz = the_whales(quiet, enough, voting, calls)
    the_answers(calls, buzz, len(voting))
    without_a_say(quiet, going_on, enough, voting, calls)


def main(args):
    match args:
        case ["count", path]:
            count(path)
        case ["try", path, folder]:
            print("REHEARSAL on whales whose ends were read before. This is no answer to the plan")
            report(*whales(path, OLD), dates(folder))
        case ["read", path, folder, word] if word == WORD:
            print("THE READING of the 17 whales")
            is_it_the_table(path)
            calls = dates(folder)                      # first, so that a wrong folder stops us before an end of a whale is read
            quiet, going_on = whales(path, NEW)
            beside_the_plan({sea: sum(v.series for v in quiet if v.place == sea) for sea in NEW}, sum(v.series for v in going_on))
            report(quiet, going_on, calls)
        case ["read", *_]:
            raise SystemExit(f"REFUSED. No file was opened and no end was read. Once the plan is public, say so: read TABLE CALLS {WORD}")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
