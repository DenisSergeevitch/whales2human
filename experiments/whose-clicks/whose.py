"""Did a sperm whale make this row of 5 to 14 clicks? A small network, and older ways to beat

  python3 whose.py pack ROWS ROWS.npz                 all rows that rows.py cut, in one file
  python3 whose.py learn ROWS.npz MODELS STEPS        teaches the networks and sets the limits. Writes MODELS/trained-*.pt and trained-ways.json
  score, table, codas and apply use the pinned release by default; add --trained at the end to score locally trained models instead.
  python3 whose.py score ROWS.npz MODELS PART         test 1. PART is check (the fortnights that did not teach) or closed (the places that nothing here has heard)
  python3 whose.py table ROWS.npz MODELS PART OUT.csv.gz   what every way says about each row of a part
  python3 whose.py again closed.csv.gz ways.json closed    test 1 once more from such a table, without sound and without a graphics card
  python3 whose.py codas ROWS.npz GIVEN.npz TABLE.csv MODELS   test 2. GIVEN.npz holds the rows of TABLE.csv, those of #3170 with loudness and what their pulses showed
  python3 whose.py apply GIVEN.npz MODELS OUT.csv.gz  what the ways say about rows of rows.py given
  python3 whose.py count OUT.csv.gz                   how many of these each way takes, by recorder

The network gets 16 ms of each click from one hydrophone at a time, each click as loud as the others. It does not get the times of the clicks, their direction, their loudness, the place or the day.
Every step loads the rows of its own part and no others. If somebody starts the language model on this computer, teaching stops within seconds."""

import collections
import csv
import datetime
import gzip
import hashlib
import io
import json
import pathlib
import subprocess
import sys
import threading
import time

import numpy as np

HEAD = ["side", "like", "whale", "clicks", "begin", "loud", "bearing", "height", "khz", "low", "ms", "peak", "clear"]
OPEN, VOTE = ("JAX", "SAV", "WIL", "CHB"), ("HAT", "BLE")  # places that teach, closed places that decide
SEEDS, LEVELS = 2, [0, 14, 16, 19, 23, 99]  # networks, dB over the background
TONE, QUIET = 0.15, 15  # how strong the made-up filters are, dB of the loudest noise under the clicks
PASS, DRAWS = 0.05, 10000  # share of the rows "without" that may pass on the fortnights for the limits, drawings for an interval
MORE, EXTRA = 0.20, 0.05  # test 1: so many more rows found than by the pulse test, and at most so many more passed
FROZEN_WAYS = pathlib.Path(__file__).with_name("ways.json")


def pack(folder, out):
    x, of, rows, names, noise, whose, times = [], [], [], [], [], [], []
    for p in sorted(pathlib.Path(folder).glob("*/*/*Z.npz")):
        name = p.parent.parent.name, p.parent.name, p.name.split(".")[1]
        with np.load(p) as z:
            of.append(z["row"].astype("i8") + len(names))
            x.append(z["x"])
            rows.append(z["rows"])
            times.append(z["time"])
            if len(z["rows"]):
                noise.append(z["noise"])
                whose += [name] * len(z["noise"])
            names += [name] * len(z["rows"])
    arrays = {k: np.concatenate(v) for k, v in {"x": x, "of": of, "rows": rows, "time": times, "noise": noise}.items()}
    np.savez(out, **arrays, names=np.array(names), whose=np.array(whose).reshape(-1, 3))
    print(len(names), "rows,", len(arrays["x"]), "clicks,", len(whose), "moments without a click")


def week(recorder, recording, days=7):
    """Rows of one place and week are drawn together"""
    day = datetime.date(int(recording[:4]), int(recording[4:6]), int(recording[6:8])).toordinal()
    return f"{recorder[:3]} {day // days}"


def part(recorder, recording):
    """Open places teach, but not in every third of their fortnights, drawn by a hash. On these the limits are set"""
    if recorder[:3] not in OPEN:
        return "closed"
    return "check" if hashlib.sha256(week(recorder, recording, 14).encode()).digest()[0] % 3 == 0 else "learn"


