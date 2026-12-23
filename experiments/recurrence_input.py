"""Generate forecast laws only, then bracket the power of independent redraws."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy
import sys

schedule = runpy.run_path(str(Path(__file__).with_name("recurrence_schedule.py")))
power = schedule["power"]
# PR 1031, revision 6f8d5684692b30a04cf1193506408044e851f802.
PINS = {
    "model": "ecabb7b90f304a88827c178a23f8a2f932a0e91bd8548c07d22f12a7d1e482da",
    "pair": "958fc1fcbbb0fe465b53b60a642bad73b5ad20393347b1877c5a54033bbbbbcd",
}


def library(folder):
    with TemporaryDirectory() as temp:
        for key, digest in PINS.items():
            name = f"margin_{key}.py"
            raw = (folder / name).read_bytes()
            if sha256(raw).hexdigest() != digest:
                raise ValueError(f"Expected the pinned version of {name}")
            (Path(temp) / name).write_bytes(raw)
        return runpy.run_path(str(Path(temp) / "margin_pair.py"))


def pairs(first, hazard):
    # First indices 1..99, second indices 2..100, respectively.
    a, b = [], []
    surv = 1.
    for p, h in zip(first, hazard, strict=True):
        b.append(h * surv)
        surv *= 1-h
        a.append(p / surv)
    assert min(a+b) > 0
    return a[:-1], b[1:]


def contexts(api, model, items, fits, rates, step):
    for block, (_, marks, choices) in enumerate(items):
        for seq in api["src"]["episodes"](marks, choices[0], 1):
            last = {}
            for i, (c, _, p, _) in enumerate(model["forecasts"](api, fits, seq, 1)):
                t, role = seq[i]
                for r in (1, 2):
                    if role & r:
                        last[r] = t
                sign = 0
                if len(last) == 2 and role != 3:
                    sign = 1 if abs(last[1]-last[2]) <= 5 else -1
                factors = [pairs(p, rates[role, 1]),
                           pairs([v-x for v, x in zip(c, p, strict=True)], rates[role, 2])]
                yield block, t, sign, power.make_law(sign, factors, step)


def count(rows, sign):
    latest = {}
    total = 0
    for block, t, s, _ in rows:
        if s == sign and (block not in latest or t >= latest[block]+100):
            latest[block] = t
            total += 1
    return total


def main(root, tracks, margins, step):
    if step not in (256, 512):
        raise ValueError("Choose resolution 256 or 512")
    lib = library(margins)
    model = lib["model"]
    api = model["helpers"](tracks)
    items = model["roster"](api, root, True)
    fits, history = model["train"](api, items, 1, 0)
    rates = lib["train_second"](history, api["roles"]["model"]["age"])
    for name in ("later", "alt"):
        rows = list(contexts(api, model, items[name], fits, rates, step))
        power.check_errors([x[-1] for x in rows])
        result = schedule["assess"]([(b, t, v) for b, t, s, v in rows], step)
        result["all"] = schedule["fixed"]([(t, v) for b, t, s, v in rows])
        result["panel"] = name
        result["signs"] = Counter(s for b, t, s, v in rows)
        result["max_positive"] = count(rows, 1)
        result["max_negative"] = count(rows, -1)
        result["rake_iterations"] = max(v[-1] for b, t, s, v in rows if v)
        print(json.dumps(result, allow_nan=False), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        a, b = pairs([.1, .2, .3, .2], [.3, .2, .4, .1])
        assert abs(a[1]*b[2]-.2*.6*.1) < 1e-14
        assert abs(a[0]*b[0]-.1*.2) < 1e-14
        print("One intervening tick and direct second start passed")
    elif len(sys.argv) in (4, 5):
        main(*map(Path, sys.argv[1:4]), int(sys.argv[4]) if len(sys.argv) == 5 else 512)
    else:
        raise SystemExit("Pass data, track helpers, margin helpers and optional resolution")
