"""Exploratory timing diagnostic after a zero-support result. See follow-up.md."""
from collections import Counter
from hashlib import file_digest
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import wavfile

main = runpy.run_path(str(Path(__file__).with_name("audit.py")))
SHIFTS = [0, .10, .25, .50, 1., 2.]


def timing(arrays, level, simple=False):
    # List possible delays per mark. A triple requires three delays
    # inside the same 57-sample interval on each of the other channels.
    ref = arrays[3]
    limits = 17*96
    bank = {c: [tuple(int(a-t) for a in arrays[c] if abs(t-a) <= limits) for t in ref]
            for c in (4, 5)}
    later = [np.where((ref-t >= 4800) & (ref-t <= 33600))[0] for t in ref]
    counts = Counter()
    accepted = []
    for i, pending in enumerate(later):
        for j in pending:
            for k in later[j]:
                contiguous = (k == i+2)
                if simple and not contiguous:
                    continue
                counts["total"] += 1
                slots = [i, j, k]
                candidates = []
                for c in (4, 5):
                    found = [lags for lags in product(*(bank[c][pos] for pos in slots))
                             if max(lags)-min(lags) <= 57]
                    counts[c] += bool(found)
                    candidates.append(found)
                a, b = candidates
                counts["both"] += bool(a and b)
                if len(a) == len(b) == 1:
                    t = ref[slots]
                    accepted.append(({3:t, 4:t+a[0], 5:t+b[0]}, np.mean(level[slots])))
    result = [counts[label] for label in ("total", 4, 5, "both")] + [len(accepted)]
    return accepted, result


def positive():
    fs = 288000
    rng = np.random.default_rng(12571)
    data = rng.standard_normal((fs*4, 5))
    times = np.array([.32, .49, .66, 2.32, 2.49, 2.66])
    u = np.arange(-720, 720)/fs
    envelope = np.exp(-.5*(u/.00040)**2)
    for c, shift, f in ((3, 0, 2000), (4, .012, 5000), (5, -.015, 8000)):
        for t in (np.r_[times, [.42, 2.42]] if c == 3 else times):
            center = round((t+shift)*fs)
            wave = 50*(np.cos(2*np.pi*18000*u)+np.cos(2*np.pi*f*u))
            data[center-720:center+720, c-1] += wave*envelope
    found = {c:main["peaks"](data[:, c-1]) for c in [3, 4, 5]}
    arrays = {c:a for c, (a, _) in found.items()}
    for simple in (True, False):
        triples, _ = timing(arrays, found[3][1], simple)
        print("constructed", "adjacent" if simple else "unrestricted", len(triples))
    assert len(triples) >= 2
    diff = []
    for t in times:
        freq = []
        for c, shift in [(3, 0), (4, .012)]:
            p = round((t+shift)*fs)
            freq.append(main["strongest"](data[p-720:p+720, c-1], 720))
        diff.append(abs(freq[0]-freq[1]))
    assert min(diff) >= 2000
    print("constructed minimum peak difference Hz 3 vs 4", min(diff))


def run(folder):
    positive()
    manifest = Path("experiments/vertical.sha256").read_text().splitlines()
    frozen = {}
    for m in main["MINUTES"]:
        pin, name = manifest[m-1].split()
        path = folder / name
        with path.open("rb") as handle:
            assert file_digest(handle, "sha256").hexdigest() == pin
        _, x = wavfile.read(path, mmap=True)
        found = {c:main["peaks"](x[:, c-1]) for c in [3, 4, 5]}
        events = {c:a for c, (a, _) in found.items()}
        level = found[3][1]
        accepted, adjacent = timing(events, level, True)
        other, status = main["align"](events, level, 50, 350)
        assert adjacent[0] == sum(status.values()) and len(accepted) == len(other) == 0
        print(m, "adjacent total with4 with5 both unique", *adjacent)
        accepted, all_counts = timing(events, level)
        print(m, "unrestricted", *all_counts)
        shifted = [timing({**events, 5:events[5]+round(d*96000)}, level)[1][-1] for d in SHIFTS[1:]]
        print(m, "unique after shifts", *shifted)
        frozen[m] = {}
        for ms in (17, 13):
            eligible = [(g, v) for g, v in accepted if all(np.max(abs(g[c]-g[3])) <= 96*ms for c in (4, 5))]
            links = main["donors"](eligible)
            used = {t for i, j in links for t in eligible[i][0][3]}
            print(m, ms, "groups distinct_marks queries distinct_query_marks different_donors", len(eligible),
                  len({t for g, _ in eligible for t in g[3]}), len(links), len(used), len({j for _, j in links}))
            frozen[m][ms] = (path, eligible, links)
    for ms in (17, 13):
        for arm, half, offset in main["ARMS"]:
            scores = []
            for m in frozen:
                path, groups, links = frozen[m][ms]
                _, x = wavfile.read(path, mmap=True)
                result = main["measure"](x, groups, links, half, offset)
                if len(result):
                    scores.append(result.mean(axis=0))
                    print("gain", m, ms, arm, len(result), main["values"](np.diff(scores[-1], axis=1)[:, 0]))
            if scores:
                print("equal-minute mean", ms, arm, "same donor", main["values"](np.mean(scores, axis=0).ravel()))
            else:
                print(ms, arm, "no donors")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("use assertions")
    run(Path(sys.argv[1]))
