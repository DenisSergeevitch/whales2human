"""Fixed-minute range choices at all six published height settings."""
import csv
from pathlib import Path
import runpy
from statistics import median
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE/'measured-whales'
HEIGHTS = (4., 4.5, 5., 5.5, 6., 6.5)


def estimates():
    m = runpy.run_path(str(DATA/'count.py'))
    judge = m['Judge'](DATA, m['TEST'])
    assert len(judge.P) == 7
    minutes = m['table'](DATA/'minutes.csv')
    for w in m['table'](DATA/'every_whale.csv'):
        if w['counts'] != '1':
            continue
        mic = w['microphone']
        rows = [r for r in minutes if r['microphone'] == mic and r['whale'] == w['whale']]
        assert len(rows) == int(w['minutes']) >= 4 and float(w['score']) >= 4
        time, echo, copy = (np.array([float(r[k]) for r in rows]) for k in ('s','echo','copy'))
        depth = m['TEST'][mic][4]
        tracks = {k: judge.far(k, mic, time) for k in judge.P}
        results = {}
        for h in HEIGHTS:
            est = m['both'](echo, copy, depth, h)[0]
            errors = {}
            for k, (far, _, ok) in tracks.items():
                if ok.sum() < 2:
                    continue
                errors[k] = np.median(abs(est[ok]/far[ok]-1))
                # Independent scalar form of the same range equation.
                check = []
                for i in np.flatnonzero(ok):
                    t = 1.5*echo[i]
                    s = max(.02, min(1., .75*copy[i]/h))
                    r = (depth**2-t**2/4)/(depth*s+t/2)
                    check.append(abs(far[i]-r)/far[i])
                assert abs(median(check)-errors[k]) < 1e-12
            results[h] = {k for k in errors if errors[k] <= .20}
            if h == 4.5:
                assert round(float(errors[int(w['likest'])]), 3) == float(w['wrong'])
        yield mic, int(w['likest']), len(errors), results


def decide(groups):
    choices = {next(iter(g)) for g in groups if len(g) == 1}
    zero = any(not g for g in groups)
    multiple = any(len(g) > 1 for g in groups)
    conflict = len(choices) > 1
    unique = next(iter(choices)) if not (zero or multiple or conflict) else None
    return unique, zero, multiple, conflict


def summarize(rows, hidden, height):
    counts = dict(mode='hidden' if hidden else 'intact', height=height, sequences=len(rows),
                  mic_ref=len({(m,k) for m,k,_,_ in rows}), candidates=0,
                  two_or_more=0, issued=0, holds=0, correct=0, errors=0, target_pass=0,
                  no_pass=0, multiple=0, conflicting=0, new_issue=0, same=0,
                  switch=0, lost_correct=0, lost_error=0, held_both=0)
    for _, ref, n, sets in rows:
        masks = {h: s-{ref} if hidden else s for h,s in sets.items()}
        selected = list(masks.values()) if height == 'grid' else [masks[height]]
        pick, zero, many, conflict = decide(selected)
        base = decide([masks[4.5]])[0]
        counts['candidates'] += n-hidden
        counts['two_or_more'] += n-hidden >= 2
        counts['issued'] += pick is not None
        counts['holds'] += pick is None
        counts['correct'] += pick == ref
        counts['errors'] += pick is not None and pick != ref
        counts['target_pass'] += all(ref in s for s in selected)
        counts['no_pass'] += zero
        counts['multiple'] += many
        counts['conflicting'] += conflict
        if base is None:
            transition = 'held_both' if pick is None else 'new_issue'
        elif pick is None:
            transition = 'lost_correct' if base == ref else 'lost_error'
        else:
            transition = 'same' if pick == base else 'switch'
        counts[transition] += 1
    return counts


if __name__ == '__main__':
    rows = list(estimates())
    assert len(rows) == 10
    result = [summarize(rows, hidden, h) for hidden in (False, True) for h in (*HEIGHTS, 'grid')]
    with (HERE/'id-rangenull.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)