class Rows:
    """The rows of some parts: learn, check, closed or given. Nothing else is read from the file"""

    def __init__(self, path, *parts):
        z = np.load(path)
        names, whose = z["names"], z["whose"]
        its = lambda n: "given" if n[0] == "given" else part(n[1], n[2])
        self.part = np.array([its(n) for n in names])
        keep = np.isin(self.part, parts)
        clicks = keep[z["of"]]
        self.x, self.time = z["x"][clicks], z["time"][clicks]
        self.of = (np.cumsum(keep) - 1)[z["of"][clicks]]
        self.table, self.part = z["rows"][keep], self.part[keep]
        self.side, self.recorder, self.recording = names[keep].T
        self.sperm, self.like = self.side == "sperm", self["like"] > 0
        self.place = np.array([r[:3] for r in self.recorder])
        self.month = np.array([r + s[:6] for r, s in zip(self.recorder, self.recording, strict=True)])
        self.week = np.array([week(*v) for v in zip(self.recorder, self.recording, strict=True)])
        self.level = np.digitize(self["loud"], LEVELS)
        self.count = np.bincount(self.of, minlength=len(self.side))
        self.first = np.cumsum(self.count) - self.count
        quiet = np.isin([its(n) for n in whose], parts) if len(whose) else np.zeros(0, bool)
        self.noise, self.whose = z["noise"][quiet], whose[quiet]

    def __getitem__(self, name):
        return self.table[:, HEAD.index(name)]

    def fair(self, use):
        """Weights with which both sides have the same recorders and the same loudness, and every week of a side counts the same within them"""
        cell, w = np.array([f"{r} {v}" for r, v in zip(self.recorder, self.level, strict=True)]), np.zeros(len(self.side))
        for c in np.unique(cell[use]):
            sides = [use & (cell == c) & (self.sperm == s) for s in (True, False)]
            if min(k.sum() for k in sides) >= 5:
                for k in sides:
                    _, of, n = np.unique(self.week[k], return_inverse=True, return_counts=True)
                    w[k] = min(v.sum() for v in sides) ** 0.5 / len(n) / n[of]
        return w / w.sum()


# ---------------------------------------------------------------- regressions


def numbers(rows):
    """For each row: the mean spectrum in 40 bands and how the sound of a click fades, in 16 steps of 1 ms, both relative to the loudest"""
    out, window = np.zeros((len(rows.side), 56)), np.hanning(256)
    for a in range(0, len(rows.x), 4096):
        s = rows.x[a : a + 4096].astype("f4")
        p = np.log(np.abs(np.fft.rfft(s * window, 512)) ** 2 + 1)[..., 48:248].reshape(len(s), 4, 40, 5).mean((1, 3))
        e = np.log((s**2).reshape(len(s), 4, 16, 16).mean((1, 3)) + 1)
        np.add.at(out, rows.of[a : a + 4096], np.hstack([p - p.mean(1, keepdims=True), e - e.max(1, keepdims=True)]))
    return out / rows.count[:, None]


def inputs(rows):
    sound = numbers(rows)
    pulses = np.column_stack([np.log1p(rows["peak"]), rows["ms"], rows["clear"]])
    if (rows.side == "given").any():  # their loudness, height and middle were not measured
        return {"spectrum, fading and pulses": np.hstack([sound, pulses])}
    return {
        "spectrum, fading and pulses": np.hstack([sound, pulses]),
        "middle of the spectrum": np.column_stack([rows["khz"], rows["low"]]),
        "loudness, height and number": np.column_stack([rows["loud"], rows["height"], rows["clicks"]]),
    }


