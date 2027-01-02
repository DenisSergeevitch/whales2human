"""T-3462 under the S19A repairs. See replay.md and plan.md."""
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from enclose import SCORE, certificate

PINS = {key: h for h, key in (s.split() for s in (HERE / "pins.sha256").read_text().splitlines())}


def checked(path, key):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError(f"Hash mismatch for {key}: {path}")
    return raw


def load(path):
    spec = spec_from_file_location(path.stem, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def setup():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path, help="unchanged S19A CSV")
    parser.add_argument("dialogues", type=Path, help="S01 sperm-whale-dialogues.csv")
    parser.add_argument("--experiments", type=Path, default=HERE.parent)
    parser.add_argument("--mender", type=Path, help="directory with mend.py and rows.csv from #4592")
    args = parser.parse_args()
    if not args.mender:
        args.mender = args.experiments / "s19a-rows"
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for key in PINS:
        if key.startswith("s19a-rows/"):
            checked(args.mender / Path(key).name, key)
        elif "/" in key:
            checked(args.experiments / key, key)
    checked(args.retagged, "original")
    checked(args.dialogues, "dialogues")
    sys.path.insert(0, str(args.experiments / "race-ranks"))
    return args


def generate(args, temp):
    """Pin the seven actual files, including deletion rather than repair."""
    mend = load(args.mender / "mend.py")
    data = temp / "retagged.csv"
    original = args.retagged.read_bytes()
    data.write_bytes(original)
    yield "original"
    for name, options in [
        ("clicks", dict(what="clicks")), ("both", {}), ("adjacent", dict(by_time=True)),
        ("s01-time", dict(s01=args.dialogues)), ("s01adj", dict(s01=args.dialogues, by_time=True)),
    ]:
        with redirect_stdout(io.StringIO()):
            mend.main(args.retagged, data, **options)
        if name == "both":
            full = data.read_text(encoding="utf8").splitlines()
        yield name
    # #4592 replay.py: retain original lines identical at the same position.
    old = original.decode("utf8").splitlines()
    same = [a for a, b in zip(old, full) if a == b]
    assert (len(old)-1, len(old)-len(same), len(full)-len(old)) == (3933, 77, 27)
    data.write_bytes("".join(s + "\n" for s in same).encode())
    yield "without"


def readers(args, temp, name):
    """Change only the expected digest in temporary input adapters."""
    from score import P
    checked(temp / "retagged.csv", name)
    P.HERE = temp  # parent reads inputs.sha256 here
    (temp / "inputs.sha256").write_text(f"{PINS[name]}  retagged.csv\n")
    codas, _ = P.read_s19a(temp)
    P.mark_disputed(codas)
    study = P.Study([c for c in codas if c.tag in P.FIRST])

    key = "race-ranks/check.py"
    code = checked(args.experiments / key, key)
    assert code.count(PINS["original"].encode()) == 1
    copy = temp / "second.py"
    copy.write_bytes(code.replace(PINS["original"].encode(), PINS[name].encode()))
    q = load(copy)
    history, cases = q.choices(temp)
    clocks = {tag: q.train(tag, history, cases) for tag in q.VIEWS}
    by_line = {r[1]: r for r in cases}
    assert len(cases) == len(study.all) == len(by_line)
    for k in study.all:
        tag, _, cue, active, wait, y, _ = by_line.pop(k.line)
        assert (tag, cue, y) == (k.tag[2:], bool(k.cue), k.y)
        if y is None:
            continue
        assert (wait <= 3) == (k.next.t <= k.t+4)
        yield k, study.clocks(k.date), q, q.curves(active, clocks[tag])
    assert not by_line


def audit(args, temp, name):
    from score import rates
    from extra import lower_counts
    from ranks import cells, solve
    counts = np.zeros((2, 2), dtype=int)
    matrices = np.zeros((2, 2, 64, 64))
    early = a = b = 0
    broad = 0.
    for k, clock, q, second in readers(args, temp, name):
        t, r = rates(k, clock)
        j = 0 if k.cue else 1
        counts[j] += [k.y, 1]
        matrices[0, j] += cells(64, t, r)[0]
        matrices[1, j] += q.replay(*second)[0]
        if k.cue:
            early += k.y * int(k.next.t <= k.t+4)
            h = np.c_[np.zeros(2), np.cumsum(r*np.diff(t), axis=1)]
            broad += lower_counts(t, r, h, -np.expm1(-h[:, -1]))[1]
            a += certificate(t, r)
            b += certificate(second[0], second[1].T)

    # Fit with analytic areas, evaluate the same measure by quadrature.
    wins, size = counts.T
    target = wins / size
    m, n = matrices / size[:, None, None]
    assert abs(m-n).max() < 1e-8
    gap, law, _, _ = solve(m, m, target)
    replay = (law*n).sum(axis=(1, 2))
    assert abs(abs(replay-target).max()-gap) < 1e-8
    verdict = "excluded" if min(a, b) > SCORE*early else "unresolved"
    print(name, *(f"{w}/{s}" for w, s in counts), early,
          f"{100*gap:.8f}", f"{broad:.8f}", a, b, verdict, flush=True)


def main():
    args = setup()
    print("version joined plain early_C gap_pp old_bound lower_A_x1e10 lower_B_x1e10 fitted_family")
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for name in generate(args, temp):
            audit(args, temp, name)


if __name__ == "__main__":
    main()
