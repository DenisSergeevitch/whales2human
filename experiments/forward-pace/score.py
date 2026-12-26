"""Compute paired errors, missing-outcome bounds, and prespecified controls."""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import FILES, issue, match, mean, parent, read, verify


def gain(i, target):
    h, q = i.forecasts()[:2]
    return 100 * (abs(target.log - h) - abs(target.log - q))


def summary(sent, results):
    pairs = [(i, results[i.key][1]) for i in sent]
    ok = [(i, y) for i, y in pairs if y]
    g = [gain(i, y) for i, y in ok]
    total = math.fsum(g)
    missing = math.fsum(100 * abs(i.forecasts()[1]-i.forecasts()[0]) for i, y in pairs if not y)
    # Each adversarial replacement can take gain as low as -|H-Q| or as high as +|H-Q|.
    residual, n_flip = abs(total), 0
    for delta in sorted((math.copysign(1, total)*z + 100*abs(i.forecasts()[1]-i.forecasts()[0])
                         for z, (i, _) in zip(g, ok)), reverse=True):
        if residual <= 1e-10:
            break
        residual -= delta
        n_flip += 1
    assert residual <= 1e-10
    losses = [mean(100*abs(i.forecasts()[k] - y.log) for i, y in ok) for k in range(4)]
    shifted = [(i, y) for i, y in ok if i.donor is not None]
    return dict(sent=len(sent), checked=len(ok), weeks=len({i.week for i, _ in ok}),
                losses=losses, gain=mean(g), wins=sum(v > 1e-10 for v in g),
                ties=sum(abs(v) <= 1e-10 for v in g), replace=n_flip,
                bounds=[(total+d*missing)/len(sent) for d in (-1,1)] if sent else None,
                donor_n=len(shifted), donor_losses=[
                    mean(100*abs(i.forecasts()[k]-y.log) for i,y in shifted) for k in (0,1,4)])


def grouped(sent, key):
    out = defaultdict(list)
    for i in sent:
        out[key(i)].append(i)
    return dict(sorted(out.items()))


def resample(sent, results):
    mat = []
    for v in grouped(sent, lambda i: i.week).values():
        gs = [gain(i, results[i.key][1]) for i in v if results[i.key][1]]
        mat.append((math.fsum(gs), len(gs)))
    boot = np.random.default_rng(2310).integers(len(mat), size=(10000,len(mat)))
    s, n = np.array(mat)[boot].sum(axis=1).T
    draws = s[n > 0] / n[n > 0]
    return dict(weeks=len(mat), empty=int((n == 0).sum()),
                interval=np.percentile(draws,[2.5,97.5]).tolist() if len(draws) else None)


def write_rows(file, rows):
    with file.open('x',newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def contrast(old, changed):
    a = {k:t for k, (_, t) in old.items() if t}
    b = {k:t for k, (_, t) in changed.items() if t}
    return dict(lost=len(a.keys()-b.keys()), added=len(b.keys()-a.keys()),
                changed=sum(a[k] != b[k] for k in a.keys() & b.keys()))


def run(out):
    verify()
    out.mkdir()
    files = {n:read(n) for n in FILES}
    original, flow = defaultdict(list), {}
    sent, strict = [], []
    for name, groups in files.items():
        for mode, row in parent(name):
            original[FILES[name][0] + '_' + mode].append(row)
        current, counts = issue(name, groups)
        flow[name] = counts
        sent.extend(current)
        strict.extend(issue(name, groups, D('.50'))[0])
        # Cut the input at every issued file and reconstruct the entire prefix.
        for t in {i.t for i in current}:
            prefix = {u:v for u,v in groups.items() if u <= t}
            assert issue(name, prefix)[0] == [i for i in current if i.t <= t]
    assert len(sent) == len({i.key for i in sent})
    report = {'recount':{}, 'screen': flow}
    for key, rows in original.items():
        x = np.array(rows)
        report['recount'][key] = [len(rows), *np.linalg.lstsq(x[:,:2], x[:,2], rcond=None)[0]]

    def follow(cases, **kw):
        return {i.key:match(i, files[i.name], **kw) for i in cases}

    base = follow(sent)
    report['main'] = summary(sent, base)
    report['follow'] = Counter(r for r,_ in base.values())
    report['by_cue'] = {k:Counter(base[i.key][0] for i in v)
                        for k,v in grouped(sent, lambda i: 'longer' if i.a.log>=i.c else 'shorter').items()}
    report['bootstrap'] = resample(sent, base)
    for label, key in [('panel',lambda i: FILES[i.name][0]), ('deployment',lambda i:i.name)]:
        report[label] = {k:summary(v,base) for k,v in grouped(sent,key).items()}
    for label, key in [('week', lambda i:i.week), ('deployment',lambda i:i.name)]:
        report['omit_'+label] = {k:mean(gain(i,base[i.key][1]) for i in sent if
                                   key(i)!=k and base[i.key][1]) for k in grouped(sent,key)}
    past = follow(sent, direction=-1)
    both = [i for i in sent if base[i.key][1] and past[i.key][1]]
    report['time'] = dict(both=len(both), gain_now=summary(both,base)['gain'],
                          gain_past=summary(both,past)['gain'])
    common = [i for i in sent if i.donor]
    proxy = follow(common, decoy=True)
    report['identity'] = dict(n=len(common), real=Counter(base[i.key][0] for i in common),
                              displaced=Counter(x[0] for x in proxy.values()))
    first = {}
    for i in sorted(sent,key=lambda j:(j.t,j.b.num,j.name)):
        y = base[i.key][1]
        if y:
            first.setdefault((i.name,y.line),i)
    report['checks'] = {}
    for mode, cases, kw in [('separation',strict,{}), ('closer',sent,dict(width=D('.05'))),
                             ('plus',sent,dict(shift=60)), ('minus',sent,dict(shift=-60)),
                             ('once',list(first.values()),{})]:
        z = follow(cases, **kw)
        report['checks'][mode] = {**summary(cases,z), **contrast(base,z)}

    dates = []
    for date,v in grouped(sent,lambda i:i.t.date().isoformat()).items():
        r = summary(v,base)
        dates.append(dict(date=date, issued=r['sent'], checked=r['checked'],
                          gain=round(r['gain'],8) if r['gain'] is not None else ''))
    write_rows(out/'dates.csv',dates)
    report['date_mean'] = mean(r['gain'] for r in dates if r['checked'])
    decisions = []
    for i in sent:
        why,y = base[i.key]
        decisions.append(dict(deployment=i.name, date=i.t.date(), B=i.b.line, A=i.a.line,
                              status=why, target=y.line if y else '',
                              gain=round(gain(i,y),8) if y else '',
                              leverage=round(100*abs(i.forecasts()[0]-i.forecasts()[1]),8)))
    write_rows(out/'decisions.csv',decisions)
    def rounded(v):
        if isinstance(v,dict):
            return {k:rounded(x) for k,x in v.items()}
        if isinstance(v,list):
            return list(map(rounded,v))
        return round(float(v),8) if isinstance(v,float) else v
    (out/'scores.json').write_text(json.dumps(rounded(report), indent=2, sort_keys=True,
                                              allow_nan=False)+'\n')
    print(json.dumps(rounded(report['main'])))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
