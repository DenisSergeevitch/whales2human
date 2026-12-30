"""Standard-library audit of Variable aggregates. No score arrays or model fitting."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from free_recount import upper  # direct binomial summation, one-sided tail 0.05/8

ARMS = ('free', 'linked', 'silent', 'double')
STRESS = ('side', 'same')
MODELS = ('Wide', 'Mix82', 'Variable')


def pair(fields, a, b, timing=False):
    """Marginal counts a and b must reconstruct one feasible paired table."""
    g, l, n = map(int, fields[:3])
    both = a-g
    assert n == 4000 and both == b-l and min(g, l, both, n-both-g-l) >= 0
    lo = 100*(1-upper(n-g, n)-upper(l, n))
    hi = 100*(upper(g, n)+upper(n-l, n)-1)
    expected = [100*(a-b)/n, lo] + ([hi] if timing else [])
    assert len(fields) == len(expected)+3
    assert all(abs(float(z)-v) <= .00000501 for z, v in zip(fields[3:], expected))
    return (lo > -2 and hi < 2) if timing else lo > 0


def overlap(values, hits, timing=None):
    n, all_four, any_arm, low, high = map(int, values)
    assert n == 4000 and low == min(hits) and high == max(hits)
    assert 0 <= all_four <= low <= high <= any_arm <= n
    # Across the union excluding the intersection, each target is hit 1 to 3 times.
    assert any_arm+3*all_four <= sum(hits) <= 3*any_arm+all_four
    if timing:
        g, l = map(int, timing[:2])
        common, either = hits[1]-g, hits[0]+g  # Free and Linked
        assert all_four <= common <= either <= any_arm
        # Silent and Double must cover every new member of the union. At least
        # one of these arms must miss each member of common outside all_four.
        assert any_arm-either+2*all_four <= sum(hits[2:]) <= 2*any_arm-common+all_four
        print('Free/Linked changed', g+l, 'both', common, 'either', either)


def recount(lines):
    rows, gains, gaps, summary, replacements = {}, {}, {}, {}, {}
    retro = {}
    for line in lines:
        t = line.split()
        if not t or t[0] not in ('ROW', 'GAIN', 'GAP', 'STABLE', 'RETRO') or t[1] == 'panel':
            continue
        tag = t[1]
        assert tag in ('N', 'V')
        if t[0] == 'RETRO':
            assert t[2] in ARMS+STRESS and t[3] == 'Wide' and (tag, t[2]) not in retro
            retro[tag, t[2]] = tuple(map(int, t[4:]))
        elif t[0] == 'GAP':
            assert tag not in gaps
            gaps[tag] = t[2:]
        elif t[0] == 'STABLE':
            assert t[2] in MODELS and (tag, t[2]) not in summary
            summary[tag, t[2]] = t[3:]
        elif t[0] == 'GAIN':
            assert t[2] in ARMS[2:] and (tag, t[2]) not in gains
            gains[tag, t[2]] = t[3:]
        else:
            arm, model = t[2:4]
            assert arm in ARMS+STRESS and model in MODELS and (tag, arm, model) not in rows
            p, fp, w, a, b, r, u, v, z = map(int, t[4:])
            assert p == (8000 if arm in ARMS else 2000)
            assert 0 <= u <= r <= p and 0 <= fp-u <= p-r
            assert replacements.setdefault((tag, p), r) == r
            for alarms, hits, wins in ((w, a, v), (fp-w, b, z)):
                assert all(0 <= k <= p//2 for k in (alarms, hits, wins))
                assert hits-alarms <= wins <= p//2+hits-alarms
            rows[tag, arm, model] = a, b, fp <= p//100 and w <= p//200, fp
    assert len(rows) == 36 and len(gains) == 4 and len(gaps) == 2 and len(summary) == 6
    # A monotone cutoff implies these inequalities. Maximality needs the full scores.
    for (tag, arm), (fp, h) in retro.items():
        budget = rows[tag, arm, 'Variable'][3]
        old, _, _, old_fp = rows[tag, arm, 'Wide']
        assert 0 <= fp <= budget and 0 <= h <= (4000 if arm in ARMS else 1000)
        if old_fp <= budget:
            assert h >= old and fp >= old_fp
        else:
            assert h <= old
    caps, benefit, timing = [], [], []
    for tag in 'NV':
        assert 0 <= replacements[tag, 8000]-replacements[tag, 2000] <= 6000
        for arm in ARMS:
            a, b, cap, _ = rows[tag, arm, 'Variable']
            caps.append(cap)
            if arm in ARMS[2:]:
                c, d, _, _ = rows[tag, arm, 'Wide']
                benefit.append(pair(gains[tag, arm], a, c))
                print(tag, arm, 'weak/strong changes', a-c, b-d, 'positive lower limit', benefit[-1])
        for model in MODELS:
            h = [rows[tag, arm, model][0] for arm in ARMS]
            if model == 'Variable':
                timing.append(pair(gaps[tag], h[1], h[0], timing=True))
                print(tag, 'interval inside +/-2 pp', timing[-1], 'half weak found', min(h) >= 2000)
            overlap(summary[tag, model], h, gaps[tag] if model == 'Variable' else None)
        print(tag, 'Variable over a cap', [k for k in ARMS+STRESS if not rows[tag, k, 'Variable'][2]])
    print('All eight alarm caps', all(caps), 'four gains', all(benefit))
    print('Repair', all(caps+benefit), 'timing', all(timing))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    recount(Path(__file__).with_name('variable.txt').read_text(encoding='utf-8').splitlines())
