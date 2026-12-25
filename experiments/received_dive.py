"""S117A Case 1. Audits are retrospective, times in whole seconds."""
import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])


def checked(name, digest):
    path = root / name
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(name)
    return path


def audit(name, digest):
    with checked(name, digest).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))[1:]


def sec(x):
    m, s = map(int, x.split(':'))
    return 60*m+s


vis = audit('vis', 'fdbebdd5783435a92a66c69b2ad4a3f0e144d52d6d441ff7c020679cc95a8ef6')
aco = audit('aco', 'a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604')
travel = [(sec(a), sec(b)) for a, b, note, *_ in vis
          if b and '3' in note and 'travel' in note.lower()]
dives = {sec(a) for a, _, note, *_ in vis if note.strip() == 'Shallow dive: whale 3'}
marks = [(sec(a), code.strip()) for a, _, code, *_ in aco if code.startswith('CODA')]
print(len(vis), len(aco), Counter(c for _, c in marks), travel, dives)


def starts(rows):
    counts = Counter(a for a, _ in rows)
    return {a for a, c in rows if counts[a] == 1 and c in ('CODA nf', 'CODAS nf')}


def alarm(t, cues):
    return any(t-5 < a <= t for a in cues)


print("unique pure nf", len(starts(marks)))
groups = []
for a, b in travel:
    times = list(range(a+10, b if b in dives else b-4))
    actual = {t for t in times if any(t < d <= t+5 for d in dives)}
    clock = {t for t in times if t-a >= 55}
    signals = {t for t in times if alarm(t, starts(marks))}
    for t in times:
        assert (t in signals) == alarm(t, starts([r for r in marks if r[0] <= t]))
    print(a, len(times), 'miss', sorted(actual-signals), 'false', sorted(signals-actual))
    groups.append((times, actual, clock, signals))


def score(rows, offset=0):
    errors = base = timer = 0
    for times, actual, clock, signals in rows:
        shifted = {t for i, t in enumerate(times) if times[(i-offset) % len(times)] in signals}
        errors += len(actual ^ shifted)
        base += len(actual)
        timer += len(actual ^ clock)
    return errors, base, timer


print('cue persistence elapsed', score(groups))
for g in groups:
    print('omit', g[0][0], score([x for x in groups if x != g]))
period = math.lcm(*(len(g[0]) for g in groups))
print('rotation', sum(score(groups, i)[0] <= score(groups)[0] for i in range(period)), period)
for shift in [-5, -2, 2, 5]:
    cues = {s+shift for s in starts(marks)}
    changed = errors = 0
    for times, actual, _, signals in groups:
        pred = {t for t in times if alarm(t, cues)}
        changed += len(signals ^ pred)
        errors += len(actual ^ pred)
    print('shift changed errors', shift, changed, errors)

# Independent interval arithmetic from visual rows 2, 6 and penultimate,
# and acoustic audit row 8 (one-based data rows). Check the unshifted decisions
# against these manually read locators without using the scoring functions.
eligible = set(range(19, 33)) | set(range(151, 201)) | set(range(690, 711))
target = set(range(196, 201))
warn = set(range(197, 202)) & eligible
assert set.union(*(set(g[0]) for g in groups)) == eligible
assert set.union(*(g[1] for g in groups)) == target
assert set.union(*(g[3] for g in groups)) == warn
assert set.union(*(g[2] for g in groups)) == target
print('recount', len(eligible), len(target-warn), len(warn-target))

# Post hoc availability check. Wait until a block is fully annotated
# before starting the same alarm. Do not change the original forecasts.
ends = {sec(end) for a, end, *_ in aco if end and sec(a) in starts(marks)}
completed = {t for t in eligible if alarm(t, ends)}
print('completed block', sorted(completed), 'errors', len(completed ^ target))

if '--audio' in sys.argv:
    import array
    import subprocess
    import statistics

    movie = checked('film.mp4', '40f144b4f7da39f598ef6a159decb25a2cfa43acbcbb81321390e98c5146f9f8')
    raw = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(movie), '-vn', '-t', '205',
        '-af', 'pan=mono|c0=c0,aresample=48000:async=1:first_pts=0',
        '-f', 'f32le', '-'])
    x = array.array('f', raw)
    if sys.byteorder == 'big':
        x.byteswap()
    for s in range(194, 204):
        # Peak absolute first difference per 10 ms, strongest separated bins.
        p = [max(abs(x[i]-x[i-1]) for i in range(j, j+480))
             for j in range(s*48000, (s+1)*48000, 480)]
        bins = []
        for k in sorted(range(100), key=p.__getitem__, reverse=True):
            if all(abs(k-b) >= 5 for b in bins):
                bins.append(k)
            if len(bins) == 3:
                break
        print(s, 'peak/median', round(max(p)/statistics.median(p), 1),
              'bins', bins, 'full scale', sum(abs(v) >= 1 for v in x[s*48000:(s+1)*48000]))


    # Post hoc check for a rhythm already present before the marked block.
    peaks = [max(range(s*48000, (s+1)*48000), key=lambda i: abs(x[i]-x[i-1]))
             for s in range(194, 199)]
    print('strongest peak spacings (ms)', [round((b-a)/48, 1)
                                          for a, b in zip(peaks, peaks[1:])])
