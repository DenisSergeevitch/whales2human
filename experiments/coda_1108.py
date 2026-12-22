"""T-1108. Two-stage waveform search on different-rate WhAM clips."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys
import wave

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf
import xlrd


def read(folder, n):
    with wave.open(str(folder/f"{n}.wav")) as f:
        fs, channels = f.getframerate(), f.getnchannels()
        raw = np.frombuffer(f.readframes(fs), "<i2").reshape(-1,channels)
        assert len(raw) == fs
        return raw[:, 0].astype(float)


class View:
    def __init__(self, raw):
        self.y = resample_poly(raw, 12000, len(raw))
        self.anchor = int(abs(self.y[1800:6600]).argmax()+1800)
        starts = self.anchor-300+np.arange(-2, 3)
        train = self.y[starts[:, None]+np.arange(600)]
        train -= train.mean(axis=1, keepdims=True)
        self.length = np.linalg.norm(train, axis=1)
        self.norm = train/np.where(self.length>0, self.length, 1)[:,None]


def compare(a, b, raw):
    offset = b.anchor-a.anchor+np.arange(-2,3)
    scores = b.norm@a.norm[2]
    scores[abs(offset)>2040] = -np.inf
    j = int(np.argmax(scores))
    r, d = float(scores[j]), int(offset[j])
    if r < .93:
        return "training", r, d
    gain = r*b.length[j]/a.length[2]
    start = 7440+max(0, -d)
    x = a.y[start:start+2400]
    y = b.y[start+d:start+d+2400]
    i, k = [(idx*len(raw)+11999)//12000 for idx in (start,start+2400)]
    if len(np.unique(raw[i:k])) < 16:
        return "flat", r, d
    x = (x-x.mean()).reshape(20,120)
    y = y-y.mean()
    order = np.argsort(-(x*x).sum(axis=1), kind="stable")
    def error(z):
        out = []
        for selected in (order[:5], order[-10:]):
            actual, expected = z.reshape(20,120)[selected], gain*x[selected]
            norm = np.linalg.norm(actual)
            out.append(float(np.linalg.norm(actual-expected)/norm)
                       if norm > 0 and np.linalg.norm(expected)>0 else np.inf)
        return out
    real = error(y)
    decoy = error(y[::-1])
    status = "hit" if max(real) <= .30 and max(decoy) > .30 else "held"
    return status, r, d, *real, *decoy


def discover(folder, rates, refs, reverse):
    # Each column of the second matrix is one clip and one training displacement.
    controls = ([View(read(folder,i+1)[::-1]) for i in range(len(refs))] if reverse else refs)
    center = np.array([b.anchor for b in controls])
    keys = np.vstack([b.norm for b in controls])
    tally = Counter()
    for i in range(0, len(refs), 64):
        ids = np.arange(i,min(len(refs), i+64))
        scores = (np.stack([refs[j].norm[2] for j in ids]) @ keys.T).reshape(len(ids), -1, 5)
        valid = (ids[:, None] < np.arange(len(refs))) & (rates[ids, None] != rates)
        offsets = center[None, :] - np.array([refs[j].anchor for j in ids])[:,None]
        tally["pairs"] += int(valid.sum())
        tally["outside"] += int((valid & (abs(offsets)>2042)).sum())
        for m, j in zip(*np.where(valid & (scores.max(axis=2) >= .93-1e-10))):
            k = ids[m]
            result = compare(refs[k], controls[j], read(folder,k+1))
            if result[0] != "training":
                tally[result[0]] += 1
                print("candidate", reverse, k+1, j+1, *result)
    print("reverse", reverse, dict(tally))
    return tally


def dated(root, directory):
    pins = {}
    for f in ("inputs.sha256", "may-audio.sha256"):
        for row in (directory/f).read_text().splitlines():
            code, name = row.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = code
    names = sorted(k[:-5] for k in pins if k.endswith(".flac"))
    assert len(names)==27
    days = {20:{},23:{}}
    for name in names:
        for ext in (".flac",".xls"):
            if sha256((root/(name+ext)).read_bytes()).hexdigest() != pins[name+ext]:
                raise ValueError("Expected launch S04 files")
        worksheet = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        info = sf.info(root/(name+".flac"))
        assert info.samplerate==60000 and info.channels==1
        rows = []
        for i in range(1,worksheet.nrows):
            t = [round(z*60000) for z in worksheet.row_values(i)[4:] if z != ""]
            if len(t) >= 4 and 21000 <= t[0] <= info.frames-39000:
                rows.append((t[0],i,np.diff(t[:4])))
        if not rows:
            continue
        t, _, gaps = min(rows)
        y, rate = sf.read(root/(name+".flac"), start=t-21000, frames=60000)
        day = 20 if name.startswith("sw140") else 23
        sample = resample_poly(y, 48000 if day==20 else 44100, rate)
        days[day][name] = (gaps, sample)
    statuses = Counter()
    for name, (gaps, x) in days[20].items():
        other = min(days[23], key=lambda k:(np.linalg.norm(days[23][k][0]-gaps), k))
        result = compare(View(x), View(days[23][other][1]), x)
        print("dated", name, other, *result)
        statuses[result[0]] += 1
    print("dated files", len(days[20]), len(days[23]), dict(statuses))


def run(wav, may, directory):
    archive = run_path(str(directory/"recipient/clips.py"))
    archive["check"](wav)
    groups = archive["components"](wav)
    refs, rates = [], []
    for number in range(1,1502):
        a = read(wav, number)
        refs.append(View(a))
        rates.append(len(a))
    for group in groups.values():
        assert len({rates[i-1] for i in group})==1
    for flag in (False,True):
        discover(wav, np.array(rates), refs, flag)
    counts = Counter()
    for k in sorted(groups):
        a = read(wav, k)
        rate = {44100:48000,48000:44100,96000:120000,120000:96000}[len(a)]
        delay = round(rate*.008)
        recut = np.r_[np.zeros(delay), .6*resample_poly(a, rate, len(a))[:-delay]]
        res = compare(refs[k-1], View(recut), a)
        counts[len(a),res[0]] += 1
        if res[0] != "hit":
            print("miss", k, len(a), *res)
    print("controls", dict(counts))
    dated(may, directory)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent)
