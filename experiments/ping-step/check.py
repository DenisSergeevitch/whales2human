"""A reviewer's recount of the ping-step test, written from the text of plan.md before opening ping_step.py
(the reviewer had already seen the published counts). Its output is recount.txt; check.txt is the author's power trial.
The parts marked (after reading the program) were added later, to explain where the two differ.

  python3 -I check.py Supplement_data.csv        (standard library only, a few seconds)

Choices the plan leaves open are printed with their effect.
"""
import csv, math, random, statistics, sys
from collections import OrderedDict

FAR = {'sw17_182a', 'sw17_186a'}
T10 = {10: (2.2281, 1.8125), 9: (2.2622, 1.8331)}          # Student's t: two-sided 95%, one-sided 95%


def load(path):
    whales, seen = OrderedDict(), set()
    for r in csv.DictReader(open(path, newline='')):
        a, d = float(r['sfromtot']), float(r['duration'])
        key = (r['ind'], a, d, r['label'])
        if key in seen:
            continue
        seen.add(key)
        whales.setdefault(r['ind'], []).append((a, d, r['label'], r['ExposureType'], float(r['ExposureTime'])))
    for v in whales.values():
        v.sort()
    return whales


def sessions(rows):
    """session begin = row time - minutes since the session began"""
    out = []
    for a, d, lab, kind, m in rows:
        if kind != 'BP':
            b = a - 60 * m
            if not any(abs(b - x) < 5 for x, k in out):
                out.append((b, kind))
    return sorted(out)


def starts(rows, quiet=5.0):
    """trains of 1 s or more whose start follows at least `quiet` s without any row"""
    out, end = [], None
    for a, d, lab, kind, m in rows:
        if end is not None and a - end >= quiet - 1e-6 and lab == 'RC' and d >= 1.0:
            out.append((a, a - end))
        end = a + d if end is None else max(end, a + d)
    return out


def way(t, near=0.0):
    return math.hypot(7400 - 4.1 * t, near) / 1480


