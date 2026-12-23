"""Nested date and wearer holdouts for two binary actions. CPython 3.13."""
from collections import Counter, defaultdict
from math import exp, fsum, isfinite, log, log1p, sqrt, sumprod
from statistics import median
from pathlib import Path
import json
import runpy
import sys

SHIFT = log(3)


def probabilities(p, q, eta):
    """Fixed margins P(M), P(W) and log odds ratio. Order 00, 01, 10, 11."""
    if not (0 < p < 1 and 0 < q < 1 and isfinite(eta)):
        raise ValueError("Require interior margins and finite log odds ratio")
    # Flip W for positive eta, then complement both as needed. This makes
    # the odds ratio <= 1 and the constant 1-p-q nonnegative.
    flip = eta > 0
    if flip:
        q = 1-q
    reverse = p > 1-q
    if reverse:
        p, q = 1-p, 1-q
    d = max(0., 1-p-q)
    r = exp(-abs(eta))
    b = d+r*(p+q)
    z = 2*r*p*q/(b+sqrt(b*b+4*r*(1-r)*p*q)) if r else 0.
    cells = (d+z, q-z, p-z, z)
    if reverse:
        cells = cells[::-1]
    if flip:
        cells = cells[1], cells[0], cells[3], cells[2]
    return cells


def weights(rows):
    counts = Counter(r["day"] for r in rows)
    return [len(rows)/(len(counts)*counts[r["day"]]) for r in rows]


def solve(matrix, rhs):
    """Cholesky solve using the lower triangle."""
    lower, y = [], []
    for i, row in enumerate(matrix):
        v = []
        for j in range(i):
            v.append((row[j]-sumprod(v, lower[j][:j]))/lower[j][j])
        root = sqrt(row[i]-sumprod(v, v))
        y.append((rhs[i]-sumprod(v, y))/root)
        lower.append(v+[root])
    step = [0.]*len(y)
    for i in reversed(range(len(y))):
        step[i] = (y[i]-fsum(lower[j][i]*step[j] for j in range(i+1, len(y))))/lower[i][i]
    return step


def logistic(x, y, w):
    """Ridge fit. The leading column of ones is unpenalized."""
    if any(v not in (0,1) for v in y):
        raise ValueError("Remove unknown training outcomes before fitting")
    yes = sumprod(w,y)
    no = fsum(v for v,b in zip(w,y) if not b)
    if not yes or not no:
        return [log((yes+.5)/(no+.5))]+[0.]*(len(x[0])-1)
    cols = list(zip(*x, strict=True))
    beta = [log(yes/no)]+[0.]*(len(cols)-1)

    def evaluate(b):
        err, var, losses = [], [], []
        for row, hit, wt in zip(x,y,w,strict=True):
            z = sumprod(row,b)
            e = exp(-abs(z))
            low = e/(1+e)
            err.append(wt*(hit-(1-low if z>=0 else low)))
            var.append(wt*low*(1-low))
            losses.append(wt*(log1p(e)+max(0., -z if hit else z)))
        return fsum(losses)+5*sumprod(b[1:],b[1:]), err, var

    loss, err, var = evaluate(beta)
    for _ in range(60):
        score = [sumprod(col,err)-(10*beta[i] if i else 0.) for i,col in enumerate(cols)]
        if max(map(abs,score)) < 1e-9:
            return beta
        matrix = []
        for i,col in enumerate(cols):
            v = [a*t for a,t in zip(col,var)]
            row = [sumprod(v,z) for z in cols[:i+1]]
            if i:
                row[i] += 10
            matrix.append(row)
        delta = solve(matrix,score)
        for half in range(30):
            trial = [a+2.**-half*b for a,b in zip(beta,delta)]
            value, e, v = evaluate(trial)
            if value <= loss+1e-13*max(1.,loss):
                beta, loss, err, var = trial, value, e, v
                break
        else:
            raise ArithmeticError("Ridge line search failed")
    raise ArithmeticError("Ridge fit failed")


