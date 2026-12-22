"""Independent check for T-221 (w03_robustness.py). Second implementation.

Does NOT import w03_robustness.py or paired_starts.py. Re-reads paired-starts.csv
and re-derives the boundary curve, leave-one-out tables, overlap counts and the
rotation tail with a separately written rotation (explicit per-recording shift
enumeration), then asserts the decisive counts. Same analyst, same data: a
calculation check, not replication.

Usage:
    python3 -I experiments/w03_robustness_check.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    with (HERE / "paired-starts.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cj(rows, c):
    near = [r for r in rows if float(r["lag_ms"]) <= c]
    far = [r for r in rows if float(r["lag_ms"]) > c]
    return (sum(int(r["both_split"]) for r in near), len(near),
            sum(int(r["both_split"]) for r in far), len(far))


def rotation_tail(rows, c):
    # Independent rotation: build per-recording outcome lists, enumerate shifts.
    recs = {}
    for r in rows:
        recs.setdefault(r["recording"], []).append(
            (float(r["lag_ms"]) <= c, int(r["both_split"])))
    per = []
    for g in recs.values():
        n = len(g)
        shifted = []
        for s in range(n):
            tot = 0
            for i in range(n):
                if g[i][0]:
                    tot += g[(i - s) % n][1]
            shifted.append(tot)
        per.append(shifted)
    # enumerate the product of shifts
    combos = [[]]
    for opts in per:
        combos = [cb + [v] for cb in combos for v in opts]
    scores = [sum(cb) for cb in combos]
    obs = scores[0]
    near = sum(1 for r in rows if float(r["lag_ms"]) <= c)
    mean_s = sum(scores) / len(scores)
    tail = sum(1 for x in scores if x >= obs)
    return obs, near, mean_s, tail, len(scores)


def main():
    rows = load()
    fails = []

    def check(label, got, want):
        if isinstance(want, (int, tuple)):
            ok = got == want
        else:
            ok = abs(got - want) < 1e-3
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    print("Launch guards:")
    check("250 ms (j,n,fj,fn)", cj(rows, 250), (3, 4, 0, 15))
    check("300 ms (j,n)", cj(rows, 300)[:2], (3, 8))
    obs, near, mean_s, tail, total = rotation_tail(rows, 250)
    check("rotation observed", obs, 3)
    check("rotation near", near, 4)
    check("rotation mean", mean_s, 0.976)
    check("rotation tail", tail, 4)
    check("rotation total", total, 252)

    print("Boundary curve:")
    expect = {150: (1, 1, 2, 18), 200: (2, 3, 1, 16), 240: (3, 4, 0, 15),
              250: (3, 4, 0, 15),
              260: (3, 5, 0, 14), 300: (3, 8, 0, 11), 350: (3, 10, 0, 9),
              400: (3, 10, 0, 9), 500: (3, 13, 0, 6)}
    for c, e in expect.items():
        check(f"{c} ms", cj(rows, c), e)

    print("Leave-one-date-out (250 ms):")
    expect_d = {"2015-03-19": (3, 4), "2015-03-26": (1, 1),
                "2015-03-31": (3, 4), "2018-05-20": (2, 3)}
    for date, e in expect_d.items():
        sub = [r for r in rows if r["date"] != date]
        check(f"drop {date}", cj(sub, 250)[:2], e)

    print("Overlap (shared-call pair-pairs):")
    expect_ov = {"sw078a001_688": 0, "sw085a002_9376": 0, "sw085a003_20590": 3,
                 "sw090a001_587": 0, "sw140b_Coda_27": 2}
    tot = 0
    for rec, e in expect_ov.items():
        prs = [(r["earlier"], r["later"]) for r in rows if r["recording"] == rec]
        sh = sum(1 for i in range(len(prs)) for j in range(i + 1, len(prs))
                 if set(prs[i]) & set(prs[j]))
        check(f"{rec} shared", sh, e)
        tot += sh
    check("total shared", tot, 5)

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()
