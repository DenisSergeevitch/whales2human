"""Do longer codas have shorter gaps in Caribbean recordings outside S01? See longer-faster-transfer-plan.md.

  python -I longer_faster_transfer.py rsos211737_si_002.xlsx DominicaCodas.csv --count | --control | --develop | --score

Rows, date rule, slope, sign-flip test and verdict come unchanged from longer_faster.py (T-1298). Needs NumPy, SciPy and openpyxl.
Only --score relates tempo to click count in the new recordings. --control shuffles tempo within every date first.
"""
import collections
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np
import openpyxl
import scipy.stats

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("longer_faster", HERE / "longer_faster.py")
lf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lf)

SHA = ["0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]
PLACES = ("DOM", "MAR", "SLU")


def caribbean(path):
    """Rows (place, None, date, gaps, unit) of sheet FULL outside 2005-2016, with T-1298's row rules."""
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True)["FULL"].iter_rows(values_only=True)
    head = {str(name): i for i, name in enumerate(next(sheet))}
    out, blank = [], []
    for r in sheet:
        if 2005 <= int(r[head["Year"]]) <= 2016:
            continue
        gaps = [float(r[head[f"ICI{k}"]] or 0) for k in range(1, 41)]
        gaps = [g for g in gaps if g > 0]
        n = int(r[head["NumClicks"]])
        if 3 <= n <= 10 and len(gaps) == n - 1:
            place = r[head["LocName"]]
            date = tuple(int(r[head[k]]) for k in ("Year", "Month", "Day"))
            (out if place else blank).append((place, None, date, gaps, str(r[head["FVUnit"]])))
    return out, blank


def screened(rows):
    """Leave out a coda that equals another coda of its place and date with one inner click missing."""
    days, keep = collections.defaultdict(lambda: collections.defaultdict(list)), []
    for r in rows:
        days[r[0], r[2]][len(r[3])].append(r[3])
    merged = {}
    for r in rows:
        k = len(r[3])
        key = r[0], r[2], k
        if key not in merged:
            longer = days[r[0], r[2]].get(k + 1, [])
            merged[key] = np.array([g[:i] + [g[i] + g[i + 1]] + g[i + 2:] for g in longer for i in range(k)])
        m = merged[key]
        if not len(m) or not (np.abs(m / np.array(r[3]) - 1) <= .1).all(1).any():
            keep.append(r)
    return keep


def interval(b):
    half = scipy.stats.t.ppf(.975, len(b) - 1) * b.std(ddof=1) / len(b) ** .5
    return b.mean() - half, b.mean() + half


def reading(result):
    """The outcome named in the plan."""
    down = {k for k in PLACES if result[k][3] <= .05 and result[k][0] < 0}
    if any(result[k][3] <= .05 and result[k][0] > 0 for k in PLACES):
        return "reversed somewhere"
    if len(down) == 3:
        return "transfers"
    if down == {"DOM"}:
        return "Dominica only"
    if "DOM" not in down and interval(result["DOM"][2])[0] > -.5:
        return "not repeated in Dominica"
    return "unresolved"


def missed(groups, rng, rate):
    """Shuffled tempo, then one inner click of a share of codas goes unmarked: same span, one gap fewer."""
    out = {}
    for name, days in groups.items():
        out[name] = []
        for x, y in days:
            gaps, y = np.exp(x).round(), rng.permutation(y)
            hit = (rng.random(len(y)) < rate) & (gaps > 2)
            out[name].append((np.log(gaps - hit), y + np.log(gaps / (gaps - hit))))
    return out


def control(groups, spread, rng, worlds=400):
    """Power with dates that differ as much as those of EC1 in T-1298, and the slope made by missed clicks."""
    for b in (0, -.2, -.4, -.6, -.8, -.9, -1.03):
        seen = collections.Counter()
        for _ in range(worlds):
            world = {k: [(x, rng.permutation(y) + (b + rng.choice(spread)) * x) for x, y in v] for k, v in groups.items()}
            seen[reading(lf.test(world, rng, draws=2000))] += 1
        print(f"planted {b:+.2f}: " + ", ".join(f"{k} {v / worlds:.3f}" for k, v in seen.most_common()), flush=True)
    for rate in (0, .02, .05, .1, .2, .4):
        v = [[np.mean([lf.slope(x, y) for x, y in d]) for d in missed(groups, rng, rate).values()] for _ in range(100)]
        print(f"inner click unmarked in {rate:.0%} of codas, tempo shuffled: mean slope " + ", ".join(f"{k} {m:+.2f}" for k, m in zip(groups, np.mean(v, 0))), flush=True)


