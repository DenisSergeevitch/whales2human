"""Audit pooled AMAR705 event collisions in #1631 from frozen marks."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def window(row, hide):
    delays = {s[0]: s[2]*16 for s in row['seeds'] if s[0] != hide}
    times = sorted({round(t*16000) for _, times in row['receiver'] for t in times})
    predictions = [{k: round(q[0]*16000)+lag for k, lag in delays.items()} for q in row['queries']]
    choices, nearest = {}, Counter()
    for i, pred in enumerate(predictions):
        ranks = sorted((min(abs(u-t) for u in times), k) for k,t in pred.items())
        if sum(d <= 160 for d,k in ranks) != 1:
            continue
        d, k = ranks[0]
        events = [u for u in times if abs(u-pred[k]) == d]
        gap = ranks[1][0]-d if len(ranks) > 1 else float('inf')
        choices[i] = (d,k,events,gap)
        nearest[events[0]] += 1
    for i,q in enumerate(row['queries']):
        t, truth = q[:2]
        if hide is not None and truth != hide:
            continue
        cat = 'mask' if hide is not None else 'known' if truth in delays else 'outside'
        output = dict(file=row['first'],date=row['first'][8:16],block=row['block'],index=i,
                      sample=round(t*16000),category=cat,truth=truth,called=0)
        if i in choices:
            d,k,events,gap = choices[i]
            event = events[0]
            rival = min((abs(event-p) for j,pred in enumerate(predictions)
                         if i != j for p in pred.values()), default=float('inf'))
            output.update(called=1, category=('hit' if k == truth else 'wrong') if cat == 'known' else cat,
                          seed=k,event=event,residual=d,gap=gap,tie=int(len(events)>1),
                          shared=int(nearest[event]>1),conflict=int(rival<=160),rival=rival)
        yield output


def load():
    src = HERE / 'id-lagtag-windows.jsonl'
    if sha256(src.read_bytes()).hexdigest() != '972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0':
        raise ValueError(src)
    rows, seen = [], set()
    for line in src.read_text().splitlines():
        r = json.loads(line)
        if r['sample'] != 'transfer':
            continue
        key = (r['second'],r['offset'],r['block'])
        if key in seen:
            raise ValueError(key)
        seen.add(key)
        for mask in [None]+[s[0] for s in r['seeds']]:
            rows.extend(window(r, mask))
    if Counter(r['category'] for r in rows if r['called']) != {'hit':216,'wrong':4,'outside':24,'mask':33}:
        raise ValueError('replay')
    if len(rows) != 694 or sum(r['category']=='mask' for r in rows) != 286:
        raise ValueError('support')
    return rows


if __name__ == '__main__':
    rows = load()
    print('date category calls ties shared_nearest any_competitor')
    for day in ['all'] + sorted({r['date'] for r in rows}):
        for cat in ('hit','wrong','outside','mask'):
            subset = [r for r in rows if r['called'] and r['category']==cat and day in ('all',r['date'])]
            print(day, cat, len(subset), *(sum(r[k] for r in subset) for k in ('tie','shared','conflict')))
