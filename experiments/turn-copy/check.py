"""Independent sweep of each tag. Join completed states only. Fit by least squares."""
import csv
import gzip
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [["199a", "199b", "199c"], ["182a", "182b"], ["186a", "186b"],
         ["244a", "245a"], ["255b", "255c"], ["259a", "259b"]]
STEP = 60000


def records(path):
    with gzip.open(ROOT / path, "rt") as f:
        yield from csv.DictReader(f)


def sweep():
    selected = sum(PAIRS, [])
    m, rc, bz = defaultdict(list), defaultdict(list), defaultdict(set)
    for row in records("tagged-course/norway/headings.csv.gz"):
        k = row["tag"][-4:]
        if k not in selected or row["tag"][:4] not in ("sw05", "sw17", "sw19"):
            continue
        d = datetime.fromisoformat(row["start_utc"])-datetime(1970, 1, 1)
        m[k].append((round(d.total_seconds()*1000)+STEP,
                     round(10*float(row["heading_deg"])), float(row["pitch_deg"]),
                     float(row["least_depth_m"]), int(row["sonar"]=="yes"),
                     int(row["usable"] in ["yes", "care"])))
    for row in records("dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"):
        k = row["ind"][-4:]
        if k not in selected or row["ind"][:4] not in ("sw05", "sw17", "sw19"):
            continue
        if not (row["duration"] and row["GMTtime"]):
            continue
        a, length = [round(float(row[item])*1000) for item in ("GMTtime", "duration")]
        if length <= 0:
            continue
        if row["label"] == "BUZZ":
            bz[k].add(a)
        else:
            rc[k].append((a, a+length))

    def active(train, start, stop):
        spans = train[(train[:, 0] < stop) & (train[:, 1] > start)].clip(start, stop)
        points = np.unique(spans)
        if len(points) <= 1:
            return 0
        covered = ((points[:-1, None] >= spans[:, 0]) & (points[1:, None] <= spans[:, 1])).any(1)
        return np.diff(points)[covered].sum()/1000

    def sine(front, back):
        return (np.sin(np.deg2rad((front[1]-back[1])/10)) *
                np.cos(np.deg2rad(front[2])) * np.cos(np.deg2rad(back[2])))

    result = defaultdict(dict)
    for k in selected:
        seq = np.asarray(sorted(m[k]))
        marks, trains = np.array(sorted(bz[k])), np.array(rc[k])
        ends = seq[:, 0]
        for j in range(4, len(seq)):
            t = int(ends[j])
            if t-ends[j-4] != STEP*4 or not np.all(np.diff(ends[j-4:j+1]) == STEP):
                continue
            a, b, c, d, e = seq[j-4:j+1]
            if min(seq[j-4:j+1, 5])==0 or e[3]<100 or active(trains, t-120000, t)<10:
                continue
            q = marks[(marks>=t-300000) & (marks<t)]
            new = q[q>=t-60000]
            stale = q[(q>=t-240000) & (q<t-180000)]
            values = [e[3], e[2], e[3]-d[3], e[3]-a[3], sine(e, d), sine(c, b),
                      active(trains, t-300000, t), len(q), int(len(new)>0), int(len(stale)>0),
                      seq[j-4:j+1, 4].max()]
            target = sine(seq[j+1], e) if j+1<len(seq) and ends[j+1]==t+STEP else np.nan
            result[k][t] = (d[1], e[1], values, np.concatenate([new, stale]), target)
    return result, bz


def join(states, buzzes):
    for group, ids in enumerate(PAIRS):
        for i, tag in enumerate(ids):
            other = ids[(i-1) % len(ids)]
            other_times = np.array(list(states[other]))
            own_buzz = np.array(sorted(buzzes[tag]))
            for t, (_, degree, own, _, y) in states[tag].items():
                ix = other_times[(other_times<=t-15000) & (other_times>t-75000)]
                if not ix.size:
                    continue
                u, = ix
                old, a, x, marks, _ = states[other][u]
                d = ((a-old+1800) % 3600)-1800
                h = ((a-degree+1800) % 3600)-1800
                if not (150<=abs(d)<=1650 and 150<=abs(h)<=1650 and d*h<0):
                    continue
                if np.any(abs(own_buzz[:, None]-marks)<=1000) or not np.isfinite(y):
                    continue
                f = x+own+[np.sin(np.deg2rad(h/10)), np.cos(np.deg2rad(h/10)),
                           (t-u)/1000, abs(x[0]-own[0])]
                yield f"{other}/{tag}/{t}/{x[8]}/{x[9]}", group, f, np.sign(d), y


def main():
    sample = list(join(*sweep()))
    names, groups, features, side, target = map(np.array, zip(*sample))
    print("Case and cue SHA256", sha256("\n".join(sorted(names)).encode()).hexdigest())
    print("A end to B forecast, seconds", np.unique(features[:, -2]))
    assert len(target)==518 and features[:, 8].sum()==259
    errors = []
    for group in range(6):
        test = groups==group
        x, y = features[~test], target[~test]
        sd = np.std(x, axis=0)
        z = (features-x.mean(0)) / np.where(sd==0, 1, sd)
        design = np.vstack((np.c_[np.ones(len(x)), z[~test]],
                            np.c_[np.zeros(len(sd)), np.eye(len(sd))*np.sqrt(10)]))
        coeff = np.linalg.lstsq(design, np.r_[y, np.zeros(len(sd))], rcond=None)[0]
        pred = coeff[0] + z[test] @ coeff[1:]
        change = .15*side[test]
        a = features[test, 8]*change
        values = [pred*0, pred, pred+a, pred-a, pred+change*x[:, 8].mean(),
                  pred+features[test, 9]*change]
        errors.append(((np.clip(values, -1, 1)-target[test])**2).mean(1))
        print(PAIRS[group][0], test.sum(), int(features[test, 8].sum()),
              *[f"{v:.9f}" for v in errors[-1]])
    print("Mean", *[f"{v:.9f}" for v in np.mean(errors, axis=0)])


if __name__ == "__main__":
    main()
