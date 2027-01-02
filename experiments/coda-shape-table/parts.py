"""How much of the link of duration with the plain part of the first or last gap comes from how we make the codas up? #4465, #4466. python3 parts.py FOLDER > parts.txt     (NumPy, 2 minutes)
S02 without the coarse days, codas of 4 clicks or more, numbers of clicks with 4 codas or more on the date, 6 codas or more on the date"""
import collections, sys, warnings
import numpy as np
import cells as C, engine as E, tables as T

warnings.simplefilter("ignore"); rng = np.random.default_rng(20261229); B = 200
rows = T.load("S02", sys.argv[1]); late = {c.date for c in rows if c.more["coarse"]}; rows = [c for c in rows if c.date not in late and len(c.gaps) >= 3]
FIT = C.fits_for(rows, rng, False); C.FIT = FIT; C.B = B; by = collections.defaultdict(lambda: collections.defaultdict(list))
for c in rows: by[c.date][len(c.gaps)].append(c.gaps)
days = [{m: np.array(v).T for m, v in d.items() if len(v) >= 4} for d in by.values()]; days = [d for d in days if sum(G.shape[1] for G in d.values()) >= 6]


def order(G): return np.take_along_axis(np.broadcast_to(G, (B, *G.shape)), rng.random((B, *G.shape)).argsort(1), 1)


def score(make):
    """Mean over dates of the correlation of duration with the part of the first and the last gap"""
    out = []
    for d in days:
        Y = [make(G) for G in d.values()]; s = np.concatenate([y.sum(-2) for y in Y], -1); out.append([float(np.nan_to_num(E.rho(s, np.concatenate([y[..., k, :] / y.sum(-2) for y in Y], -1))).mean()) for k in (0, -1)])
    return np.mean(out, 0)


def share_dealt(k):
    """The real durations; the part of one gap dealt among the codas with the same number of clicks"""
    out = []
    for d in days: s = np.concatenate([G.sum(0) for G in d.values()]); y = np.concatenate([E.shuffled((G[k] / G.sum(0))[None], B, rng)[:, 0] for G in d.values()], -1); out.append(np.nan_to_num(E.rho(s, y)).mean())
    return np.mean(out)


real = score(lambda G: G); print(f"{len(days)} dates. Duration with the part of the first gap, of the last gap\n{'real codas':58s} {real[0]:+.2f}   {real[1]:+.2f}"); near = lambda G, j: (C.tied(G, rng) or [E.deal(G, B, rng)] * 2)[j]; seen = []
for title, make in (("first model, a common pace", lambda G: E.deal(G, B, rng)), ("third model, a common pace and tied neighbours", lambda G: near(G, 1)), ("second model, ties by distance only", lambda G: near(G, 0)), ("independent gaps", lambda G: E.deal(G, B, rng, False)), ("the gaps of each coda in random order", order), ("all gaps of a coda equal", lambda G: np.broadcast_to(G.mean(0), G.shape))):
    x = score(make); seen.append(x); print(f"{title:58s} {x[0]:+.2f}   {x[1]:+.2f}   left {real[0] - x[0]:+.2f}   {real[1] - x[1]:+.2f}", flush=True)
x = np.array([share_dealt(0), share_dealt(-1)]); seen.append(x); print(f"{'real durations, the part dealt inside the number of clicks':58s} {x[0]:+.2f}   {x[1]:+.2f}   left {real[0] - x[0]:+.2f}   {real[1] - x[1]:+.2f}"); s = np.array(seen); print(f"over these seven ways: first gap {s[:, 0].max():+.2f} to {s[:, 0].min():+.2f}, last gap {s[:, 1].max():+.2f} to {s[:, 1].min():+.2f}")
