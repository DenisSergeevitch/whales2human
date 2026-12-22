"""Does another voice follow the tag wearer's calling pace? See reverse-pace-plan.md.

Usage: python3 -I experiments/reverse_pace.py "$D" [--details] [--drop-one-click] [--as-scored]

--as-scored reproduces the earlier (first scored) version, which did not check that the
previous recipient coda b_{k-1} had ended by tau. The default enforces the plan's rule
that every feature coda ends by tau (post hoc fix after review, reason `prev_open`).
Standard library only. Reads S01/sperm-whale-dialogues.csv under D and checks SHA-256.
"""
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

DAYS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
SIBLINGS = {"106b": "106a", "114a": "114b", "119a": "119b", "078b": "078a",
            "078c": "078a", "090a": "090b"}
NAME = "S01/sperm-whale-dialogues.csv"
NS = 10**9
TOL = 2_000_000          # 2 ms in ns
WIN = 10 * NS            # activity and cue window
LO, HI = NS // 2, 30 * NS
LAMBDA = 1.0
SHUFFLES = 1000
SEED = 20261220


def ns(x):
    return round(float(x) * 1e9)


class Coda:
    __slots__ = ("row", "tag", "rec", "role", "s", "e", "gaps", "flag", "flag_any")

    def __init__(self, row, r):
        self.row = row
        self.tag = r["REC"][2:6]
        self.rec = r["REC"]
        self.role = int(r["Whale"])
        n = int(r["nClicks"])
        self.gaps = [ns(r[f"ICI{k}"]) for k in range(1, n)]
        self.s = ns(r["TsTo"])
        self.e = self.s + sum(self.gaps)
        self.flag = False
        self.flag_any = False


def load(root):
    want = next(l.split()[0] for l in
                (Path(__file__).with_name("inputs.sha256").read_text().splitlines())
                if l.split()[1] == NAME)
    path = Path(root) / NAME
    if hashlib.sha256(path.read_bytes()).hexdigest() != want:
        raise SystemExit(f"checksum mismatch for {NAME}")
    with path.open(newline="") as f:
        return [Coda(i, r) for i, r in enumerate(csv.DictReader(f), 2)]


def same_view(a, b):
    return (len(a.gaps) == len(b.gaps) and len(a.gaps) > 0
            and all(abs(x - y) <= TOL for x, y in zip(a.gaps, b.gaps)))


def flag_duplicates(codas):
    """Flag role-1 rows on a development tag that match a row on another tag of the same date."""
    by_tag = defaultdict(list)
    for c in codas:
        by_tag[c.tag].append(c)
    report = []
    for sib, dev in SIBLINGS.items():
        for a in by_tag[dev]:
            if a.role != 1:
                continue
            for b in by_tag[sib]:
                if same_view(a, b):
                    a.flag_any = b.flag_any = True
                    if b.role == 1:
                        a.flag = b.flag = True
    for tag in sorted(set(DAYS) | set(SIBLINGS)):
        rows = by_tag[tag]
        report.append((tag, sum(c.flag for c in rows), sum(c.flag_any for c in rows)))
    return report


# ---------------------------------------------------------------- linear algebra
def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    return [m[i][n] / m[i][i] for i in range(n)]


def fit(X, y):
    k = len(X[0])
    mu = [sum(x[j] for x in X) / len(X) for j in range(k)]
    sd = [math.sqrt(sum((x[j] - mu[j]) ** 2 for x in X) / len(X)) or 1.0 for j in range(k)]
    Z = [[(x[j] - mu[j]) / sd[j] for j in range(k)] for x in X]
    ybar = sum(y) / len(y)
    A = [[sum(z[i] * z[j] for z in Z) + (LAMBDA if i == j else 0.0) for j in range(k)] for i in range(k)]
    b = [sum(z[i] * (yy - ybar) for z, yy in zip(Z, y)) for i in range(k)]
    beta = solve(A, b)
    return mu, sd, ybar, beta


def predict(model, x):
    mu, sd, ybar, beta = model
    return ybar + sum(b * (v - m) / s for b, v, m, s in zip(beta, x, mu, sd))


