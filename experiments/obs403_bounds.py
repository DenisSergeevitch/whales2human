"""Exact additive MH weights and certificates for the T-403 audit."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import ceil


def mh_weights(windows):
    n = Counter((r['tag'], r['arm']) for r in windows)
    def term(r):
        a, b = n[r['tag'], 'H'], n[r['tag'], 'L']
        return F(b if r['arm'] == 'H' else -a, a+b)
    total = sum(term(r) for r in windows if r['arm'] == 'H')
    return {r['cue']: term(r)/total for r in windows} if total else {}


def cells(rows):
    """One possible onset per nonempty (a,b] cell suffices, effects combined by union."""
    groups = defaultdict(list)
    for r in rows:
        groups[r['tag'],r['rec']].append(r)
    for (tag, rec), rs in groups.items():
        cuts = sorted({r[k] for k in ('t','end') for r in rs})
        for a,b in zip(cuts,cuts[1:]):
            hit = frozenset(r['cue'] for r in rs if r['t'] < b <= r['end'])
            if hit:
                yield tag, rec, a, b, hit


def certificate(rows, release=False):
    w = mh_weights(rows)
    free = [r for r in rows if release or r['y'] != 1]
    base = sum((w[r['cue']] for r in rows if r['y'] == 1 and not release), F(0))
    cc = list(cells(free))
    def extremum(sign):
        # Opposite-arm envelope is an exact extremum only if realizable.
        desired = {r['cue'] for r in free if w[r['cue']]*sign > 0}
        attainable = set().union(*(s for *_,s in cc if all(w[i]*sign >= 0 for i in s)))
        if not desired <= attainable:
            raise ValueError('armwise bound not certified by shared cells')
        return base+sum(w[i] for i in desired)
    lo, hi = extremum(-1), extremum(1)
    if release:
        return lo, hi
    # No onset can improve more than the sum of its positive weights.
    gain = max(sum(max(0,w[i]) for i in s) for *_,s in cc)
    need = ceil(-base/gain) if base < 0 else 0
    # Certify the lower bound by exhibiting disjoint maximal-gain cells.
    chosen, used = [], set()
    for z in sorted(cc, key=lambda z: (-round(z[3]-z[2], 8), z[0], z[2])):
        s = z[-1]
        if len(chosen) < need and not s & used and sum(w[i] for i in s) == gain:
            chosen.append(z)
            used |= s
    assert len(chosen) == need and base + need*gain >= 0
    return base, lo, hi, gain, chosen, cc


def report(windows, emit):
    sets, examples, frontier, bounds = [], [], [], []
    priority = []
    for label, rs in [('published', [r for r in windows if r['y'] != 'U']), ('all', windows),
                      ('published_no_warning',[r for r in windows
                                               if r['y']!='U' and r['after_buffer']!=1])]:
        base, lo, hi, g, witness, cc = certificate(rs)
        free_lo,free_hi = certificate(rs, True)
        weights = mh_weights(rs)
        cap = hi
        pending = [r for r in rs if r['arm']=='H' and r['y'] != 1]
        for k,r in enumerate(sorted(pending,key=lambda r:(-weights[r['cue']],r['cue'])),1):
            cap -= weights[r['cue']]
            priority.append(dict(sample=label, rank=k, cue=r['cue'], tag=r['tag'],
                                 section=r['section'], t=r['t'], end=r['end'], original=r['y'],
                                 after_buffer=r['after_buffer'],
                                 decrease=float(weights[r['cue']]), ceiling_if_all_pass=float(cap)))
        assert cap == base
        for arm in ('H','L','both'):
            z = [r for r in rs if r['arm'] == arm or arm == 'both']
            n, yes = len(z), sum(r['y']==1 for r in z)
            verified = [r for r in z if r['certified']]
            rate = sum(r['y']==1 for r in verified)/len(verified) if verified else 'NA'
            bounds.append(dict(sample=label, arm=arm, n=n, positives=yes, unresolved=n-yes,
                               conditional_min=yes/n, conditional_max=1, verified_n=len(verified), verified_rate=rate))
        sets.append(dict(sample=label, n=len(rs), mh_if_none_added=float(base),
                         mh_min=float(lo), mh_max=float(hi), free_min=float(free_lo), free_max=float(free_hi),
                         max_gain_one=float(g), fewest_starts=len(witness), cells=len(cc)))
        for k in range(len(witness)+1):
            frontier.append(dict(sample=label, added=k, max_MH=float(base+k*g)))
        for j,(tag,rec,a,b,hit) in enumerate(witness,1):
            examples.append(dict(sample=label, index=j, tag=tag, rec=rec, left_open_s=a,
                                 right_closed_s=b, example_s=(a+b)/2,
                                 changed_unresolved=' '.join(map(str,sorted(hit))),
                                 status='hypothetical only'))
    emit('priority', priority)
    emit('bounds', bounds)
    emit('mh', sets)
    emit('witness', examples)
    emit('tipping', frontier)
