"""Independent grid-event replay and scoring of the exported marmoset fits."""
import argparse
import csv
import gzip
import hashlib
import math
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np


PIN = "8451a78dee4c176cc022f2b9c8e83aaeaecde6768a4ecfe10f15dd598dd7338d"
INPUT = Path("experiments/marmoset-call-again/cage-kinds.csv.gz")
SECOND = 10**16
TICK = SECOND//10
CUTS = (2, 4, 8, 16, 32, 64, 128, 256)
AGE_LIMITS = tuple(k*TICK for k in CUTS)
SETTINGS = ("together", "1-out", "2-out")
PAIRS = tuple(range(1, 11))
SHIFTS = (0,) + tuple(sign*i for i in range(50, 146, 5) for sign in (-1, 1))
RULES = ("H", "mid", "end", "late")
CATS = ("a10", "d20", "kindA", "ageB", "ageA", "kindB", "A10", "A30", "B10", "B30")
MISSING = "<missing>"
FEATURES = ("a", "d") + CATS + RULES[1:]
BITS = 1000/math.log(2)


def exact(text):
    value = Fraction(text)*SECOND
    if value.denominator != 1:
        raise ValueError("time not representable in 10^-16 seconds")
    return int(value)


def first_tick(value):
    return -(-value//TICK)


def arm(setting):
    return "together" if setting == "together" else "out"


def read_calls(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != PIN:
        raise ValueError("wrong source gzip")
    tracks = defaultdict(list)
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            key = int(r["pair"]), r["setting"], int(r["animal"])
            start, end = exact(r["start_s"]), exact(r["end_s"])
            if end < start:
                raise ValueError(f"reversed call at line {line}")
            tracks[key].append((start, line, end, r["kind"].strip() or MISSING))
    expected = {(p, s, b) for p in PAIRS for s in SETTINGS for b in (1, 2)}
    if set(tracks) != expected:
        raise ValueError("missing or unexpected track")
    return {key: sorted(rows) for key, rows in tracks.items()}


def coverage(a, b):
    left = min(a[0][0], b[0][0])
    right = max(a[-1][0], b[-1][0])
    return first_tick(left)+450, right//TICK-150


def timeline(records, first, last):
    """Advance through original timestamps once, without rounding call times."""
    seen, oldest10, oldest30 = 0, 0, 0
    latest, previous_max, maximum = None, None, None
    for tick in range(int(first), int(last)+1):
        t = tick*TICK
        while seen < len(records) and records[seen][0] <= t:
            latest = records[seen]
            previous_max = maximum
            maximum = latest[2] if maximum is None else max(maximum,latest[2])
            seen += 1
        while oldest10 < seen and records[oldest10][0] <= t-10*SECOND:
            oldest10 += 1
        while oldest30 < seen and records[oldest30][0] <= t-30*SECOND:
            oldest30 += 1
        if maximum is not None and maximum > t-TICK:
            continue
        yield (tick,latest,previous_max,maximum,min(5,seen-oldest10),min(10,seen-oldest30),seen)


def age_bin(now, last):
    if last is None:
        return len(CUTS)
    return bisect_right(AGE_LIMITS, now-last)


def candidates(records, left, right):
    """Use the latest observed onset at the current tick, after the guard."""
    cols = ("tick", "a", "d", "a10", "d20", "kindA", "ageA", "A10", "A30", *RULES[1:])
    data = {name: [] for name in cols}
    for tick, call, before, _, n10, n30, _ in timeline(records,left,right):
        now = tick*TICK
        if call is None or now-call[0] >= 15*TICK:
            continue
        start, line, finish, kind = call
        a, d = now-start, finish-start
        updates = ((start+finish), 2*finish, (3*finish-start))
        flags = [int(when+2*TICK <= 2*now < when+10*TICK) for when in updates]
        values = (tick, a, d, a//TICK, d//(SECOND//20), kind,
                  age_bin(now,before), n10, n30, *flags)
        for name, value in zip(cols,values,strict=True):
            data[name].append(value)
    return {k:np.array(v,dtype=object if k=="kindA" else np.int64) for k,v in data.items()}


def target_states(records, last, first=0):
    """Only the binary outcome uses an onset beyond the query time."""
    n = int(last)-int(first)+1
    eligible = np.zeros(n,dtype=bool)
    y = np.zeros(n,dtype=bool)
    kinds = np.full(n,MISSING,dtype=object)
    ages = np.zeros(n,dtype=np.int8)
    counts10 = np.zeros(n,dtype=np.int8)
    counts30 = np.zeros(n,dtype=np.int8)
    for tick, call, _, maximum, n10, n30, seen in timeline(records,first,last):
        j = tick-first
        eligible[j] = True
        ages[j] = age_bin(tick*TICK,maximum)
        if call is not None:
            kinds[j] = call[3]
        counts10[j],counts30[j] = n10,n30
        y[j] = seen<len(records) and records[seen][0] <= (tick+1)*TICK
    return dict(eligible=eligible, ageB=ages, kindB=kinds, y=y, B10=counts10, B30=counts30)


def build(a, b):
    left, right = coverage(a,b)
    if left+min(SHIFTS)<0 or right<left:
        raise ValueError("no fixed query window")
    return candidates(a, left, right), target_states(b, right+max(SHIFTS))


def select(A, B, delta):
    q = A["tick"]+delta
    if np.any(q<0) or np.any(q>=len(B["eligible"])):
        raise ValueError("invalid displacement")
    take = B["eligible"][q]
    return take, q[take]


def frame(A, B, delta=0):
    take, q = select(A,B,delta)
    data = {k:x[take] for k,x in A.items()}
    data.update({k:x[q] for k,x in B.items() if k!="eligible"})
    return data


def coefficients(path):
    models = defaultdict(dict)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            fold = r["direction"], int(r["pair"]), r["rule"]
            term = r["feature"], r["level"]
            value = float(r["value"])
            if not math.isfinite(value) or term in models[fold]:
                raise ValueError(f"invalid coefficient {fold} {term}")
            models[fold][term] = value
    if set(models) != {(d,p,r) for d in ("together","out") for p in PAIRS for r in RULES}:
        raise ValueError("missing or unexpected model")
    return models


def contribution(data, terms):
    """Lookup by printed training level. Test-only levels contribute zero."""
    n = len(next(iter(data.values())))
    out = np.zeros((n,len(terms)))
    if "a" in data:
        out[:] = [t["intercept",""] for t in terms]
        for feat in ("a", "d"):
            out += np.outer(data[feat]/SECOND, [t[feat,""] for t in terms])
        for k, rule in enumerate(RULES[1:], 1):
            out[:,k] += data[rule]*terms[k][rule,""]
    for feat in CATS:
        if feat in data and n:
            values, code = np.unique(data[feat], return_inverse=True)
            table = np.array([[t.get((feat,str(v)),0.) for t in terms] for v in values])
            out += table[code]
    return out


def training_checks(real, models):
    """Independent source split, categorical domains and first-order diagnostics."""
    from scipy.sparse import csr_matrix
    from scipy.special import expit
    worst, bound, defect = 0., 0., 0.
    for direction in ("together","out"):
        allowed = [k for k in real if arm(k[1]) != direction]
        pair = np.concatenate([np.full(len(real[k]["y"]),k[0]) for k in allowed])
        data = {f:np.concatenate([real[k][f] for k in allowed]) for f in (*FEATURES,"y")}
        n = len(pair)
        names = [("intercept",""), ("a",""), ("d","")]
        index = [np.full(n,j) for j in range(3)]
        values = [np.ones(n), data["a"]/SECOND, data["d"]/SECOND]
        for feat in CATS:
            levels, codes = np.unique(data[feat],return_inverse=True)
            index.append(codes+len(names))
            names.extend((feat,str(v)) for v in levels)
            values.append(np.ones(n))
        for feat in RULES[1:]:
            index.append(np.full(n,len(names)))
            names.append((feat,""))
            values.append(data[feat])
        matrix = csr_matrix((np.concatenate(values), (np.tile(np.arange(n),len(index)),
                            np.concatenate(index))), shape=(n,len(names)))
        for held in PAIRS:
            source = pair!=held
            if set(pair[source]) != set(PAIRS)-{held}:
                raise ValueError("wrong training pairs")
            X = matrix[source]
            y = data["y"][source].astype(float)
            if min(y) == max(y):
                raise ValueError("single training outcome")
            available = np.asarray(X.sum(axis=0)).ravel()>0
            domain = {key for key, ok in zip(names, available) if key[0] in CATS and ok}
            domain.update(names[:3])
            for rule in RULES:
                terms = models[direction,held,rule]
                want = domain | ({(rule,"")} if rule!="H" else set())
                if set(terms) != want:
                    raise ValueError(f"wrong levels {direction} {held} {rule}: {want ^ set(terms)}")
                beta = np.array([terms.get(name,0.) for name in names])
                prob = expit(X@beta)
                grad = X.T@(prob-y)
                grad[1:] += beta[1:]
                norm = max(abs(v) for name,v in zip(names,grad) if name in want)
                worst = max(worst,norm)
                # Post hoc check of the supplied training objective. Enforce the
                # intercept constraint by mixing fitted probabilities toward 0 or 1.
                if not np.all((prob>0) & (prob<1)):
                    raise ValueError("saturated fitted probability")
                total = y.sum()
                if prob.sum() >= total:
                    q = prob*(total/prob.sum())
                else:
                    q = prob+(1-prob)*((total-prob.sum())/(1-prob).sum())
                defect = max(defect,abs((q-y).sum()))
                penalty = beta+X.T@(q-y)
                chi = np.sum((q-prob)**2/(prob*(1-prob)))
                dual = chi + .5*sum(v*v for name,v in zip(names,penalty)
                                     if name in want and name[0]!="intercept")
                bound = max(bound,dual)
    print(f"80 source domains agree, largest absolute score-equation residual {worst:.6g}")
    print("post hoc objective-gap bound in nats", f"{bound:.6g}",
          "maximum numerical imbalance", f"{defect:.6g}")


def evaluate(y, logits):
    return -np.logaddexp(0., np.where(y[:,None], -logits, logits))


def oracle(z):
    """Expectation and variance of the total raw log-score gain, in nats."""
    h, end = z[:,0], z[:,2]
    prob = np.exp(-np.logaddexp(0.,-end))
    yes = np.logaddexp(0.,-h)-np.logaddexp(0.,-end)
    no = np.logaddexp(0.,h)-np.logaddexp(0.,end)
    return sum(prob*yes+(1-prob)*no), sum(prob*(1-prob)*(end-h)**2)


def reconstruct(tracks, models):
    rows, logits = {}, {}
    shifts = defaultdict(lambda:np.zeros(3))
    for key, b in sorted(tracks.items()):
        p,s,target = key
        a = tracks[p,s,3-target]
        A,B = build(a,b)
        direction = arm(s)
        terms = [models[direction,p,r] for r in RULES]
        left = contribution(A,terms)
        right = contribution(B,terms)
        rows[key] = frame(A,B)
        for delta in SHIFTS:
            take, q = select(A,B,delta)
            y = B["y"][q]
            z = left[take]+right[q]
            scores = evaluate(y,z)
            shifts[direction,p,delta] += (len(q), int(y.sum()), np.sum(scores[:,2]-scores[:,0]))
            if delta==0:
                logits[key] = z
    for (d,p,delta), values in shifts.items():
        if not values[0]:
            raise ValueError(f"empty displaced comparison {d} {p} {delta}")
        values[2] *= BITS/values[0]
    return rows, logits, shifts


def ledger(path, rows):
    lookup = {(*key,int(t)):(key,i) for key, data in rows.items()
              for i,t in enumerate(data["tick"])}
    if len(lookup) != sum(len(d["tick"]) for d in rows.values()):
        raise ValueError("repeated reconstructed key")
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            ident = int(r["pair"]), r["setting"], int(r["target"]), int(r["tick"])
            if ident not in lookup:
                raise ValueError(f"unknown or repeated key {ident}")
            key, i = lookup.pop(ident)
            yield key,i,r
    if lookup:
        raise ValueError(f"{len(lookup)} missing keys")


def compare(directory, rows, logits, shifts):
    n = 0
    for key,i,r in ledger(directory/"rows.csv.gz",rows):
        for f in (*FEATURES,"y"):
            val = r[f] if f in ("kindA","kindB") else exact(r[f]) if f in ("a","d") else int(r[f])
            if rows[key][f][i] != val:
                raise ValueError(f"wrong {f} in {key}, tick {r['tick']}")
        n += 1
    print("real keys, outcomes and features agree",n)
    worst = 0.
    for key,i,r in ledger(directory/"pred.csv.gz",rows):
        z = np.array([float(r[rule]) for rule in RULES])
        error = np.max(abs(z-logits[key][i]))
        # Bernoulli log score is 1-Lipschitz in the logit. Bound two scores.
        if not 2*BITS*error < 1e-6:
            raise ValueError(f"logit disagreement {key} {r['tick']}")
        worst = max(worst,error)
    print("real logits",4*n,"largest absolute error", f"{worst:.6g}")
    print("upper bound on contrast error in bits per 1000", f"{2*BITS*worst:.6g}")
    todo = shifts.copy()
    worst = 0.
    with (directory/"shifts.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            q, rem = divmod(exact(r["delta"]), TICK)
            k = r["direction"], int(r["pair"]), q
            if rem or k not in todo:
                raise ValueError(f"wrong or duplicate shift {k}")
            count, hits, gain = todo.pop(k)
            if count!=int(r["n"]) or hits!=int(r["y"]):
                raise ValueError(f"displaced risk set disagreement {k}")
            err = abs(gain-float(r["gain"]))
            if not err < 1e-6:
                raise ValueError(f"shifted gain discrepancy {k}")
            worst = max(worst,err)
    if todo:
        raise ValueError(f"{len(todo)} missing shift records")
    print("shift records including zero",len(shifts),"largest gain error",f"{worst:.6g}")


def summaries(rows, logits, shifts, models):
    print("direction pair marks hits mid end late end_vs_mid end_vs_late",
          "scores_H_mid_end_late differences_H_mid_late")
    for direction in ("together","out"):
        scores = []
        expected, var, varying, total = 0.,0.,0,0
        mismatch = np.zeros(2,dtype=int)
        for p in PAIRS:
            keys = [k for k in rows if k[0]==p and arm(k[1])==direction]
            z = np.concatenate([logits[k] for k in keys])
            y = np.concatenate([rows[k]["y"] for k in keys])
            mid,end,late = [np.concatenate([rows[k][term] for k in keys]) for term in RULES[1:]]
            n = len(y)
            if not n:
                raise ValueError("empty test pair")
            total += n
            varying += int(min(y)!=max(y) and min(end)!=max(end))
            differ = [int((end!=mid).sum()), int((end!=late).sum())]
            mismatch += differ
            rule_scores = BITS*evaluate(y,z).mean(axis=0)
            scores.append(rule_scores)
            diff = rule_scores[2]-rule_scores[[0,1,3]]
            mu, sigma2 = oracle(z)
            weight = BITS/(len(PAIRS)*n)
            expected += weight*mu
            var += weight**2*sigma2
            print(direction,p,n,int(y.sum()),int(mid.sum()),int(end.sum()),int(late.sum()),*differ,
                  *(f"{v:.8f}" for v in (*rule_scores,*diff)))
        scores = np.array(scores)
        gains = scores[:,2:3]-scores[:,[0,1,3]]
        deletions = (gains.sum(axis=0)-gains)/(len(PAIRS)-1)
        shifted = {q:np.mean([shifts[direction,p,q][2] for p in PAIRS]) for q in SHIFTS}
        if abs(shifted[0]-np.mean(gains[:,0])) >= 1e-6:
            raise ValueError("shift-zero score mismatch")
        signs = [sum(models[direction,p,k][k,""]>0 for p in PAIRS) for k in RULES[1:]]
        print(direction,"marks",total,"varying pairs",varying,"different mid late",*mismatch)
        print("positive update coefficients",*signs)
        print("mean H mid late",*(f"{v:.8f}" for v in gains.mean(axis=0)))
        print("delete min",*(f"{v:.8f}" for v in deletions.min(axis=0)))
        print("delete max",*(f"{v:.8f}" for v in deletions.max(axis=0)))
        print("strictly smaller displaced gains",sum(v<shifted[0] for v in shifted.values()))
        print("optimistic mean and SD",f"{expected:.8f}", f"{math.sqrt(var):.8f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private",type=Path)
    parser.add_argument("--input",type=Path,default=INPUT)
    args = parser.parse_args()
    source = read_calls(args.input)
    models = coefficients(args.private/"coef.csv")
    rows, logits, shifts = reconstruct(source,models)
    compare(args.private,rows,logits,shifts)
    training_checks(rows,models)
    summaries(rows,logits,shifts,models)


if __name__ == "__main__":
    main()
