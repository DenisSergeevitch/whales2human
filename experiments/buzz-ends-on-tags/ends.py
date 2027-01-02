"""How hunting buzzes end on tags that sat on the whales, against long calls. The rules are in plan.md. NumPy only.

python3 ends.py lists CLALL                                     the new whales, their last gaps stay closed: lists.txt
python3 ends.py seen CLALL CALLS BUZZES SHEET2 SHEET3 SW17_196A     what we had read before: seen.txt
python3 ends.py power CLALL CALLS BUZZES SHEET2 SHEET3          how often the rules give which answer: power.txt
python3 ends.py rehearse CLALL CALLS                            the whole reading, on whales read before: rehearsal.txt
python3 ends.py read CLALL CALLS public                         the new ends, only when the plan is public"""
import csv
import importlib.util
import io
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent.absolute()
SPLIT, SILENCE, PACE, DEEP, LONG = .2785, 1.0, .060, 100, 2.5        # s, s, s, m; finished: the last gap against the pace
BUZZ, CALL = 60, 16                                                  # clicks
MANY, VOTE, FIVE, THREE = 20, .6, 5, 3                               # buzzes of a whale, share of them with a finished end, whales with a vote, finished calls of a date
PULSE = .016                                                         # s: a click marked one pulse late moves by 8 ms at most and makes a step back of twice that at most
DOUBLE, RUNS, SPLITS, STEPS = .02, .04, .06, .15                     # the four lines: double gaps beyond the smooth curve, long gaps, split gaps, ends with a deep step back
DRAWS, PARTS, EACH = 20000, 10, 40

NEW = {                                                              # the whales whose buzz ends we have never seen, with the day of the tag
    "Norway 2019": {"sw19_241a": "29 August", "sw19_248b": "5 September", "sw19_250a": "7 September", "sw19_253b+c": "10 September", "sw19_254a": "11 September",
                    "sw19_255b": "12 September", "sw19_255c": "12 September", "sw19_259a": "16 September"},
    "Mediterranean 2003": {"sw03_247a": "4 September", "sw03_249a": "6 September", "sw03_249c": "6 September", "sw03_253c": "10 September"},
    "Azores 2021": {"sw21_196a": "15 July", "sw21_209a": "28 July", "sw21_211a": "30 July", "sw21_215a": "3 August"},
    "New Zealand 2013": {"pm13_061a": "2 March"}}
ONE = {"sw19_253b": "sw19_253b+c", "sw19_253c": "sw19_253b+c"}       # two tags on one whale, one after the other
READ = set("""sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a sw16_126a sw16_130a
sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a""".split())    # Norway, T-2436


def load(name, *way):
    """A program of another folder of the project, by its path."""
    spec = importlib.util.spec_from_file_location(name, HERE.parent.joinpath(*way))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---- buzzes from the click lists (S429C)

def lists(path):
    """Tag, times of its clicks in order, depths. A time that stands twice counts once."""
    def done():
        x, first = np.unique(np.array(t), return_index=True)
        return now, x, np.array(z)[first]
    now, t, z = None, [], []
    with open(path) as f:
        next(f)
        for line in f:
            _, s, tag, depth = line.split()
            tag = tag.strip('"')
            if tag != now:
                if now:
                    yield done()
                now, t, z = tag, [], []
            t.append(float(s))
            z.append(float(depth) if depth != "NA" else np.nan)
    yield done()