def line_up(x, y, w):
    """Logistic regression with weights: middle and spread of each number, and what it counts"""
    m = np.average(x, 0, w)
    s = np.sqrt(np.average((x - m) ** 2, 0, w)) + 1e-9
    z, w = np.column_stack([(x - m) / s, np.ones(len(x))]), w * len(w)
    b, hold = np.zeros(z.shape[1]), np.eye(z.shape[1]) * 1e-2 * w.sum()
    hold[-1, -1] = 0
    for _ in range(50):
        p = 1 / (1 + np.exp(-(z @ b).clip(-30, 30)))
        step = np.linalg.solve((z * (w * p * (1 - p) + 1e-9)[:, None]).T @ z + hold, z.T @ (w * (y - p)) - hold @ b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return {"middle": m.tolist(), "spread": s.tolist(), "counts": b.tolist()}


def line(way, x):
    return np.column_stack([(x - way["middle"]) / way["spread"], np.ones(len(x))]) @ np.array(way["counts"])


# ---------------------------------------------------------------- the network


def network():
    import torch
    from torch import nn

    def layer(i, o, k, s):
        return nn.Sequential(nn.Conv1d(i, o, k, s, k // 2), nn.BatchNorm1d(o), nn.GELU())

    class Whose(nn.Module):
        """Two ears. One listens to each click, the other looks at the mean spectrum of the row and at its echoes, where the pulses of a sperm whale stand out"""

        def __init__(self):
            super().__init__()
            self.click = nn.Sequential(layer(1, 32, 9, 1), layer(32, 64, 9, 2), layer(64, 96, 7, 2), layer(96, 128, 7, 2), layer(128, 128, 5, 2))
            self.mean = nn.Sequential(layer(2, 32, 7, 1), layer(32, 64, 7, 2), layer(64, 96, 5, 2), layer(96, 128, 5, 2))
            self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(512, 128), nn.GELU(), nn.Dropout(0.3), nn.Linear(128, 1))
            self.register_buffer("window", torch.hann_window(256))

        def forward(self, x, of, n):
            """x: clicks of all rows, one after another. of: the row of each click. n: number of rows"""
            count = torch.bincount(of, minlength=n)[:, None]
            middle = lambda v: torch.zeros(n, v.shape[1], device=v.device).index_add_(0, of, v) / count
            x = x / (x.pow(2).mean(-1, keepdim=True).sqrt() + 1e-6)
            h = self.click(x[:, None])
            h = middle(torch.cat([h.mean(-1), h.amax(-1)], 1))
            p = middle((torch.fft.rfft(x * self.window, 512).abs() ** 2 + 1e-3).log())
            p = p - p.mean(-1, keepdim=True)
            c = torch.fft.irfft(p)[:, :257]
            c = (c / (c[:, 32:144].std(-1, keepdim=True) + 1e-6)).clamp(-6, 6)
            g = self.mean(torch.stack([p, c], 1))
            return self.out(torch.cat([h, g.mean(-1), g.amax(-1)], 1))[:, 0]

    return Whose()


def disturb(x, of, n):
    """What must not matter: a smooth filter and noise, the same for all clicks of a row, and where in the window a click sits"""
    import torch

    f = torch.fft.rfft(x)
    w = torch.arange(f.shape[-1], device=x.device) / (f.shape[-1] - 1)
    tone = sum(TONE * torch.randn(n, 1, device=x.device) * torch.cos(np.pi * i * w + 2 * np.pi * torch.rand(n, 1, device=x.device)) for i in range(1, 5))
    late = torch.randint(-4, 5, (len(x), 1), device=x.device)
    x = torch.fft.irfft(f * torch.exp(tone[of]) * torch.exp(-1j * np.pi * w * late), x.shape[-1])
    loud = x.pow(2).mean(-1, keepdim=True).sqrt()
    return x + torch.randn_like(x) * loud * 10 ** (-(QUIET + 25 * torch.rand(n, 1, device=x.device))[of] / 20)


def busy():
    try:
        return "strata.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq strata.exe"], capture_output=True, text=True, check=False).stdout
    except FileNotFoundError:
        return False


STOP = threading.Event()


def watch():
    while not busy():
        time.sleep(5)
    STOP.set()


def teach(rows, use, path, steps, seed):
    import torch

    torch.manual_seed(seed)
    rng, dev = np.random.default_rng(seed), "cuda" if torch.cuda.is_available() else "cpu"
    x, model, w = torch.as_tensor(rows.x, device=dev), network().to(dev).train(), rows.fair(use)
    some = np.flatnonzero(w)
    optimiser = torch.optim.AdamW(model.parameters(), 1e-3, weight_decay=0.05)
    plan = torch.optim.lr_scheduler.OneCycleLR(optimiser, 2e-3, total_steps=steps, pct_start=0.1)
    start, losses = time.time(), []
    for _ in range(steps):
        if STOP.is_set():
            sys.exit("STOPPED: somebody needs the graphics card")
        q = rng.choice(some, 256, p=w[some])
        own = [rows.first[r] + rng.permutation(rows.count[r])[: rng.integers(5, rows.count[r] + 1)] for r in q]
        of = torch.as_tensor(np.repeat(np.arange(len(q)), [len(k) for k in own]), device=dev)
        h = torch.as_tensor(rng.integers(0, 4, len(q)), device=dev)
        y = torch.as_tensor(rows.sperm[q].astype("f4"), device=dev)
        clicks = x[torch.as_tensor(np.concatenate(own), device=dev), h[of]].float()
        loss = torch.nn.functional.binary_cross_entropy_with_logits(model(disturb(clicks, of, len(q)), of, len(q)), y)
        optimiser.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimiser.step()
        plan.step()
        losses.append(float(loss.detach()))
    torch.save(model.state_dict(), path)
    print(
        f"{path}: {steps} steps in {time.time() - start:.0f} s, loss {np.mean(losses[:100]):.3f} at first, {np.mean(losses[-100:]):.3f} at the end", flush=True
    )


def load_models(paths, hashes=None):
    """Verify every pinned file, then load the very bytes that were checked."""
    import torch

    sources = []
    for path in paths:
        if hashes is None:
            sources.append(path)
            continue
        data = path.read_bytes()
        expected, found = hashes[path.name], hashlib.sha256(data).hexdigest()
        if found != expected:
            sys.exit(f"{path}: SHA-256 mismatch (expected {expected}, found {found})")
        sources.append(io.BytesIO(data))
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    models = []
    for source in sources:
        model = network().to(dev).eval()
        model.load_state_dict(torch.load(source, map_location=dev, weights_only=True))
        models.append(model)
    return dev, models


