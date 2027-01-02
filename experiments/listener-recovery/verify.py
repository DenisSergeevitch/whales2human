"""Second reader. Uses integer grid boundaries and scalar, nested means."""
import calendar
import csv
import math
import re
import time
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import ttest_1samp

here = Path(__file__).resolve().parent
report = (here/"results.txt").read_text().splitlines()


def require(test, why):
    if not test:
        raise ValueError(why)


def load(filename):
    with (here.parent/filename).open() as f:
        return list(csv.DictReader(f))


def match(name, values, control):
    row = next(s for s in report if s.startswith(name+" groups="))
    nums = [float(s) for s in re.findall(r"-?\d+\.?\d*", row.replace("CI95","CI"))]
    a = np.array(values, float)*100
    p = np.array(control, float)*100
    ci = ttest_1samp(a, 0).confidence_interval()
    prob = ttest_1samp(a, 0, alternative="greater").pvalue
    omit = [np.delete(a, j).mean() for j in range(len(a))]
    actual = [len(a), a.mean(), ci.low, ci.high, prob, p.mean(), min(omit), max(omit)]
    require(np.allclose(nums, actual, atol=.00005001, rtol=0), (name, nums, actual))
    require(abs(prob-nums[4]) < .00000051, name)
    print(name, "matched", len(a), "groups, pp %.6f" % a.mean())


def epoch(file):
    return calendar.timegm(time.strptime(file.split(".")[1], "%Y%m%dT%H%M%SZ"))


def maine():
    cases = []
    for year in ("2022", "2024"):
        stem = "slow-listeners/"+year+"-"
        lengths = {r["recording"]:int(r["seconds"]) for r in load(stem+"recordings.csv")}
        seen = defaultdict(list)
        for r in load(stem+"bouts.csv"):
            seen[r["recording"]].append(Decimal(r["begin"]))
        for r in load(stem+"listeners.csv"):
            if r["who"] == "listener":
                f = r["recording"]
                for s in seen[f]:
                    if 60 <= s <= lengths[f]-60 and not any(0 < s-k <= 90 for k in seen[f]):
                        cases.append((f, lengths[f], s, r["clicks_in_5s"]))
    west = [(r["recording"], int(r["seconds"]), Decimal(r["begin"]), r["clicks_in_5s"])
            for r in load("slow-listeners-gulf/cases.csv") if r["who"] == "listener"
            and 60 <= Decimal(r["begin"]) <= int(r["seconds"])-60]
    east_days = set()
    for name, panel in (("entrance", cases), ("interior", west), ("interior-disjoint", west)):
        by = defaultdict(list)
        for f, length, s, seq in panel:
            start = epoch(f)
            dates = set(range(start//86400, (start+length-1)//86400+1))
            if s < 70 or (f.startswith("AMAR370") and start+length >= epoch("x.20250412T042100Z")):
                continue
            if name == "entrance":
                east_days.update(dates)
            if name == "interior-disjoint" and dates & east_days:
                continue
            require(start//604800 == (start+length-1)//604800, "check crossed week")
            b = "".join("0" if c in "01" else "1" for c in seq)
            out = []
            for shift in (0, 30, 60):
                ms = int((s-shift)*1000)
                pre, post = ms//5000, (ms+5499)//5000
                out.append(int(b[pre-2:pre] == "11" and b[post:post+4] in ("0010","0001","0011")))
            by[start//604800].append(out)
        weeks = [np.array(v) for _, v in sorted(by.items())]
        sums = np.vstack(weeks).sum(axis=0)
        print(name, len(np.vstack(weeks)), "events", *sums)
        means = [list(map(mean, zip(*a.tolist()))) for a in weeks]
        match(name, [x-y for x,y,z in means], [y-z for x,y,z in means])


def gulf():
    ignore = {r["call"] for r in load("after-a-call/looks.csv") if r["eye"] == "not"}
    dates, training, quiet = defaultdict(set), set(), []
    values = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in load("gulf-mended/after-a-call/listeners.csv"):
        e, k = r["encounter"], r["what"]
        s = Decimal(r["moment"])
        dates[e].update(range(int((s-1200)//86400), int((s+1200)//86400)+1))
        if r["training"] == "1":
            training.add(e)
        if r["call"] in ignore or r["own_ms"] or not r["delay"] or k not in ("bout","120 s before","quiet"):
            continue
        a,b,c,d,u,v = [float(r[f]) for f in ("strength","last","age","before","next","way")]
        if not math.isfinite(u+v):
            continue
        z = [.35*a+.441*b-.407-.335*abs(d)+math.log(c)*.05-u,
             abs(d-v)+.042*a-.006*b-.004*math.log(c)-.377*abs(d)-.194,
             v-d+.072-.05*a-.002*b+.015*math.log(c)+.094*abs(d)]
        if e in training:
            if k == "quiet":
                quiet.append(z)
        else:
            values[e][k][s].append(z)
    connected = []
    for e, span in dates.items():
        span.update(range(min(span), max(span)+1))
        related = [group for group in connected if any(dates[k]&span for k in group)]
        for group in related:
            connected.remove(group)
        connected.append({e}.union(*related))
    keep = {e for e,m in values.items() if m["bout"] and m["120 s before"] and len(m["quiet"])>=5}
    require(len(quiet) == 1322 and len(keep) == 47, "reference")
    for j,name in enumerate(("weak","turn","sink")):
        cut = sorted(r[j] for r in quiet)[(9*len(quiet)-1)//10]
        rates = {}
        for e in keep:
            def rate(key):
                return mean(Fraction(sum(z[j]>cut for z in lines),len(lines))
                            for lines in values[e][key].values())
            rates[e] = (rate("bout")-rate("quiet"),rate("120 s before")-rate("quiet"))
        for exclude in (False, True):
            groups = [a&keep for a in connected if a&keep and not (exclude and a&training)]
            changes, leads = [[mean(rates[e][i] for e in a) for a in groups] for i in (0,1)]
            match(name+("-no-overlap" if exclude else ""), changes, leads)


if __name__ == "__main__":
    maine()
    gulf()