def pace(g):
    """The median gap in the middle third."""
    return float(np.median(g[len(g) // 3:2 * len(g) // 3]))


def gather(path, public=False):
    """Whale -> gaps and pace of its buzzes, and the same for buzzes after which it clicks on within a second.
    Of whales that we have not read only the first two thirds of the gaps, as long as the plan is not public."""
    quiet, loose = defaultdict(list), defaultdict(list)
    for tag, t, z in lists(path):
        g = np.diff(t)
        cut = np.flatnonzero(g >= SPLIT)
        for a, b in zip(np.r_[0, cut[:-1] + 1], cut):                # not the last series of a list: nobody knows what follows it
            s = g[a:b]
            if len(s) + 1 >= BUZZ and pace(s) <= PACE and np.nanmedian(z[a:b + 1]) >= DEEP:
                (quiet if g[b] >= SILENCE else loose)[ONE.get(tag, tag)].append((s if public or tag in READ else s[:2 * len(s) // 3], pace(s)))
    return quiet, loose


# ---- long calls, measured like buzzes

def calls(folder):
    """(table, date) -> finished long calls. The clock, the pace and the end are those of the buzzes, only the number of clicks is another. Dates with three or more.
    S01 Dominica, marked by people; S02 Pacific, marked by people; S05 Dominica, 8 July 2023, marked by a program, calls that overlap no other."""
    rows, folder = [], Path(folder)
    for r in csv.DictReader(open(folder / "sperm-whale-dialogues.csv")):
        rows.append(("S01", "day " + r["REC"][2:5], r["REC"][:6], [float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]))      # the tag name holds the day of the year
    for r in csv.DictReader(open(folder / "pacific_coda_data.csv", encoding="utf-8-sig")):
        rows.append(("S02", r["date"], "", [float(v) for k, v in r.items() if k.startswith("ICI") and v and float(v)]))
    birth = list(sheet(folder / "41598_2025_27438_MOESM1_ESM.xlsx"))
    for piece, t, g in birth:
        if g and sum(p == piece and u < t + sum(g) and u + sum(h) > t for p, u, h in birth) == 1:
            rows.append(("S05", "2023-07-08", "", g))
    out, seen, every = defaultdict(list), defaultdict(list), Counter()
    for table, day, tag, g in rows:
        if len(g) + 1 < CALL:
            continue
        if any(t != tag and len(h) == len(g) and max(abs(a - b) for a, b in zip(h, g)) < .02 for t, h in seen[table, day]):
            continue                                                 # one call on two tags counts once, as it stands first in the table
        seen[table, day].append((tag, g))
        g = np.array(g[:next((i for i, x in enumerate(g) if x >= SPLIT), len(g))])
        if len(g) + 1 >= CALL and pace(g) <= PACE:
            every[table] += 1
            if g[-1] >= LONG * pace(g):
                out[table, day].append(g)
    return {k: v for k, v in out.items() if len(v) >= THREE}, every


def sheet(path):
    """Recording, start and gaps of each call in the spreadsheet of S05."""
    ns, z = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}", zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in i.iter(ns + "t")) for i in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(ns + "si")]

    def column(ref):
        n = 0
        for ch in re.match("[A-Z]+", ref).group(0):
            n = n * 26 + ord(ch) - 64
        return n - 1
    for r in list(ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(ns + "row"))[2:]:
        c = {column(x.get("r")): (words[int(x.find(ns + "v").text)] if x.get("t") == "s" else x.find(ns + "v").text) for x in r.findall(ns + "c") if x.find(ns + "v") is not None}
        g = []
        for k in range(4, max(c) + 1):                               # the longest calls go on after the last column with a name, ICI39
            if not (float(c.get(k) or 0) > 0):
                break
            g.append(round(float(c[k]), 9))
        yield c[0], float(c[3]), g


# ---- what is counted at an end

def up(g):
    """The last four steps: True where a gap is longer than the one before it."""
    return np.round(g[-4:], 9) > np.round(g[-5:-1], 9)


def forgiven(g):
    """Steady, or steady after any one repair near the end: a lost click put back or an extra click taken out."""
    ok = lambda x: bool(up(np.asarray(x)).all())
    if ok(g):
        return True
    n = len(g)
    for i in range(n - 7, n - 1):                                    # a lost click: a gap about twice as long as its neighbours is cut in two
        a, b = g[i - 1], g[i + 1]
        if 1.6 <= g[i] / np.sqrt(a * b) < 2.6:
            r = (b / a) ** (1 / 3)
            x = g[i] / (1 + r)
            if ok(np.r_[g[:i], x, x * r, g[i + 1:]]):
                return True
    for i in range(n - 7, n - 2):                                    # an extra click: two gaps that together are about as long as their neighbours are joined
        if .8 <= (g[i] + g[i + 1]) / np.sqrt(g[i - 1] * g[i + 2]) < 1.25 and ok(np.r_[g[:i], g[i] + g[i + 1], g[i + 2:]]):
            return True
    i = n - 2                                                        # the last two gaps have no right neighbour: compare with the growth before them
    return bool(.8 <= (g[i] + g[i + 1]) / (g[i - 1] ** 2 / g[i - 2]) < 1.25 and ok(np.r_[g[:i], g[i] + g[i + 1]]))


EDGES = np.array([1.5, 1.8, 2.2, 2.5])


def mark(g):
    """One end. 0 steady, 1 steady with one mistake forgiven, 2 last two steps up, 3 the two steps before them up. Of its 2nd to 5th last gaps, divided by the geometric mean of their neighbours:
    4 to 6 how many lie in the three windows around twice, 7 how many are longer still. 8 Of four pairs of gaps, how many are together shorter than the geometric mean of the gaps on either side.
    9 Does it step back by more than 16 ms?"""
    u, k = up(g), np.arange(1, 5)
    r = g[-1 - k] / np.sqrt(g[-2 - k] * g[-k])
    pairs = (g[-1 - k] + g[-2 - k]) / np.sqrt(g[-3 - k] * g[-k])
    return np.r_[u.all(), forgiven(g), u[2:].all(), u[:2].all(), np.histogram(r, EDGES)[0] / 4, np.mean(r > EDGES[-1]), np.mean(pairs < 1), (np.diff(g[-5:]) < -PULSE).any()]


def whale(ends):
    """One row for a whale or a date: the mean over its ends."""
    return np.mean([mark(g) for g in ends], 0)


def doubles(row):
    """Gaps of 1.8 to 2.2 times the mean of their neighbours, beyond the smooth curve through the windows on both sides."""
    w = np.log(EDGES[1:] / EDGES[:-1])
    lo, mid, hi = row[..., 4], row[..., 5], row[..., 6]
    return mid - np.sqrt(lo / w[0] * hi / w[2]) * w[1]


def finished(items):
    return [g for g, p in items if g[-1] >= LONG * p]


def factor(n):
    return float(load("cover", "day-intervals", "cover.py").factor(np.ones(n)))


def draw(rows, seed, draws=DRAWS):
    """Means of rows drawn anew, each row with the same weight."""
    n = len(rows)
    return np.random.default_rng(seed).multinomial(n, np.ones(n) / n, draws) / n @ rows


def span(rows, what, wide=None, draws=DRAWS):
    """A mean over whales or dates and its 95% interval, widened for their small number (T-2716). what: from the mean row to a number."""
    wide = wide or factor(len(rows))
    m = what(rows.mean(0))
    lo, hi = np.quantile(what(draw(rows, 1, draws)), [.025, .975])
    return m, m - wide * (m - lo), m + wide * (hi - m)


def less(a, b):
    """The difference of two independent means, its interval from theirs, joined like independent errors."""
    m = a[0] - b[0]
    return m, m - np.hypot(a[0] - a[1], b[2] - b[0]), m + np.hypot(a[2] - a[0], b[0] - b[1])


STEADY, MENDED, LAST, BEFORE, LONGER, SPLIT_UP, DEEPLY = ((lambda i: lambda r: r[..., i])(i) for i in (0, 1, 2, 3, 7, 8, 9))
SHAPE = lambda r: r[..., 3] - r[..., 2]
QUESTIONS = {"steady, one mistake forgiven in the buzzes": (STEADY, MENDED), "two steps before less last two": (SHAPE, SHAPE),
             "steady, nothing forgiven": (STEADY, STEADY), "last two steps up": (LAST, LAST), "two steps before them up": (BEFORE, BEFORE)}
TRACES = {"double gaps": doubles, "long gaps": LONGER, "split gaps": SPLIT_UP, "ends with a deep step back": DEEPLY}


def judge(talk, hunt, wide=(None, None), draws=DRAWS, questions=QUESTIONS):
    """The answers of the plan. talk: one row for each date of calls, hunt: one row for each voting whale."""
    talk, hunt = np.array(talk), np.array(hunt)
    d = {name: less(span(talk, a, wide[0], draws), span(hunt, b, wide[1], draws)) for name, (a, b) in questions.items()}
    m, lo, _ = d["steady, one mistake forgiven in the buzzes"]
    answer = "LESS STEADY" if lo > 0 else "NOT LESS STEADY" if m <= 0 else "OPEN"
    t = {name: span(hunt, what, wide[1], draws) for name, what in TRACES.items()}
    out = {"single lost clicks": t["double gaps"][2] < DOUBLE, "clicks lost in a row": t["long gaps"][2] < RUNS, "extra clicks": t["split gaps"][2] < SPLITS,
           "clicks marked at a wrong pulse": t["ends with a deep step back"][1] > STEPS}
    _, lo, hi = d["two steps before less last two"]
    where = "cannot say" if answer != "LESS STEADY" or not all(out.values()) else "yes" if lo > 0 else "no" if hi < 0 else "cannot say"
    return answer, out, where, d, t


def words(answer, out):
    if answer != "LESS STEADY":
        return answer
    return "LESS STEADY, probably the whales" if all(out.values()) else "LESS STEADY, not excluded: " + ", ".join(k for k, v in out.items() if not v)


# ---- commands

def percent(x):
    return "  ".join(f"{100 * v:8.0f}%" for v in x)


def alone(name, by, least=1):
    rows = np.array([whale(v) for v in by.values() if len(v) >= least])
    print(f"{name}: {sum(len(v) for v in by.values() if len(v) >= least)} finished ends, {len(rows)} whales or dates | " + " | ".join(
        "{} {:.0f}% ({:.0f} to {:.0f})".format(w, *(100 * min(1, max(0, x)) for x in span(rows, f))) for w, f in (("steady", STEADY), ("one mistake forgiven", MENDED), ("last two up", LAST), ("two before up", BEFORE)))
        + " | double gaps {:+.1f} points ({:+.1f} to {:+.1f})".format(*(100 * x for x in span(rows, doubles))) + " | long gaps {:.1f}% ({:.1f} to {:.1f})".format(*(100 * x for x in span(rows, LONGER)))
        + " | split gaps {:.1f}% ({:.1f} to {:.1f})".format(*(100 * x for x in span(rows, SPLIT_UP))) + " | deep steps back {:.0f}% ({:.0f} to {:.0f})".format(*(100 * x for x in span(rows, DEEPLY))))


def voters(whales):
    """Whales with 20 buzzes or more. Those whose list has a finished end in 60% of them have a vote, the others are shown apart: such a list often falls silent in mid-buzz."""
    many = {k: v for k, v in whales.items() if len(v) >= MANY}
    yes = {k: finished(v) for k, v in many.items() if len(finished(v)) >= VOTE * len(v)}
    return yes, {k: finished(v) for k, v in many.items() if k not in yes}


def tell(whales, loose, talk, place):
    """Everything that the plan promises."""
    yes, no = voters(whales)
    C, H = [whale(v) for v in talk.values()], {k: whale(v) for k, v in yes.items()}
    if len(H) >= FIVE:
        answer, out, where, d, traces = judge(C, list(H.values()))
        print(f"Answer: {words(answer, out)} | {len(H)} whales with a vote, {sum(map(len, yes.values()))} finished ends")
        for name, (m, lo, hi) in d.items():
            print(f"   calls less buzzes, {name}: {100 * m:+.0f} points ({100 * lo:+.0f} to {100 * hi:+.0f})")
        for name, (m, lo, hi) in traces.items():
            print(f"   {name}: {100 * m:.1f} ({100 * lo:.1f} to {100 * hi:.1f})")
        print("   could it be the lists? " + ", ".join(f"{k}: {'excluded' if v else 'not excluded'}" for k, v in out.items()))
        print(f"Second question, mostly in the two steps before the last two: {where}")
    else:
        print(f"Answer: OPEN, only {len(H)} whales have a vote")
    print(f"\n{'':20s} {'':12s} buzzes finished " + "  ".join(f"{w:>9s}" for w in ("steady", "forgiven", "last two", "before")))
    print(f"{'calls':20s} {len(talk):2d} dates {'':10s} {sum(map(len, talk.values())):8d}  " + percent(np.mean(C, 0)[:4]))
    table = []
    for vote, group in (("yes", yes), ("no", no)):
        if vote == "no" and group:
            print("without a vote, fewer than 60% of the buzzes with a finished end:")
        for k in sorted(group, key=lambda k: (place(k), k)):
            v = group[k]
            u = np.array([up(g) for g in v]).reshape(-1, 4)
            print(f"{place(k):20s} {k:12s} {len(whales[k]):6d} {len(v):8d}  " + (percent(whale(v)[:4]) if v else "        -"))
            table.append([place(k), k, vote, len(whales[k]), len(v), int(u.all(1).sum()), sum(map(forgiven, v)), int(u[:, 2:].all(1).sum()), int(u[:, :2].all(1).sum())])
    if len(H) < FIVE:
        return table
    print("\nThe same answer in other ways:")

    def again(name, rows):
        if len(rows) >= 3:
            answer, out, where, q, _ = judge(C, rows)
            m, lo, hi = q["steady, one mistake forgiven in the buzzes"]
            print(f"   {name}: {len(rows)} | {percent(np.mean(rows, 0)[:4])} | calls less buzzes, one mistake forgiven {100 * m:+.0f} ({100 * lo:+.0f} to {100 * hi:+.0f}) | {words(answer, out)}")
        elif rows:
            print(f"   {name}: {len(rows)} | {percent(np.mean(rows, 0)[:4])}")
    for sea in sorted({place(k) for k in H}):
        again(sea, [r for k, r in H.items() if place(k) == sea])
    again("without Norway", [r for k, r in H.items() if "Norway" not in place(k)])
    again("without sw21_211a", [r for k, r in H.items() if k != "sw21_211a"])
    again("all whales with five finished ends, vote or not", [*H.values(), *(whale(v) for v in no.values() if len(v) >= FIVE)])
    day = {k: next(((sea, days[k]) for sea, days in NEW.items() if k in days), (k, "")) for k in H}
    again("days, each with one vote", [np.mean([H[k] for k in H if day[k] == x], 0) for x in sorted(set(day.values()))])
    on = {k: finished(loose.get(k, [])) for k in H}
    again("ends after which the whale clicks on within a second", [whale(v) for v in on.values() if len(v) >= FIVE])
    print(f"   whales less steady than the calls ({100 * np.mean(C, 0)[0]:.0f}%), one mistake forgiven: {sum(r[1] < np.mean(C, 0)[0] for r in H.values())} of {len(H)}")
    return table


HEAD = "place whale vote buzzes finished steady forgiven last_two two_before".split()


def dominica(folder):
    """The buzzes of S744C by whale, by the same rules (they all lie deeper than 100 m)."""
    events, t, out = {r["event_id"]: r for r in csv.DictReader(open(Path(folder) / "buzz_events.csv"))}, defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(Path(folder) / "buzz_clicks.csv")):
        t[r["event_id"]].append(float(r["click_time_from_buzz_start_s"]))
    for e, x in t.items():
        pause, g = events[e]["post_buzz_pause_s"], np.diff(np.sort(x))
        if pause and float(pause) >= SILENCE and len(x) >= BUZZ and pace(g) <= PACE:
            out[events[e]["individual_id"]].append((g, pace(g)))
    return out


def twice(path, sheets):
    """The same buzzes off Norway in the second table, S243C. For each buzz that stands in both: tag, finished or not, its last 13 clicks in S429C, those of S243C from there to one second
    after the end by the same clock, and how far the times of 48 earlier clicks lie apart (s)."""
    read, other = load("buzzes", "ending-without-listener", "buzzes.py"), {}
    for f in sheets:
        z = zipfile.ZipFile(f)
        for n in z.namelist():
            d = read.load(z.read(n))
            other[n[8:-4]] = np.unique(d["sfromtot"].ravel())
    for tag, t, z in lists(path):
        if tag not in other or tag not in READ:
            continue
        g, c = np.diff(t), other[tag]
        cut = np.flatnonzero(g >= SPLIT)
        for a, b in zip(np.r_[0, cut[:-1] + 1], cut):
            s = g[a:b]
            if len(s) + 1 < BUZZ or g[b] < SILENCE or pace(s) > PACE or not np.nanmedian(z[a:b + 1]) >= DEEP:
                continue
            x = t[a:b + 1]
            old = x[-60:-12]
            d = np.concatenate([c[np.searchsorted(c, v - 2):np.searchsorted(c, v + 2)] - v for v in old])
            if not len(d):
                continue
            h, e = np.histogram(d, bins=np.arange(-2, 2.001, .002))
            shift = float(np.median(d[np.abs(d - e[h.argmax()] - .001) < .003]))
            k = np.clip(np.searchsorted(c, old + shift), 1, len(c) - 1)
            off = np.where(np.abs(c[k] - old - shift) < np.abs(c[k - 1] - old - shift), c[k] - old - shift, c[k - 1] - old - shift)
            if (np.abs(off) < .002).mean() < .8:
                continue
            q = (c >= x[-13] + shift - .002) & (c <= x[-1] + shift + 1)
            yield tag, bool(s[-1] >= LONG * pace(s)), x[-13:], c[q] - shift, off - np.median(off)


def kindest(x, c):
    """Is there any way to settle the differences between the two tables near the end that makes it steady? Not later than 0.15 s after the end of S429C."""
    c = c[c <= x[-1] + .15]
    alike = [v for v in x if len(c) and np.abs(c - v).min() <= .003]
    doubt = sorted([v for v in x if not len(c) or np.abs(c - v).min() > .003] + [v for v in c if np.abs(x - v).min() > .003])[-10:]
    for m in range(2 ** len(doubt)):
        t = np.sort(np.r_[alike, [v for i, v in enumerate(doubt) if m >> i & 1]])
        if len(t) >= 6 and up(np.diff(t)).all():
            return True
    return False


def mistakes(pairs):
    """What S429C does to an end, if S243C is right: which of the last clicks it lacks, and where it has an extra one (after which click, and how far to the next)."""
    out = []
    for x, c in pairs:
        if len(c) < 6 or len(c) > 30:
            continue
        lost = [len(c) - 1 - i for i, v in enumerate(c) if np.abs(x - v).min() > .003]
        extra = []
        for v in x:
            if np.abs(c - v).min() > .003 and c[0] < v < c[-1]:
                i = int(np.searchsorted(c, v)) - 1
                extra.append((len(c) - 1 - i, (v - c[i]) / (c[i + 1] - c[i])))
        out.append((lost, extra))
    return out


def spoil(g, how, rng):
    """An end as a list with mistakes would give it. how: a list of real mistakes, or what happens to the last twelve clicks."""
    t = np.r_[0, np.cumsum(g)]
    n, keep, more = len(t), np.ones(len(t), bool), []
    last = np.arange(n - 12, n)
    if isinstance(how, list):
        lost, extra = how[rng.integers(len(how))]
        keep[[n - 1 - k for k in lost if k < n - 1]] = False
        more = [t[n - 1 - k] + f * (t[n - k] - t[n - 1 - k]) for k, f in extra if 0 < k < n]
    elif how == "one in five lost":
        keep[last] = rng.random(12) >= .2
    elif how == "lost in a row":                                     # 30% of them, two or three at a time
        deaf = rng.random() < .3
        for i in last:
            keep[i] = not deaf
            deaf = rng.random() >= .4 if deaf else rng.random() < .3 * .4 / .7
    elif isinstance(how, tuple):                                     # 30% of them marked so many ms late, and a share of them lost
        t[last] += how[0] / 1000 * (rng.random(12) < .3)
        keep[last] = rng.random(12) >= how[1]
    elif how == "early end":                                         # the last click missing in every second end
        keep[-1] = rng.random() < .5
    elif how == "extra":                                             # one more click in every fourth gap
        more = [t[i - 1] + rng.uniform(.25, .75) * (t[i] - t[i - 1]) for i in last if rng.random() < .25]
    return np.diff(np.sort(np.r_[t[keep], more]))


def dressed(hunts, talk, rng, size=300):
    """Ends shaped like those of old buzzes, but as steady as the calls: which of the four steps go up is drawn from the calls, then an end of a whale that does the same."""
    kind = lambda g: tuple(up(g))
    want = [kind(v[rng.integers(len(v))]) for v in (list(talk.values())[i] for i in rng.integers(len(talk), size=20000))]
    everybody = defaultdict(list)
    for v in hunts:
        for g in v:
            everybody[kind(g)].append(g)
    out = []
    for v in hunts:
        own = defaultdict(list)
        for g in v:
            own[kind(g)].append(g)
        pick = [own.get(k) or everybody[k] for k in (want[i] for i in rng.integers(len(want), size=size)) if everybody[k]]
        out.append([q[rng.integers(len(q))] for q in pick])
    return out


def pool(sources, how, rng, size=120):
    """The marks of the ends of each source, or of ends spoiled as a list would spoil them."""
    if how is None:
        return [np.array([mark(g) for g in v]) for v in sources]
    out = []
    for v in sources:
        q, v = [], [g[-40:] for g in v]                              # the pace of the last forty gaps stands for that of the buzz
        while len(q) < size:
            g = spoil(v[rng.integers(len(v))], how, rng)
            if len(g) >= 9 and g.max() < SPLIT and g.min() > 0 and g[-1] >= LONG * pace(g):
                q.append(mark(g))
        out.append(np.array(q))
    return out


if __name__ == "__main__":
    todo, arg = sys.argv[1], sys.argv[2:]
    names = {k: sea for sea, days in NEW.items() for k in days}
    if todo == "read" and arg[-1] != "public":
        sys.exit("These ends are closed until the plan is public. Say `public` at the end when it is.")
    if todo == "lists":
        everything, on = gather(arg[0])
        fresh = {k: everything[k] for k in names}
        print(f"{len(fresh)} whales, {sum(map(len, fresh.values()))} buzzes. Nothing is shown of the last third of a buzz")
        print("In the middle: gaps 1.7 to 2.4 times their neighbours (a lost click), longer ones, gaps under 0.6 of their neighbours (an extra click), and of a thousand clicks how many lie 3 to 10 ms off their place")
        for k in names:
            near, own, off = [], [], []
            for g, _ in fresh[k]:
                m = g[len(g) // 2:]
                d = np.abs(np.diff(m)) / 2                           # half the difference of two gaps: how far the click between them lies from the middle of its neighbours
                off += list(((d >= .003) & (d <= .010))[np.abs((m[:-1] + m[1:]) / (2 * np.median(m)) - 1) < .1])
                near += [np.median(np.r_[m[max(0, i - 4):i], m[i + 1:i + 5]]) for i in range(len(m))]
                own += list(m)
            x = np.array(own) / np.array(near)
            print(f"   {names[k]:20s} {k:12s} {len(fresh[k]):4d} buzzes, pace {1000 * np.median([p for _, p in fresh[k]]):4.1f} ms | middle: double {100 * np.mean((x >= 1.7) & (x <= 2.4)):.2f}%, longer {100 * np.mean(x > 2.4):.2f}%, "
                  f"short {100 * np.mean(x < .6):.2f}%, off their place {1000 * np.mean(off):.0f} of 1,000 | another {len(on[k]):3d} after which the whale clicks on within a second")
        print("   after", sum(len(on[k]) for k in names), "more buzzes the whale clicks on within a second")
        print("left out because of T-2964:", {k: len(everything[k]) for k in ("sw19_241b", "sw19_243a", "sw19_245a", "sw19_248a", "sw19_259b")})
    if todo in ("seen", "power", "rehearse", "read"):
        talk, every = calls(arg[1])
    if todo == "seen":
        alone("Long calls", talk)
        for table in ("S01", "S02", "S05"):
            q = {d: v for (t, d), v in talk.items() if t == table}
            print(f"   {table}: {sum(map(len, q.values()))} finished on {len(q)} dates with three or more, {every[table]} long calls in all | " + percent(whale([g for v in q.values() for g in v])[:4]))
        for name, test in (("30 to 60 ms", lambda p: p >= .03), ("faster than 30 ms", lambda p: p < .03)):
            q = [g for v in talk.values() for g in v if test(pace(g))]
            print(f"   pace {name}: {len(q)} calls | " + percent(whale(q)[:4]))
        yes, no = voters({k: v for k, v in gather(arg[0])[0].items() if k in READ})
        islands = dominica(arg[2])
        caribbean, _ = voters(islands)
        alone("Buzzes off Dominica (S744C)", caribbean)
        print(f"   lowest share of buzzes with a finished end: {100 * min(len(caribbean[k]) / len(islands[k]) for k in caribbean):.0f}%")
        alone("Buzzes off Norway 2005 to 2017 (S429C), whales with a vote", yes)
        alone("   without a vote", no, 5)
        for name, by in (("Dominica", caribbean), ("Norway", yes)):
            answer, out, where, d, _ = judge([whale(v) for v in talk.values()], [whale(v) for v in by.values()])
            print(f"   {name}: {words(answer, out)}, second question {where} | " + " | ".join(f"{k} {100 * m:+.0f} ({100 * lo:+.0f} to {100 * hi:+.0f})" for k, (m, lo, hi) in d.items()))
            print("   steady by whale:", " ".join(f"{100 * x:.0f}" for x in sorted((whale(v)[0] for v in by.values()), reverse=True)))
        middle = {k: [g for g in v if .025 <= pace(g) < .030] for k, v in yes.items()}
        q = [g for v in middle.values() for g in v]
        c = [g for v in talk.values() for g in v if .025 <= pace(g) < .030]
        print(f"   pace 25 to 30 ms: {len(q)} buzzes of {sum(map(bool, middle.values()))} old whales off Norway | {percent(whale(q)[:4])} | {len(c)} calls | {percent(whale(c)[:4])}")
        read = load("buzzes", "ending-without-listener", "buzzes.py")
        one = [np.diff(t) for _, t in read.azores(Path(arg[5]))]
        print("One whale off the Azores (S744A):", len(finished([(g, pace(g)) for g in one if pace(g) <= PACE])), "finished ends |", percent(whale(finished([(g, pace(g)) for g in one if pace(g) <= PACE]))[:4]))
        both = list(twice(arg[0], arg[3:5]))
        mine = [q for q in both if q[0] in yes and q[1]]
        same = sum(len(c) >= 6 and np.abs(c[-6:] - x[-6:]).max() <= .003 for _, _, x, c, _ in mine)
        off = np.abs(np.concatenate([q[4] for q in both]))
        on = {vote: [np.sum(c > x[-1] + .003) >= 10 for tag, f, x, c, _ in both if not f and (tag in yes) == vote] for vote in (True, False)}
        apart = np.concatenate([[np.abs(c - v).min() for v in x[-12:]] for _, _, x, c, _ in mine if len(c)])
        kind = defaultdict(list)
        for tag, _, x, c, _ in mine:
            kind[tag].append(np.full(7, kindest(x, c), float))
        print(f"Two tables off Norway (S429C, S243C). Times of the same click agree to 0.1 ms in {100 * np.mean(off < 1e-4):.0f}%, once the shift of the clocks is taken off")
        for vote, v in on.items():
            print(f"   whales {'with' if vote else 'without'} a vote, not finished in S429C: {len(v)} ends stand in both, and in {sum(v)} S243C has ten clicks or more in the second in which S429C is silent")
        print(f"   finished, whales with a vote: {len(mine)} ends stand in both, {same} with the same last six clicks and nothing after them, in {sum(np.sum(c > x[-1] + .003) > 0 for _, _, x, c, _ in mine)} S243C has at least one more click within a second")
        print(f"   the last twelve clicks: S243C has the same click 3 to 8 ms away in {100 * np.mean((apart > .003) & (apart <= .008)):.1f}%, 8 to 16 ms away in {100 * np.mean((apart > .008) & (apart <= .016)):.1f}%")
        print("   steady, if the last ten differences between the tables are settled in favour of a steady end, with clicks up to 0.15 s after it: {:.0f}% ({:.0f} to {:.0f})".format(*(100 * x for x in span(np.array([np.mean(v, 0) for v in kind.values()]), STEADY))))
    if todo == "power":
        everything, _ = gather(arg[0])
        yes, _ = voters({k: v for k, v in everything.items() if k in READ})
        caribbean, _ = voters(dominica(arg[2]))
        how, C, rng = mistakes([(x, c) for tag, f, x, c, _ in twice(arg[0], arg[3:5]) if f and tag in yes]), [whale(v) for v in talk.values()], np.random.default_rng(1)
        fresh = [len(everything[k]) for k in names]
        norway, islands, speech = list(yes.values()), list(caribbean.values()), list(talk.values())
        true = [("like the old whales off Norway", norway, None), ("like the whales off Dominica", islands, None), ("like the calls", speech, None)]
        kinds = [("as steady as the calls, in the shape of buzzes", None), ("the same, with the mistakes found off Norway", how), ("the same, one in five clicks lost", "one in five lost"),
                 ("the same, 30% lost, two or three in a row", "lost in a row"), ("the same, an extra click in every fourth gap", "extra"), ("the same, 30% marked 8 ms late", (8, 0)),
                 ("the same, the last click missing in every second end", "early end"), ("the same, 30% marked 8 ms late and one in twenty lost", (8, .05)), ("the same, 30% marked 12 ms late", (12, 0))]
        sizes = len(fresh), 12, 8
        n, s = defaultdict(Counter), defaultdict(list)
        for part in range(PARTS):                                    # new made-up ends for each part
            even = dressed(norway + islands, talk, rng)
            worlds = [(name, pool(src, way, rng)) for name, src, way in true] + [(name, pool(even, way, rng)) for name, way in kinds]
            for few in sizes:
                wide = factor(len(C)), factor(few)
                for name, marks in worlds:
                    for _ in range(EACH):
                        ends = [round(.85 * m) for m in (fresh if few == len(fresh) else rng.choice(fresh, few, replace=False))]
                        H = [q[rng.integers(len(q), size=m)].mean(0) for m, q in zip(ends, (marks[i] for i in rng.integers(len(marks), size=few)))]
                        answer, out, where, _, t = judge(C, H, wide, 500, {k: QUESTIONS[k] for k in list(QUESTIONS)[:2]})
                        q = n[few, name]
                        q["whales" if answer == "LESS STEADY" and all(out.values()) else "but" if answer == "LESS STEADY" else answer] += 1
                        q.update("not excluded: " + k for k, v in out.items() if not v)
                        q["second yes"] += where == "yes"
                        s[name].append(np.r_[np.mean(H, 0)[:2], [x[0] for x in t.values()]])
        print(f"Shares of {PARTS * EACH} tries with {sizes[0]} / {sizes[1]} / {sizes[2]} whales with a vote. For each a whale (or a date of calls) is drawn, and 85% as many of its ends as the new whale has buzzes")
        print(f"{'':56s} {'probably the whales':>20s} {'less steady, but':>18s} {'not less steady':>18s} {'open':>16s} {'second: the same':>18s}")
        for name in [x[0] for x in true + kinds]:
            show = lambda k: " / ".join(f"{100 * n[few, name][k] / (PARTS * EACH):.0f}%" for few in sizes)
            print(f"{name:56s} {show('whales'):>20s} {show('but'):>18s} {show('NOT LESS STEADY'):>18s} {show('OPEN'):>16s} {show('second yes'):>18s}")
        print("What the lists show on average: steady, one mistake forgiven | double gaps, long gaps, split gaps, deep steps back | not excluded with 17 whales")
        for name in [x[0] for x in true + kinds]:
            m, q = 100 * np.mean(s[name], 0), n[sizes[0], name]
            print(f"{name:56s} {m[0]:.0f}% {m[1]:.0f}% | {m[2]:.1f} {m[3]:.1f} {m[4]:.1f} {m[5]:.0f} | " + ", ".join(f"{k[14:]} {100 * v / (PARTS * EACH):.0f}%" for k, v in q.items() if k.startswith("not excluded")))
    if todo == "rehearse":
        quiet, loose = gather(arg[0])
        tell({k: v for k, v in quiet.items() if k in READ}, loose, talk, lambda k: "Norway 2005-2017")
    if todo == "read":
        quiet, loose = gather(arg[0], True)
        table = tell({k: quiet[k] for k in names}, loose, talk, names.get)
        with open(HERE / "counts.csv", "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([HEAD, *table])