def scoring_models(folder, trained):
    folder = pathlib.Path(folder)
    ways = json.loads(((folder / "trained-ways.json") if trained else FROZEN_WAYS).read_text())
    prefix = "trained-" if trained else ""
    models = load_models([folder / f"{prefix}{seed}.pt" for seed in range(SEEDS)], None if trained else ways["files"])
    print("Scoring locally trained models." if trained else "Scoring pinned release models.")
    return models, ways


def hear(models, x, first, count):
    """What the networks say, the mean over hydrophones and networks. Above 0 they lean to a sperm whale"""
    import torch

    dev, networks = models
    out = np.zeros(len(first))
    for model in networks:
        with torch.no_grad():
            for a in range(0, len(first), 512):
                own = [np.arange(f, f + c) for f, c in zip(first[a : a + 512], count[a : a + 512], strict=True)]
                of = torch.as_tensor(np.repeat(np.arange(len(own)), [len(k) for k in own]), device=dev)
                y = torch.as_tensor(x[np.concatenate(own)], device=dev).float()
                out[a : a + 512] += sum(model(y[:, h], of, len(own)) for h in range(4)).cpu().numpy() / 4 / SEEDS
    return out


def learn(rows, models, steps):
    models = pathlib.Path(models)
    models.mkdir(parents=True, exist_ok=True)
    threading.Thread(target=watch, daemon=True).start()
    use, limit = (rows.part == "learn") & ~rows.like, (rows.part == "check") & ~rows.like & ~rows.sperm
    w = rows.fair(use)
    for name, k in (("teach", use & (w > 0)), ("set the limits", limit)):
        print(f"{(k & rows.sperm).sum()} rows of sperm whales and {(k & ~rows.sperm).sum()} of others in {len(set(rows.week[k]))} weeks {name}", flush=True)
    ways = {name: line_up(x[w > 0], rows.sperm[w > 0], w[w > 0]) for name, x in inputs(rows).items()}
    paths = [models / f"trained-{seed}.pt" for seed in range(SEEDS)]
    for seed, path in enumerate(paths):
        if not path.exists():
            teach(rows, use, path, int(steps), seed)
    _, of, n = np.unique(rows.week[limit], return_inverse=True, return_counts=True)
    share = 1 / len(n) / n[of]  # every week counts the same
    print("Scoring locally trained models to set the limits.")
    for name, v in values(rows, load_models(paths), ways).items():
        order = np.argsort(-v[limit])
        ways.setdefault(name, {})["limit"] = float(v[limit][order][np.searchsorted(np.cumsum(share[order]), PASS)])
    ways["files"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    (models / "trained-ways.json").write_text(json.dumps(ways, indent=1) + "\n")
    print({k: round(v["limit"], 3) for k, v in ways.items() if "limit" in v})


def values(rows, models, ways, five=False):
    """For each way one number for each row, larger for a sperm whale"""
    count = np.full(len(rows.count), 5) if five else rows.count
    return {"network": hear(models, rows.x, rows.first, count)} | ({} if five else {k: line(ways[k], x) for k, x in inputs(rows).items()})


# ---------------------------------------------------------------- how good is it?


def share(rows, k, v, signed=False):
    """Mean of v over some rows, each place counts the same. 95% by drawing the weeks of each place, never narrower than for independent rows with four made-up ones, half of them low and half high"""
    rng, got, middle, spread = np.random.default_rng(0), 0, [], 0
    places = np.unique(rows.place[k])
    for place in places:
        own = np.flatnonzero(k & (rows.place == place))
        weeks, of = np.unique(rows.week[own], return_inverse=True)
        total, count = np.bincount(of, v[own].astype(float)), np.bincount(of)
        drawn = rng.multinomial(len(weeks), np.full(len(weeks), 1 / len(weeks)), DRAWS)
        got = got + (drawn @ total) / (drawn @ count) / len(places)
        middle.append(total.sum() / count.sum())
        with_four = np.concatenate([v[own].astype(float), [-1, -1, 1, 1] if signed else [0, 0, 1, 1]])
        spread += with_four.var() / len(with_four)
    value, half = float(np.mean(middle)), 1.96 * spread**0.5 / len(places)
    low, high = np.percentile(got, [2.5, 97.5])
    return value, float(max(min(low, value - half), -1 if signed else 0)), float(min(max(high, value + half), 1))


def rank(good, bad):
    """How often a row "with" gets more than one "without". A tie counts half"""
    bad = np.sort(bad)
    return float(np.mean(np.searchsorted(bad, good, "left") + np.searchsorted(bad, good, "right")) / 2 / len(bad))


def order(rows, k, v):
    """The mean of rank over places, 95% by drawing the weeks of each place and kind"""
    sides = []
    for place in np.unique(rows.place[k]):
        own = [np.flatnonzero(k & (rows.place == place) & (rows.sperm == s)) for s in (True, False)]
        if min(map(len, own)):
            sides.append([[q[rows.week[q] == w] for w in np.unique(rows.week[q])] for q in own])
    rng, got = np.random.default_rng(0), []
    if not sides:
        return np.nan, np.nan, np.nan
    mean = lambda pick: float(np.mean([rank(*(v[np.concatenate(pick(s))] for s in two)) for two in sides]))
    for _ in range(1000):
        got.append(mean(lambda s: [s[i] for i in rng.integers(0, len(s), len(s))]))
    return mean(lambda s: s), *np.percentile(got, [2.5, 97.5])


def say(v):
    return "{:.0f}% ({:.0f} to {:.0f})".format(*(100 * np.array(v)))


def points(v):
    return "{:+.0f} points ({:+.1f} to {:+.1f})".format(*(100 * np.array(v)))


def reading(more, extra):
    """The table of test 1, the first line that applies"""
    if more[1] > MORE and extra[2] < EXTRA:
        return "finds many more rows of whales with measured pulses, for hardly more that pass"
    if more[1] > 0:
        return "finds more, at a price"
    return "worse than the pulse test" if more[2] < 0 else "cannot tell"


def compare(rows, k, said, limits):
    """Every way beside the pulse test on the same rows"""
    s, o, clear = k & rows.sperm, k & ~rows.sperm, rows["clear"] > 0
    print(f"  {s.sum()} rows with a sperm whale in {len(set(rows.week[s]))} weeks, {o.sum()} without in {len(set(rows.week[o]))} weeks")
    print("  pulse test:", "; ".join(f"{word} {say(share(rows, q, clear))}" for word, q in (("finds", s), ("passes", o)) if q.any()))
    out = {}
    for way, v in said.items():
        yes = v > limits[way]["limit"]
        line = "; ".join(f"{word} {say(share(rows, q, yes))}" for word, q in (("finds", s), ("passes", o)) if q.any())
        if s.any() and o.any():
            out[way] = [share(rows, q, yes.astype(int) - clear, True) for q in (s, o)]
            line += "; over the pulse test: finds {}, passes {}; in order {:.3f} ({:.3f} to {:.3f})".format(*map(points, out[way]), *order(rows, k, v))
        print(f"  {way}: {line}", flush=True)
    return out


def score(rows, models, ways, which):
    said, five = values(rows, models, ways), values(rows, models, ways, True)["network"]
    tell(rows, said, five, ways, which)
    silence(rows, models)
    swap(rows, models, ways["network"]["limit"])


def tell(rows, said, five, ways, which):
    """Everything about test 1 that follows from what the ways said about each row"""
    both = {m for m in np.unique(rows.month) if len(set(rows.sperm[rows.month == m])) == 2}
    fair = np.isin(rows.month, sorted(both))
    vote = VOTE if which == "closed" else sorted(set(rows.place[fair & ~rows.like]))
    main = fair & ~rows.like & np.isin(rows.place, vote)
    if set(vote) - set(rows.place[main]):
        sys.exit(f"no rows of both kinds from {set(vote) - set(rows.place[main])}")
    print(f"== part {which}. finds: of the rows from a sperm whale with measured pulses, passes: of the rows from recordings without one for three days")
    print(f"rows at random, {' and '.join(vote)}, months in which a recorder has both kinds. This decides")
    for way, (more, extra) in compare(rows, main, said, ways).items():
        print(f"  -> {way}: {reading(more, extra)}")
    a, b = (said[k] > ways[k]["limit"] for k in ("network", "spectrum, fading and pulses"))
    more, extra = (share(rows, main & (rows.sperm == s), a.astype(int) - b, True) for s in (True, False))
    better = more[1] > 0 and extra[2] < EXTRA
    print(
        f"  network over the regression with pulses: finds {points(more)}, passes {points(extra)} -> {'the network' if better else 'the regression, it is simpler'}"
    )
    print("No vote:")
    for place in np.unique(rows.place):
        print(f"{place}, all months")
        compare(rows, ~rows.like & (rows.place == place), said, ways)
    print("rows that look like codas, all months")
    compare(rows, rows.like, said, ways)
    print("network with the first five clicks only: in order {:.3f} ({:.3f} to {:.3f})".format(*order(rows, main, five)))
    for low, high, v in zip(LEVELS[:-1], LEVELS[1:], range(1, len(LEVELS)), strict=True):
        s, o = (a[main & (rows.level == v) & (rows.sperm == side)] for side in (True, False))
        if len(s) and len(o):
            print(f"  {low} to {high} dB: finds {100 * s.mean():.0f}% of {len(s)}, passes {100 * o.mean():.0f}% of {len(o)}")


KEPT = ["clicks", "begin", "loud", "height", "khz", "clear"]


def table(rows, models, ways, which, out):
    """What every way says about each row of a part, so that the score can be repeated without sound"""
    said, five = values(rows, models, ways), values(rows, models, ways, True)["network"]
    gap = [float(np.median(np.diff(rows.time[a : a + c]))) for a, c in zip(rows.first, rows.count, strict=True)]
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["side", "recorder", "recording", "like_coda", *KEPT, "gap", *said, "network, five clicks"])
        for r in range(len(rows.side)):
            some = [f"{rows[k][r]:.6g}" for k in KEPT]
            w.writerow(
                [
                    rows.side[r],
                    rows.recorder[r],
                    rows.recording[r],
                    int(rows.like[r]),
                    *some,
                    f"{gap[r]:.3f}",
                    *(f"{v[r]:.17g}" for v in said.values()),
                    f"{five[r]:.17g}",
                ]
            )
    print(len(rows.side), "rows of part", which)


