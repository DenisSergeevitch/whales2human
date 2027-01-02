"""Forward timing of original dc annotations on Norwegian search trains."""
import csv
import gzip
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from math import log2
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "dc-blackfish-audit/extract"
GROUPS = ["241a 241b", "243a", "244a 245a", "248b", "250a", "253a 253b 253c 254a",
          "255b 255c 255d", "259a 259b"]
GROUP = {tag: i for i, tags in enumerate(GROUPS) for tag in tags.split()}
PARTNER = {}
for i in (0, 2, 6, 7):
    a, b = GROUPS[i].split()[:2]
    PARTNER[a] = b
    PARTNER[b] = a


def table(label, digest):
    f = ROOT / f"s2648r_audit_{label}.csv.gz"
    assert sha256(f.read_bytes()).hexdigest() == digest
    with gzip.open(f, "rt") as fp:
        yield from csv.DictReader(fp)


def load():
    dc = defaultdict(dict)
    n = 0
    for r in table("dw", "17da3e260e2b504f2e50ad8a3574f667570c0ee73e7ef6c9f4ec541ba1580f60"):
        if r["label_orig"] == "dc":
            n += 1
            assert r["ind"].startswith("sw19_")
            tag = r["ind"][-4:]
            s = round(1000 * float(r["GMTtime"]))
            dc[tag][s] = "buzz" in r["notes"].lower()
    assert n == 186 and set(dc) == set(GROUP)
    raw = defaultdict(list)
    invalid = 0
    for r in table("rc_buzz", "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"):
        tag = r["ind"][-4:]
        if tag not in dc or not r["ind"].startswith("sw19_"):
            continue
        try:
            s, d = [round(1000 * float(r[k])) for k in ("GMTtime", "duration")]
            if d<=0:
                raise ValueError
        except (ValueError, OverflowError):
            invalid += 1
            continue
        raw[tag, r["label"]].append((s, s+d))
    marks = {}
    for key, entries in raw.items():
        spans = []
        for x, y in sorted(entries):
            if spans and spans[-1][1]>=x:
                spans[-1] = (spans[-1][0], max(y, spans[-1][1]))
            else:
                spans.append((x, y))
        marks[key] = spans
    print("DC marks", n, "unique", sum(map(len, dc.values())), "invalid RC or BUZZ", invalid)
    return dc, marks


class History:
    def __init__(self, tag, dc, marks):
        self.tag = tag
        self.dc = sorted(dc[tag])
        self.rc = marks[tag, "RC"]
        self.bz = marks[tag, "BUZZ"]
        self.on = [x for x, _ in self.bz]
        self.off = [y for _, y in self.bz]
        self.first = min(self.rc[0][0], self.on[0])
        self.end = max(self.rc[-1][1], self.off[-1])

    def reason(self, s, own):
        if self.first > s-300000:
            return "short history"
        j = bisect_left(self.rc, (s,))-1
        if j<0 or self.rc[j][0]>s-5000 or self.rc[j][1]<s:
            return "no RC"
        if bisect_left(self.on, s+2000)>bisect_right(self.off, s-10000):
            return "already buzzing"
        if bisect_left(self.dc, s+(0 if own else 2000))>bisect_left(self.dc, s-30000):
            return "near DC"

    def features(self, s):
        i = bisect_right(self.off, s)
        elapsed = min(300000, s-self.off[i-1]) if i else 300000
        count = bisect_left(self.on, s)-bisect_left(self.on, s-300000)
        active = 0
        for j in range(bisect_left(self.rc, (s,))-1, -1, -1):
            a, b = self.rc[j]
            if b<=s-300000:
                break
            active += min(s, b)-max(s-300000, a)
        return log2(1+elapsed/1000), count, active/60000

    def matches(self, s):
        k = bisect_left(self.rc, (s,))-1
        age = s-self.rc[k][0]
        target = self.features(s)
        options = []
        for a, b in self.rc[:k]:
            u = a+age
            if u<=s-300000 and u<=b and not self.reason(u, False):
                cost = sum(abs(x-y) for x, y in zip(target, self.features(u)))
                options.append((cost, -u))
        return [-u for _, u in sorted(options)[:10]]

    def y(self, s, delay):
        return int(bisect_left(self.on, s+32000)>bisect_left(self.on, s+2000+delay))


