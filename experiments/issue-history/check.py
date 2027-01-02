"""Recount via integer grid sets and monotone constraints. No study imports."""
import csv
import hashlib
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
with source.open(encoding="utf-8-sig") as f:
    rows = list(enumerate(csv.DictReader(f), 2))
# Seconds, copied from the S1821W deployment rows. All seven begin at 0.
ends = dict(zip("091a 097a 100a 103a 115b 133a 134a".split(),
                (31504, 23060, 20510, 22118, 2908, 22222, 13194)))
all_counts = Counter()
trace = hashlib.sha256()
for tag, stop in ends.items():
    c = Counter()
    starts = {i: round(Decimal(r["TsTo"])*1000000) for i, r in rows
              if r["Tag"] == "sw"+tag and r["Focal"] in ("1.0", "0.0")
              and 0 <= Decimal(r["TsTo"]) < stop}
    own = {i for i in starts if rows[i-2][1]["Focal"] == "1.0"}
    # A row arrives on its first grid point, earns a released anchor
    # five ticks later, and blocks the old clock for exactly five ticks.
    arrival = {i: (u+199999)//200000 for i, u in starts.items()}
    cant, can, targets = set(), set(), set()
    for i in own:
        k = arrival[i]
        cant.update(range(k, k+5))
        can.update(range(k+5, min(stop*5, starts[i]//200000+41)))
        targets.add(k-1)
    old = can-cant
    known, seen = set(), set()
    for t in sorted(can):
        past = set(range(t-4, t))
        bits = ''.join('1' if u in old else '0' for u in range(t-4, t+1))
        trace.update(f"{tag} {200000*t} {bits} {int(t in targets)}\n".encode())
        veto = (past & can)-old
        already = any(u-4 <= arrival[i] <= t-5 for u in veto for i in own)
        c.update(K=already, Ky=already and t in targets)
        c.update(ticks=1, y=t in targets, restored=t not in old, L=bool(veto),
                 Ly=bool(veto) and t in targets)
        hidden = {i for i, k in arrival.items() if 0 <= t-k < 5}
        cue = {i for i in hidden if 1 <= t-arrival[i] <= 3}
        if not cue:
            continue
        seen |= cue
        # Issued ticks eliminate W on a union. Each withheld tick with
        # an anchor needs at least one W unless a released W explains it.
        excluded = {i for i in hidden if any(arrival[i] <= u for u in past & old)}
        needs = []
        for u in veto:
            if not any(u-4 <= arrival[i] <= u for i in own-hidden):
                needs.append({i for i in hidden-excluded if arrival[i] <= u})
        assert not excluded & own and all(a & own for a in needs)
        known |= cue & excluded
        for a in needs:
            if len(a) == 1:
                known |= cue & a
        yes = any(a <= cue for a in needs)
        no = cue <= excluded
        assert not (yes and no)
        assert not yes or cue & own
        assert not no or not cue & own
        now = t in old or hidden == cue
        c.update(cue=1, past=yes or no, pastW=yes, now=now,
                 extra=(yes or no) and not now, bandW=bool(cue & own))
    c.update(known=len(known), seen=len(seen))
    print(tag, dict(c))
    all_counts.update(c)
print("trace", trace.hexdigest(), dict(all_counts))