class Told:
    """The rows as they stand in such a table"""

    def __init__(self, path):
        with gzip.open(path, "rt") as f:
            self.rows = list(csv.DictReader(f))
        column = lambda k: np.array([r[k] for r in self.rows])
        self.recorder, self.recording = column("recorder"), column("recording")
        self.sperm, self.like = column("side") == "sperm", column("like_coda") == "1"
        self.place = np.array([r[:3] for r in self.recorder])
        self.month = np.array([r + s[:6] for r, s in zip(self.recorder, self.recording, strict=True)])
        self.week = np.array([week(*v) for v in zip(self.recorder, self.recording, strict=True)])
        self.level = np.digitize(self["loud"], LEVELS)

    def __getitem__(self, name):
        return np.array([float(r[name]) for r in self.rows])


def again(path, ways, which):
    """The score of test 1 from the table, some seconds"""
    rows, ways = Told(path), json.loads(pathlib.Path(ways).read_text())
    tell(rows, {k: rows[k] for k in ("network", *(w for w in ways if "middle" in ways[w]))}, rows["network, five clicks"], ways, which)
    print(
        "After the score, no vote. If the limit had been set at Hatteras and Blake Escarpment themselves, so that so many rows without a sperm whale pass there, the network would find:"
    )
    v, use = rows["network"], ~rows.like
    for part_ in (0.01, 0.02, 0.05, 0.1):
        out = [(v[k & rows.sperm] > np.quantile(v[k & ~rows.sperm], 1 - part_)).mean() for k in (use & (rows.place == p) for p in VOTE)]
        print(f"  {100 * part_:.0f}% pass: {100 * np.mean(out):.0f}% ({' and '.join(f'{100 * x:.0f}%' for x in out)})")
    out = []
    for p in VOTE:
        good, bad = (use & (rows.place == p) & k for k in (rows.sperm, ~rows.sperm))
        as_many = (rows["clear"][bad] > 0).mean()
        out.append(
            f"{p} {100 * (v[good] > np.quantile(v[bad], 1 - as_many)).mean():.0f}% with {100 * as_many:.1f}% passing, the pulse test {100 * (rows['clear'][good] > 0).mean():.0f}%"
        )
    print("  as many as the pulse test lets pass at each: " + "; ".join(out))
    yes, gap = v > ways["network"]["limit"], rows["gap"]
    for p in np.unique(rows.recorder[np.isin(rows.place, VOTE)]):
        for word, k in (("taken", yes), ("not taken", ~yes)):
            k = use & (rows.recorder == p) & ~rows.sperm & k
            below, slow = (rows["height"][k] < -5).mean(), ((gap[k] > 0.35) & (gap[k] < 1.6)).mean()
            print(
                f"  {p}, without a sperm whale, {word}: {k.sum()} rows in {len(set(rows.recording[k]))} recordings, {100 * below:.0f}% from below -5 degrees, {100 * slow:.0f}% with 0.35 to 1.6 s from click to click, {100 * (rows['clear'][k] > 0).mean():.0f}% with clear pulses"
            )
    trains(rows, yes)