def lodo(events, cue, y=None, dates=None):
    """Leave one date out. Returns {date: (n, mse_base, mse_upd, coef_cue)}."""
    y = y or [ev["y"] for ev in events]
    dates = dates or sorted({ev["date"] for ev in events})
    out = {}
    for d in dates:
        tr = [i for i, ev in enumerate(events) if ev["date"] != d and ev["date"] in dates]
        te = [i for i, ev in enumerate(events) if ev["date"] == d]
        if not te:
            continue
        Xb = [events[i]["base"] for i in tr]
        Xu = [events[i]["base"] + [cue[i]] for i in tr]
        yt = [y[i] for i in tr]
        mb, mu = fit(Xb, yt), fit(Xu, yt)
        eb = sum((y[i] - predict(mb, events[i]["base"])) ** 2 for i in te) / len(te)
        eu = sum((y[i] - predict(mu, events[i]["base"] + [cue[i]])) ** 2 for i in te) / len(te)
        out[d] = (len(te), eb, eu, mu[3][-1])
    return out


def avg_gain(res):
    return sum(eb - eu for _, eb, eu, _ in res.values()) / len(res)


# ---------------------------------------------------------------- events
def build(codas, reverse=True, drop_one_click=False, end_check=True):
    """Build eligible events. reverse=True: recipient = roles >= 2, caller = role 1.

    A one-click recipient coda has zero duration. The frozen plan did not say how to
    handle it. The primary run (as scored) floors its duration at 1 ms. With
    drop_one_click it is excluded instead, as `one_click`, after dup_block. This was added
    after the independent check and is a sensitivity run.

    end_check (default, post hoc after review): the plan requires every feature coda to
    end by tau, with end = start + sum of gaps. P uses b_{k-1}, so a case whose previous
    recipient coda is still running at tau is excluded as `prev_open`, after dup_block.
    The earlier scored version (end_check=False, --as-scored) did not check this.
    """
    dev = [c for c in codas if c.tag in DAYS]
    recs = defaultdict(list)
    for c in dev:
        recs[c.rec].append(c)
    reasons = Counter()
    events, recipients = [], 0
    for rec, cs in recs.items():
        cs.sort(key=lambda c: (c.s, c.row))
        date = DAYS[cs[0].tag]
        roles = sorted({c.role for c in cs})
        brs = [r for r in roles if r >= 2] if reverse else [1]
        for br in brs:
            B = [c for c in cs if c.role == br]
            for k, b in enumerate(B):
                recipients += 1
                tau = b.e
                if k == 0:
                    reasons["first"] += 1; continue
                P = b.s - B[k - 1].s
                if not LO <= P <= HI:
                    reasons["prev_range"] += 1; continue
                if k + 1 >= len(B):
                    reasons["no_next"] += 1; continue
                nxt = B[k + 1]
                if nxt.s < tau:
                    reasons["next_early"] += 1; continue
                T = nxt.s - b.s
                if T > HI:
                    reasons["next_far"] += 1; continue
                fin = [c for c in cs if c.role != br and c.e <= tau]
                if reverse:
                    W = [c for c in fin if c.role == 1]
                    crole = 1
                else:
                    recent = [c for c in fin if c.e > tau - WIN]
                    if recent:
                        last = max(recent, key=lambda c: (c.e, c.s, -c.role))
                        crole = last.role
                        W = [c for c in fin if c.role == crole]
                    else:
                        W = []
                W.sort(key=lambda c: (c.e, c.s))
                if len(W) < 2 or W[-1].e <= tau - WIN:
                    reasons["no_cue"] += 1; continue
                w0, w1 = W[-2], W[-1]
                Q = w1.s - w0.s
                if not LO <= Q <= HI:
                    reasons["cue_range"] += 1; continue
                window = [c for c in fin if c.e > tau - WIN]
                used = [B[k - 1], b, nxt, w0, w1] + window
                if any(c.flag for c in used):
                    reasons["dup_block"] += 1; continue
                if end_check and B[k - 1].e > tau:
                    reasons["prev_open"] += 1; continue
                if drop_one_click and b.e == b.s:
                    reasons["one_click"] += 1; continue
                ev = dict(date=date, rec=rec, role=br, row=b.row, P=P, T=T, Q=Q,
                          y=math.log(T / NS), z=math.log(Q / NS),
                          base=[math.log(P / NS), math.log(1 + len(window)),
                                math.log((b.e - b.s) / NS) if b.e > b.s else math.log(1e-3)],
                          flag_any=any(c.flag_any for c in used))
                # future-cue placebo: caller's first two codas starting after tau
                fut = sorted((c for c in cs if c.role == crole and c.s > tau), key=lambda c: (c.s, c.row))
                if len(fut) >= 2 and LO <= fut[1].s - fut[0].s <= HI and not (fut[0].flag or fut[1].flag):
                    ev["placebo"] = math.log((fut[1].s - fut[0].s) / NS)
                # third-voice rival (reverse only): another non-wearer role C != B
                if reverse:
                    best = None
                    for cr in roles:
                        if cr in (1, br):
                            continue
                        C = sorted((c for c in fin if c.role == cr), key=lambda c: (c.e, c.s))
                        if len(C) >= 2 and C[-1].e > tau - WIN and LO <= C[-1].s - C[-2].s <= HI:
                            if best is None or (C[-1].e, C[-1].s) > best[0]:
                                best = ((C[-1].e, C[-1].s), math.log((C[-1].s - C[-2].s) / NS))
                    if best:
                        ev["third"] = best[1]
                events.append(ev)
    return events, reasons, recipients, len(dev)