def margins(rows):
    if not rows:
        raise ValueError("No training cases after excluding the held wearer")
    w = weights(rows)
    stats = []
    for col in zip(*(r["features"] for r in rows),strict=True):
        mu = sumprod(w,col)/fsum(w)
        sd = 0. if min(col)==max(col) else sqrt(
            fsum(v*(a-mu)**2 for v,a in zip(w,col))/fsum(w))
        stats.append((mu,sd))

    def design(r):
        return (1.,)+tuple((a-mu)/sd if sd else 0.
                           for a,(mu,sd) in zip(r["features"],stats,strict=True))
    x = list(map(design,rows))
    models = [logistic(x,[r[k] for r in rows],w) for k in ("m","w")]

    def predict_one(r):
        z = design(r)
        return tuple(max(.01,min(.99,1/(1+exp(-max(-10.,sumprod(z,b)))))) for b in models)
    return predict_one


def calibrate(rows, pq):
    """Profile eta on [-5,5] using inner held-wearer predictions.

    Recode each observed cell as 11. If the original cell was discordant,
    its recoded log odds ratio is -eta. The derivative of log cell mass
    is the signed opposite cell divided by the quadratic discriminant root.
    """
    if not rows:
        raise ValueError("Empty calibration set")
    terms = [[],[]]
    for r,(p,q),w in zip(rows,pq,weights(rows),strict=True):
        if not r["m"]:
            p = 1-p
        if not r["w"]:
            q = 1-q
        d = 1-p-q
        terms[r["m"] != r["w"]].append((w,abs(d),2*(p*(1-p)+q*(1-q)),
            (p-q)**2,2*min(p*q,(1-p)*(1-q)),max(d,0.),max(-d,0.)))
    if not all(terms):
        return 5. if terms[0] else -5.

    def profile(eta, value=False):
        sums = []
        for group, odds in zip(terms,(exp(eta),exp(-eta))):
            points = []
            for w,d,v,c,u,opp,hit in group:
                root = sqrt(d*d+odds*(v+odds*c))
                small = odds*u/(d+odds*(1-d)+root)
                points.append(w*(log(hit+small) if value else (opp+small)/root))
            sums.append(fsum(points))
        return fsum(sums) if value else log(sums[0]/sums[1])

    # Signed cell scores are +/- normalized inverse cell probabilities,
    # whose absolute values sum to one. Each log absolute score therefore
    # has derivative bounded by one (a weighted average of score differences).
    # The log ratio of positive to negative score totals is 2-Lipschitz.
    # It vanishes at every interior optimum, even for multimodal profiles.
    candidates = [-5.,5.]
    work = [(-5.,5.,profile(-5.),profile(5.))]
    while work:
        lo,hi,left,right = work.pop()
        if abs(left)+abs(right) > 2*(hi-lo)+1e-12:
            continue
        mid = (lo+hi)/2
        if hi-lo < 1e-10:
            candidates.append(mid)
            continue
        center = profile(mid)
        work.extend(((lo,mid,left,center),(mid,hi,center,right)))
    return max(candidates,key=lambda v:(profile(v,True),-abs(profile(v))))


def wearer(r):
    value = r["wearer"]
    return None if value in ("unknown","",None) else value


def validate(rows):
    days = {}
    seen = set()
    for r in rows:
        if r["id"] in seen or days.setdefault(r["day"], wearer(r)) != wearer(r):
            raise ValueError("Require unique case IDs and one wearer per date")
        seen.add(r["id"])
        if r["x"] not in (0,1) or not all(isfinite(a) for a in (*r["features"],r["prior"])):
            raise ValueError("Invalid history")


