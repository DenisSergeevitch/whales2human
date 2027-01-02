"""Replay two MBARC files, lock the parent arrival tracks and change bandwidth."""
from collections import defaultdict
from csv import DictReader
from hashlib import file_digest, sha256
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf


PARENT = "7afb19a24c6088635595bbc64d40ab8c65bc1700da0b0cd458edc0f6aaf3f567"
TABLE = "499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b"
FILES = {
    "USWTR06E_DL08_111022_205115.x.flac":
        "fa98ccb2a88287be35763d31958f176763f0e07c365ba57d281b47aad91e530c",
    "SOCAL29E_sitE_081204_172230.x.flac":
        "d5fd9a66c094dd5868e19ea757fea33522dda18b1e44e8711e2735eb22ab7d21",
}
LOW = (2000., 7400.)
TAPS = signal.firwin(4001, 7700, fs=400000, window=("kaiser", 8.6))


def pinned(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError("wrong text input")
    return data.decode("utf8")


def inputs(folder):
    # Review the pinned module before running. Only its local analysis is needed.
    path = folder / "pipeline.py"
    src = pinned(path, PARENT).split("def stage_a_screen_one(")[0]
    core = {"__name__": "dual"}
    exec(compile(src, str(path), "exec"), core)
    lines = pinned(folder / "full-tracks.tsv", TABLE).splitlines()
    files = defaultdict(list)
    for r in DictReader(lines, delimiter="\t"):
        files[r["file_name"]].append(r)
    for name in FILES:
        ocean = files[name][0]["ocean"]
        ranks = {}
        for k, rows in files.items():
            if rows[0]["ocean"] == ocean:
                n = sum(a["block_idx"] == b["block_idx"] and close(a, b)
                        for a, b in combinations(rows, 2))
                ranks[k] = (n, len(rows))
        assert name == max(ranks, key=ranks.get)
        print(ocean, "pace pairs, tracks", *ranks[name])
        path = folder/name
        with path.open("rb") as handle:
            if file_digest(handle, "sha256").hexdigest() != FILES[name]:
                print(ocean, "wrong audio hash")
                continue
        yield core, ocean, path, files[name]


def close(a, b):
    return abs(float(a["med_ici_s"])-float(b["med_ici_s"])) <= .15


def readings(engine, td, te, x, lowrate, parent):
    half = len(td)//2
    out = {}
    for key, t in zip(("d1", "e2", "e1", "d2"), (td[:half], te[half:], te[:half], td[half:])):
        est = engine["coherent_ipi"]
        values = [est(t, x, 200000, (2000., 14000.)), est(t, x, 200000, LOW), est(t, lowrate, 16000, LOW)]
        assert abs(values[0][0]-float(parent[key+"_alt_ms"])) <= .001
        # Keep thousandths of a ms as integers for the equality boundary.
        out[key] = np.array([[round(v[0]*1000), v[1]] for v in values])
    return out


def extract(engine, path, rows):
    sections = engine["parse_harp_blocks"](path)
    for block in sorted(set(int(r["block_idx"]) for r in rows)):
        table = sorted((r for r in rows if int(r["block_idx"]) == block),
                       key=lambda r: int(r["track_idx"]))
        a, b, _, sr = sections[block]
        x, rate = sf.read(path, start=round(a*sr), stop=round(b*sr), dtype="float32")
        assert sr == rate == 200000 and x.ndim == 1
        ticks, snr = engine["detect_clicks"](x, rate)
        tracks = engine["find_echo_tracks"](ticks, snr, len(x)/rate, float(table[0]["z_h_m"]))
        assert [tr["n_pairs"] for tr in tracks] == [int(r["n_pairs"]) for r in table]
        all_marks = np.concatenate([tr[k] for tr in tracks for k in ("di", "ei")])
        assert len(all_marks) == len(set(all_marks))
        narrow = signal.resample_poly(x, 2, 25, window=TAPS)
        views, spans = [], []
        for tr, r in zip(tracks, table):
            td, te = ticks[tr["di"]], ticks[tr["ei"]]
            views.append(readings(engine, td, te, x, narrow, r))
            spans.append((td[0], td[-1]))
        del x, narrow
        pairs = []
        for i, j in product(range(len(table)), repeat=2):
            if i != j:
                if not close(table[i], table[j]):
                    continue
                if min(spans[i][1], spans[j][1])-max(spans[i][0], spans[j][0]) < 10:
                    continue
            for pre, post in (("d1", "e2"), ("e1", "d2")):
                a, b = views[i][pre], views[j][post]
                match = abs(a[:, 0]-b[:, 0]) <= 150
                clear = np.minimum(a[:, 1], b[:, 1]) >= 2.
                pairs.append([block, i != j, tracks[i]["dsnr_sign_flip"], *match, clear[0], clear[2]])
        print("block tracks arrivals", block, len(tracks), len(all_marks)//2, flush=True)
        yield from pairs


def summary(name, rows):
    # Columns: block, other track, level reversal, wide, narrow, resampled, clear wide, clear resampled.
    data = np.array(rows, dtype=int)
    block, other, flip, wide, _, low, good, ready = data.T
    cuts = {"all": np.ones(len(data), bool), "wide-clear": good, "both-clear": good & ready,
            "flip": flip, "no-flip": 1-flip, "wide-match": wide, "wide-miss": 1-wide}
    print(name, "group kind N matches_14_7.4_16k errors_14_7.4_16k adverse_16k")
    for label, mask in cuts.items():
        for k, kind in enumerate(("own", "rival")):
            keep = (mask == 1) & (other == k)
            m = data[keep, 3:6].sum(axis=0)
            errors = m if k else sum(keep)-m
            adverse = np.sum(keep & ((ready == 0) | (low == k)))
            print(label, kind, keep.sum(), *m, *errors, adverse)
    print("leave out block | own and rival available | own minus rival 16k match")
    gains = []
    for v in np.unique(block):
        groups = [low[(other == k) & (block != v)] for k in (0, 1)]
        if all(map(len, groups)):
            gains.append(groups[0].mean()-groups[1].mean())
            print(v, *map(len, groups), f"{gains[-1]:.6f}")
        else:
            print(v, *map(len, groups), "unavailable")
    ok = True
    for k in (0, 1):
        errors = data[other == k, 3:6] == k
        if len(errors) < (10, 5)[k]:
            ok = False
        else:
            x, y, z = errors.mean(axis=0)
            ok = ok and z <= .20 and z-x <= .10+1e-12
    ok = bool(ok and gains and min(gains) > 0.)
    print(name, "passes", ok)
    return ok


def main(folder):
    freqs = [4000, 7400, 8000, 14000]
    response = abs(signal.freqz(TAPS, worN=freqs, fs=400000)[1])
    assert max(abs(response[:2]-1)) < .01 and max(response[2:]) < .001
    print("filter at 4000 7400 8000 14000", *(f"{v:.8f}" for v in response))
    verdict, pooled = [], []
    for engine, ocean, path, table in inputs(folder):
        data = list(extract(engine, path, table))
        verdict.append(summary(ocean, data))
        pooled.extend([[r[0]+100*len(verdict), *r[1:]] for r in data])
    if pooled:
        summary("combined", pooled)
    print("both files pass", len(verdict) == 2 and all(verdict))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main(Path(sys.argv[1]))