def trains(rows, yes):
    """Recordings "without" in which T-2986 followed a long steady train of clicks, but could not measure its pulses. How many pass without them?"""
    folder, odd = pathlib.Path(__file__).resolve().parent.parent / "whale-minutes" / "whales", set()
    for recorder in np.unique(rows.recorder[np.isin(rows.place, VOTE)]):
        with gzip.open(folder / f"{recorder}.csv.gz", "rt") as f:
            odd |= {
                (recorder, w["recording"])
                for w in csv.DictReader(f)
                if int(w["clicks"]) >= 60 and int(w["steady"]) >= 30 and 0.35 <= float(w["interval"]) <= 1.6
            }
    bad = ~rows.sperm & np.array([v in odd for v in zip(rows.recorder, rows.recording, strict=True)])
    both = {m for m in np.unique(rows.month) if len(set(rows.sperm[rows.month == m])) == 2}
    use = ~rows.like & ~rows.sperm & np.isin(rows.place, VOTE)
    fair = use & ~bad & np.isin(rows.month, sorted(both))
    print(f"  recordings with a long steady train whose pulses could not be measured. Without them {say(share(rows, fair, yes))} pass")
    for recorder in np.unique(rows.recorder[use & bad]):
        k = use & bad & (rows.recorder == recorder)
        print(f"    {recorder}: {len(set(rows.recording[k]))} recordings, {k.sum()} rows, {(k & yes).sum()} taken")


