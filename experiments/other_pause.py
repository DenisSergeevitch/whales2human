"""Other-role pause as a listener cue for a role change. See other-pause-plan.md.

Standard library only. Reproduces the cohort, per-date Brier table and
verdict on the pinned S19A raw file.
"""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from statistics import mean

RAW_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def read(path, digest):
    with open(path, "rb") as f:
        blob = f.read()
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    with open(path, "r", encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


@dataclass(frozen=True)
class Mark:
    row: int
    tag: str
    rec: str
    start: float
    duration: float
    count: int
    last_ici: float
    role: int
    whale: int

    @property
    def end(self):
        return self.start + self.duration


def norm_date(d):
    # Dates look like 'DD-MM-YYYY'. The month may be written with a Hebrew
    # month name: מרץ = 03 (March), מאי = 05 (May). Those dates are known.
    # Day and year are always numeric in the pinned file.
    HEBREW_MONTHS = {"מרץ": "03", "מאי": "05"}
    parts = d.split("-")
    if len(parts) != 3:
        return None, False
    day, mon, yr = parts
    if mon in HEBREW_MONTHS:
        mon = HEBREW_MONTHS[mon]
    def num(s):
        return s.isascii() and s.isdigit()
    known = num(day) and num(mon) and num(yr)
    key = (day if num(day) else "UU") + "-" + (mon if num(mon) else "UU") + "-" + yr
    return key, known


def build(raw):
    groups = defaultdict(list)
    for i, r in enumerate(raw, 1):
        tag = r["Tag"]
        rec = r["REC"]
        try:
            n = int(r["nClicks"])
        except (ValueError, TypeError):
            continue
        try:
            start = float(r["TsTo"])
            dur = float(r["Duration"])
        except (ValueError, TypeError):
            continue
        # Role comes from Whale only: Whale == 1 is the tag wearer (role 1);
        # every Whale >= 2 is merged into the other role (role 0). Focal is
        # required only as a screen (it is blank on all 157 sw133b rows, which
        # are then excluded, leaving 22 tags); where present Focal == 1.0 iff
        # Whale == 1, so it does not define the role.
        try:
            focal = float(r["Focal"])
            whale = int(r.get("Whale"))
        except (ValueError, TypeError):
            continue
        if whale == 1:
            role = 1
        elif whale >= 2:
            role = 0
        else:
            continue
        ics = []
        for k in range(1, n):  # n clicks -> n-1 inter-click intervals
            v = r.get(f"ICI{k}")
            try:
                ics.append(float(v) if v not in (None, "") else 0.0)
            except ValueError:
                ics.append(0.0)
        # clean-screen checks
        ok = (
            n >= 2
            and n <= 41
            and focal in (0.0, 1.0)
            and len(ics) >= 1
            and all(x > 0 for x in ics)
            and abs(sum(ics) - dur) <= 1e-3
        )
        last_ici = ics[-1] if ics else 0.0
        m = Mark(i, tag, rec, start, dur, n, last_ici, role, whale)
        if ok:
            groups[(tag, rec)].append(m)
    return groups


def segmentize(groups):
    """Within each (tag,rec), sort by start and split into segments on gaps
    > 10 s. Also detect ties (duplicate start within a group) and drop those
    groups' duplicated rows (counted)."""
    segs = []
    audit = Counter()
    for key, marks in groups.items():
        marks = sorted(marks, key=lambda m: m.start)
        times = Counter(m.start for m in marks)
        # if any duplicate start, drop the later duplicates in that group
        if any(c > 1 for c in times.values()):
            seen = set()
            dedup = []
            for m in marks:
                if m.start in seen:
                    audit["ties"] += 1
                    continue
                seen.add(m.start)
                dedup.append(m)
            marks = dedup
        if not marks:
            continue
        seg = [marks[0]]
        for m in marks[1:]:
            if m.start - seg[-1].start > 10.0:
                segs.append(seg)
                seg = []
            seg.append(m)
        if seg:
            segs.append(seg)
    return segs, audit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    ap.add_argument("--sensitivity", action="store_true",
                    help="also score a sensitivity run with distinct Whale identities")
    args = ap.parse_args()
    raw = read(args.table, RAW_SHA)
    groups = build(raw)
    segs, audit = segmentize(groups)
    # Build tag->(day, known) map from raw
    tag_day = {}
    tag_known = {}
    for r in raw:
        d = r.get("Date", "")
        key, known = norm_date(d)
        t = r["Tag"]
        if t not in tag_day:
            tag_day[t] = key
            tag_known[t] = known
        else:
            # if this tag has a known date, prefer it
            if known and not tag_known[t]:
                tag_known[t] = True
                tag_day[t] = key
    # Now gather qualifying starts
    rows = []
    for seg in segs:
        tag = seg[0].tag
        day = tag_day.get(tag, "?")
        known = tag_known.get(tag, False)
        for i in range(3, len(seg)):
            x = seg[i]
            C = seg[i - 1]
            B = seg[i - 2]
            A = seg[i - 3]
            # roles
            role_x = x.role
            role_c = C.role
            # need both roles present in prior history
            prior_roles = {m.role for m in seg[:i]}
            if len(prior_roles) < 2:
                continue
            other = 1 - role_c
            # u: current pause (x.start - C.end)
            u = x.start - C.end
            # v: focal's own prior pause. Focal's role = role_c. Find the
            # two most recent codas of role_c before i (excluding i).
            own = [m for m in seg[:i] if m.role == role_c]
            if len(own) < 2:
                continue
            c1, c0 = own[-1], own[-2]
            v = c1.start - c0.end
            last_ic = math.log(max(c1.last_ici, 1e-6))
            count = c1.count
            # repeat: are the two most recent codas (by time) the same role?
            repeat = 1 if seg[i - 1].role == seg[i - 2].role else 0
            # phase: alternating? (A,B roles differ)
            phase = 1 if A.role != B.role else 0
            # other role's most recent pause
            other_codas = [m for m in seg[:i] if m.role == other]
            if len(other_codas) < 2:
                o_pause = None
            else:
                o1, o0 = other_codas[-1], other_codas[-2]
                o_pause = o1.start - o0.end
            rows.append({
                "tag": tag, "day": day, "known": known,
                "i": i, "xrow": x.row,
                "y": int(role_x != role_c),
                "u": u, "v": v, "last_ic": last_ic, "count": count,
                "repeat": repeat, "phase": phase,
                "o_pause": o_pause,
            })
    # Report cohort
    parent = [r for r in rows if r["o_pause"] is not None]
    known_parent = [r for r in parent if r["known"]]
    unknown_parent = [r for r in parent if not r["known"]]
    print(f"parent starts {len(rows)}")
    print(f"primary (both roles, other has 2+) {len(parent)}")
    print(f"  known-date {len(known_parent)}  unknown-date {len(unknown_parent)}")
    print(f"dates {len({r['day'] for r in parent})}  "
          f"known-dates {len({r['day'] for r in known_parent})}")
    print(f"switches {sum(r['y'] for r in parent)}  "
          f"known-switches {sum(r['y'] for r in known_parent)}")
    print(f"audit {dict(audit)}")
    if len(known_parent) < 30 or len({r['day'] for r in known_parent}) < 6:
        print("abstain: insufficient known-date rows/dates")
        return
    score(known_parent, "primary")
    if args.sensitivity:
        score(sensitivity_rows(segs, tag_day, tag_known), "sensitivity (distinct Whale)")


def sensitivity_rows(segs, tag_day, tag_known):
    """Sensitivity: roles are distinct Whale ids, not merged.
    y = 1 iff X's Whale differs from C's Whale; v/last_ic/count from the two
    most recent codas of C's Whale; o_pause from the two most recent codas
    of the Whale of the most recent prior coda not by C's Whale."""
    rows = []
    for seg in segs:
        tag = seg[0].tag
        day = tag_day.get(tag, "?")
        known = tag_known.get(tag, False)
        for i in range(3, len(seg)):
            x, C, B, A = seg[i], seg[i - 1], seg[i - 2], seg[i - 3]
            prior = seg[:i]
            if len({m.whale for m in prior}) < 2:
                continue
            own = [m for m in prior if m.whale == C.whale]
            if len(own) < 2:
                continue
            other_marks = [m for m in prior if m.whale != C.whale]
            other_whale = other_marks[-1].whale
            other = [m for m in prior if m.whale == other_whale]
            if len(other) < 2:
                continue
            c1, c0 = own[-1], own[-2]
            o1, o0 = other[-1], other[-2]
            rows.append({
                "tag": tag, "day": day, "known": known, "i": i,
                "y": int(x.whale != C.whale),
                "u": x.start - C.end,
                "v": c1.start - c0.end,
                "last_ic": math.log(max(c1.last_ici, 1e-6)),
                "count": c1.count,
                "repeat": 1 if C.whale == B.whale else 0,
                "phase": 1 if A.whale != B.whale else 0,
                "o_pause": o1.start - o0.end,
            })
    return [r for r in rows if r["known"]]


def ridge_fit(X, y, lam=0.05):
    # standardise
    n = len(X)
    p = len(X[0])
    mu = [sum(X[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((X[i][j] - mu[j]) ** 2 for i in range(n)) / n) for j in range(p)]
    scale = [s if s > 1e-10 else 1.0 for s in sd]
    Z = [[(X[i][j] - mu[j]) / scale[j] for j in range(p)] for i in range(n)]
    ymean = sum(y) / n
    Zc = [[Z[i][j] for j in range(p)] for i in range(n)]
    yc = [y[i] - ymean for i in range(n)]
    # normal equations with ridge
    A = [[sum(Zc[i][k] * Zc[i][j] for i in range(n)) + (lam if k == j else 0.0)
          for j in range(p)] for k in range(p)]
    b = [sum(Zc[i][k] * yc[i] for i in range(n)) for k in range(p)]
    # solve A w = b by Gaussian elimination
    n2 = p
    M = [A[k][:] + [b[k]] for k in range(n2)]
    for col in range(n2):
        piv = max(range(col, n2), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        if abs(M[col][col]) < 1e-12:
            raise ValueError("Singular")
        for r in range(col + 1, n2):
            f = M[r][col] / M[col][col]
            for c2 in range(col, n2 + 1):
                M[r][c2] -= f * M[col][c2]
    w = [0.0] * n2
    for r in range(n2 - 1, -1, -1):
        s = M[r][n2] - sum(M[r][c2] * w[c2] for c2 in range(r + 1, n2))
        w[r] = s / M[r][r]
    return mu, scale, ymean, w


def predict(X, y, lam=0.05):
    mu, scale, ymean, w = ridge_fit(X, y, lam)
    out = []
    for x in X:
        z = [(x[j] - mu[j]) / scale[j] for j in range(len(mu))]
        p = ymean + sum(z[j] * w[j] for j in range(len(w)))
        out.append(min(1.0, max(0.0, p)))
    return out


def design_B(r):
    return [r["u"], r["v"], r["last_ic"], r["count"], r["repeat"], r["phase"]]


def design_BO(r):
    return design_B(r) + [r["o_pause"]]


def score(rows, label):
    # leave-one-date-out
    days = sorted({r["day"] for r in rows})
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    # pre-compute per-day loss for B and B+O
    per_day = []
    for d in days:
        test = by_day[d]
        train = [r for r in rows if r["day"] != d]
        if len(train) < 2:
            continue
        ytr = [r["y"] for r in train]
        Xtr_B = [design_B(r) for r in train]
        Xtr_O = [design_BO(r) for r in train]
        pB = predict(Xtr_B, ytr)
        pO = predict(Xtr_O, ytr)
        # evaluate on test
        Xte_B = [design_B(r) for r in test]
        Xte_O = [design_BO(r) for r in test]
        # refit on train, then predict test with the train fit
        muB, scB, ymB, wB = ridge_fit(Xtr_B, ytr)
        muO, scO, ymO, wO = ridge_fit(Xtr_O, ytr)
        def ev(x, mu, sc, ym, w):
            z = [(x[j] - mu[j]) / sc[j] for j in range(len(mu))]
            p = ym + sum(z[j] * w[j] for j in range(len(w)))
            return min(1.0, max(0.0, p))
        lB = mean((r["y"] - ev(design_B(r), muB, scB, ymB, wB)) ** 2 for r in test)
        lO = mean((r["y"] - ev(design_BO(r), muO, scO, ymO, wO)) ** 2 for r in test)
        per_day.append((d, len(test), sum(r["y"] for r in test), lB, lO, lB - lO))
    # report
    print(f"\n[{label}] per-date Brier (B vs B+O):")
    print(f"{'date':<14}{'n':>4}{'sw':>4}{'B':>10}{'B+O':>10}{'gain':>10}")
    for d, n, sw, lB, lO, g in per_day:
        print(f"{d:<14}{n:>4}{sw:>4}{lB:>10.6f}{lO:>10.6f}{g:>+10.6f}")
    gains = [g for _, _, _, _, _, g in per_day]
    if not gains:
        print("abstain: no scored dates")
        return
    mB = mean(lB for _, _, _, lB, _, _ in per_day)
    mO = mean(lO for _, _, _, _, lO, _ in per_day)
    mg = mean(gains)
    wins = sum(g > 0 for g in gains)
    deleted = [(sum(gains) - g) / (len(gains) - 1) for g in gains]
    min_del = min(deleted) if deleted else 0.0
    ok = (
        mg > 0
        and wins > len(gains) / 2
        and min_del > 0
        and len(per_day) >= 6
    )
    print(f"\n[{label}] mean B {mB:.6f}  B+O {mO:.6f}  gain {mg:+.6f}")
    print(f"[{label}] {wins}/{len(gains)} dates positive; "
          f"delete-one min {min_del:+.6f}")
    print(f"[{label}] -> {'PASS' if ok else 'FAIL/ABSTAIN'}")
    # permuted control
    perm_control(rows, by_day, label)


def perm_control(rows, by_day, label):
    """Replace O with a random other-row's O within same day & count stratum,
    re-score B+O(perm) and compare to B+O(actual)."""
    import random
    rng = random.Random(20261222)
    days = sorted(by_day.keys())
    # build strata by (day, count)
    strata = defaultdict(list)
    for r in rows:
        strata[(r["day"], r["count"])].append(r)
    per_day_perm = []
    for d in days:
        test = by_day[d]
        train = [r for r in rows if r["day"] != d]
        if len(train) < 2:
            continue
        # Permuted O: draw from rows of the same (day, count) stratum, seed
        # 20261222, so the marginal distribution of O and the focal history
        # are preserved while the specific pairing is broken.
        train_perm = []
        test_perm = []
        for r in train:
            pool = strata.get((r["day"], r["count"]), [r])
            o = pool[rng.randrange(len(pool))]["o_pause"]
            train_perm.append(dict(r, o_pause=o))
        for r in test:
            pool = strata.get((r["day"], r["count"]), [r])
            o = pool[rng.randrange(len(pool))]["o_pause"]
            test_perm.append(dict(r, o_pause=o))
        ytr = [r["y"] for r in train_perm]
        Xtr = [design_BO(r) for r in train_perm]
        muO, scO, ymO, wO = ridge_fit(Xtr, ytr)
        def ev(x, mu, sc, ym, w):
            z = [(x[j] - mu[j]) / sc[j] for j in range(len(mu))]
            p = ym + sum(z[j] * w[j] for j in range(len(w)))
            return min(1.0, max(0.0, p))
        lO_perm = mean((r["y"] - ev(design_BO(r), muO, scO, ymO, wO)) ** 2
                       for r in test_perm)
        # recompute actual lO for this date
        Xtr_a = [design_BO(r) for r in train]
        muA, scA, ymA, wA = ridge_fit(Xtr_a, [r["y"] for r in train])
        lO_act = mean((r["y"] - ev(design_BO(r), muA, scA, ymA, wA)) ** 2
                      for r in test)
        per_day_perm.append((d, lO_act, lO_perm))
    if not per_day_perm:
        return
    m_act = mean(a for _, a, _ in per_day_perm)
    m_perm = mean(p for _, _, p in per_day_perm)
    print(f"[{label}] permuted control: B+O(actual) {m_act:.6f}  "
          f"B+O(perm) {m_perm:.6f}")
    print(f"[{label}] -> permuted "
          f"{'BEATS or MATCHES actual (link not doing the work)' if m_perm <= m_act else 'worse than actual (pairing matters)'}")


if __name__ == "__main__":
    main()
