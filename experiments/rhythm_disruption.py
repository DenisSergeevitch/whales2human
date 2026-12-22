"""T-874. Does a break in the incoming rhythm raise the wearer's activity?

See rhythm-disruption-plan.md. Movement readers, copy rule and deployments come
unchanged from acceleration.py (#18).
"""
import argparse
import contextlib
import csv
import importlib.util
import io
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("acceleration",
                                              Path(__file__).with_name("acceleration.py"))
acc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acc)

GAP = Decimal(".015")
NEAR = Decimal(".005")
STABLE = Decimal(".010")
WINDOW = Decimal(10)
FOLD = {"sw078a": "078a+085a", "sw085a": "078a+085a"}


def read(root):
    """S01 rows on the seven primary tags, with REC and local role."""
    rows = defaultdict(list)
    path = acc.verified(root, "S01/sperm-whale-dialogues.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][:6]
            if tag not in acc.DEPLOYMENTS:
                continue
            gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            clicks = tuple(accumulate(gaps, initial=Decimal(r["TsTo"])))
            rows[tag].append(dict(row=number, rec=r["REC"], role=int(r["Whale"]),
                                  clicks=clicks))
    return rows


def contour(clicks):
    gaps = [clicks[k+1] - clicks[k] for k in range(4)]
    return tuple(-1 if d < -STABLE else 1 if d > STABLE else 0
                 for d in (gaps[k+1] - gaps[k] for k in range(3)))


def openings(calls, audit):
    """Qualifying non-wearer openings on one tag, in (fifth, row) order."""
    marks = sorted((t, c["row"]) for c in calls for t in c["clicks"])
    times = [t for t, _ in marks]
    complete = sorted((c for c in calls if len(c["clicks"]) >= 5),
                      key=lambda c: (c["clicks"][4], c["row"]))
    kept, earlier = [], []
    for c in complete:
        opening = c["clicks"][:5]
        before = list(earlier)
        earlier.append(opening)
        if c["role"] == 1:
            continue
        audit["non-wearer five-click"] += 1
        if min(opening[k+1] - opening[k] for k in range(4)) < GAP:
            audit["gap < 15 ms"] += 1
            continue
        lo = bisect_left(times, opening[0] - Decimal(".5"))
        hi = bisect_right(times, opening[4])
        others = [t for t, row in marks[lo:hi] if row != c["row"]]
        if any(abs(t - k) <= NEAR for t in others for k in opening):
            audit["conflict"] += 1
            continue
        if any(acc.possible_copy(e, opening) for e in before):
            audit["copy"] += 1
            continue
        kept.append(c)
    return kept


def previous(kept, i, same_role):
    now = kept[i]
    first = now["clicks"][0]
    best = None
    for j, c in enumerate(kept):
        if j == i or c["rec"] != now["rec"]:
            continue
        if same_role and c["role"] != now["role"]:
            continue
        fifth = c["clicks"][4]
        if fifth < first and first - fifth <= WINDOW and \
                not acc.possible_copy(c["clicks"][:5], now["clicks"][:5]):
            if best is None or (fifth, c["row"]) > (best["clicks"][4], best["row"]):
                best = c
    return best


def logsd(x):
    s = x.std()
    return np.log(s) if np.isfinite(s) and s > 0 else None


def movement(samples, f, v):
    """#18 predictors at anchors f (first) and v (fifth), plus activity through issue."""
    if f - 210 < 0 or v + 110 > len(samples):
        return None
    parts = [logsd(samples[f-210:f-110, 0]), logsd(samples[f-110:f-10, 0]),
             logsd(samples[f-10:v, 0]), logsd(samples[v+10:v+110, 0])]
    posture = samples[f-110:f-10, 1:].reshape(2, 50, 2).mean(axis=1).ravel()
    if None in parts or not np.isfinite(posture).all():
        return None
    return [parts[0], parts[1], *posture, parts[2]], parts[3]


def build(root, same_role=False, verbose=False):
    calls = read(root)
    out = []
    for tag, (date, _) in acc.DEPLOYMENTS.items():
        audit = Counter()
        kept = openings(calls[tag], audit)
        with contextlib.redirect_stdout(io.StringIO()):
            samples = acc.measurements(root, tag)
        starts = [sorted(c["clicks"][0] for c in calls[tag] if (c["role"] == 1) == w)
                  for w in (True, False)]
        for i, c in enumerate(kept):
            p = previous(kept, i, same_role)
            if p is None:
                audit["no previous"] += 1
                continue
            t1, t5 = c["clicks"][0], c["clicks"][4]
            f, v = int(10*t1), int(10*t5)
            real = movement(samples, f, v)
            if real is None:
                audit["coverage"] += 1
                continue
            s = (v - f) + 120
            placebo = movement(samples, f - s, v - s)
            history = [bisect_left(t, t1 - 1) - bisect_left(t, t1 - 21) for t in starts]
            prev_code, cur_code = contour(p["clicks"]), contour(c["clicks"])
            context = [*prev_code,
                       np.log(float(t5 - t1)), np.log(float(p["clicks"][4] - p["clicks"][0])),
                       np.log(float(t1 - p["clicks"][4])), float(c["role"] != p["role"])]
            audit["scored"] += 1
            out.append(dict(tag=tag, date=date, fold=FOLD.get(tag, tag), row=c["row"],
                            prev_row=p["row"], fifth=t5, cur=cur_code, prev=prev_code,
                            change=c["role"] != p["role"],
                            x=real[0] + history + context, y=real[1],
                            px=None if placebo is None else placebo[0] + history + context,
                            py=None if placebo is None else
                            logsd(samples[f-110:f-10, 0])))
        if verbose:
            print(date, tag, dict(audit))
    return out


def disruption(cur, prev):
    return float(sum(a != b for a, b in zip(cur, prev)))


def fit(x, y, folds):
    pred = np.empty_like(y)
    slopes = {}
    for fold in sorted(set(folds)):
        train = folds != fold
        scale = x[train].std(axis=0)
        scale[scale == 0] = 1
        z = (x - x[train].mean(axis=0)) / scale
        intercept = y[train].mean()
        beta = np.linalg.solve(z[train].T @ z[train] + 10*np.eye(x.shape[1]),
                               z[train].T @ (y[train] - intercept))
        pred[~train] = intercept + z[~train] @ beta
        slopes[fold] = beta[-1] / scale[-1]
    return pred, slopes


def date_mse(dates, y, pred):
    return np.mean([np.mean((y[dates == d] - pred[dates == d]) ** 2)
                    for d in sorted(set(dates))])


def score(events, cues, target="y", features="x"):
    x = np.array([e[features] for e in events], float)
    y = np.array([e[target] for e in events], float)
    folds = np.array([e["fold"] for e in events])
    dates = np.array([e["date"] for e in events])
    base, _ = fit(x, y, folds)
    cue, slopes = fit(np.column_stack((x, cues)), y, folds)
    h, d = date_mse(dates, y, base), date_mse(dates, y, cue)
    return h, d, h - d, slopes


def rotations(events, observed, draws=999):
    strata = defaultdict(list)
    for i, e in sorted(enumerate(events), key=lambda v: (v[1]["date"], v[1]["fifth"])):
        strata[e["date"], e["prev"], e["change"]].append(i)
    rng = np.random.default_rng(0)
    null = []
    for _ in range(draws):
        cur = [e["cur"] for e in events]
        for idx in strata.values():
            k = rng.integers(len(idx))
            moved = [cur[j] for j in idx]
            moved = moved[-k:] + moved[:-k] if k else moved
            for j, c in zip(idx, moved):
                cur[j] = c
        cues = np.array([disruption(c, e["prev"]) for c, e in zip(cur, events)])
        null.append(score(events, cues)[2])
    null = np.array(null)
    return null.mean(), (1 + np.sum(null >= observed)) / (draws + 1)


def main(root, details):
    events = build(root, verbose=True)
    cues = np.array([disruption(e["cur"], e["prev"]) for e in events])
    dates = sorted(set(e["date"] for e in events))
    print("\ndate        forecasts  disruption 0/1/2/3  >0")
    for d in dates:
        c = Counter(int(cues[i]) for i, e in enumerate(events) if e["date"] == d)
        print(d, f"{sum(c.values()):9}", " ".join(f"{c[k]:4}" for k in range(4)),
              f"{sum(c.values()) - c[0]:5}")
    support = sum(sum(1 for i, e in enumerate(events) if e["date"] == d and cues[i] > 0) >= 40
                  for d in dates)
    print(f"Total {len(events)}, disruption > 0 in {int(np.sum(cues > 0))}; "
          f"dates with >= 40: {support}")
    if support < 4:
        print("Verdict: identification gap")
        return

    h, d, g, slopes = score(events, cues)
    rel = g / h
    print(f"\nDate-equal MSE  H {h:.6f}  D {d:.6f}  G {g:+.6f}  relative gain {rel:+.4%}")
    print("Fold slopes (log SD per disruption step):",
          " ".join(f"{k} {v:+.5f}" for k, v in sorted(slopes.items())))
    positive = sum(v > 0 for v in slopes.values())
    mean, tail = rotations(events, g)
    print(f"Conditional rotation: null mean {mean:+.6f}, upper tail {tail:.3f}")

    keep = [e for e in events if e["date"] != "2015-03-02"]
    kc = np.array([disruption(e["cur"], e["prev"]) for e in keep])
    g_omit = score(keep, kc)[2]
    print(f"Without 2015-03-02: G {g_omit:+.6f}")

    both = [e for e in events if e["px"] is not None and e["py"] is not None]
    bc = np.array([disruption(e["cur"], e["prev"]) for e in both])
    hb, db, gb, _ = score(both, bc)
    hp, dp, gp, pslopes = score(both, bc, target="py", features="px")
    print(f"Placebo subset {len(both)}: real G {gb:+.6f} ({gb/hb:+.4%}); "
          f"placebo H {hp:.6f} D {dp:.6f} G {gp:+.6f} ({gp/hp:+.4%})")

    print("\nSensitivities (reported only)")
    same = build(root, same_role=True)
    sc = np.array([disruption(e["cur"], e["prev"]) for e in same])
    hs, _, gs, ss = score(same, sc)
    print(f"Same local role: {len(same)} forecasts, G {gs:+.6f} ({gs/hs:+.4%}), "
          f"positive slopes {sum(v > 0 for v in ss.values())}/6")
    spaced, last = [], {}
    for e in sorted(events, key=lambda e: (e["tag"], e["fifth"])):
        if e["tag"] not in last or e["fifth"] - last[e["tag"]] >= 11:
            spaced.append(e)
            last[e["tag"]] = e["fifth"]
    pc = np.array([disruption(e["cur"], e["prev"]) for e in spaced])
    hn, _, gn, sn = score(spaced, pc)
    print(f"Non-overlapping: {len(spaced)} forecasts, G {gn:+.6f} ({gn/hn:+.4%}), "
          f"positive slopes {sum(v > 0 for v in sn.values())}/6")

    checks = [rel >= .02, positive >= 5, tail <= .05, g_omit > 0,
              gp / hp < .02 and gp / hp < gb / hb]
    print("\nChecks (relative >= 2%, slopes >= 5/6, tail <= .05, without 2015-03-02, placebo):",
          checks)
    if all(checks):
        verdict = "supported (exploratory candidate)"
    elif g <= 0 or sum(v < 0 for v in slopes.values()) > 3:
        verdict = "failed"
    else:
        verdict = "inconclusive"
    print("Verdict:", verdict)
    if details:
        print("\ndate row prev_row current previous disruption role_change target")
        for e, c in zip(events, cues):
            print(e["date"], e["row"], e["prev_row"], "".join("-0+"[k+1] for k in e["cur"]),
                  "".join("-0+"[k+1] for k in e["prev"]), int(c), int(e["change"]),
                  f"{e['y']:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of the S01 and S06 directories")
    parser.add_argument("--details", action="store_true", help="list every forecast")
    args = parser.parse_args()
    main(args.root, args.details)