def by_unit(rows):
    """Mean slope over units, each date going to its commonest unit and an unknown unit standing alone."""
    units = collections.defaultdict(list)
    for (_place, date), v in sorted(group(rows).items()):
        days = usable(v)
        if days:
            unit = collections.Counter(r[4] for r in v).most_common(1)[0][0]
            units[date if unit == "UNK" else unit].append(lf.slope(*days))
    return np.array([np.mean(v) for v in units.values()])


def group(rows):
    out = collections.defaultdict(list)
    for r in rows:
        out[r[0], r[2]].append(r)
    return out


def usable(v):
    """T-1298's date rule for one place and date."""
    n = np.array([len(r[3]) for r in v])
    if len(n) >= 20 and len(n) - collections.Counter(n).most_common(1)[0][1] >= 5:
        return np.log(n), np.log([np.mean(r[3]) for r in v])


def show(title, groups, rng):
    result = lf.test(groups, rng)
    lf.show(title, result)
    for k, r in result.items():
        print("   {} 95% interval over dates {:+.3f} to {:+.3f}".format(k, *interval(r[2])))
    return result


def main():
    for path, digest in zip(sys.argv[1:3], SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    rng = np.random.default_rng(lf.SEED)
    rows, blank = caribbean(sys.argv[1])
    groups = lf.by_day(rows)
    old = [r for r in lf.load([sys.argv[2]])[0] if r[0] == "EC1"]
    if "--count" in sys.argv:
        days = {k: v for k, v in group(rows).items() if usable(v)}
        print(f"rows {len(rows)}, without a place {len(blank)}, usable dates by place", dict(collections.Counter(k[0] for k in days)))
        print("tested:", {k: (len(v), sum(len(x) for x, _ in v)) for k, v in groups.items()}, "dates, codas")
        for place in PLACES:
            unit = collections.Counter(collections.Counter(r[4] for r in v).most_common(1)[0][0] for k, v in days.items() if k[0] == place)
            print(f"  {place}: years", dict(collections.Counter(k[1][0] for k in days if k[0] == place)), " units", dict(unit))
    if "--control" in sys.argv:
        b = np.array([lf.slope(x, y) for x, y in lf.by_day(old)["EC1"]])
        control(groups, b - b.mean(), rng)
    if "--develop" in sys.argv:
        show("S01, EC1, as published", lf.by_day(old), rng)
        kept = screened(old)
        print(f"\nscreen leaves {len(kept)} of {len(old)} codas")
        show("S01, EC1, without codas that look like another one with a missed click", lf.by_day(kept), rng)
    if "--score" in sys.argv:
        result = show("MAIN, slope within the date", groups, rng)
        print(f"\nREADING: {reading(result)}")
        lf.show("rank correlation within the date", lf.test(groups, rng, lf.spearman))
        show("without five-click codas", lf.by_day(rows, skip=5), rng)
        show("without the last gap", lf.by_day(rows, last=False), rng)
        kept = screened(rows)
        print(f"\nscreen leaves {len(kept)} of {len(rows)} codas")
        show("without codas that look like another one with a missed click", lf.by_day(kept), rng)
        show("from 2018 on", lf.by_day([r for r in rows if r[2][0] >= 2018]), rng)
        show("2018 files without a place counted as Dominica", lf.by_day(rows + [("DOM",) + r[1:] for r in blank]), rng)
        b = by_unit([r for r in rows if r[0] in PLACES])
        print(f"\nunits weighted equally: {len(b)} units, {b.mean():+.3f}, below zero {np.sum(b < 0)}")


if __name__ == "__main__":
    main()
