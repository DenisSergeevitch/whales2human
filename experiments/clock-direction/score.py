"""T-4035. Direction of short gaps in a previously studied component of S19A."""
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shifts import TAGS, GROUPS, evaluate
from laws import bound, cluster, independent, mean, sensitivity, tail


def report(name, rows, broad=False, grouped=False):
    laws = [r.broad if broad else r.primary for r in rows]
    variable = [r.tag for r, h in zip(rows, laws) if len(h) > 1]
    hist = independent(laws)
    assert hist.total() == prod(h.total() for h in laws)
    assert mean(hist) == sum(map(mean, laws))
    switches = sum(r.switches for r in rows)
    obs = sum(r.score for r in rows)
    wo, ow = sum(r.wo for r in rows), sum(r.ow for r in rows)
    shifts = sum(h.total() for r, h in zip(rows, laws) if r.switches)
    excess = obs-mean(hist)
    size = f"{float(100*excess/switches):+.4f}" if switches else "n/a"
    print(name, sum(r.marks for r in rows), len(rows), switches, wo, ow, obs,
          shifts, len(variable), len(set(variable)),
          f"{float(mean(hist)):+.5f}", f"{float(excess):+.5f}", size,
          f"{float(tail(hist, obs)):.8f}")
    if grouped:
        law = cluster(rows, grouped)
        assert mean(law) == mean(hist)
        print("  common rank tail, conservative upper",
              f"{float(tail(law, obs)):.8f}", f"{float(bound(law, obs)):.8f}")
    return hist


def main(path):
    rows = evaluate(path)
    print("mixed primary sizes", min(r.primary.total() for r in rows if r.switches),
          max(r.primary.total() for r in rows if r.switches))
    print("name marks blocks switches WO OW D shifts variable dates expected residual per100 tail")
    for tag in TAGS:
        report(tag, [r for r in rows if r.tag == tag])
    groups = {tag: key for key, tags in GROUPS.items() for tag in tags}
    for key, tags in GROUPS.items():
        report(key, [r for r in rows if r.tag in tags])
    report("broader", rows, broad=True)
    report("without061b", [r for r in rows if r.tag != "061b"])
    report("linked", [r for r in rows if r.tag in groups], grouped=groups)
    primary = report("primary", rows, grouped={t: t for t in TAGS})
    rates = list(sensitivity(primary, sum(r.switches for r in rows)))
    print("independent rejection null, positive, negative",
          *(f"{float(x):.10f}" for x in rates))
    print("positive and negative non-rejection", *(f"{float(1-x):.8g}" for x in rates[1:]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    main(sys.argv[1])
