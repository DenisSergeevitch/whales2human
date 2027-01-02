"""Two asynchronous recorders. Only the local sample rates must agree."""
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from math import exp, inf, sqrt
from pathlib import Path
from statistics import mean
import sys

PATH = Path(__file__).resolve().parent.parent / "ble-missing-middle" / "echo-pairs.csv"
DIGEST = "7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d"
BASE = (281, 868, 900, 32)  # horizontal metres, depths in metres, error per gap in samples
TESTS = {
    "main": BASE,
    "archive": (Fraction(89037, 1000), 868, 900, 32),
    "long": (320, 868, 900, 32),
    "equal": (281, 868, 868, 32),
    "2ms": (281, 868, 900, 64),
    "long+2ms": (320, 868, 900, 64),
}


def minimum_squared(u, v, h, k, error, rate=16000, speed=1500):
    """Infimum of horizontal separation squared for one proposed order.

    u,v are signed local gaps in samples. error bounds EACH GAP, not each
    peak. Requires upper endpoints shorter than the vertical two-way time.
    inf denotes impossible order. Use a strictly positive test baseline.
    """
    if min(h, k, rate, speed) <= 0 or error < 0:
        raise ValueError("invalid geometry or uncertainty")
    if min(u, v) + error <= 0:
        return inf
    if (u + error) * speed >= 2 * rate * h or (v + error) * speed >= 2 * rate * k:
        raise ValueError("outside short-gap domain")
    if abs(u - v) <= 2 * error:
        return 0
    if v < u:
        u, v, h, k = v, u, k, h
    x, y = u + error, v - error
    return max(0, Fraction((y*y - x*x) * (h*h*y*y - k*k*x*x), x*x*y*y))


def lower(u, v, h, k, error):
    return min(minimum_squared(s*u, s*v, h, k, error) for s in (-1, 1))


def reject(gaps, settings=BASE):
    b, h, k, error = settings
    if b <= 0:
        raise ValueError("baseline must be positive")
    return lower(*gaps, h, k, error) > b*b


def alternatives(gaps):
    u, v = gaps
    b, h, k, e = BASE
    x, y = sorted(map(abs, gaps))
    reversal = min(u, v) < -e and max(u, v) > e
    coarse = 2*(y-e) > 3*(x+e)
    smooth = y-e > (x+e) * (k/h) * exp(b/(2*k))
    return {"reversal": reversal, "ratio": coarse, "ratio+order": coarse or reversal,
            "exp": smooth, "exp+order": smooth or reversal,
            "local-orders": reject((abs(u), abs(v))), "main": reject(gaps)}


def rows():
    raw = PATH.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("unexpected T-3326 worksheet")
    table = list(csv.DictReader(StringIO(raw.decode("utf-8"))))
    assert len(table) == 134
    for i, (e, d) in enumerate(zip(table[::2], table[1::2]), 1):
        assert e["reference"] + d["reference"] == "ED"
        assert int(e["pair"]) == int(d["pair"]) == i
        assert all(e[k] == d[k] for k in ("day", "file384", "file705"))
    return table


def missing(r):
    return any(not v for k, v in r.items() if k.startswith("raw_"))


def gaps(r, source):
    a, b, c, d = (int(r[f"{source}_{k}_1"]) for k in "abcd")
    return b - a, d - c


def flanks(r, source):
    def fail(paths):
        for i, j in [(0, 1), (1, 2), (0, 2)]:
            a, b = sorted(int(r[f"{source}_{p}_{j}"]) - int(r[f"{source}_{p}_{i}"])
                          for p in paths)
            if 1385*(b-32) > 1415*(a+32):
                return True
        return False
    return fail("ab") and fail("cd")


def decoy(panel, source):
    for label in "DE":
        actual, rotated = [], []
        for day in sorted({r["day"] for r in panel}):
            a = [gaps(r, source) for r in panel if r["day"] == day and r["reference"] == label]
            n = len(a)
            if n > 1:
                actual.append(mean(map(reject, a)))
                rotated.append(mean(reject((a[i][0], a[(i+j) % n][1]))
                                    for j in range(1, n) for i in range(n)))
        print(f"  {label} on {len(actual)} nonsingleton dates: "
              f"{mean(actual):.2%} linked, {mean(rotated):.2%} shifted")


