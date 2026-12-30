"""T-4935. Read only hash-checked files. The T-4535 heading fit excludes the test day."""
from pathlib import Path
from hashlib import file_digest
import csv
import sys

HERE = Path(__file__).resolve().parent
CASES = (1, 3, 9, 18, 24)
SITES = (384, 705)
FILES = {
    "frame.py": "6e743e9db0a9d665b5a4f14c4eaa69ae7adfa6636e5665df7542dda027398a1c",
    "measure.py": "3a8c1748e852d0edba0c631b99f1a1b23313d0d36c4f4434012725ebe9b02f0a",
    "raw.py": "09c3bf8cc7971fd34f667e5b40e29d0ebc2deed5cc3b7cb8491e7f01cfac49ce",
    "verify.py": "5ef63c3b92a76fa847c961ef20b9db4e864307e1e635531bc95026a96e758ffc",
    "tables.sha256": "507f5755da3726ee13e55867c70ab2f0e175e9076d453d4781da08bf38adfd23",
}


def check(path, h):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != h:
            raise ValueError(f"Changed input {path.name}. Use the pinned LF export.")


def upstream(root):
    base = Path(root).resolve() / "experiments"
    mod = base / "two-clocks"
    for name, h in FILES.items():
        check(mod / name, h)
    for line in (mod / "tables.sha256").read_text().splitlines():
        h, s = line.split()
        if "/whales/" not in s and not s.endswith("/days.csv"):
            check(base.parent / s, h)
    return mod


def inventory(root):
    mod = upstream(root)
    paths = mod.parent
    echo = paths / "ble-missing-middle"
    with (paths / "adeon-coupling-files.csv").open() as f:
        held = {r["path"].split("/")[-1] for r in csv.DictReader(f) if r["split"] == "held"}
    checks = {}
    for name in ("echo", "audio"):
        for line in (echo / (name + ".sha256")).read_text().splitlines():
            h, f = line.split()
            assert checks.setdefault(f, h) == h
    with (echo / "cases.csv").open() as src:
        rows = [r for r in csv.DictReader(src) if r["shift"] == "0"]
    assert len(rows) == 24
    names = {f"AMAR{d}." + rows[i-1][f"file{d}"] + ".flac" for d in SITES for i in CASES}
    if names & held or len(names) != 8:
        raise ValueError("Held recording or different panel")
    return {f: checks[f] for f in sorted(names)}


def prepare(root, folder, audio):
    for name, h in inventory(root).items():
        check(Path(audio) / name, h)
    sys.path.insert(0, str(upstream(root)))
    from frame import contrasts, flags, fit, transform, META, RECS
    from measure import samples

    mask = flags(Path(folder) / "protected.csv")
    training = list(contrasts(Path(folder), mask))
    assert len(training) == 285
    rows = {}
    for group, case, day, row, ticks in samples():
        if group != "close" or case not in CASES:
            continue
        stamps = [row[f"file{d}"] for d in SITES]
        assert len(ticks) == 4 and all(s.startswith(day) for s in stamps)
        stations = []
        for k, d in enumerate(SITES):
            cal = fit(training, day, d, day < "20191105")
            meta = META[RECS[d]]
            assert meta["corner"] == "3"
            stations.append(dict(
                device=d, stamp=stamps[k], ticks=ticks[2*k:2*k+2],
                cal=cal, matrix=transform(d, stamps[k], cal["angle"]).tolist(),
                mm=[round(10 * float(meta[c + "_cm"])) for c in "xy"],
            ))
        rows[case] = dict(day=day, sites=stations, **mask(*stamps))
    assert tuple(rows) == CASES
    return rows, training


if __name__ == "__main__":
    import json

    root, folder, audio = sys.argv[1:4]
    roster, train = prepare(root, folder, audio)
    for i, case in roster.items():
        print(i, case["day"], "hum", case["hum"], "reuse", case["overlap"],
              [(s["device"], s["cal"]["angle"], s["cal"]["training_dates"],
                s["cal"]["contrasts"]) for s in case["sites"]])
    if len(sys.argv) == 5:
        dst = Path(sys.argv[4])
        (dst / "fits").mkdir(parents=True, exist_ok=False)
        for name, obj in [
            ("panel", roster), ("cal", train),
            ("fits/main", [{"day": x["day"], "cal": [s["cal"] for s in x["sites"]]}
                           for x in roster.values()]),
        ]:
            with (dst / (name + ".json")).open("x") as f:
                json.dump(obj, f)
