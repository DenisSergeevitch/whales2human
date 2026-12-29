"""Run all three detectors on identical waveforms. No installation or network calls."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import FS, HERE, decode, rows, sample
from detector import RULES, calibration, detect, matched

BANDS = [("early", 0, 4000), ("late", 12000, FS), ("next", FS, 2*FS),
         ("second", 2*FS, 3*FS), ("third", 3*FS, 4*FS)]


def waveform(row, folder, pcm):
    name = Path(row["file"]).stem + ".pcm"
    data = (folder / name).read_bytes() if pcm else decode(folder, row)
    receipt = sha256(data).hexdigest() + "  " + name
    if receipt not in (HERE / "clips.sha256").read_text().splitlines():
        raise ValueError("clip digest: " + name)
    b = np.frombuffer(data, dtype="u1").reshape(126*FS, 4, 3).astype("i4")
    v = b[..., 0] | (b[..., 1] << 8) | (b[..., 2] << 16)
    return ((v ^ 8388608) - 8388608).T.astype("f4", order="C") / np.float32(8388608)


def mixture(x, y, gain, phase):
    out = x.copy()
    taper = np.ones(6400)
    ramp = (1-np.cos(np.pi*np.arange(80)/79))/2
    taper[:80], taper[-80:] = ramp, ramp[::-1]
    for s in range(3, 117):
        if s % 6 == phase:
            a = (s+4)*FS + 4800
            out[:, a:a+6400] += (y[:, a:a+6400]*taper*gain).astype("f4")
    return out


def index(times, phase, lo, hi):
    # At most one edit per six seconds. Each band is left closed.
    s = (times-lo)//FS
    return (s >= 3) & (s < 117) & (s % 6 == phase) & (times-s*FS < hi)


def run_one(host, donor, x, y, cal, gain, clean):
    ref = clean[0]
    t = ref[0]
    common = matched(ref, clean[1]) & matched(ref, clean[2])
    null = np.stack([np.roll(ch, delay*16) for ch, delay in zip(x, (0, 71, 139, 257))])
    key = dict(pair=host["id"], host=host["recording"])
    controls, counts = [], {}
    for j, rule in enumerate(RULES):
        shuffled, _ = detect(null, cal, rule)
        controls.append(dict(**key, donor=donor["recording"], rule=rule, gain=f"{gain:.12g}",
                             reference=len(t), common=int(common.sum()), control=len(shuffled[0]),
                             missing=int((~matched(ref, clean[j])).sum()),
                             added=int((~matched(clean[j], ref)).sum())))
        for band, _, _ in BANDS:
            counts[rule, band] = dict(**key, rule=rule, band=band, n=0, lost=0, all_n=0,
                                      all_lost=0, own_n=0, own_lost=0, new=0)
    changes = []
    overflow = 0
    for phase in range(6):
        z = mixture(x, y, gain, phase)
        overflow += int((abs(z) > 1).sum())
        for j, rule in enumerate(RULES):
            mixed, _ = detect(z, cal, rule)
            gone = ~matched(ref, mixed)
            old_loss = ~matched(clean[j], mixed)
            added = ~matched(mixed, clean[j])
            for band, lo, hi in BANDS:
                at = index(t, phase, lo, hi)
                own = index(clean[j][0], phase, lo, hi)
                late = index(mixed[0], phase, lo, hi)
                q = counts[rule, band]
                q["n"] += int((at & common).sum())
                q["lost"] += int((at & common & gone).sum())
                q["all_n"] += int(at.sum())
                q["all_lost"] += int((at & gone).sum())
                q["own_n"] += int(own.sum())
                q["own_lost"] += int((own & old_loss).sum())
                q["new"] += int((late & added).sum())
                for p in t[at & common & gone]:
                    changes.append(dict(**key, rule=rule, band=band, s=(p-lo)//FS, sample=p))
    for c in controls:
        c["over"] = overflow
    positions = dict(**key, samples=" ".join(map(str, t[common])))
    return controls, list(counts.values()), changes, [positions]


def run_pair(job):
    a, b, folder, pcm = job
    assert a["site"] == b["site"] and a["id"] == b["id"]
    cfg = rows(HERE.parent / "whale-minutes" / "recorders.csv")
    cal = calibration(next(d for d in cfg if d["recorder"] == a["site"]))
    x, y = (waveform(r, folder, pcm) for r in (a, b))
    cx, px = zip(*(detect(x, cal, rule) for rule in RULES))
    cy, py = zip(*(detect(y, cal, rule) for rule in RULES))
    assert 0 < px[0] < np.inf and 0 < py[0] < np.inf
    first = run_one(a, b, x, y, cal, np.sqrt(px[0]/py[0]), cx)
    second = run_one(b, a, y, x, cal, np.sqrt(py[0]/px[0]), cy)
    print("finished", a["id"], flush=True)
    return [u+v for u, v in zip(first, second)]


def write(path, records):
    with path.open("w", encoding="utf8", newline="") as f:
        fields = list(records[0]) if records else ["pair", "host", "rule", "band", "s", "sample"]
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("audio", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--pcm", action="store_true", help="use verified interleaved signed 24-bit LE clips")
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    inputs = sample()
    jobs = [(a, b, args.audio, args.pcm) for a, b in zip(inputs[::2], inputs[1::2])]
    with ProcessPoolExecutor(args.workers) as pool:
        data = list(pool.map(run_pair, jobs))
    args.out.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(["controls", "counts", "losses", "anchors"]):
        write(args.out / (name+".csv"), [r for batch in data for r in batch[i]])
