"""Fixed-direction recorder audit. Run with --wav for one NOAA range check."""
import csv
import gzip
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha1, sha256
from itertools import pairwise
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "slow-listeners"
BLOBS = {2022: "59a408ef163af985558acaaf8cde454271fc2638",
         2024: "f5a046ad3c739bfe9f8ec57d5780e022498413d3"}


def inputs():
    pins = (HERE.parent / "slow-silence-selection/inputs.sha256").read_bytes()
    assert sha256(pins).hexdigest() == "d519f3ee814dc15e586a4c2680e80891fd24b7d5732066fb218862a5bdca3b80"
    for line in pins.decode().splitlines():
        digest, name = line.split()
        assert sha256((TABLES / name).read_bytes()).hexdigest() == digest
    for year, blob in BLOBS.items():
        data = trains(year).read_bytes()
        assert sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == blob
    manifest = (TABLES / "sha256.csv").read_bytes()
    assert sha256(manifest).hexdigest() == "4647af2fae44f05e04865f53831bd24008cd661a8fb8f6930593e328e3438468"


def trains(year):
    return HERE.parent / f"slow-click-beat/trains-{year}.csv.gz"


def rows(name):
    with (TABLES / name).open() as f:
        yield from csv.DictReader(f)


def tick_bins(times):
    # Integer ticks are 0.1 ms, so any nonzero remainder clears 0.05 ms.
    return {t // 50000 for t in times if t % 50000}


def train_marks(year, lengths):
    seen, hunted, series = defaultdict(set), defaultdict(set), defaultdict(set)
    with gzip.open(trains(year), "rt") as f:
        for r in csv.DictReader(f):
            name = r["recording"]
            assert name in lengths
            slow, hunt = [tuple(round(float(x) * 10000) for x in r[k].split())
                          for k in ("slow_clicks", "hunting_clicks")]
            hunted[name].update(tick_bins(hunt))
            series[name, r["caller"], slow].update(hunt)
    gaps = Counter()
    for (name, _, times), hunt in series.items():
        backed = {times[0], times[-1]}
        backed.update(b for a, b, c in zip(times, times[1:], times[2:])
                      if abs(2*b - a - c) > 2)
        seen[name].update(tick_bins(backed))
        for a, b in pairwise(times):
            if a in backed and b in backed and 30000 <= b - a <= 300000:
                gaps[any(a < t < b for t in hunt)] += 1
    print(year, "series", len(series), "backed 3–30s gaps", gaps.total(),
          "with interior hunting mark", gaps[True])
    return seen, hunted


def clock(name):
    return datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")


def week(name):
    return (clock(name) - datetime(1970, 1, 1)).days // 7


def cadence(year, lengths):
    steps, gaps = [], []
    for a, b in pairwise(sorted(lengths)):
        assert a.split(".")[0] == b.split(".")[0]
        step = int((clock(b) - clock(a)).total_seconds())
        steps.append(step)
        gaps.append(step - lengths[a])
    print(year, "files", len(lengths), "steps <,=,>1200s",
          sum(s < 1200 for s in steps), steps.count(1200), sum(s > 1200 for s in steps),
          "min gap ±1s", min(gaps), "possible 3–30s", sum(2 <= g <= 31 for g in gaps))


def cases(year):
    lengths, starts, listeners = {}, defaultdict(list), defaultdict(list)
    base = defaultdict(Counter)
    for r in rows(f"{year}-recordings.csv"):
        key = r["recording"]
        assert key not in lengths
        lengths[key] = int(r["seconds"])
    cadence(year, lengths)
    seen, hunted = train_marks(year, lengths)
    for r in rows(f"{year}-bouts.csv"):
        key = r["recording"]
        assert key in lengths
        starts[key].append(float(r["begin"]))
        for t in (r["begin"], r["end"]):
            cs = round(float(t) * 100)
            if cs % 500:
                base[key][cs // 500] += 1
    row_marks = defaultdict(Counter)
    for r in rows(f"{year}-listeners.csv"):
        key = r["recording"]
        counts = [int(x, 36) for x in r["clicks_in_5s"]]
        assert len(counts) == (lengths[key]+4)//5
        row_marks[key].update(j for j, n in enumerate(counts) if n)
        if r["who"] == "listener":
            listeners[key].append(counts)

    for key, marks in row_marks.items():
        base[key].update(marks)
    flow = Counter()
    for key, times in starts.items():
        prev = -1e9
        for t in sorted(times):
            gap, prev = t - prev, t
            flow["bouts"] += 1
            if gap <= 90:
                flow["close"] += 1
            elif not 60 <= t <= lengths[key]-60:
                flow["edge"] += 1
            elif not listeners[key]:
                flow["no B"] += 1
            else:
                i = round(t/5)
                full = 5*(i+12) <= lengths[key]-1
                flow["interior" if full else "partial"] += 1
                bins = set(range(i-12, i+12))
                blank = bins - base[key].keys()
                for counts in listeners[key]:
                    assert min(bins) >= 0 and max(bins) < len(counts)
                    other = all(base[key][j] > int(counts[j] > 0) or j in seen[key]
                                for j in bins)
                    end = int(t//5)
                    prior = all(row_marks[key][j] > int(counts[j] > 0)
                                for j in range(end-12, end))
                    yield (key, t, counts, full, blank, blank-seen[key]-hunted[key], other, prior)
    print(year, dict(flow))


def activity(case, mode):
    _, t, n, *_ = case
    i = round(t/5)
    if mode == "lead":
        a, b = n[i-12:i-6], n[i-6:i]
    elif mode == "whole":
        left, right = int(t//5), int(-(-t//5))
        a, b = n[left-11:left], n[right:right+11]
    else:
        a, b = n[i-12:i], n[i:i+12]
    assert len(a) == len(b) > 0
    return sum(x >= 2 for x in a), sum(x >= 2 for x in b), len(a)


def report(label, panel, mode="rounded"):
    if not panel:
        print(label, "no cases")
        return
    by_week = defaultdict(list)
    before = after = 0
    for case in panel:
        a, b, width = activity(case, mode)
        before += a
        after += b
        by_week[week(case[0])].append(b-a)
    groups = [(sum(by_week[k]), len(by_week[k])) for k in sorted(by_week)]
    rng = random.Random(3586)
    draws = []
    for _ in range(4000):
        sample = [groups[rng.randrange(len(groups))] for _ in groups]
        x, y = zip(*sample)
        draws.append(100*sum(x)/(width*sum(y)))
    draws.sort()

    def quantile(p):
        j, f = divmod(p*(len(draws)-1), 1)
        return draws[int(j)]*(1-f) + draws[int(j)+1]*f

    n = len(panel)
    diff = after-before
    print(label, "files/dates/weeks/cases", len({c[0] for c in panel}),
          len({clock(c[0]).date() for c in panel}), len(groups), n,
          "counts", before, after, "/", width*n,
          f"{100*diff/(width*n):+.3f} pp [{quantile(.025):+.3f},{quantile(.975):+.3f}]")
    return diff


def bounds(panel, diff, source=5):
    signed = defaultdict(Counter)
    for case in panel:
        key, t = case[:2]
        i = round(t/5)
        for j in case[source]:
            signed[key][j] += 1 if j >= i else -1
    denom = len(panel)*12
    if not denom:
        return
    for sign in (-1, 1):
        possible = [max([0] + [sign*x for x in file.values()]) for file in signed.values()]
        gains = sorted((x for x in possible if x), reverse=True)

        def needed(target):
            total = sign*diff
            if total >= target:
                return 0
            for k, gain in enumerate(gains, 1):
                total += gain
                if total >= target:
                    return k
            return None

        print("lower" if sign < 0 else "upper", len(gains), "files",
              sum(gains), "bins", f"{100*(diff+sign*sum(gains))/denom:+.3f} pp",
              "files to margin", needed((denom+24)//25),
              "to zero", needed(0) if sign*diff < 0 else "n/a")
    return signed


def sample(panel, signed):
    choices = [(x, k, j) for k, bins in signed.items() if k.startswith("AMAR511")
               for j, x in bins.items() if x]
    if not choices:
        return
    value, name, j = min(choices)
    if value > 0:
        value, name, j = min(choices, key=lambda r: (-r[0], *r[1:]))
    start = min(round(t/5)-12 for k, t, _, _, _, blank, *_ in panel if k == name and j in blank)
    print("WAV choice", name, "window s", 5*start, "blank s", 5*j, "signed", value)
    return name, start, j


def run():
    inputs()
    all_cases = [case for year in BLOBS for case in cases(year)]
    report("original", all_cases)
    full = [c for c in all_cases if c[3]]
    if not full:
        return
    largest = min(Counter(week(c[0]) for c in full).items(), key=lambda p: (-p[1], p[0]))[0]
    choice = None
    for label, panel in [("interior", full),
                         ("511", [c for c in full if c[0].startswith("AMAR511")]),
                         ("370", [c for c in full if c[0].startswith("AMAR370")]),
                         (f"omit {largest}", [c for c in full if week(c[0]) != largest])]:
        diff = report(label, panel)
        signed = bounds(panel, diff)
        if label == "interior":
            choice = sample(panel, signed)
            print("without T-2827")
            bounds(panel, diff, 4)
    report("whole", full, "whole")
    report("lead", full, "lead")
    report("witnessed", [c for c in full if not c[5]])
    report("other", [c for c in full if c[6]])
    report("prior only (post hoc)", [c for c in full if c[7]], "whole")
    return choice



def wav(name, start, j):
    r, = [r for r in rows("sha256.csv") if r["recording"] == name]
    size = int(r["bytes"])

    def fetch(lo, length, digest):
        span = f"{lo}-{lo+length-1}"
        url = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + r["file"]
        with urlopen(Request(url, headers={"Range": "bytes="+span}), timeout=90) as f:
            assert f.status == 206 and f.headers["Content-Range"] == f"bytes {span}/{size}"
            data = f.read(length+1)
            assert len(data) == length
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"unresolved: range {span} changed")
        print("range", span, digest)
        return data

    h = fetch(0, 72, "422254236c5c83fcf90e78d400439971a1d7715c7986f26f85126fc4bfe4db88")
    assert h[:4] == b"RIFF" and h[8:16] == b"WAVEfmt " and h[64:68] == b"data"
    assert h[20:36] == bytes.fromhex("01000400803e000000ee02000c001800")
    assert int.from_bytes(h[68:], "little") == size-72
    block = 80000*12
    data = fetch(72+start*block, 24*block,
                 "9b3afb9630ad1399d2110336d4894e7c60024787db5103fc09910303e2605ebe")

    def flat(pcm):
        longest = run = 0
        prev = None
        for i in range(0, len(pcm), 12):
            frame = pcm[i:i+12]
            run = run+1 if frame == prev else 1
            prev = frame
            longest = max(longest, run)
        n = sum(pcm[a:a+12]*80000 == pcm[a:a+block] for a in range(0, len(pcm), block))
        print("flat bins", n, "longest run (frames)", longest)
        return longest

    flat(data)
    p = (j-start)*block
    planted = flat(data[:p]+bytes(block)+data[p+block:])
    assert planted >= 80000


if __name__ == "__main__":
    selected = run()
    if selected and "--wav" in sys.argv:
        wav(*selected)