def file_check(panel, source):
    """Post-review sensitivity to the most concentrated unresolved D cases."""
    tracks = [r for r in panel if r["reference"] == "D"]
    files = sorted({r["file384"] for r in tracks})
    by_file = {f: [r for r in tracks if r["file384"] == f] for f in files}
    unresolved = {f: [r for r in group if not reject(gaps(r, source))]
                  for f, group in by_file.items()}
    focal = max(files, key=lambda f: len(unresolved[f]))
    picks = [int(r[f"{source}_a_1"]) for r in unresolved[focal]]
    excluded = {f: len(group)-len(unresolved[f]) for f, group in by_file.items()}
    others = [f for f in files if f != focal]
    print(f"  D by AMAR384 file: {len(files)} files, equal weight "
          f"{mean(excluded[f]/len(by_file[f]) for f in files):.2%} excluded")
    print(f"  {focal}: {excluded[focal]}/{len(by_file[focal])} excluded, "
          f"unresolved span {(max(picks)-min(picks))/16000:.6f} s" if picks
          else "  All D cases excluded")
    print(f"  Elsewhere: {sum(excluded[f] for f in others)}/"
          f"{sum(len(by_file[f]) for f in others)} excluded")


def report(panel, source, details):
    files = {(r["file384"], r["file705"]) for r in panel}
    days = sorted({r["day"] for r in panel})
    n = len(panel)//2
    print(f"{source}: {n} matches, {len(files)} file pairs, {len(days)} dates")
    outcomes = []
    for r in panel:
        g = gaps(r, source)
        row = {"flanks": flanks(r, source), **alternatives(g)}
        row.update({k: reject(g, opts) for k, opts in TESTS.items()})
        outcomes.append(row)
        if details:
            lo = sqrt(lower(*g, *BASE[1:]))
            bits = " ".join(k for k, failed in row.items() if failed)
            print(f"  {r['pair']}{r['reference']} {g} min_m={lo:.3f} exclusions: {bits}")
    print("  test          D   E      pp       leave-one-date-out     D/E by date")
    for name in outcomes[0]:
        counts, contrasts = [], []
        for day in days:
            cases = [(r["reference"], out[name]) for r, out in zip(panel, outcomes)
                     if r["day"] == day]
            d, e = (sum(v for side, v in cases if side == s) for s in "DE")
            counts.append((d, e))
            contrasts.append(Fraction(200*(d-e), len(cases)))
        total_d, total_e = map(sum, zip(*counts))
        avg = mean(contrasts)
        loo = [(sum(contrasts)-x)/(len(days)-1) for x in contrasts]
        print(f"  {name:12} {total_d:3} {total_e:3} {float(avg):7.2f}"
              f"    [{float(min(loo)):7.2f}, {float(max(loo)):7.2f}]      "
              + "  ".join(f"{d}/{e}" for d, e in counts))
        if name == "main":
            support = n >= 30 and len(files) >= 10 and len(days) >= 4
            passes = avg >= 50 and min(loo) > 0 and 10*total_e <= n
            verdict = "inconclusive" if not support else ("pass" if passes else "fail")
    print("  joint gate:", verdict)
    for test in ("ratio", "exp+order", "flanks"):
        for a, b in (("main", test), (test, "main")):
            extra = [r["pair"]+r["reference"] for r, v in zip(panel, outcomes)
                     if v[a] and not v[b]]
            print(f"  {a} excludes, {b} permits:", " ".join(extra) or "-")
    decoy(panel, source)
    file_check(panel, source)


if __name__ == "__main__":
    table = rows()
    excluded = {r["pair"] for r in table if missing(r)}
    common = [r for r in table if r["pair"] not in excluded]
    print("missing raw:", " ".join(r["pair"]+r["reference"] for r in table if missing(r)))
    print("matched comparisons by date (table, common)")
    for day in sorted({r["day"] for r in table}):
        print(day, *(sum(r["day"] == day for r in p)//2 for p in (table, common)))
    for panel, mode in ((table, "table"), (common, "table"), (common, "raw")):
        report(panel, mode, "--details" in sys.argv)
