"""Second implementation for the two-tag label study (experiments/two-tag-labels-plan.md).

Written separately from two_tag_labels.py and shares no code with it. It
does not detect clicks and does not match clicks across tags by waveform.
It uses only calls annotated on BOTH tags (rhythm links between the two
worksheets: same click count >= 4, every gap within 2 ms, start offset
within 0.1 s of the modal offset) and times each mark on its own tag:
the leading edge (first crossing of 20 % of the local 3-20 kHz envelope
maximum within 6 ms before it; the maximum is searched within 2 ms of the
mark). For a link, delta = median over clicks of (edge on b - edge on a).

It recounts the offset-free contrast D = delta_X - delta_Y between links
credited to the wearer of a only (X) and of b only (Y), and between links
louder on a vs louder on b (envelope peak ratio >= 6 dB from the window
median), within 10 s and 30 s, with a drift allowance of 50 ppm x |dt| plus
timing scatter. D > 0 is expected if the credited (or louder) tag's whale
is nearer that tag. A clock offset never enters. Row locators only.

    python -I experiments/two_tag_recount.py "$D/S04"

An earlier version matched each mark across tags by envelope
cross-correlation; the same call then gave delays up to 35 ms apart when
read from either tag, so that matching was rejected (see the plan).
"""
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt

PAIRS = (("sw140a_Coda_15", "sw140b_Coda_19"), ("sw140a_Coda_16", "sw140b_Coda_21"))
DRIFT = 50e-6


def marks(xls):
    sh = xlrd.open_workbook(xls).sheet_by_index(0)
    out = []
    for r in range(1, sh.nrows):
        row = sh.row_values(r)
        if row[0] == "":
            continue
        out.append(dict(key=f"{Path(xls).stem}:{r + 1}", focal=None if row[1] == "" else int(row[1]),
                        toa=np.array([float(x) for x in row[4:] if x != ""])))
    return out


def env_of(path):
    x, fs = sf.read(path, always_2d=True)
    sos = butter(4, (3000, 20000), btype="bandpass", fs=fs, output="sos")
    y = sosfiltfilt(sos, x[:, 0])
    e = np.empty_like(y)
    step = 1 << 19
    for s in range(0, len(y), step):
        a, b = max(0, s - 3000), min(len(y), s + step + 3000)
        e[s:min(len(y), s + step)] = np.abs(hilbert(y[a:b]))[s - a:s - a + min(step, len(y) - s)]
    return e, fs, x[:, 0]


def edge(e, raw, fs, t):
    k0 = int(round(t * fs))
    lo, hi = k0 - int(0.002 * fs), k0 + int(0.002 * fs)
    k = lo + int(np.argmax(e[lo:hi]))
    a = max(0, k - int(0.006 * fs))
    above = np.nonzero(e[a:k + 1] >= 0.2 * e[k])[0]
    clipped = bool(np.max(np.abs(raw[k - int(0.005 * fs):k + int(0.005 * fs)])) >= 0.999)
    return (a + above[0]) / fs, e[k], clipped


def links(ma, mb):
    cand = []
    for x in ma:
        for y in mb:
            if len(x["toa"]) == len(y["toa"]) >= 4 and np.all(np.abs(np.diff(x["toa"]) - np.diff(y["toa"])) <= 0.002):
                cand.append((y["toa"][0] - x["toa"][0], x, y))
    if not cand:
        return [], None
    h = Counter(round(o, 1) for o, _, _ in cand)
    mode = max(h, key=h.get)
    good = [(o, x, y) for o, x, y in cand if abs(o - mode) <= 0.1]
    ca, cb = Counter(x["key"] for _, x, _ in good), Counter(y["key"] for _, _, y in good)
    return [(o, x, y) for o, x, y in good if ca[x["key"]] == 1 and cb[y["key"]] == 1], mode


def main(folder):
    folder = Path(folder)
    L = []
    for fa, fb in PAIRS:
        ma, mb = marks(folder / f"{fa}.xls"), marks(folder / f"{fb}.xls")
        lk, mode = links(ma, mb)
        ea, fs, ra = env_of(folder / f"{fa}.flac")
        eb, _, rb = env_of(folder / f"{fb}.flac")
        for o, x, y in lk:
            pa = [edge(ea, ra, fs, t) for t in x["toa"]]
            pb = [edge(eb, rb, fs, t) for t in y["toa"]]
            d = np.array([b[0] - a[0] for a, b in zip(pa, pb)])
            dm = np.array(y["toa"] - x["toa"])
            lev = float(np.median([20 * math.log10(a[1] / b[1]) for a, b in zip(pa, pb)]))
            credit = {(1, 0): "A", (0, 1): "B", (1, 1): "both", (0, 0): "neither"}.get((x["focal"], y["focal"]), "unlabelled")
            L.append(dict(pair=f"{fa}/{fb}", t=float(np.median(x["toa"])), d=float(np.median(d)),
                          s=1.4826 * float(np.median(np.abs(d - np.median(d)))) / math.sqrt(len(d)),
                          dmark=float(np.median(dm)), lev=lev, credit=credit, ka=x["key"], kb=y["key"],
                          clip=any(a[2] or b[2] for a, b in zip(pa, pb))))
        print(f"{fa}/{fb}: {len(lk)} links at modal offset {mode} s")
    for pr in sorted({l["pair"] for l in L}):
        ls = sorted([l for l in L if l["pair"] == pr], key=lambda l: l["t"])
        med = np.median([l["lev"] for l in ls])
        for l in ls:
            l["lv"] = "a" if l["lev"] >= med + 6 else ("b" if l["lev"] <= med - 6 else None)
            print(f"  {l['ka']:18s} {l['kb']:18s} t_a {l['t']:7.2f} credit {l['credit']:8s} delta edges "
                  f"{1000 * l['d']:+9.3f} ± {1000 * l['s']:.3f} ms, marks {1000 * l['dmark']:+9.3f} ms, "
                  f"level a-b {l['lev']:+6.1f} dB louder {l['lv']} clip {l['clip']}")
    for name, X, Y in (("credited A-only (X) vs B-only (Y)", lambda l: l["credit"] == "A", lambda l: l["credit"] == "B"),
                       ("louder on a (X) vs louder on b (Y), >= 6 dB from window median",
                        lambda l: l["lv"] == "a", lambda l: l["lv"] == "b")):
        for dt in (10.0, 30.0, 1e9):
            cnt = defaultdict(Counter)
            for x in L:
                for y in L:
                    if x["pair"] != y["pair"] or not X(x) or not Y(y) or abs(x["t"] - y["t"]) > dt:
                        continue
                    D = x["d"] - y["d"]
                    sd = math.sqrt(x["s"] ** 2 + y["s"] ** 2) + DRIFT * abs(x["t"] - y["t"])
                    cls = "expected" if D > 2 * sd else ("reversed" if D < -2 * sd else "unresolved")
                    cnt[x["pair"]][cls] += 1
                    if dt == 30.0:
                        print(f"    {x['ka']} vs {y['ka']}: dt {y['t'] - x['t']:+6.1f} s, D {1000 * D:+.2f} ± "
                              f"{1000 * sd:.2f} ms {cls}")
            print(f"## {name}, |dt| <= {'all' if dt > 1e6 else f'{dt:g} s'}: " + "; ".join(
                f"{pr}: expected {c['expected']}, reversed {c['reversed']}, unresolved {c['unresolved']}"
                for pr, c in sorted(cnt.items())))


if __name__ == "__main__":
    main(sys.argv[1])
