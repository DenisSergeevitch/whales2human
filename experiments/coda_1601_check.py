"""Reconstruct S429C Gulf locator switches on an exact integer clock."""
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
import sys

PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
TAGS = ('239a', '239b', '254a', '254b', '254c')
NS = 1 << 19
S = NS * 10**9


def read(path):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PIN:
            raise ValueError('Expected S429C clall.txt')
    tags = {f'"sw02_{k}"'.encode(): k for k in TAGS}
    times = {k: [] for k in TAGS}
    with path.open('rb') as f:
        next(f)
        for line in f:
            _, raw, tag, _ = line.split()
            if tag in tags:
                times[tags[tag]].append(Decimal(raw.decode()))
    return times


def cell(t):
    # At these magnitudes even 1/8 of a binary32 step is an integer tick.
    if not 128 <= t < 65536:
        raise ValueError('Outside the clock range of these records')
    p, q = t.as_integer_ratio()
    exponent = (p // q).bit_length() - 1
    step = S >> (23 - exponent)
    mantissa, rem = divmod(p * S, q * step)
    if 2*rem > q*step or (2*rem == q*step and mantissa % 2):
        mantissa += 1
    if mantissa == 1 << 24:
        mantissa //= 2
        step *= 2
    center = mantissa * step
    down = step // 2 if mantissa == 1 << 23 else step
    # A decimal unit at the fifteenth significant place is 10^(adjusted-14).
    fits = 2 * abs(center*q - p*S) * 10**(14-t.adjusted()) <= q*S
    return fits, step*1000 > S, (center-down//4, center, center+step//4)


def classify(v):
    return (S//5 <= v[1]-v[0] <= 3*S//2
            and S//5 <= v[2]-v[1] <= 3*S//2
            and S//5 <= v[3]-v[2] <= 3*S//2
            and S//5 <= v[4]-v[3] <= 3*S//2
            and v[5]-v[4] > 2*S)


def envelope(cells):
    # Added after scoring. Bound each gap independently. Ignoring shared
    # endpoints can only overstate the number of possible locators.
    limits = [(2*l-m, 2*u-m) for l,m,u in cells]
    gaps = [(b[0]-a[1], b[1]-a[0]) for a,b in zip(limits,limits[1:])]
    lo, hi, final = S//5, 3*S//2, 2*S
    counts = [sum(x <= cut <= y for x,y in gaps) for cut in (lo,hi,final)]
    certain = [x >= lo and y <= hi for x,y in gaps]
    possible = [y >= lo and x <= hi for x,y in gaps]
    lower = upper = 0
    for i in range(4,len(gaps)):
        lower += gaps[i][0] > final and all(certain[i-4:i])
        upper += gaps[i][1] > final and all(possible[i-4:i])
    return lower, upper, *counts


def scan(tag, data):
    unique = {}
    for t in data:
        k = round(t * 10**9) * NS
        info = cell(t)
        if k in unique and info != unique[k]:
            raise ValueError('Different cells at one rounded ns')
        unique[k] = info
    marks = sorted(unique)
    compatible = sum(c[0] for c in unique.values())
    coarse = sum(c[1] for c in unique.values())
    nominal = model = control = 0
    for left in range(len(marks)-5):
        v = marks[left:left+6]
        nominal += classify(v)
        bits = [0, 0]
        for pos, t in enumerate(marks[left:left+6]):
            j = left + pos
            fits, _, options = unique[t]
            if not fits:
                continue
            for k, trial in enumerate((options, (t-NS, t, t+NS))):
                outcomes = set()
                for z in trial:
                    if j and z <= marks[j-1]:
                        continue
                    if j+1 < len(marks) and z >= marks[j+1]:
                        continue
                    v[pos] = z
                    outcomes.add(classify(v))
                if len(outcomes) == 2:
                    bits[k] |= 1 << pos
            v[pos] = t
        if any(bits):
            print('case', tag, left+4, *bits)
            model += bool(bits[0])
            control += bool(bits[1])
    print('tag', tag, len(data), len(marks), compatible, coarse, nominal, model, control)
    if compatible != len(marks):
        raise ValueError('Full-cell diagnostic requires compatible times')
    print('envelope', tag, *envelope([unique[t][2] for t in marks]))


if __name__ == '__main__':
    planted = [cell(Decimal(32768+offset))[2] for offset in (0,1,2,3,4,6)]
    assert envelope(planted) == (0,1,0,0,1)
    assert not classify([x[1] for x in planted])
    assert classify([x[1] for x in planted[:-1]] + [planted[-1][2]])
    for key, observations in read(Path(sys.argv[1])).items():
        scan(key, observations)