@dataclass
class Case:
    sender: str
    recipient: str
    s: int
    note: bool
    controls: list
    y: int
    hits: int

    def stamp(self):
        return f"{self.sender}/{self.recipient}/{self.s}/{self.y}/{self.hits}/"+",".join(map(str, self.controls))

    def outputs(self):
        p = (self.hits+1)/(len(self.controls)+2)
        return [self.y, p]+[(guess-self.y)**2 for guess in (p, p+.15*(1-p), .85*p)]


def collect(dc, histories, paired=False, shift=0, delay=0, verbose=False):
    cases = []
    count = Counter()
    for tag in sorted(dc):
        if paired and tag not in PARTNER:
            continue
        x = histories[PARTNER[tag] if paired else tag]
        for original, note in sorted(dc[tag].items()):
            count["available"] += 1
            reason = histories[tag].reason(original, True)
            if reason:
                count["A "+reason] += 1
                continue
            s = original+shift
            if paired and (reason := x.reason(s, False)):
                count["B "+reason] += 1
                continue
            if x.end<s+32000:
                count["censored"] += 1
                continue
            controls = x.matches(s)
            if len(controls)<5:
                count["few matches"] += 1
                continue
            count["scored"] += 1
            cases.append(Case(tag, x.tag, s, note, controls, x.y(s, delay),
                              sum(x.y(u, delay) for u in controls)))
    if verbose:
        print("Paired" if paired else "Same tag", dict(count))
        print("Digest", sha256("\n".join(sorted(c.stamp() for c in cases)).encode()).hexdigest())
        usage = Counter((c.recipient, u) for c in cases for u in c.controls)
        print("Control links", sum(usage.values()), "distinct", len(usage),
              "maximum reuse", max(usage.values(), default=0))
    return cases


def score(label, cases, verbose=False):
    summary = []
    for key in sorted({GROUP[c.sender] for c in cases}):
        rows = [c for c in cases if GROUP[c.sender]==key]
        metrics = list(map(mean, zip(*(c.outputs() for c in rows))))
        summary.append(metrics)
        if verbose:
            days = sorted({datetime.fromtimestamp((c.s+2000)/1000, timezone.utc).date() for c in rows})
            print(GROUPS[key][:3], len(rows), sum(c.y for c in rows),
                  *[f"{q:.6f}" for q in metrics], *days)
    if not summary:
        print(label, "no support")
        return
    print(label, "n, hits, groups, wins", len(cases), sum(c.y for c in cases), len(summary),
          sum(int(m[3]<m[2]) for m in summary),
          "outcome p ordinary increase decrease", *[f"{mean(v):.6f}" for v in zip(*summary)])
    if verbose:
        for now in (0, 1):
            rows = [c for c in cases if c.y==now]
            if rows:
                c = min(rows, key=lambda r: r.outputs()[1])
                print("Example tag target ms outcome control hits controls", c.stamp())


def main():
    dc, marks = load()
    hs = {k: History(k, dc, marks) for k in dc}
    for paired, label in [(False, "own"), (True, "other")]:
        rows = collect(dc, hs, paired, verbose=True)
        score(label, rows, True)
        score("wait five more seconds", collect(dc, hs, paired, delay=5000))
        if paired:
            for shift in (-5000, 5000):
                score(f"shift A {shift} ms", collect(dc, hs, paired, shift=shift))
        else:
            score("no buzz note", [c for c in rows if not c.note])
            for i, tags in enumerate(GROUPS):
                score("omit "+tags[:3], [c for c in rows if GROUP[c.sender]!=i])


if __name__ == "__main__":
    main()