def swap(rows, models, limit):
    """Does it lean on the sea or the recorder? The clicks of each row get as much noise again as they have, from moments without a click in another recording of the same place: once of the same
    kind, once of the other kind. If only the clicks count, both give the same answer"""
    names = np.array([" ".join(w) for w in rows.whose])
    quiet = {n: np.flatnonzero(names == n) for n in np.unique(names)}
    own = np.array([" ".join(v) for v in zip(rows.side, rows.recorder, rows.recording, strict=True)])
    use = np.flatnonzero(~rows.like)
    said = {}
    for same in (True, False):
        rng, x = np.random.default_rng(0), rows.x.astype("f4")
        for r in use:
            pool = [
                n
                for n in quiet
                if n.split()[1][:3] == rows.place[r] and (n.startswith("sperm") == rows.sperm[r]) == same and n != own[r] and len(quiet[n]) >= 8
            ]
            k = np.arange(rows.first[r], rows.first[r] + rows.count[r])
            some = rows.noise[rng.choice(quiet[rng.choice(pool)], len(k))].astype("f4")
            loud = np.sqrt((x[k][:, :, :24] ** 2).mean(-1, keepdims=True))  # before the click
            x[k] += some / (np.sqrt((some**2).mean(-1, keepdims=True)) + 1e-9) * loud
        said[same] = hear(models, x, rows.first[use], rows.count[use]) > limit
    small = type("Some", (), {"place": rows.place[use], "week": rows.week[use]})()
    for word, side in (("finds", True), ("passes", False)):
        k = rows.sperm[use] == side
        a, b = share(small, k, said[True]), share(small, k, said[False])
        print(
            f"noise added from the same kind: {word} {say(a)}, from the other kind: {word} {say(b)}, {points(share(small, k, said[False].astype(int) - said[True], True))}",
            flush=True,
        )


def silence(rows, models):
    """Does it hear the clicks, or the sea and the recorder around them? The same networks on moments without a click, eight at a time"""
    names = np.array([" ".join(w) for w in rows.whose])
    got = []
    for name in np.unique(names):
        side, recorder, recording = name.split()
        k = np.flatnonzero(names == name)
        got += [(side == "sperm", recorder[:3], week(recorder, recording), f) for f in k[0] + np.arange(0, len(k) - 7, 8)]
    quiet = type("Quiet", (), {})()
    quiet.sperm, quiet.place, quiet.week = (np.array([g[i] for g in got]) for i in range(3))
    first = np.array([g[3] for g in got])
    v = hear(models, rows.noise, first, np.full(len(got), 8))
    print("moments without a click: in order {:.3f} ({:.3f} to {:.3f}), 0.5 is chance".format(*order(quiet, np.ones(len(got), bool), v)))
    s = rows.noise.astype("f4")
    sharp = (np.abs(s).max(-1) / (np.sqrt((s**2).mean(-1)) + 1e-9)).max(
        -1
    )  # the loudest sample over the mean loudness, at the hydrophone where it stands out most
    calm = np.array([np.median(sharp[f : f + 8]) for f in first])
    for name, k in (("the calmer half", calm <= np.median(calm)), ("the sharper half", calm > np.median(calm))):
        print("  {}: {:.3f} ({:.3f} to {:.3f})".format(name, *order(quiet, k, v)))


