"""POST HOC AFTER THE SECOND REVIEW: recount of rejudge.py in separate code.

Usage: python3 -I experiments/hear-overlap-crossview/recheck.py S19A.csv out/rejudge.txt --out DIR
Uses the csv reader, clock and matcher of check.py; imports neither run.py nor rejudge.py.
Recounts J1 (all four readings, with its own block draws), J2, J3, J5 and J6, compares every
count with rejudge.txt exactly and every interval end within 0.015, and writes DIR/recheck.txt.
J4 and J7 to J10 are not recounted here.
"""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check as C

# one clock per date: the listed tag is the zero of its date
ZERO = {"sw090a", "sw119a", "sw078c", "sw091a", "sw133a"}


def majority_view(c, lag, ts, ow):
    """Owners of the matched clicks, and the coda against the row that holds most of them."""
    got = [(x + lag, h) for x, h in ((x, C.nearest(ts, x + lag)) for x in c) if h is not None]
    n = {}
    for _, h in got:
        n[ow[h]] = n.get(ow[h], 0) + 1
    top = max(n, key=lambda q: n[q])
    own = [t for t, q in zip(ts, ow) if q == top]
    whole = all(C.within(own, x + lag) for x in c)
    alone = "missing" if not whole else "same" if len(own) == len(c) else "extended"
    foreign = [ts[h] for _, h in got if ow[h] != top]
    twice = [any(abs(t - f) <= 0.001 for t in own) for f in foreign]
    return n, alone, twice


def lag_of(c, ts):
    best, bc = 0, -1
    for z in sorted(range(-300, 301), key=lambda z: (abs(z), z)):
        s = sum(C.within(ts, x + z / 1000) for x in c)
        if s > bc:
            best, bc = z, s
    return best / 1000


def collect(rows):
    recs = []
    for a, b, role in C.PAIRS:
        o = C.offset(rows, a, b)
        for v, ref, oo in ((a, b, o), (b, a, -o)):
            ts, ow = C.ref_clicks(rows, ref, oo)
            res, st = C.judge(rows, v, ref, oo), C.status(rows, v)
            first = [r[2][0] - oo for r in rows.values() if r[0] == ref]
            for k, z in res.items():
                c = rows[k][2]
                dd, mm, yy = rows[k][1].split("-")
                t0 = c[0] if v in ZERO else c[0] + oo  # reference clock = view clock + oo
                e = dict(role=role, date=f"{yy}-{mm}-{dd}", st=st[k], n=len(c), z=z, alone=z, fix=z, one=False, twice=False,
                         block=(rows[k][1], int(t0 // 600)), cov=any(abs(f - c[0]) <= 30 for f in first))
                if z == "split":
                    n, alone, twice = majority_view(c, lag_of(c, ts), ts, ow)
                    if sum(m > 1 for m in n.values()) < 2:
                        e.update(one=True, alone=alone, twice=all(twice))
                    if all(twice):  # nothing foreign is left once double-listed clicks go home
                        size = sum(q == max(n, key=lambda q: n[q]) for q in ow)
                        m = sum(n.values())
                        e["fix"] = "missing" if m < len(c) or size < len(c) else "same" if size == len(c) else "extended"
                recs.append(e)
    return recs


def value(e, reading):
    if reading == "left-out" and e["one"]:
        return None
    return {"planned": e["z"], "left-out": e["z"], "rejudged": e["alone"], "dup-fix": e["fix"]}[reading] != "same"


def cell(recs, reading, st):
    x = [value(e, reading) for e in recs if e["st"] == st and e["z"] != "absent"]
    x = [y for y in x if y is not None]
    return (sum(x), len(x))


def show(c):
    return f"{c[0]}/{c[1]} {c[0] / c[1]:.3f}" if c[1] else "0/0 none"


def draws(recs, reading):
    bl = {}
    for e in recs:
        if e["z"] == "absent" or e["st"] == "near" or value(e, reading) is None:
            continue
        m = bl.setdefault(e["block"], [0, 0, 0, 0])
        j = 0 if e["st"] == "overlapping" else 2
        m[j] += value(e, reading)
        m[j + 1] += 1
    bl = list(bl.values())
    g = random.Random(7)
    d = []
    for _ in range(10000):
        s = [sum(z) for z in zip(*(g.choice(bl) for _ in bl))]
        if s[1] and s[3]:
            d.append(s[0] / s[1] - s[2] / s[3])
    d.sort()
    return d[int(0.025 * len(d))], d[int(0.975 * len(d))], len(bl), sum(m[1] > 0 for m in bl)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("rejudge")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    recs = collect(C.read(a.csv))
    txt = open(a.rejudge).read().split("\n")
    out, miss = [], []

    def exact(line):
        ok = line in txt
        out.append(("ok   " if ok else "DIFF ") + line)
        if not ok:
            miss.append(line)

    for role in ("held", "dev"):
        rr = [e for e in recs if e["role"] == role]
        for q in ("planned", "dup-fix", "rejudged", "left-out"):
            o, i = cell(rr, q, "overlapping"), cell(rr, q, "isolated")
            head = f"{role} {q} | {show(o)} | {show(i)} | {o[0] / o[1] - i[0] / i[1]:.4f} ["
            hit = [t for t in txt if t.startswith(head)]
            lo, hi, nb, no = draws(rr, q)
            ok = False
            if hit:
                x, y = hit[0][len(head):].split("]")
                l2, h2 = map(float, x.split(","))
                ok = abs(l2 - lo) <= 0.015 and abs(h2 - hi) <= 0.015 and y.split() == [str(nb), str(no)]
            out.append(("ok   " if ok else "DIFF ") + head + f"{lo:.4f}, {hi:.4f}] {nb} {no}")
            if not ok:
                miss.append(head)
    dates = sorted({e["date"] for e in recs})
    for dt in dates:
        for q in ("planned", "dup-fix", "rejudged", "left-out"):
            rr = [e for e in recs if e["date"] == dt]
            exact(f"{dt} {q} | {show(cell(rr, q, 'overlapping'))} | {show(cell(rr, q, 'isolated'))}")
    cnt = {}
    for e in recs:
        if e["one"]:
            key = f"{e['role']} {e['st']} {'double-listed' if e['twice'] else 'not-double-listed'} {e['alone']}"
            cnt[key] = cnt.get(key, 0) + 1
    for key in sorted(cnt):
        exact(f"{key} {cnt[key]}")
    for dt in dates:
        for s in ("overlapping", "isolated"):
            q = [e for e in recs if e["date"] == dt and e["st"] == s]
            exact(f"{dt} {s} {len(q)} {sum(e['z'] == 'merged' for e in q)} {sum(e['z'] == 'absent' for e in q)} | "
                  f"{sum(e['cov'] for e in q)} {sum(e['cov'] and e['z'] == 'absent' for e in q)}")
    for role in ("held", "dev"):
        for name, few in (("3-5", True), ("6+", False)):
            rr = [e for e in recs if e["role"] == role and (e["n"] < 6) == few]
            exact(f"{role} {name} | {show(cell(rr, 'rejudged', 'overlapping'))} | {show(cell(rr, 'rejudged', 'isolated'))}")
    out.append(f"agreement with rejudge.txt: {'PASS' if not miss else 'FAIL'} ({len(out)} lines compared)")
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "recheck.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
