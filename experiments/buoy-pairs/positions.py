"""Follow-up to the duration count. Print all fitted witnesses with --details."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import F, count, layout
from rays import E, stationary, two_locations, veto
from score import inputs, plants


def upper(gaps):
    windows = [(max(F(1,10**6),abs(g)-2*E),abs(g)+2*E) for g in gaps.values()]
    times = layout(windows)
    for a,b in windows:
        assert any(a <= t-u <= b for t in times for u in times)
    return times


def control(gaps, xyz):
    if veto(gaps, xyz):
        raise ValueError("moving control lost in depth check")


def analyse(p):
    low = count(p.gaps,p.positions)[0]
    high = upper(p.gaps)
    fixed = None
    new = low
    if p.reference() and low == 2:
        fixed = stationary(p)
        if veto(p.gaps,p.positions):
            new = 3
            assert fixed is None
    assert new <= len(high)
    return low,new,len(high),fixed,two_locations(p)


def show(panel):
    fixed_keys = [k for k,v in panel.items() if v[3]]
    print("bounds (original, refined, direct-only upper) and counts",
          sorted(Counter(v[:3] for v in panel.values()).items()))
    print("whole panel",len(panel),"same lower and direct upper",
          sum(v[1] == v[2] for v in panel.values()),
          "two distinct positions",sum(bool(v[4]) for v in panel.values()))
    print("stationary two",len(fixed_keys),"also distinct positions",
          sum(bool(panel[k][4]) for k in fixed_keys))
    if fixed_keys:
        spreads = [max(panel[k][3][-1].values())-min(panel[k][3][-1].values()) for k in fixed_keys]
        print("clock spread ms (min, max)",min(spreads)/1e6,max(spreads)/1e6)
    print("date cases old>=3 new>=3 fixed two-positions both omit-new>=3 omit-total")
    total = sum(v[1]>=3 for v in panel.values())
    for d in sorted(set(k[0] for k in panel)):
        take = [v for k,v in panel.items() if k[0]==d]
        refined = sum(v[1]>=3 for v in take)
        print(d,len(take),sum(v[0]>=3 for v in take),refined,
              sum(bool(v[3]) for v in take), sum(bool(v[4]) for v in take),
              sum(bool(v[3] and v[4]) for v in take), total-refined,len(panel)-len(take))


if __name__ == "__main__":
    rows, stations, _ = inputs()
    plants(stations,control)
    reference, all_cases = {}, {}
    for p in rows:
        k = p.group[2],p.group[0],*p.lines
        all_cases[k] = analyse(p)
        if p.reference():
            reference[k] = all_cases[k]
        if "--details" in sys.argv:
            print(k,all_cases[k])
    print("reference-compatible")
    show(reference)
    print("all (two-pulse search restricted to reference subset)")
    show(all_cases)
