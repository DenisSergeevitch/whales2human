"""Post-plan support audit only. No scored decision or model fit.

Use T-865 readers from the repository root. Read only the FLAC metadata
after verifying each checksum. For each B, access a single anonymous
cluster-end bit after its cutoff, with the archived role, block and
duplicate annotations fixed throughout. No return outcomes are assigned.
"""
from collections import Counter, defaultdict
from copy import copy
from hashlib import sha256
from pathlib import Path
import sys

EXP = Path("experiments").resolve()
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


def duration(root, unit):
    lines = (EXP/"missed-codas"/"inputs.sha256").read_text().splitlines()
    hashes = {name: h for h, name in (ln.split() for ln in lines)}
    rel = "S04/"+unit+".flac"
    data = (root/rel).read_bytes()
    if sha256(data).hexdigest() != hashes[rel]:
        raise ValueError(rel)
    assert data[:4] == b"fLaC" and data[4] & 127 == 0
    v = int.from_bytes(data[18:26], "big")
    hz, samples = v >> 44, v % (2**36)
    assert hz == 60000
    return (samples*L.SEC)//hz


def exposure(rows, b, e):
    return any(b-L.SEC < r.start <= b and r.focal == 0 and
               any(b <= x <= e for x in r.clicks) for r in rows)


def challenge(rows, origin, t, date):
    # No actual later starts. Keep retrospective masks and truncate reaches.
    pre = []
    for r in rows:
        a = copy(r)
        a.reach = min(t, a.reach)
        pre.append(a)
    def included(rs):
        iv, _ = L.build_intervals(rs, date)
        return any(w[1] == origin.end and w[2] > 4*L.SEC for w in iv)

    assert not included(pre)
    # Add an anonymous support mark one clock tick beyond the landmark.
    fake = L.Row()
    fake.unit, fake.tag, fake.line = origin.unit, origin.tag, -1
    fake.focal = fake.block = None
    fake.start = fake.reach = t+1
    fake.flag = False
    assert included(pre+[fake])


def assess(root, early):
    if early:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    else:
        rows, dates = M.load(root), M.DATES
    L.flag_duplicates(rows, dates)
    L.log = lambda *a: None
    units = defaultdict(list)
    for r in rows:
        units[r.unit].append(r)
    counts = defaultdict(Counter)
    for u, rr in sorted(units.items()):
        if all(r.focal is None for r in rr):
            continue
        rr.sort(key=lambda r: (r.start, r.line))
        spans, cl = [], {}
        for r in rr:  # No roles used for cluster limits.
            if not spans or r.start > spans[-1][1]+30*L.SEC:
                spans.append([r.start, r.reach])
            spans[-1][1] = max(spans[-1][1], r.reach)
            cl[r.line] = spans[-1]
        stop = None if early else duration(root, u)
        for j, o in enumerate(rr):
            if o.focal != 1 or not o.complete:
                continue
            e, b = o.end, o.start
            t = e+4*L.SEC
            prefix = [r for r in rr if r.start <= t]
            if sum(r.focal == 1 and r.complete and r.end == e for r in prefix) != 1:
                continue
            if any(r.focal == 1 for r in prefix[j+1:]):
                continue
            if any(r.block is not None and r.block <= t and r.reach+7*L.SEC >= e
                   for r in prefix):
                continue
            if any(r.flag and r.reach >= e-60*L.SEC for r in prefix):
                continue
            challenge(prefix, o, t, dates)
            start, end = cl[o.line]
            c = counts[dates[o.tag], end > t]
            d = e-b+L.SEC
            x, z = exposure(prefix, b, e), exposure(prefix, b-d, e-d)
            c.update(n=1, X=x, Z=z, completeZ=start <= b-d-L.SEC)
            if not early:
                c.update(through_t=stop >= t, through_next=stop >= t+L.SEC,
                         through_next_X=stop >= t+L.SEC and x)
            older = [r for r in prefix[:j] if r.focal == 1 and r.complete
                     and r.end < b and r.start >= start]
            if older:
                a = max(older, key=lambda w: (w.end, w.start, w.line))
                if a.start-L.SEC >= start:
                    c.update(prior=1, prior_X=x, prior_Z=z,
                             prior_overlap=exposure(prefix, a.start, a.end))
    fields = ["n", "X", "Z", "completeZ", "prior", "prior_X", "prior_Z", "prior_overlap"]
    if not early:
        fields.extend(["through_t", "through_next", "through_next_X"])
    print("day kept", *fields)
    for key, c in sorted(counts.items()):
        print(*key, *(c[f] for f in fields))
    for keep in (False, True):
        total = sum((v for (d, k), v in counts.items() if k == keep), Counter())
        print("all", keep, *(total[f] for f in fields))


if __name__ == "__main__":
    for panel in [True, False]:
        assess(Path(sys.argv[1]), panel)
