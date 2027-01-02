"""Reconstruct the frozen panels, then compare return scores with compatible words."""
import sys
from hashlib import sha256
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contractions
import trails
import views


def analyze(name, series, full=False, primary=False):
    observed = {d: trails.returns(s) for d, s in series.items()}
    n = sum(map(len, series.values()))
    k = sum(observed.values())
    print(name, "groups", len(series), "symbols", n, "triples", n-2*len(series), "returns", k)
    moments = {d: contractions.moments(seq) for d, seq in series.items()}
    mean = sum(m for _, m, _ in moments.values())
    variance = sum(v for _, _, v in moments.values())
    variable = sum(v > 0 for _, _, v in moments.values())
    print(f"day or chain: expected {float(mean):.6f} SD {sqrt(variance):.6f} variable {variable}")
    if full:
        daily = {d: trails.histogram(seq) for d, seq in series.items()}
        for d, h in daily.items():
            assert moments[d] == trails.moments(h)
        joint = trails.combine(daily.values())
        print("possible range", min(joint), max(joint))
        if primary:
            print("day   symbols  observed  expected   min   max   orders   excess without day")
            for d, h in daily.items():
                total, exp, _ = moments[d]
                rest = k-observed[d]-(mean-exp)
                print(d, f"{len(series[d]):4} {observed[d]:8} {float(exp):10.4f}",
                      f"{min(h):6} {max(h):4} {total:9} {float(rest):12.5f}")
            print("joint histogram sha256", sha256(str(sorted(joint.items())).encode()).hexdigest())
            p, power = trails.test(joint, k)
            print(f"upper tail {float(p):.9f} power at double weight {float(power):.9f}")
        else:
            print(f"daily upper tail {float(trails.test(joint, k)[0]):.9f}")
    local = [trails.histogram(s, width=10) for s in series.values()]
    restricted = trails.combine(local)
    _, m, v = trails.moments(restricted)
    print(f"blocks: expected {float(m):.6f} SD {sqrt(v):.6f} variable {sum(len(h)>1 for h in local)}",
          "range", min(restricted), max(restricted))
    if full:
        print(f"block upper tail {float(trails.test(restricted, k)[0]):.9f}")


if __name__ == "__main__":
    main, restored, clean = views.galapagos(sys.argv[1])
    analyze("S03 primary", main, True, True)
    analyze("S03 restored", restored, True)
    analyze("S03 clean", clean, True)
    panels = views.dominica(sys.argv[2])
    for name, days in zip(("pooled strict", "focal repeats", "focal restored", "focal chains"), panels):
        analyze("S19A "+name, days)