def lag(t, near=0.0, at='ping'):
    """t = seconds since session begin; seconds since the last arrival, or None"""
    if at == 'start':
        x = t - way(t, near)
        return x % 20 if 0 <= x < 2420 else None
    if t < way(0, near) or t - way(0, near) > 2420:
        return None
    n = int(t // 20) + 1
    while n >= 0 and 20 * n + way(20 * n, near) > t:
        n -= 1
    return t - 20 * n - way(20 * n, near)


def near_ping(x):
    x %= 20
    return x < 5 or x >= 19


def score(by_whale, turns=20000, seed=1):
    by_whale = {w: v for w, v in by_whale.items() if v}
    n = sum(map(len, by_whale.values()))
    k = {w: sum(map(near_ping, v)) for w, v in by_whale.items()}
    hit, m = sum(k.values()), len(by_whale)
    # exact distribution of one whale's count when its clock is turned: 200 even steps of 0.1 s
    tables = [[sum(near_ping(x + s / 10 + 0.05) for x in v) for s in range(200)] for v in by_whale.values()]
    rng = random.Random(seed)
    far = sum(abs(sum(rng.choice(t) for t in tables) - .3 * n) >= abs(hit - .3 * n) - 1e-9 for _ in range(turns))
    share = (hit / n - .3) / .5
    resid = [k[w] - hit / n * len(v) for w, v in by_whale.items()]
    between = math.sqrt(m / (m - 1) * sum(r * r for r in resid)) / n
    coin = math.sqrt(.3 * .7 / n)
    se = max(between, coin) / .5
    two, one = T10[m - 1]
    return dict(n=n, whales=m, hit=hit, exp=.3 * n, p=(far + 1) / (turns + 1), share=share,
                lo=share - two * se, hi=share + two * se, limit=share + one * se, se=se, k=k,
                used='whales' if between > coin else 'coin')


def show(name, s):
    print(f"{name:<44} n {s['n']:4d} whales {s['whales']:2d} | in window {s['hit']:4d} by chance {s['exp']:6.1f} | p {s['p']:.3f}"
          f" | share {s['share']:+.3f} ({s['lo']:+.3f} to {s['hi']:+.3f}) one-sided limit {s['limit']:+.3f} (spread of {s['used']})")


def main(path):
    W = load(path)
    S = {w: sessions(v) for w, v in W.items()}
    St = {w: starts(v) for w, v in W.items()}
    use = [w for w in W if w not in FAR]

    def collect(kinds, near=0.0, at='ping', quiet=None, lo=0, hi=1e9, shift=0.0):
        out = {}
        for w in use:
            q = St[w] if quiet is None else starts(W[w], quiet)
            for b, kind in S[w]:
                if kind in kinds:
                    for a, gap in q:
                        x = lag(a - b + shift, near, at)
                        if x is not None and lo <= a - b < hi:
                            out.setdefault(w, []).append(x)
        return out

    ALL = ('HPS', 'MPS', 'CAS')
    print('sessions scored: pulsed', sum(k in ('HPS', 'MPS') for w in use for b, k in S[w]),
          '| continuous', sum(k == 'CAS' for w in use for b, k in S[w]), '| silent approach', sum(k == 'NS' for w in use for b, k in S[w]))
    main_ = score(collect(ALL))
    show('PLANNED: all sonar', main_)
    show('1 s pings alone', score(collect(('HPS', 'MPS'))))
    show('continuous alone', score(collect(('CAS',))))
    show('ship without sonar', score(collect(('NS',))))
    before = {}
    for w in use:
        if any(k in ALL for b, k in S[w]):
            b = S[w][0][0]
            before[w] = [(a - b) % 20 for a, gap in St[w] if a < b]
    bs = score(before)
    show('before any session, ship clock run back', bs)
    just = {}
    for w in use:
        for b, k in S[w]:
            if k in ALL:
                just.setdefault(w, []).extend(x for a, gap in St[w] for x in [lag(a - b + 2400)] if x is not None and a < b)
    show('40 minutes before each sonar session', score(just))
    print('per whale, in window / starts:', ' '.join(f"{w[2:]} {main_['k'][w]}/{len(v)}" for w, v in collect(ALL).items()))
    print('one-sided limit above the time before any session, spreads added: '
          f"{main_['share'] - bs['share'] + T10[10][1] * math.hypot(main_['se'], bs['se']):+.3f}")
    print('without each whale, share:', ' '.join(f"{w[2:]} {score({x: y for x, y in collect(ALL).items() if x != w}, 200)['share']:+.3f}" for w in main_['k']))

    print('\nchoices the plan leaves open')
    for near in (0, 300, 1000):
        for at in ('ping', 'start'):
            s = score(collect(ALL, near, at), 2000)
            print(f"  nearest pass {near:4d} m, travel time taken at the {at:<5}: {s['hit']} of {s['n']}, limit {s['limit']:+.3f}")

    print('\n"before any session": no ping sounded, so where its clock starts is free. The plan does not say where')
    for cut, move, name in [(60, 5.0, "(after reading the program) last 60 s dropped, clock moved by 5.0 s")] + \
            [(0, float(m), f'clock moved by {m:2d} s') for m in range(0, 20, 2)]:
        b_ = {w: [(a - S[w][0][0] - move) % 20 for a, gap in St[w] if a < S[w][0][0] - cut] for w in before}
        s = score(b_, 200)
        print(f"  {name}: {s['hit']} of {s['n']}, share {s['share']:+.3f}, limit of the sonar share above it "
              f"{main_['share'] - s['share'] + T10[10][1] * math.hypot(main_['se'], s['se']):+.3f}")

    print('\nwhat the yardstick of 11% means')
    print('  T-737: (262 - 153.1) / 959 =', round((262 - 153.1) / 959, 3), '; another coda had begun within the last second at',
          round(153.1 / 959, 3), 'of starts by chance (rotation), so its clock is full of cues')
    print('  a ping comes once in 20 s: one second in twenty = 0.05')
    for name, ratio in (('observed / rotated', 262 / 153.1), ('hazard ratio of the full model', 2.54)):
        extra = (ratio - 1) * 0.05
        print(f"  the same rise ({name} {ratio:.2f}, for one second) after a ping would give a share of {extra / (1 + extra):.3f} of starts")
    for lim in (.11, main_['limit'], .143):
        print(f"  a share of {lim:.3f} of starts at one ping in 20 s needs a rise of {1 + lim / (1 - lim) / .05:.1f} times in that second")

    rng = random.Random(5)
    sizes = [len(v) for v in collect(ALL).values()]
    for f in (.034, .071, .11):
        yes = no = 0
        for _ in range(2000):
            k = n = 0
            for z in sizes:
                clock = rng.gauss(0, 1)
                for _ in range(z):
                    x = rng.uniform(0, 1) + clock + rng.gauss(0, 1) if rng.random() < f else rng.uniform(0, 20)
                    k += near_ping(x)
                    n += 1
            se = math.sqrt(.21 / n)
            yes += (k / n - .3) / se > 1.96
            no += (k / n - .3) / .5 + 1.8125 * se / .5 < .11
        print(f"  made-up answers within 1 s, clocks off by 1 s, share {f:.3f}: planned test p <= .05 in {yes / 20:.0f}%,"
              f" first limit of the 'no' rule passed in {no / 20:.0f}% (normal approximation)")

    quiet = total = longq = 0
    for w in use:
        for b, k in S[w]:
            if k in ALL:
                lo, hi, end = b, b + 2400, b
                total += 2400
                prev = max([a + d for a, d, *_ in W[w] if a < b] or [b])
                end = max(b, prev)
                for a, d, *_ in W[w]:
                    if b <= a < hi:
                        if a > end:
                            quiet += a - end
                            longq += (a - end) * (a - end >= 5)
                        end = max(end, a + d)
                if end < hi:
                    quiet += hi - end
                    longq += (hi - end) * (hi - end >= 5)
    print(f'\nsonar time without any marked click train or buzz: {quiet / total:.3f}, in silences of 5 s or more: {longq / total:.3f}')
    b = [b for b, k in S['sw17_182b'] if k == 'HPS'][0]
    print(f"  the tag of sw17_182b came off during its last session (Cure et al. 2021): last row ends {max(a + d for a, d, *_ in W['sw17_182b']) - b:.0f} s"
          " after the session began; the rest is counted above as silence")


if __name__ == '__main__':
    main(sys.argv[1])