def table(res, label):
    print(f"\n{label}")
    print(f"  {'date':8} {'n':>5} {'mse_base':>10} {'mse_upd':>10} {'gain':>10} {'coef':>8}")
    for d, (n, eb, eu, c) in sorted(res.items()):
        print(f"  {d:8} {n:5d} {eb:10.6f} {eu:10.6f} {eb - eu:+10.6f} {c:+8.4f}")
    pos = sum(eb > eu for _, eb, eu, _ in res.values())
    cpos = sum(c > 0 for *_, c in res.values())
    print(f"  date-averaged gain {avg_gain(res):+.6f}; positive dates {pos}/{len(res)}; positive coef {cpos}/{len(res)}")
    return pos, cpos


def subset_compare(events, key, label):
    sub = [ev for ev in events if key in ev]
    if len(sub) < 10 or len({ev["date"] for ev in sub}) < 3:
        print(f"\n{label}: only {len(sub)} events, not scored")
        return
    real = lodo(sub, [ev["z"] for ev in sub])
    alt = lodo(sub, [ev[key] for ev in sub])
    print(f"\n{label}: {len(sub)} events on {len(real)} dates")
    print(f"  wearer cue gain {avg_gain(real):+.6f} ({sum(a[1] > a[2] for a in real.values())}/{len(real)} dates)")
    print(f"  {key:>6} cue gain {avg_gain(alt):+.6f} ({sum(a[1] > a[2] for a in alt.values())}/{len(alt)} dates)")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    details = "--details" in sys.argv
    drop1 = "--drop-one-click" in sys.argv
    endchk = "--as-scored" not in sys.argv
    codas = load(sys.argv[1])
    report = flag_duplicates(codas)
    print("Cross-view duplicate flags (role 1 vs role 1 on another same-date tag; any-role in brackets)")
    for tag, f, fa in report:
        print(f"  sw{tag}: {f} [{fa}]")

    # reconciliation of all rows
    dev = [c for c in codas if c.tag in DAYS]
    sib = [c for c in codas if c.tag in SIBLINGS]
    other = len(codas) - len(dev) - len(sib)
    print(f"\nRows: {len(codas)} = {len(dev)} development-tag + {len(sib)} sibling-tag (flagging only)"
          f" + {other} other tags (unused)")
    w_rows = sum(c.role == 1 for c in dev)
    print(f"Development rows: {len(dev)} = {w_rows} role 1 (cue/context only) + {len(dev) - w_rows} recipient codas")

    events, reasons, nrec, _ = build(codas, reverse=True, drop_one_click=drop1, end_check=endchk)
    if not endchk:
        print("Earlier version (--as-scored): previous recipient coda not required to end by tau")
    if drop1:
        print("Sensitivity run: one-click recipient codas excluded (not the frozen primary)")
    excl = sum(reasons.values())
    print(f"Recipient codas: {nrec} = {len(events)} retained + {excl} excluded")
    for k in "first prev_range no_next next_early next_far no_cue cue_range dup_block prev_open one_click".split():
        print(f"  {k:11} {reasons[k]}")
    assert nrec == len(events) + excl
    per_date = Counter(ev["date"] for ev in events)
    print("Retained by date:", dict(sorted(per_date.items())))
    print("Retained by recipient role:", dict(sorted(Counter(ev["role"] for ev in events).items())))
    print(f"Retained events touching an any-role duplicate (kept in primary): {sum(ev['flag_any'] for ev in events)}")

    z = [ev["z"] for ev in events]
    res = lodo(events, z)
    pos, cpos = table(res, "Primary: leave one date out, recipient = non-wearer role, cue = wearer period")
    g = avg_gain(res)

    rng = random.Random(SEED)
    byrec = defaultdict(list)
    for i, ev in enumerate(events):
        byrec[ev["rec"]].append(i)
    null = []
    for _ in range(SHUFFLES):
        zz = z[:]
        for idx in byrec.values():
            vals = [z[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                zz[i] = v
        null.append(avg_gain(lodo(events, zz)))
    null.sort()
    q95 = null[int(0.95 * SHUFFLES) - 1]
    ge = sum(v >= g for v in null)
    print(f"  within-REC shuffles: q95 {q95:+.6f}; {ge}/{SHUFFLES} >= observed")

    dom = max(per_date, key=per_date.get)
    rest = [ev for ev in events if ev["date"] != dom]
    res_d = lodo(rest, [ev["z"] for ev in rest])
    table(res_d, f"Drop dominant date {dom} ({per_date[dom]} events) from training and testing, refit")
    gd = avg_gain(res_d)

    a = g > 0 and g > q95
    b = pos >= 5
    c = cpos >= 5
    d = gd > 0
    print(f"\nCriteria: (a) {a}  (b) {b}  (c) {c}  (d) {d}")
    verdict = "FAIL" if not (a and b) else ("INCONCLUSIVE" if not (c and d) else "EXPLORATORY CANDIDATE")
    print(f"Verdict: {verdict}")

    # controls
    subset_compare(events, "placebo", "Future-cue placebo (wearer's next period, unheard at tau)")
    subset_compare(events, "third", "Third-voice rival (another non-wearer's latest period)")
    yp = [ev["y"] + 0.25 * (ev["z"] - ev["base"][0]) for ev in events]
    rp = lodo(events, z, y=yp)
    print(f"\nPower check (25% synthetic following): gain {avg_gain(rp):+.6f}, "
          f"positive dates {sum(v[1] > v[2] for v in rp.values())}/{len(rp)}")

    # sensitivity: block any-role duplicates too
    strict = [ev for ev in events if not ev["flag_any"]]
    rs = lodo(strict, [ev["z"] for ev in strict])
    print(f"Sensitivity, also blocking any-role duplicates: {len(strict)} events, gain {avg_gain(rs):+.6f}, "
          f"positive dates {sum(v[1] > v[2] for v in rs.values())}/{len(rs)}")

    # forward direction, descriptive
    fev, freasons, fn, _ = build(codas, reverse=False, end_check=endchk)
    fr = lodo(fev, [ev["z"] for ev in fev])
    print(f"\nForward direction (descriptive): wearer codas {fn} = {len(fev)} retained + {sum(freasons.values())} excluded "
          f"{dict(freasons)}")
    print(f"  gain {avg_gain(fr):+.6f}, positive dates {sum(v[1] > v[2] for v in fr.values())}/{len(fr)}")

    print("\nDescriptive median T/P by date (wearer faster Q<P vs Q>=P)")
    for dd in sorted(per_date):
        f = [ev["T"] / ev["P"] for ev in events if ev["date"] == dd and ev["Q"] < ev["P"]]
        s = [ev["T"] / ev["P"] for ev in events if ev["date"] == dd and ev["Q"] >= ev["P"]]
        fm = f"{median(f):.3f}" if f else "  -  "
        sm = f"{median(s):.3f}" if s else "  -  "
        print(f"  {dd}: faster {fm} (n={len(f)})  slower-or-equal {sm} (n={len(s)})")

    if details:
        print("\nPer-REC gain on the dominant date (fold model)")
        tr = [ev for ev in events if ev["date"] != dom]
        mb = fit([ev["base"] for ev in tr], [ev["y"] for ev in tr])
        mu = fit([ev["base"] + [ev["z"]] for ev in tr], [ev["y"] for ev in tr])
        recg = defaultdict(list)
        for ev in events:
            if ev["date"] == dom:
                recg[ev["rec"]].append((ev["y"] - predict(mb, ev["base"])) ** 2
                                       - (ev["y"] - predict(mu, ev["base"] + [ev["z"]])) ** 2)
        for r_, v in sorted(recg.items()):
            print(f"  {r_}: n={len(v)} gain {sum(v) / len(v):+.6f}")
        print("\nEvent rows (row, date, role, P, Q, T in s)")
        for ev in events:
            print(f"  {ev['row']} {ev['date']} {ev['role']} {ev['P']/NS:.3f} {ev['Q']/NS:.3f} {ev['T']/NS:.3f}")


if __name__ == "__main__":
    main()
