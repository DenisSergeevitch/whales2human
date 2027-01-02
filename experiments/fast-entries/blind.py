"""Post hoc: would a rule that cannot tell the gap orders apart do the same?"""

import sys
from collections import Counter, defaultdict
from itertools import combinations
from math import expm1, log
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as base
from early import S, PROMPTS, streams, trials
from order_score import arm, relative, gaps, MS


def pairs(rows, rule):
    groups = defaultdict(list)
    for r in rows:
        if rule(r):
            groups[r.piece, r.a.role].append(r)
            if rule == arm and (r.b is not None or rule(r) < 0):
                print(r.piece[0], r.a.line, 'first' if rule(r) > 0 else 'last',
                      'gaps ms', *(f'{x/MS:.4f}' for x in gaps(r)), 'B', r.b or '-')
    for prefix in 'GM':
        n = discordant = close = mirrors = history = 0
        for block in groups.values():
            if not block[0].group.startswith(prefix):
                continue
            for a, b in combinations(block, 2):
                if rule(a) == rule(b) or b.a.t <= a.a.clicks[3]+S:
                    continue
                n += 1
                discordant += (a.b is None) != (b.b is None)
                x, y = gaps(a), gaps(b)
                span = abs(sum(x)-sum(y))
                distance = max(abs(x[j]-y[2-j]) for j in range(3))
                age = abs(expm1(a.history[1])-expm1(b.history[1]))
                close += span <= 10*MS
                match = max(span, distance) <= 10*MS
                mirrors += match
                history += match and age <= .5+1e-10
                if match or rule == arm:
                    print(f'  {a.piece[0]} {a.a.line}/{b.a.line} hits {int(a.b is not None)}/{int(b.b is not None)}',
                          f'span={span/MS:.4f}ms gap-max={distance/MS:.4f}ms B-age-diff={age:.4f}s')
        print(prefix, 'edges / discordant / close / mirror / history:', n, discordant, close, mirrors, history)


def losses(rows, rule):
    # Second optimizer, same input histories; evaluate the update on the logit scale.
    x = np.array([(*r.history, *sorted(gaps(r)), gaps(r)[1], int(rule(r) != 0)) for r in rows])
    y = np.array([int(r.b is not None) for r in rows])
    sign = np.array([rule(r) for r in rows])
    group = np.array([r.group for r in rows])
    earlier = np.array([g.startswith('G') for g in group])
    for prefix, panel in (('G', earlier), ('M', ~earlier)):
        result = []
        changed = hits = total = 0
        for g in sorted(set(group[panel & (sign != 0)])):
            test = (group == g) & (sign != 0)
            train = earlier & (group != g)
            sample = x[train]
            sd = np.where(np.ptp(sample, axis=0) == 0, np.inf, sample.std(axis=0))
            design = np.column_stack((np.ones(len(rows)), (x-sample.mean(axis=0))/sd))
            data, target = design[train], y[train]

            def objective(w):
                z = data @ w
                value = (np.logaddexp(0, z)-target*z).sum()+5*(w[1:] @ w[1:])
                gradient = (expit(z)-target) @ data
                gradient[1:] += 10*w[1:]
                return value, gradient

            fit = minimize(objective, np.zeros(data.shape[1]), method='BFGS', jac=True)
            if np.max(np.abs(fit.jac)) > 2e-5:
                raise ArithmeticError(fit.message)
            logits = design[test] @ fit.x
            contrasts = np.vstack((np.zeros(len(logits)), np.abs(sign[test]), sign[test]))
            predictions = expit(logits+contrasts*log(1.5)/2)
            result.append(((predictions-y[test])**2).mean(axis=1))
            different = predictions[1] != predictions[2]
            total += len(logits)
            changed += different.sum()
            hits += y[test][different].sum()
        base_loss, blind, ordered = np.mean(result, axis=0)
        print(f'{prefix} changed={changed}/{total} hits={hits} baseline-blind={base_loss-blind:+.7f}',
              f'blind-ordered={blind-ordered:+.7f} baseline-ordered={base_loss-ordered:+.7f}')


def main(retag, dialogues, folder, may):
    raw, _, _, sensors, _ = base.inputs(retag, dialogues, folder)
    rows = []
    for key, calls in streams(raw, may):
        for r in trials(key, calls, defaultdict(Counter)):
            if not r.interior:
                continue
            if key[0] in sensors:
                lo, hi = sensors[key[0]][2:4]
                if r.a.line in PROMPTS or r.a.t < lo*S or r.a.clicks[3]+S > hi*S:
                    continue
            rows.append(r)
    for rule in (arm, relative):
        print(rule.__name__)
        pairs(rows, rule)
        losses(rows, rule)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