def codas(rows, given, table, models, ways):
    """Test 2, on the rows of #3170 that look like codas. What does the network say about those at Blake Escarpment whose clicks show no clear pulses?"""
    about = collections.defaultdict(list)
    with open(table) as f:
        for r in csv.DictReader(f):
            about[r["recorder"], r["recording"]].append(r)  # rows.py given keeps their order
    given.week = np.array([s[:8] for s in given.recording])  # drawn by days
    near, far, group = values(given, models, ways), values(rows, models, ways), np.full(len(given.side), "", dtype="U60")
    loud = np.zeros(len(group))
    for n, key in enumerate(zip(given.recorder, given.recording, strict=True)):
        r = about[key].pop(0)
        if abs(float(r["times"].split()[0]) - given["begin"][n]) > 0.01:
            sys.exit(f"{key}: another row than in {table}")
        kind, shown = r["kind"], {"own pulses": "clear", "as its neighbour": "beside a clear one"}.get(r["shown_by"], "not clear")
        place = "Blake Escarpment" if r["recorder"].startswith("BLE") else "other places, " + ("a sperm whale near" if r["group"] == "near" else "none near")
        group[n] = f"{place}, {shown}" if kind == "run" and place[0] == "B" else f"{place}, {kind}" if kind != "run" else place
        loud[n] = float(r["loud"])
    none = rows.like & ~rows.sperm
    target = group == "Blake Escarpment, not clear"
    level = np.digitize(loud, LEVELS)
    print(f"{target.sum()} rows at Blake Escarpment without clear pulses, {none.sum()} rows without a sperm whale in {len(set(rows.week[none]))} weeks")
    for way, v in near.items():
        limit = ways[way]["limit"]
        yes, passed, bins = share(given, target, v > limit), [], []
        for b in np.unique(level[target]):  # rows without a sperm whale of the same loudness
            k = none & (rows.level == b)
            if k.sum() >= 5:
                bins.append((level[target] == b).sum())
                passed.append(share(rows, k, far[way] > limit))
        w = np.array(bins) / sum(bins)
        no = float(w @ [p[0] for p in passed])
        low, high = no - np.sqrt((w**2) @ [(p[0] - p[1]) ** 2 for p in passed]), no + np.sqrt((w**2) @ [(p[2] - p[0]) ** 2 for p in passed])
        more = yes[0] - no, yes[0] - no - np.hypot(yes[0] - yes[1], high - no), yes[0] - no + np.hypot(yes[2] - yes[0], no - low)
        said = "it finds rows that the pulse test misses" if more[1] > MORE else "not shown"
        print(f"  {way}: sperm whale for {say(yes)} of the first and {say((no, low, high))} of the second at the same loudness, {points(more)} -> {said}")
    print("No vote: said to be a sperm whale by the network, by the regression with pulses, by the pulse test")
    for name in np.unique(group[group != ""]):
        k = group == name
        both = [say(share(given, k, near[w] > ways[w]["limit"])) for w in ("network", "spectrum, fading and pulses")]
        print(f"  {name}: {k.sum()} rows, {both[0]}, {both[1]}, {100 * (given['clear'][k] > 0).mean():.0f}%")


def apply(rows, models, ways, out):
    said = values(rows, models, ways)
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["recorder", "recording", "begin", "clicks", "pulse test", *said, *(f"{k}: yes" for k in said)])
        for r in range(len(rows.side)):
            some = [f"{v[r]:.3f}" for v in said.values()] + [int(v[r] > ways[k]["limit"]) for k, v in said.items()]
            w.writerow([rows.recorder[r], rows.recording[r], f"{rows['begin'][r]:.3f}", rows.count[r], int(rows["clear"][r]), *some])
    print(len(rows.side), "rows")


def count(path):
    """What each way takes for a sperm whale, by recorder, from a table that apply made"""
    with gzip.open(path, "rt") as f:
        rows = list(csv.DictReader(f))
    recorder = np.array([r["recorder"] for r in rows])
    blake, odd = np.char.startswith(recorder, "BLE"), recorder == "HAT2018-501"
    groups = {"all but Blake Escarpment": ~blake, "the same without HAT2018-501": ~blake & ~odd, "Blake Escarpment": blake} | {
        r: recorder == r for r in np.unique(recorder)
    }
    for name, k in groups.items():
        print(
            f"{name:29} {k.sum():5} rows: "
            + ", ".join(
                f"{way.split(':')[0]} {100 * np.mean([int(r[way]) for r, u in zip(rows, k, strict=True) if u]):.0f}%"
                for way in rows[0]
                if way == "pulse test" or ": yes" in way
            )
        )


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    uses_models = step in ("score", "table", "codas", "apply")
    trained = bool(uses_models and rest and rest[-1] == "--trained")
    if trained:
        rest.pop()
    size = {"pack": 2, "learn": 3, "score": 3, "table": 4, "again": 3, "codas": 4, "apply": 3, "count": 1}
    if size.get(step) != len(rest) or (step in ("score", "table", "again") and rest[2] not in ("check", "closed")):
        sys.exit(__doc__)
    if uses_models:
        models, ways = scoring_models(rest[3 if step == "codas" else 1], trained)
    if step == "pack":
        pack(*rest)
    elif step == "learn":
        learn(Rows(rest[0], "learn", "check"), *rest[1:])
    elif step == "score":
        score(Rows(rest[0], rest[2]), models, ways, rest[2])
    elif step == "table":
        table(Rows(rest[0], rest[2]), models, ways, *rest[2:])
    elif step == "again":
        again(*rest)
    elif step == "count":
        count(*rest)
    elif step == "codas":
        codas(Rows(rest[0], "closed"), Rows(rest[1], "given"), rest[2], models, ways)
    else:
        apply(Rows(rest[0], "given"), models, ways, rest[2])
