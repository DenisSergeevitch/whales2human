"""Did the completed A record precede the decision? Four pinned selections, no fits."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
COUNTS = {119: (81, 128), 127: (58, 84), 150: (41, 17), 153: (60, 71)}
ON = {"182a": "17:00:35", "182b": "17:17:16", "186a": "17:03:51", "186b": "23:08:53"}
DELTA = {"182a": -282000, "182b": 0, "186a": 0, "186b": 5000}
STOP = {"182": "30:00:52", "186": "35:46:32"}
BLOCKS = {"182": "17:36:00 22:18:00 22:58:01 24:54:00 25:34:01 27:28:00 28:08:19 29:39:00",
          "186": "23:40:00 28:12:00 28:52:01 32:32:00 33:12:01 34:33:00"}


def clock(text):
    h, m, s = map(int, text.split(":"))
    return 1000*(h*3600 + m*60 + s)


def ms(text):
    v = float(text)*1000
    if abs(v-round(v)) > .0001:
        raise ValueError(f"Check sub-millisecond field {text}")
    return round(v)


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: int
    end: int
    pause: int
    classified: bool
    rate_ok: bool
    peak_ok: bool


def peak_ok(row, bins, start, end):
    """#150: eligibility for peak estimation. The actual peak time is immaterial."""
    if row["filtBool1"] != "TRUE":
        return False
    t, rates = start, []
    while t < end:
        if t not in bins:
            return False
        width, usable, rate = bins[t]
        if width == 500 and usable:
            rates.append(rate)
        t += width
    return t == end+10 and len(rates) >= 4 and max(rates) > 0


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check Data Sheet 1 checksum")
    levels, tags = defaultdict(dict), defaultdict(list)
    with zipfile.ZipFile(path) as z:
        def table(name):
            with z.open(f"IsojunnoMiller_2018_{name}.csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f)):
                    tag = r["ind"].removeprefix("sw17_")
                    if tag in ON:
                        yield tag, r, ms(r["sfromtot"]), ms(r["duration"])

        for tag, r, t, length in table("ltab"):
            rate = float(r["clickrate"])
            if length <= 0 or t in levels[tag] or not math.isfinite(rate):
                raise ValueError("Check bin boundaries or rate")
            levels[tag][t] = length, r["filtBool1"] == "TRUE", rate
        for tag, r, t, length in table("btab"):
            # These movement fields are complete on all four tags in this release.
            if length <= 0 or not all(math.isfinite(float(r[k])) for k in
                                      ("depth_mean", "vspeed_mean", "odba_rms", "pitch_var")):
                raise ValueError(r[""])
            if min(float(r["pitch_var"]), float(r["odba_rms"])) < 0:
                raise ValueError(r[""])
            ok = r["rMax"] != "NA" and float(r["rMax"]) > 0
            classified = (r["buzztype"] not in ("", "NA") and ok
                          and r["repChange"] != "NA" and float(r["repChange"]) >= 0)
            start = clock(ON[tag])+t
            tags[tag].append(Buzz(r[""], tag, start, start+length, ms(r["pausedurl"]),
                                  classified, ok, peak_ok(r, levels[tag], t, t+length)))
    for tag in ON:
        rows = tags[tag]
        if not rows or any(a.start >= b.start or a.end >= b.end for a, b in zip(rows, rows[1:])):
            raise ValueError(f"Check event order: {tag}")
    return tags


def select(pr, day, tags, corrected):
    """Return original row identities; only the comparison clocks change."""
    offset = DELTA if corrected else dict.fromkeys(ON, 0)
    times = iter(map(clock, BLOCKS[day].split()))
    windows = list(zip(times, times))
    out = {}
    for left, right in ("ab", "ba"):
        own, other = tags[day+left], tags[day+right]
        db, da = offset[day+left], offset[day+right]
        for i, b in enumerate(own):
            t = b.start+db
            lo, hi = next(((u, v) for u, v in windows if u <= t < v), (0, 0))
            if pr == 119:
                if t >= clock(STOP[day]):
                    continue
            elif not hi or b.end+db >= hi:
                continue
            # #150 uses the latest eligible donor. The other three first assign
            # the latest one and only then screen the assigned record.
            j = next((k for k in reversed(range(len(other)))
                      if 30000 <= t-other[k].end-da <= 600000
                      and (pr != 150 or (other[k].peak_ok and other[k].start+da >= lo))), None)
            if j is None:
                continue
            a = other[j]
            if pr == 150:
                if b.peak_ok and sum(x.peak_ok and x.start+db >= lo and 0 <= b.start-x.end <= 1800000
                                     for x in own[:i]) >= 2:
                    out[b] = a
                continue
            if not i or not 0 < b.start-own[i-1].end <= 600000:
                continue
            p = own[i-1]
            if pr == 119:
                if all(x.classified for x in (a, b, p)):
                    out[b] = a
                continue
            if not j or not 0 < a.start-other[j-1].end <= 600000:
                continue
            q = other[j-1]
            if min(q.start+da, p.start+db) < lo:
                continue
            following = own[i+1] if i+1 < len(own) else None
            if pr == 127:
                if following and b.end < following.start < hi-db:
                    out[b] = a
                continue
            if b.end+db+2000 >= hi or not all(x.rate_ok for x in (a, p, q)):
                continue
            if min(p.pause, b.pause) < 0 or p.end+p.pause > b.start:
                continue
            if following and b.end+b.pause > following.start:
                continue
            if any(max(abs(x.start+da-y.start-db), abs(x.end+da-y.end-db)) <= 1000
                   for x in (a, q) for y in (p, b)):
                continue
            out[b] = a
    return out


def audit(tags, details):
    print("PR day n onset[after,short,valid,old] decision[after,start_after,after_by_>15s,lead_<15s] "
          "new[kept,replaced,dropped,added]")
    all_pairs, invalid, future = set(), set(), set()
    late_by_margin = {ms: set() for ms in (-15000, 0, 15000)}
    for pr, expected in COUNTS.items():
        for day, n in zip(("182", "186"), expected):
            links = select(pr, day, tags, False)
            if len(links) != n:
                raise ValueError(f"Check #{pr} {day}: expected {n}, reconstructed {len(links)}")
            revised = select(pr, day, tags, True)
            starts, decisions, began = [], [], []
            for b, a in links.items():
                original = b.start-a.end
                onset = original+DELTA[b.tag]-DELTA[a.tag]
                decision = onset+(b.end-b.start if pr == 127 else 0)
                starts.append(onset)
                decisions.append(decision)
                began.append(decision+a.end-a.start)
                all_pairs.add((b, a))
                if not 30000 <= onset <= 600000:
                    invalid.add((b, a))
                if decision < 0:
                    future.add((b, a))
                for margin, affected in late_by_margin.items():
                    if decision < margin:
                        affected.add((b, a))
                if details:
                    print("original", pr, b.key, a.key, original, onset, decision, began[-1])
            if details:
                for b, a in revised.items():
                    print("reselected", pr, b.key, a.key)
            kept = len(links.items() & revised.items())
            print(pr, day, n, sum(x < 0 for x in starts), sum(0 <= x < 30000 for x in starts),
                  sum(30000 <= x <= 600000 for x in starts), sum(x > 600000 for x in starts),
                  sum(x < 0 for x in decisions), sum(x < 0 for x in began),
                  sum(x < -15000 for x in decisions), sum(x < 15000 for x in decisions),
                  kept, len(links.keys() & revised.keys())-kept, len(links.keys()-revised.keys()),
                  len(revised.keys()-links.keys()))
            for tag in (day+"a", day+"b"):
                group = [d for b, d in zip(links, decisions) if b.tag == tag]
                print("B", pr, tag, "future/total", sum(x < 0 for x in group), len(group))
    for name, pairs in (("all", all_pairs), ("outside", invalid), ("future", future)):
        print(name, "distinct B,A links and B events", len(pairs), len({b for b, a in pairs}))
        for day in ("182", "186"):
            group = [(b, a) for b, a in pairs if b.tag[:3] == day]
            print(day, name, "links, B, A", len(group), len({b for b, a in group}),
                  len({a for b, a in group}))
    print("distinct future links if A moved -15/0/+15 s", *map(len, late_by_margin.values()))


def compare_origins(tags, path):
    """Additional comparison with 2020 minute counts, independent of forecast selection."""
    import rdata

    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"):
        raise ValueError("Check 2020 minute table checksum")
    frame = rdata.read_rda(path)["mtab"]
    print("tag bins measured offset_s starts attach[covered,hits] recording[covered,hits] "
          "common[n,attach_hits,recording_hits]")
    for tag in ON:
        rows = frame[frame.Tag_ID == "sw17_"+tag]
        day = datetime.strptime("2017"+tag[:3], "%Y%j").replace(tzinfo=timezone.utc)
        attachment = round(day.timestamp()*1000)+clock(ON[tag])
        counts = {}
        for utc, elapsed, n in zip(rows.Start_UTC, rows.sfromtot, rows.nBUZZ):
            t = ms(utc)
            if t-ms(elapsed) != attachment+DELTA[tag] or t in counts:
                raise ValueError(f"Check origin {tag}")
            if not math.isnan(n) and (n < 0 or int(n) != n):
                raise ValueError(f"Check start count {tag}")
            counts[t] = None if math.isnan(n) else int(n)
        ticks = sorted(counts)
        if not ticks or any(b-a != 60000 for a, b in zip(ticks, ticks[1:])):
            raise ValueError(f"Check minute spacing {tag}")
        base = min(counts)

        def locate(b, delta):
            t = attachment + b.start-clock(ON[tag]) + delta
            k = base + (t-base)//60000*60000
            return k if counts.get(k) is not None else None

        def hits(bins):
            return sum(min(counts[t], n) for t, n in Counter(bins).items() if t is not None)

        a = [locate(b, 0) for b in tags[tag]]
        r = [locate(b, DELTA[tag]) for b in tags[tag]]
        both = [(u, v) for u, v in zip(a, r) if u is not None and v is not None]
        print(tag, len(counts), sum(n is not None for n in counts.values()), DELTA[tag]//1000,
              len(a), len(a)-a.count(None), hits(a), len(r)-r.count(None), hits(r), len(both),
              hits(u for u, _ in both), hits(v for _, v in both))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--minutes", type=Path, help="Optional 2020 mtab/etab release; needs rdata")
    args = parser.parse_args()
    tags = load(args.archive)
    audit(tags, args.details)
    if args.minutes:
        compare_origins(tags, args.minutes)
