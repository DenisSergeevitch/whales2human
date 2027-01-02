"""Post hoc. The ±5 s check, age of the train and earlier search reuse."""
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import runpy

base = runpy.run_path(str(Path(__file__).with_name("count.py")))
History, collect, score = (base[k] for k in ("History", "collect", "score"))
dc, marks = base["load"]()
hs = {tag: History(tag, dc, marks) for tag in dc}

counts = Counter()
for tag, x in hs.items():
    for s in x.dc:
        near = [(a, b) for a, b in x.rc if a<=s+5000 and b>=s-5000]
        if any(a<=s-5000 and b>=s for a, b in near):
            counts["full five seconds"] += 1
        elif any(a<=s<=b for a, b in near):
            counts["covers point, short"] += 1
            if any(a==s for a, b in near):
                counts["of these start exactly at dc"] += 1
        elif any(a<s for a, b in near):
            counts["recent only or nearby both sides"] += 1
        elif near:
            counts["later only"] += 1
        else:
            counts["neither"] += 1
print("RC annotation at dc", counts)
for paired in (False, True):
    cases = collect(dc, hs, paired)
    labels, blocks = Counter(), defaultdict(list)
    for c in cases:
        x = hs[c.recipient]
        for u in c.controls:
            labels[c.recipient, bisect_left(x.rc, (u,))-1] += 1
            blocks[c.recipient].append(u)
    components = 0
    for times in blocks.values():
        ordered = sorted(times)
        components += 1+sum(b-a>=30000 for a,b in zip(ordered, ordered[1:]))
    print("A to B" if paired else "Same", "searches reused", len(labels), "distinct of",
          sum(labels.values()), "max uses", max(labels.values()), "disjoint time components", components)
    print("Equal cases outcome, p and three Brier errors",
          *[round(mean(v), 6) for v in zip(*(c.outputs() for c in cases))])

# Keep a continuous pre-cue RC and vary how much of it is required.
class Alternative(History):
    def reason(self, s, own):
        result = super().reason(s, own)
        if result and result != "no RC":
            return result
        j = bisect_left(self.rc, (s,))-1
        if j<0 or self.rc[j][0]>s-self.age or self.rc[j][1] < s+self.extension:
            return "no RC"
        if bisect_left(self.on, s+2000)>sum(x<=s-10000 for x in self.off):
            return "already buzzing"
        if bisect_left(self.dc, s+(0 if own else 2000))>bisect_left(self.dc, s-30000):
            return "near DC"


for age, extension in [(1, 0), (1000, 0), (2000, 0), (5000, 0), (10000, 0), (5000, 2000)]:
    Alternative.age, Alternative.extension = age, extension
    alt = {tag: Alternative(tag, dc, marks) for tag in dc}
    cases = collect(dc, alt)
    represented = Counter(base["GROUP"][c.sender] for c in cases)
    print("Age ms", age, "extension ms", extension, "groups with three", sum(k>=3 for k in represented.values()))
    score("same tag", cases)
    if (age, extension)==(5000, 0):
        assert [c.stamp() for c in cases] == [c.stamp() for c in collect(dc, hs)]
print("Three groups meeting the initial support level only")
cases = collect(dc, hs)
groups = Counter(base["GROUP"][c.sender] for c in cases)
score("same tag", [c for c in cases if groups[base["GROUP"][c.sender]]>=3])

# If a control is 300 to 332 s back, its outcome may enter the current
# 300 s matching history. Repeat with a fully separated control horizon.
print("Selected controls potentially touching the recent history",
      sum(c.s-u<332000 for c in cases for u in c.controls))


class Separated(History):
    def matches(self, s):
        k = bisect_left(self.rc, (s,))-1
        age = s-self.rc[k][0]
        target = self.features(s)
        options = []
        for a, b in self.rc[:k]:
            u = a+age
            if u<=s-332000 and u<=b and not self.reason(u, False):
                cost = sum(abs(x-y) for x, y in zip(target, self.features(u)))
                options.append((cost, -u))
        return [-u for _, u in sorted(options)[:10]]


sep = {k: Separated(k, dc, marks) for k in dc}
score("332 s separation", collect(dc, sep))
