"""T02. Check reuse and test a short echo cue in a single CETI recording."""
import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path

import numpy as np
import openpyxl
from scipy import ndimage, signal
import soundfile as sf

MS = 96
FS = 1000*MS
WAV = "8b097aaf1a3b674213e5e3e44f4ec9351305e60e0fc79ba5f0de5f2df63f6043"
BOOK = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
FILTER = signal.butter(4, [2000, 24000], fs=FS, btype="bandpass", output="sos")


def checked(p, expected):
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(p.name)
    return p


def compare_audio(root, raw):
    manifest = Path(__file__).with_name("paired-opening.sha256")
    snippets = [(s, raw[s*FS:(s+1)*FS].tobytes()) for s in range(2, 85, 10)]
    files = channels = 0
    hits = Counter()
    for line in manifest.read_text().splitlines():
        sha, name = line.split()
        if not name.endswith(".WAV"):
            continue
        x, fs = sf.read(checked(root/name, sha), dtype="int32", always_2d=True)
        assert fs == FS
        files += 1
        for i, data in enumerate(x.T):
            channels += 1
            samples = data.tobytes()
            for sec, needle in snippets:
                pos = samples.find(needle)
                while pos != -1:
                    if pos % 4 == 0:
                        hits[name, i, pos//4-sec*FS] += 1
                    pos = samples.find(needle, pos+1)
    print("S62R", files, channels, len(snippets), "matches", hits.most_common(5))


def peaks(x):
    power = (x.reshape(-1, MS//4)**2).sum(1)
    prev = np.median(power.reshape(-1, 4000), axis=1)
    threshold = 16*np.repeat(np.r_[np.inf, prev[:-1]], 4000)
    idx = np.flatnonzero((power > threshold) & (power == ndimage.maximum_filter1d(power, 9)))
    return idx*(MS//4)+MS//8


def compare_marks(root, t, raw):
    book = openpyxl.load_workbook(checked(root/"IPI_dataset.xlsx", BOOK),
                                 read_only=True, data_only=True)
    by_name = defaultdict(list)
    for sheet in book:
        for r in sheet.iter_rows(min_row=2, values_only=True):
            key = str(r[3]).strip()
            if key.startswith(("CETI22", "CETI23")):
                by_name[key].append(float(r[4]))
    print("S120", len(by_name), sum(map(len, by_name.values())))
    pulse = np.zeros(85000, dtype=bool)
    pulse[np.minimum(84999, np.rint(t/MS).astype(int))] = True
    mask = ndimage.maximum_filter1d(pulse, 3)
    train = mask[1000:41000].astype(float)
    ranking = []
    for name, times in sorted(by_name.items()):
        z = np.unique(np.rint(np.array(times)*1000).astype(int))
        table = np.zeros(z[-1]-z[0]+1)
        table[z-z[0]] = 1
        cross = signal.correlate(train, table, method="fft")
        counts = np.rint(cross).astype(int)
        pos = np.argmax(counts)
        ranking.append((-int(counts[pos]), name, int(1000+pos-z[-1])))
    print("top (-matches, name, offset ms)", sorted(ranking)[:5])
    score, name, offset = min(ranking)
    z = np.unique(np.rint(np.array(by_name[name])*1000).astype(int))

    def test(delta, lo=41000, hi=85000):
        r = z+offset+delta
        r = r[(r >= lo) & (r < hi)]
        return int(mask[r].sum()), len(r)

    fit, n = test(0, 1000, 41000)
    assert fit == -score
    hold, m = test(0)
    decoy = [test(d)[0] for d in range(-1000, 1001, 10) if d]
    print("fit", fit, n, "later", hold, m, "decoy max", max(decoy),
          "tail", (1+sum(v >= hold for v in decoy))/201)
    ticks = np.unique(np.rint(np.array(by_name[name])*FS).astype(int))+offset*MS
    for lo, hi in [(1000, 41000), (41000, 85000)]:
        q = ticks[(ticks >= lo*MS) & (ticks < hi*MS)]
        err = [min(abs(t-j)) for j in q]
        print("samples", lo, len(q), "within 0.5 ms", sum(x <= 48 for x in err),
              "median deviation ms", np.median(err)/MS if err else "NA")


    later = []
    for _, key, delta in ranking:
        times = np.unique(np.rint(np.array(by_name[key])*1000).astype(int))+delta
        use = times[(times >= 41000) & (times < 85000)]
        later.append((int(mask[use].sum()), key, len(use)))
    print("later ranking", sorted(later, reverse=True)[:3])
    print("neighbor scores", [(d, test(d, 1000, 41000)[0], test(d)[0]) for d in range(-2, 4)])
    ticks = np.unique(np.rint(np.array(by_name[name])*FS).astype(int))-155*FS
    for lo, hi in [(0, 1), (1, 41), (41, 85)]:
        q = ticks[(ticks >= lo*FS) & (ticks < hi*FS-2*MS)]
        err = [min(abs(t-j)) for j in q]
        samples = [np.argmax(abs(raw[j-192:j+193]))-192 for j in q]
        for tick, e in zip(q, samples):
            if abs(e) > 24 or tick == q[0] or tick == q[-1]:
                print("anchor sample, signed difference", int(tick), int(e))
        print("round 155", lo, len(q), "peaks within .5ms", sum(e <= 48 for e in err),
              "raw within .25ms", sum(abs(e) <= 24 for e in samples),
              "raw median absolute samples", np.median(np.abs(samples)))


def identify(x, peaks, long=False):
    low = (23 if long else 3)*MS
    high = low+17*MS
    seen = {1: [], -1: []}
    marks = {1: [], -1: []}
    count = Counter()
    for p in peaks:
        if p+high+MS//2 > len(x):
            continue
        direct = x[p-MS//2:p+MS//2]
        window = x[p+low-MS//2:p+high+MS//2]
        sums = np.r_[0., np.cumsum(window**2)]
        energy = sums[MS:]-sums[:-MS]
        power = direct@direct
        cos = np.correlate(window, direct)/np.sqrt(power*np.maximum(energy, 1e-30))
        magnitude = abs(cos)
        i = magnitude.argmax()
        best = magnitude[i]
        magnitude[max(0, i-24):i+25] = 0
        sign = 1 if cos[i] > 0 else -1
        lag = low+i
        if best < .65:
            count["weak"] += 1
        elif not .005*power <= energy[i] <= power:
            count["ratio"] += 1
        elif best-magnitude.max() < .05:
            count["rival"] += 1
        elif any(min(abs(p-q), abs(p+lag-q)) <= MS for q in seen[sign]):
            count["reuse"] += 1
        else:
            seen[sign].extend([p, p+lag])
            marks[sign].append((int(p), int(lag)))
    print("path screen", low//MS, dict(count), "negative positive", len(marks[-1]), len(marks[1]))
    return marks


def near(x, y):
    return abs(x[1]-y[1]) <= 24


def trials(rows, planted, label):
    runs = {}
    count = Counter()
    for j, p in enumerate(rows):
        if p[0]+2050*MS > 85*FS:
            count["edge"] += 1
            continue
        prior = [q for q in rows[:j] if near(p, q)]
        if len(prior) < 2:
            count["short"] += 1
            continue
        u, v = prior[-2:]
        a, b = v[0]-u[0], p[0]-v[0]
        if min(a, b) < 300*MS or max(a, b) > 1500*MS or 5*max(a, b) > 3*(a+b):
            count["irregular"] += 1
            continue
        runs[j] = (u, v, p)
    answers = {}
    for j, b in runs.items():
        t = b[-1][0]
        reason = "no A"
        for k in reversed(runs):
            a = runs[k]
            age = t-a[-1][0]
            if age > FS:
                break
            if age < 100*MS or any(near(a[-1], z) for z in rows[k+1:j+1]):
                continue
            if min(abs(x[1]-y[1]) for x in a for y in b) < MS:
                reason = "lag"
                continue
            if np.ptp([x[0]-y[0] for x, y in zip(a, b)]) <= 5*MS:
                reason = "copy"
                continue
            target = next((z for z in rows[j+1:] if near(z, b[-1])), None)
            if not target or target[0]-t > 2*FS:
                reason = "missing"
            elif target[0]-t <= 50*MS:
                reason = "underway"
            elif target in answers:
                reason = "repeat"
            else:
                answers[target] = a, b
                reason = "scored"
            break
        if label == "inverted":
            recent = sum(100*MS <= t-x[-1][0] <= FS for x in runs.values())
            print("history", *b, "earlier", recent, reason)
        count[reason] += 1
    print(label, "runs", len(runs), "gates", dict(count))
    if not answers:
        return
    cases = []
    recovered = 0
    for target, (a, b) in answers.items():
        last_a = a[-1][0]-a[-2][0]
        last_b = b[-1][0]-b[-2][0]
        mean = (b[-1][0]-b[0][0])/2
        y = target[0]-b[-1][0]
        cases.append((b[-1][0], last_a, last_b, mean, y))
        if planted:
            recovered += all(x in planted for x in (*a, *b, target))
        else:
            print("case", label, *a, *b, target)
    t, a, b, m, y = np.array(cases).T
    loss = np.abs(np.stack([b, m, .75*b+.25*a, 1.25*b-.25*a])-y)/MS
    rotated = [abs(.75*b+.25*np.roll(a, i)-y).mean()/MS for i in range(1, len(a))]
    print(label, "last mean update reverse", loss.mean(1), "tail",
          (1+sum(e <= loss[2].mean()+1e-10 for e in rotated))/len(t), "planted", recovered)
    for keep in (t < 42.5*FS, t >= 42.5*FS):
        print("half", keep.sum(), loss[:, keep].mean(1) if keep.any() else "NA")


def path_test(x, t):
    for long in (False, True):
        marks = identify(x, t, long)
        trials(marks[-1], set(), "long" if long else "inverted")
        if not long:
            trials(marks[1], set(), "positive")
    rng = np.random.default_rng(188)
    planted = []
    y = x.copy()
    for start, step, lag in [(2000, 650, 7), (2200, 720, 16)]:
        for tick in range(start, 84950, step):
            p = tick*MS
            pulse = np.hanning(MS)*rng.normal(size=MS)
            pulse *= 20*np.std(x[:FS])/np.std(pulse)
            for q, scale in [(p, 1.), (p+lag*MS, -.5)]:
                y[q-MS//2:q+MS//2] += pulse*scale
            planted.append((p, lag*MS))
    marks = identify(y, peaks(y))[-1]
    matches = {q for q in marks if any(q[1] == lag and abs(q[0]-p) <= 48 for p, lag in planted)}
    print("injected", len(planted), "found", len(matches))
    trials(marks, matches, "injected")


def run(path, comparison, remote):
    raw, fs = sf.read(checked(path, WAV), dtype="int32")
    assert fs == FS and raw.shape == (85*FS+1,)
    raw = raw[:-1]
    x = signal.sosfilt(FILTER, raw/2**31)
    t = peaks(x)
    print("peaks", len(t))
    if remote:
        compare_audio(remote, raw)
    if comparison:
        compare_marks(comparison, t, raw.astype(float))
    path_test(x, t)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    parser.add_argument("--comparison", type=Path)
    parser.add_argument("--remote", type=Path, help="directory containing Remote")
    args = parser.parse_args()
    run(args.wav, args.comparison, args.remote)
