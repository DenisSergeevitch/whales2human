"""Reproduce the frozen S02 to S03 local template test with NumPy."""
import argparse
from collections import Counter
import csv
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

FILES = {
    'S02': ('pacific_coda_data.csv', '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
    'S03': ('codasp.galapagos.20260423.csv', '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'),
}
K = 32
RULES = ('pooled', 'local', 'elsewhere', 'repeat')


def load(root, source):
    name, digest = FILES[source]
    path = root / source / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    seen, counts, rows = set(), Counter(), []
    with path.open(encoding='utf-8-sig', newline='') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts['rows'] += 1
            if source == 'S02':
                if len(r['date']) != 10 or r['date'][:4] != r['year'] or int(r['year']) >= 2023:
                    counts['date excluded'] += 1
                    continue
                day = date.fromisoformat(r['date'])
                key = day, r['grpvar'], r['coda_number']
            else:
                day = datetime.strptime(r['date'], '%Y%m%d').date()
                if day.year != 2023:
                    counts['date excluded'] += 1
                    continue
                key = day, r['codanum']
            if key in seen:
                raise ValueError(f'duplicate key at line {line}')
            seen.add(key)
            n = int(r.get('nclicks', 6))
            gaps = [float(r[f'ICI{i}'] or '0') if i < n else 0. for i in range(1, 6)]
            if not all(np.isfinite(g) and g >= .015 for g in gaps[:3]):
                counts['no opening'] += 1
                continue
            counts['issued'] += 1
            if not (np.isfinite(gaps[3]) and gaps[3] > 0):
                counts['no fourth gap'] += 1
            rows.append((line, day.isoformat(), r.get('loc') == 'GAL', *gaps))
    print(source, dict(counts))
    return rows


def score(values, z):
    """CRPS by sorted ranks, then the median of times relative to gap three."""
    a = np.sort(values)
    n = len(a)
    half_spread = a @ (2*np.arange(n) + 1 - n) / n**2
    return np.mean(abs(a-z)) - half_spread, np.median(np.exp(a))


def forecast(rows, tests, mode):
    line, day, site, *gaps = map(np.asarray, zip(*rows))
    logs = np.log(np.column_stack(gaps[:3]))
    outcome = np.log(gaps[3]/gaps[2])
    results = []
    exact = 0
    for i, d, _, a, b, c, t, next_gap in tests:
        d2 = np.sum((logs - np.log([a,b,c]))**2, axis=1)
        exact += int(np.any(d2 == 0))
        order = np.lexsort((line, d2))
        if mode == 'no_exact':
            order = order[d2[order] != 0]
        forecasts = []
        for candidates in (order, order[site[order]], order[~site[order]]):
            if mode == 'one_per_date':
                _, first = np.unique(day[candidates], return_index=True)
                candidates = candidates[np.sort(first)]
            if len(candidates) < K:
                print('abstain', mode, 'too few donors')
                return []
            forecasts.append(outcome[candidates[:K]])
        forecasts.append(np.zeros(1))
        if not (np.isfinite(t) and t > 0):
            continue
        z = np.log(t/c)
        scores, medians = map(np.asarray, zip(*(score(v,z) for v in forecasts)))
        results.append((i,d,next_gap>0,t,scores,c*medians))
    print(mode, 'exact openings among issued', exact)
    return results


def tail(gains):
    """All sign assignments by summing two halves, including zero gains."""
    def sums(x):
        a = np.zeros(1)
        for z in x:
            a = np.r_[a+z, a-z]
        return a
    left, right = np.array_split(gains, 2)
    a, b = sums(left), np.sort(sums(right))
    count = np.sum(len(b) - np.searchsorted(b, gains.sum()-1e-12-a))
    return count, len(a)*len(b)


def summarize(label, results, writer):
    if not results:
        return
    lines, dates, _, times, losses, predicted = map(np.asarray, zip(*results))
    days = np.unique(dates)
    absolute = 1000 * abs(times[:,None]-predicted)
    daily = np.array([losses[dates == d].mean(axis=0) for d in days])
    daily_ms = np.array([absolute[dates == d].mean(axis=0) for d in days])
    by_date = daily[:,0] - daily[:,1]
    delta = losses[:,0] - losses[:,1]
    counts = Counter(dates)
    contributed = delta / np.array([len(days) * counts[d] for d in dates])
    print(label, 'calls dates',len(lines),len(days),'date wins ties losses',
          (by_date>0).sum(),(by_date==0).sum(),(by_date<0).sum())
    print('equal date CRPS', daily.mean(axis=0), 'gain %.12f pooled %.12f' % (by_date.mean(),delta.mean()))
    print('equal date MAE ms',daily_ms.mean(axis=0))
    if label == 'primary':
        rng = np.random.default_rng(621)
        samples = rng.choice(by_date,size=(10000,len(days))).mean(axis=1)
        omit = (by_date.sum()-by_date)/(len(days)-1)
        print('relative gain',by_date.mean()/daily[:,0].mean(),'bootstrap',np.quantile(samples,[.025,.975]))
        print('omission',omit.min(),omit.max(),'tail',*tail(by_date))
        for day, risk, value in zip(days,daily,by_date):
            print(day,np.sum(dates==day),'%.9f %.9f %+.9f'%(risk[0],risk[1],value))
        for k in (contributed.argmax(),contributed.argmin(),delta.argmax(),delta.argmin()):
            print('extreme, weighted then raw',lines[k],dates[k],times[k],predicted[k,:2],losses[k,:2],contributed[k])
    if writer is not None:
        for line,d,t,l,p in zip(lines,dates,times,losses,predicted):
            writer.writerow([label,line,d,t,*l,*p])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='data directory with S02 and S03')
    parser.add_argument('--details', type=Path)
    args = parser.parse_args()
    np.set_printoptions(precision=10)
    refs = [r for r in load(args.root,'S02') if np.isfinite(r[6]) and r[6] > 0]
    tests = load(args.root, 'S03')
    for label in (True,False):
        sub = [r for r in refs if r[2]==label]
        print('local' if label else 'elsewhere','templates dates',len(sub),len({r[1] for r in sub}))
    out = args.details.open('w',newline='') if args.details else None
    try:
        writer = csv.writer(out,delimiter='\t',lineterminator='\n') if out else None
        if writer is not None:
            writer.writerow(['mode','line','date','observed_s',*RULES,*[r+'_median_s' for r in RULES]])
        print('order',RULES)
        for mode in ('primary','one_per_date','no_exact'):
            cases = forecast(refs,tests,mode)
            summarize(mode,cases,writer)
            if mode=='primary':
                summarize('interior',[r for r in cases if r[2]],writer)
    finally:
        if out:
            out.close()


if __name__ == '__main__':
    main()