def outer(training, test, cache):
    # Training has already excluded every date of the held wearer.
    def fitted(batch):
        key = frozenset(r["day"] for r in batch)
        if key not in cache:
            cache[key] = margins(batch)
        return cache[key]
    model = fitted(training)
    inner = {who:fitted([r for r in training if wearer(r)!=who])
             for who in dict.fromkeys(map(wearer,training))}
    pq = [inner[wearer(r)](r) for r in training]
    eta = calibrate(training,pq)
    # Ordinary outer training median, ties low. Reweight dates inside
    # each side. With no training cases at all on a side, reuse pooled.
    cut = median(r["prior"] for r in training)
    by_angle = {}
    for above in (False,True):
        group = [(r,probs) for r,probs in zip(training,pq) if (r["prior"]>cut)==above]
        by_angle[above] = calibrate(*zip(*group)) if group else eta
    xmean = sumprod(weights(training),[r["x"] for r in training])/len(training)
    results = []
    for r in test:
        p,q = model(r)
        shift = SHIFT*(r["x"]-xmean)
        split = by_angle[r["prior"]>cut]
        def triples(base):
            return tuple(probabilities(p,q,base+s) for s in (0.,shift,-shift))
        results.append(dict(id=r["id"],p=p,q=q,eta=eta,eta_split=split,xmean=xmean,
                            threshold=cut,pooled=triples(eta),split=triples(split)))
    return results


def forecast(development, later=()):
    """Return one dict per row, development then later, preserving input order.

    All training uses development only, excluding every date of the held
    wearer. Unknown wearers form one block. The held outcomes are never
    used in their own fold. Each of pooled and split contains unchanged,
    positive and reversed forecasts in that order. Each is (00,01,10,11).
    """
    dev = list(development)
    rows = dev+list(later)
    validate(rows)
    batches = defaultdict(list)
    for r in rows:
        batches[wearer(r)].append(r)
    predictions, cache = {}, {}
    for who,test in batches.items():
        training = [r for r in dev if wearer(r)!=who]
        for z in outer(training,test,cache):
            predictions[z["id"]] = z
    return [predictions[r["id"]] for r in rows]


def mean(xs):
    return fsum(xs)/len(xs)


def score(rows, pred):
    daily = defaultdict(list)
    for r, z in zip(rows, pred, strict=True):
        assert r["id"] == z["id"] and r["w"] is not None
        cell = 2*r["m"] + r["w"]
        daily[r["day"]].append([log(b[cell]/a[cell])
                                 for a,b,c in (z["pooled"],z["split"])] +
                                [log(z["pooled"][2][cell]/z["pooled"][0][cell])])
    dates = {d:list(map(mean,zip(*cases))) for d,cases in daily.items()}
    avg = list(map(mean,zip(*dates.values())))
    omit = {d:mean([x[0] for k,x in dates.items() if k!=d]) for d in dates}
    return dict(n=len(rows), dates=dates, mean=avg, omit=omit)


def run(data, shift):
    src = runpy.run_path(str(Path(__file__).with_name("section_motion.py")))
    all_rows, flow = src["assemble"](data,shift)
    for spaced in (True,False):
        rows = [r for r in all_rows if not spaced or r["disjoint"]]
        dev = [r for r in rows if r["day"] in src["DEV"]]
        later = [r for r in rows if r["day"] in src["LATER"]]
        assert len(dev)+len(later)==len(rows)
        pred = forecast(dev,[dict(r,m=None,w=None) for r in later])
        first = score(dev,pred[:len(dev)])
        second = score(later,pred[len(dev):])
        print(json.dumps(dict(shift=shift, spaced=spaced, dev=first, later=second, flow=flow if not shift else None),allow_nan=False))


def test():
    for eta in (0.,SHIFT,-SHIFT):
        a,b,c,d = probabilities(.27,.49,eta)
        assert abs(b+d-.49)<1e-10 and abs(c+d-.27)<1e-10
        assert abs(log(a*d/(b*c))-eta)<1e-10
    print("Fixed predicted margins and odds checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and --test or DATA")
    if sys.argv[1]=="--test":
        test()
    else:
        for shift in (0,-1,1):
            run(sys.argv[1], shift)
