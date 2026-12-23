"""T-1108. Cross-check by independent decoding and scalar holdout scores."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
from scipy.signal import resample_poly
import soundfile
import xlrd


def channel(root, number):
    with soundfile.SoundFile(root/f"{number}.wav") as f:
        return f.read(f.samplerate, always_2d=True)[:,0]


def features(v):
    samples = resample_poly(v, 12000, len(v))
    center = 1800+int(np.argmax(np.abs(samples[1800:6600])))
    return center, samples


def train(view, delta=0):
    center, z = view
    patch = z[center+delta-300:center+delta+300]
    y = patch-patch.sum()/600
    size = np.sqrt(y@y)
    return y/size if size else np.zeros(600)


def match(x, y, original):
    r, lag = -np.inf, None
    for edit in range(-2, 3):
        off = y[0]-x[0]+edit
        if abs(off) > 2040:
            continue
        score = np.dot(train(x), train(y, edit))
        if score > r:
            r, lag = score, off
    if r < .93:
        return "training", []
    j = x[0]
    a, b = x[1][j-300:j+300], y[1][j+lag-300:j+lag+300]
    model = np.polyfit(a, b, 1)[0]
    i = 7440-min(0,lag)
    u = int(np.ceil(i*len(original)/12000))
    w = int(np.ceil((i+2400)*len(original)/12000))
    if len(set(original[u:w])) < 16:
        return "flat", []
    source = x[1][i:i+2400]
    target = y[1][i+lag:i+lag+2400]
    predicted = source-source.mean()
    ref = target-target.mean()
    order = sorted(range(20), key=lambda k: -sum(predicted[k*120:(k+1)*120]**2))
    errors = []
    for actual in (ref, ref[::-1]):
        for selected in (order[:5], order[10:]):
            indices = [j for k in selected for j in range(k*120, (k+1)*120)]
            s, t = predicted[indices], actual[indices]
            er = np.sqrt(sum((model*s-t)**2)/sum(t**2)) if (t@t) and (s@s) else np.inf
            errors.append(float(er))
    status = "hit" if max(errors[:2]) <= .30 and max(errors[2:]) > .30 else "held"
    return status, [lag, float(r), *errors]


def survey(root, keys, original, rev):
    # Screen eligible pairs in rows by training dot products, then refit the
    # surviving candidates with a separate least-squares implementation.
    rates = np.array([v for v in keys])
    b = [features(channel(root, i)[::-1]) for i in range(1,1502)] if rev else original
    anchors = np.array([x[0] for x in b])
    panels = np.stack([[train(item, d) for d in range(-2, 3)] for item in b])
    eligible = passed = 0
    for i, x in enumerate(original):
        usable = np.where((rates != rates[i]) & (np.arange(len(b)) > i)
                          & (abs(anchors-x[0])<=2042))[0]
        eligible += len(usable)
        r = np.einsum("ijk,k->ij",panels[usable],train(x))
        for j in usable[np.max(r, axis=1, initial=-2) >= .92999999]:
            status, details = match(x, b[j], channel(root,i+1))
            if status != "training":
                print("candidate", rev, i+1, j+1, status, details)
                passed += int(status == "hit")
    print("within offset", rev, eligible, "hits", passed)


def dated(root, directory):
    dates = [[], []]
    manifest = {}
    for path in ("inputs.sha256","may-audio.sha256"):
        for line in (directory/path).read_text().splitlines():
            digest, item = line.split()
            if item.startswith("S04/"):
                manifest[Path(item).name] = digest
    for key in sorted(k[:-4] for k in manifest if k.endswith(".xls")):
        for suffix in (".xls",".flac"):
            if sha256((root/(key+suffix)).read_bytes()).hexdigest() != manifest[key+suffix]:
                raise ValueError("Wrong S04 version")
        sheet = xlrd.open_workbook(str(root/(key+".xls"))).sheets()[0]
        with soundfile.SoundFile(root/(key+".flac")) as f:
            rows = []
            for r in range(1,sheet.nrows):
                times = [round(t*60000) for t in sheet.row_values(r)[4:8] if t != ""]
                if len(times)==4 and times[0]>=21000 and len(f)-times[0]>=39000:
                    rows.append(times)
            if rows:
                seq = min(rows, key=lambda t:t[0])
                f.seek(seq[0]-21000)
                late = int(key.startswith("sw143"))
                freq = (48000,44100)[late]
                wave = resample_poly(f.read(60000), freq, 60000)
                dates[late].append((key, np.diff(seq), wave))
    counts = Counter()
    for name, gap, source in dates[0]:
        _, _, dest = min(dates[1], key=lambda r: (sum((gap-r[1])**2),r[0]))
        status, _ = match(features(source), features(dest), source)
        counts[status] += 1
    print("dated", dict(counts))


def verify(root, may, directory):
    reader = run_path(str(directory/"recipient/clips.py"))
    reader["check"](root)
    groups = reader["components"](root)
    rates, views = [], []
    checks = Counter()
    for i in range(1,1502):
        v = channel(root, i)
        rates.append(len(v))
        views.append(features(v))
        if i in groups:
            sr = {44100:48000,48000:44100,96000:120000,120000:96000}[len(v)]
            raw = np.zeros(sr)
            n = round(.008*sr)
            raw[n:] = .60*resample_poly(v, sr, len(v))[:sr-n]
            status, _ = match(views[-1], features(raw), v)
            checks[len(v), status] += 1
    print("controls", dict(checks))
    for rev in (False, True):
        survey(root, rates, views, rev)
    dated(may, directory)


if __name__ == "__main__":
    verify(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent)
