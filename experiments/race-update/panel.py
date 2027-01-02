"""Pinned T-3462 inputs and T-4592 repairs. See replay.md."""
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PINS = {key: h for h, key in (s.split() for s in (HERE/'pins.sha256').read_text().splitlines())}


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
    parser.add_argument("retagged", type=Path)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--experiments", type=Path, default=HERE.parent)
    parser.add_argument("--mender", type=Path)
    a = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if not a.mender:
        a.mender = a.experiments / "s19a-rows"
    for key in PINS:
        if key.startswith("s19a-rows/"):
            checked(a.mender / Path(key).name, key)
        elif "/" in key:
            checked(a.experiments / key, key)
    checked(a.retagged, "original")
    checked(a.dialogues, "dialogues")
    a.ranks = a.experiments / "race-ranks"
    sys.path.insert(0, str(a.ranks))
    law = json.loads((a.ranks / "pairing.json").read_bytes())
    assert law["n"] == 2048
    weights, permutations = zip(*law["mixture"])
    assert min(weights) >= 0 and abs(sum(weights)-1) < 1e-12
    assert all(sorted(p) == list(range(2048)) for p in permutations)
    a.law = np.array(weights)/sum(weights), np.array(permutations)
    return a


class Panel:
    """Both reconstructions on the same hashed input. Pairs by physical CSV line."""
    def __init__(self, args, tmp, name):
        from score import P
        data = tmp / "retagged.csv"
        if name == 'original':
            data.write_bytes(checked(args.retagged, "original"))
        else:
            mend = load(args.mender / "mend.py")
            with redirect_stdout(io.StringIO()):
                mend.main(args.retagged, data, **({"s01": args.dialogues} if name == "s01-time" else {}))
        checked(data, name)
        P.HERE = tmp
        (tmp / 'inputs.sha256').write_text(PINS[name]+' retagged.csv\n')
        codas, _ = P.read_s19a(tmp)
        P.mark_disputed(codas)
        self.study = P.Study([c for c in codas if c.tag in P.FIRST])
        # In a disposable adapter change only the expected input digest.
        raw = checked(args.ranks / "check.py", "race-ranks/check.py")
        assert raw.count(PINS["original"].encode()) == 1
        other = tmp / "reader.py"
        other.write_bytes(raw.replace(PINS["original"].encode(), PINS[name].encode()))
        q = self.q = load(other)
        self.history, self.rows = q.choices(tmp)
        self.bad, self.groups = q.marks(tmp)
        self.rows_by_id = {v[1]: v for v in self.rows}
        self.cases = {v.line: v for v in self.study.all}
        assert len(self.cases) == len(self.study.all) == len(self.rows)
        assert set(self.cases) == set(self.rows_by_id)
        for key, k in self.cases.items():
            tag, _, cue, active, wait, y, _ = self.rows_by_id[key]
            assert (tag, cue, y) == (k.tag[2:], bool(k.cue), k.y)
            if y is not None:
                assert abs(wait-k.wait) < 1e-9
        self.name = name
        self.law = args.law

    def clocks(self, omit=None):
        from score import rates
        q = self.q
        history = [r for r in self.history if r[0][:3] != omit]
        cases = [r for r in self.rows if r[0][:3] != omit]
        fit = {t: q.train(t, history, cases) for t in q.VIEWS if t[:3] != omit}
        out = {}
        for row in cases:
            tag, line, _, active, *_ = row
            k = self.cases[line]
            t, r, _ = q.curves(active, fit[tag])
            out[line] = rates(k, self.study.clocks(k.date, omit)), (t, r.T)
        return out
