"""T-4961. Substitute frozen worlds in the local channel-1 delay equations."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from math import cos, dist, hypot, radians, sin
from pathlib import Path


HERE = Path(__file__).resolve().parent
SCALE = 16000 / 1500
HEIGHT = {384: 0.499, 705: 0.504}
VIEWS = ("left24", "left48", "repick")
ORDER = ("1A", "1B", "3A", "3B")
PULSES = [k + str(device) for device in HEIGHT for k in ORDER]
PROTOCOL = {
    "readings": "5cd760c1bd759f704b3dcd9085f4b5ad5c4f91de58e455e821385fd6c60ece99",
    "worlds": "ec8501c5dde7aed91c9f2f8b50ba52bcdfddbbfb1ccd1bffe41a778fa9f0b2fd",
    "raised": "4c32516ef380280c5aeea051b411df14663bd3f423b43d4f801cefb71d87b338",
}
LIMITS = (0.5, 0.5 + SCALE * 0.01)


def load(name):
    raw = (HERE / (name + ".json")).read_bytes().replace(b"\r\n", b"\n")
    if name in PROTOCOL and sha256(raw).hexdigest() != PROTOCOL[name]:
        raise ValueError("Frozen input changed: " + name)
    return json.loads(raw)


def dot(u, v):
    return sum(i*j for i, j in zip(u, v, strict=True))


def sub(u, v):
    return tuple(i-j for i, j in zip(u, v, strict=True))


def offsets(site, yaw, mirror):
    a, b = [v/1000 for v in site["mm"]]
    h = HEIGHT[site["device"]] * (-1 if mirror else 1)
    c, s = cos(radians(yaw)), sin(radians(yaw))
    for r in [(0., 0., h), (a, 0., 0.), (0., 0., 0.), (0., b, 0.)]:
        x, y, z = (dot(row, r) for row in site["matrix"])
        yield c*x-s*y, s*x+c*y, z


def predict(d, ri, rj):
    return SCALE * dot(sub(rj, ri), d) / hypot(*d), SCALE * (dist(d, ri) - dist(d, rj))


@dataclass(frozen=True)
class Curve:
    pulse: str
    device: int
    view: str
    pair: str
    plane: float
    sphere: float
    winner: float
    all_peaks: tuple

    def peaks(self, rival):
        return self.all_peaks if rival else (self.winner,)

    def error(self, rival=False):
        # One observed lag must work for both forward models.
        return min(max(abs(p - self.plane), abs(p - self.sphere)) for p in self.peaks(rival))

    def bias(self, eps, rival):
        low, high = sorted((self.plane, self.sphere))
        return merge((p-low-eps, p-high+eps) for p in self.peaks(rival))


def observations(data):
    missing = []
    if set(data) != set(PULSES):
        raise ValueError("Incorrect pulse list")
    for key, frames in data.items():
        for view, (clip, *row) in zip(VIEWS, frames, strict=True):
            for pair, (lag, height, local) in zip(("12", "13", "14"), row, strict=True):
                if clip or lag is None or not local:
                    missing.append((key, view, pair))
                elif lag not in local or height < .4 or not all(-144 <= p <= 144 for p in local):
                    raise ValueError("Inconsistent local peaks")
    return missing


def curves(data, stations, yaw, world, mirror=False):
    rows = []
    for i, (site, angle) in enumerate(zip(stations, yaw, strict=True)):
        device = site["device"]
        r = list(offsets(site, angle, mirror))
        for label, point in zip(ORDER, world["points"], strict=True):
            d = sub(point, (281*i, 0., 0.))
            key = label + str(device)
            for view, (_, *frame) in zip(VIEWS, data[key], strict=True):
                for j, (k, _, rivals) in enumerate(frame, start=1):
                    rows.append(Curve(key, device, view, f"1{j+1}", *predict(d, r[0], r[j]),
                                      k/16, tuple(p/16 for p in rivals)))
    if len(rows) != 72:
        raise ValueError("Incomplete raised equations")
    return rows


def merge(ranges):
    out = []
    for a, b in sorted(ranges):
        if a > b:
            continue
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def intersect(a, b):
    return merge((max(u, x), min(v, y)) for (u, v), (x, y) in product(a, b))


def allowed_bias(rows, eps, rival):
    out = {k: [(float("-inf"), float("inf"))] for k in HEIGHT}
    for row in rows:
        i = row.device
        out[i] = intersect(out[i], row.bias(eps, rival))
    return out


def label_bias(values):
    def each(ranges):
        return ",".join(f"[{lo:.5f},{hi:.5f}]" for lo, hi in ranges) or "empty"
    return " ".join(each(values[k]) for k in HEIGHT)


def worst(rows, *, rival=False, view=None, pair=None, pulse=None):
    return max(row.error(rival) for row in rows
               if (view is None or row.view == view) and (pair is None or row.pair == pair)
               and (pulse is None or row.pulse == pulse))


def checks():
    # A source above the origin is earlier at a positively raised hydrophone.
    p, q = predict((0, 0, 500.), (0, 0, .499), (0, 0, 0))
    assert abs(p + .499*SCALE) < 1e-10 and abs(q-p) < 1e-10
    # A separate peak fits each prediction, but neither peak fits both.
    v = Curve("test", 384, VIEWS[0], "13", 0., 0.3, 0., (0., .3))
    assert v.error(True) > .2
    assert v.bias(.1, True) == []
    assert intersect(v.bias(.2, True), [(0., 0.)]) == []
    assert intersect([(0., 1.)], [(1., 2.)]) == [(1., 1.)]
    assert merge([(0., .2), (.1, .4), (.6, 1.)]) == [(0., .4), (.6, 1.)]


def summarize(rows, flipped):
    top = max(rows, key=Curve.error)
    print("  worst", top.pulse, top.view, top.pair,
          f"measured={top.winner:.6f} plane={top.plane:.6f} sphere={top.sphere:.6f}")
    print("  pulse maxima", " ".join(f"{worst(rows,pulse=k):.6f}" for k in PULSES))
    modes = [worst(rows, pair="13"), *(worst(rows, view=v) for v in VIEWS),
             worst(rows, rival=True), worst(flipped)]
    print("  sensitivity ", " ".join(f"{v:.6f}" for v in modes))
    print("  common bias (winners and alternatives at each tolerance)")
    for eps in LIMITS:
        print(f"  {eps:.6f} ", " | ".join(label_bias(allowed_bias(rows, eps, alt))
                                         for alt in (False, True)))


def audit(group, stations, data):
    patterns = {}
    accepted = set()
    for world in group["worlds"]:
        sign = world["pattern"]
        v = curves(data, stations, group["yaw"], world)
        patterns[sign] = v
        error = worst(v)
        if error <= .5:
            accepted.add(sign)
        counts = [sum(x.error() > cut for x in v) for cut in (.25, .5, 1.)]
        print(sign, f"maximum={error:.6f} over 0.25/0.5/1:", *counts)
        summarize(v, curves(data, stations, group["yaw"], world, mirror=True))
    changing = {s for s in patterns if s[0] == s[1]}
    same = set(patterns) - changing
    contrasts = sorted(product(changing, same))
    survivors = [(a, b) for a, b in contrasts if a in accepted and b in accepted]
    print("Unmodified leader contrasts", survivors)
    for eps in LIMITS:
        for rival in (False, True):
            answers = []
            for a, b in contrasts:
                windows = allowed_bias(patterns[a] + patterns[b], eps, rival)
                if all(windows.values()):
                    answers.append(f"{a}/{b} {label_bias(windows)}")
            print(f"Joint bias {eps:.6f}", "all" if rival else "winners",
                  " | ".join(answers) or "none")
    return bool(survivors)


def main():
    checks()
    stations = load("readings")["instruments"]
    groups, data = load("worlds"), load("raised")
    missing = observations(data)
    print("Missing raised readings:", len(missing))
    if missing:
        print("Incomplete", missing)
        return
    obs = [a for frames in data.values() for row in frames for a in row[1:]]
    print("Lowest peak correlation, total admitted maxima:", min(a[1] for a in obs),
          sum(len(a[2]) for a in obs))
    print("Pulse order:", *PULSES)
    print("Sensitivity order: 13 only, left24, left48, repick, alternatives, flipped height")
    print("Bias ranges: 384 705 for winners | 384 705 for all admitted peaks")
    print("All lags, errors and biases in samples. Comparisons use full precision.")
    results = {}
    for limit in ("2", "4", "6", "10"):
        print("\nSpeed limit", limit, "m/s")
        results[limit] = audit(groups[limit], stations, data)
    print("\nPrimary repeated and changing leader pair at 2 m/s:", results["2"])


if __name__ == "__main__":
    main()
