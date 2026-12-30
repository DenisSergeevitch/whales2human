"""Check the logged list operations from a local ETH source tree. Never run notebook cells."""

import ast
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys


PIN = "52b72dc2d0946e02df069be6896e6f6a3802283e"
NOTE = "notebooks/data_consolidation/excursions/"
SRC = "src/whalesonic/consolidate/excursion/"
ORIGINAL = {
    "nov27": (NOTE + "2023-11-27--21.ipynb",
              "65af891d576a7b205d83720378bbb51e6ecf3ba0d60d5b16d402dbcbb78ae72e"),
    "jan12": (NOTE + "2024-01-12--08.ipynb",
              "e0d496bff63214220f74be11feb6a104c7f09231632f90f53f46243703f6af07"),
    "validate": ("notebooks/validation/V1_TransmissionExperiments.ipynb",
                 "c307a39567dce7e4272794cc73304299c32c40a2316d6a74c3bea4066424a71c"),
    "excursion": (SRC + "excursion.py",
                  "cc9812b02530b57902840657962334ac0cd538b2bcd91a91b2af3bf9f656d697"),
    "tdms": (SRC + "read_tdms.py",
             "9beb3afe6c6d8c8e1347062be805ad07f5dbc3743986cffdeb06391f17472418"),
}


def fetch_local(root, tag):
    path, expected = ORIGINAL[tag]
    data = (root / path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(path)
    return data.decode("utf-8")


def notebook(root, tag):
    cells = json.loads(fetch_local(root, tag))["cells"]
    return [("".join(c["source"]),
             "".join("".join(out.get("text", "")) for out in c.get("outputs", ())),
             c.get("execution_count")) for c in cells]


def joins(code):
    funcs = {n.name: n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)}
    for writer in ("consolidate", "write_emissions_to_emissions_file"):
        body = funcs[writer]
        pair, = [n for n in ast.walk(body) if isinstance(n, ast.For)
                 and ast.unparse(n.iter) == "zip(emission_signals, emission_tracks)"]
        assert ast.unparse(pair.target) == "(emission_signal, emission_track)"
        assert "_write_emission(emission_group, emission_signal, emission_track)" in ast.unparse(pair)
        print(writer, "list pairing at line", pair.lineno)
    recorder = ast.unparse(funcs["consolidate"])
    assert "t0 < emission_track.t0 < t1" in recorder
    read = ast.unparse(funcs["read_speaker_signals"])
    assert "emission_signals.extend([em[0] for em in r])" in read
    assert "emission_tracks.extend([em[1] for em in r])" in read
    write = ast.unparse(funcs["_write_emission"])
    assert "data=emission_signal[ch]" in write and "np.datetime_as_string(emission_track.t0" in write


def times(cells, date, expected):
    _, trace, read = next(c for c in cells if "E.read_speaker_signals()" in c[0])
    _, output, save = next(c for c in cells if "E.write_emissions_to_emissions_file()" in c[0])
    full = re.findall(date + r"T\d\d:\d\d:\d\d", trace)
    drive = [datetime.fromisoformat(t) for t in full]
    names = re.findall(date + r"--\d\d-\d\d-\d\d", output.split("writing depth")[0])
    exported = [datetime.strptime(t, "%Y-%m-%d--%H-%M-%S") for t in names]
    assert len(drive) == expected == len(set(drive))
    return drive, exported, read, save


def main(root):
    joins(fetch_local(root, "excursion"))
    reader = fetch_local(root, "tdms")
    assert all(f"signals['hyd{i}']" in reader for i in range(1, 5))
    assert "ret_list.append([resampled_signals, speaker_track.crop(t_start, t_end)])" in reader
    nov = notebook(root, "nov27")
    all_six, exported, read, save = times(nov, "2023-11-27", 6)
    changes = []
    for src, out, count in nov:
        if count is None:
            continue
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.Attribute) and n.attr in ("emission_tracks", "emission_signals"):
                if isinstance(n.ctx, (ast.Store, ast.Del)):
                    changes.append((count, n.attr))
    assert len(changes) == 1 and changes[0][1] == "emission_tracks"
    trim = changes[0][0]
    assert "E.emission_tracks = E.emission_tracks[2:]" in next(c[0] for c in nov if c[2] == trim)
    _, bounds, first = next(c for c in nov if "E.overlap(E.rec_tracks[0:4])" in c[0])
    a, b = map(datetime.fromisoformat, bounds.splitlines()[0].split())
    assert read < trim < first < save
    assert all(a < t < b for t in all_six)
    assert all_six[2:] == exported
    observed = list(zip(all_six, exported))
    assert [(s, t) for s, t in observed if a < t < b] == observed
    print("Nov 27 UTC: signal by logged order -> exported key")
    for idx, (s, t) in enumerate(observed, 78):
        print(s.time(), "->", idx, t.time(), "offset seconds", int((t - s).total_seconds()))
    print("unused signals", *[s.time() for s in all_six[len(observed):]])
    print("six signals inside recording bounds, labels changed by track-only cut")
    assert list(zip(all_six[2:], exported)) == [(t, t) for t in exported]
    jan = notebook(root, "jan12")
    grid, keys, _, _ = times(jan, "2024-01-12", 51)
    assert sorted(grid) == sorted(keys) and len(grid) == len(keys)
    source = "\n".join(c[0] for c in notebook(root, "validate"))
    assert "N_EMISSIONS = 16" in source and "bucket sync on boat" in source
    print("January signal list and key list agree in order", grid == keys)
    for j, key in enumerate(sorted(keys)):
        if j % 17 == 16:
            print("January slot after grid", 129 + j, key.time())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    main(Path(sys.argv[1]))
