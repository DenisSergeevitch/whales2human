"""Recount T-1090 from the frozen plan without reading the scorer."""

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal
from itertools import pairwise, permutations
from math import exp, hypot, log, sqrt
from pathlib import Path

import numpy as np

M = 60
TICKS = 10_000
SOUND = 1538.0
SHIFTS = 10_000
SEED = 1090
DETECTION = 0.938
DETECTION_SE = 0.024
HERE = Path(__file__).resolve().parent
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
BINS = np.r_[0.15, np.arange(2, 41, 2)]
PROFILE = (0, 0.15, 1, 2, 3, 5, 10, 20, 40)
GROUPS = "ACD"
ORDERED = tuple(permutations(GROUPS, 2))
LEGS = (
    ("1", 37.6, 44.2, -1, ((239, 256), (207, 210), (264, 270))),
    ("2", 46, 51, -1, ((235, 247), (204, 208), (259, 264))),
    ("3", 52, 56, -1, ((238, 248), (201, 203), None)),
    ("4", 59, 68, 1, ((227, 234), (199, 203), (252, 259))),
    ("5a", 86, 96, -1, ((223, 231), (199, 206), (241, 245))),
    ("5b", 96, 106, -1, ((217, 228), (195, 200), None)),
    ("5c", 106, 117, -1, ((206, 211), None, (232, 235))),
)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ticks(value: str | float) -> int:
    scaled = Decimal(str(value)) * TICKS
    assert scaled == int(scaled)
    return int(scaled)


def delta(a: np.ndarray | float, b: np.ndarray | float) -> np.ndarray:
    return (np.asarray(a) - b + 180) % 360 - 180


def unit(heading: np.ndarray) -> np.ndarray:
    r = np.radians(heading)
    return np.column_stack((np.sin(r), np.cos(r)))


def compass(xy: np.ndarray) -> np.ndarray:
    return np.degrees(np.arctan2(xy[:, 0], xy[:, 1])) % 360


def integrate(samples: np.ndarray, step: float) -> np.ndarray:
    return np.vstack((np.zeros(samples.shape[1]), np.cumsum((samples[1:] + samples[:-1]) * (step / 2), axis=0)))


def interpolate(x: np.ndarray, points: np.ndarray, values: np.ndarray) -> np.ndarray:
    return np.column_stack([np.interp(x, points, column) for column in values.T])


def current_fit(
    minute: np.ndarray,
    speed: np.ndarray,
    course: np.ndarray,
    head: np.ndarray,
    *,
    centred_turn: bool = False,
    robust: bool = True,
) -> tuple[np.ndarray, int]:
    turn = np.abs(delta(head[1:], head[:-1]))
    rate = np.abs(delta(head[2:], head[:-2])) / 2 if centred_turn else np.maximum(turn[1:], turn[:-1])
    use = (minute[1:-1] >= 0) & (minute[1:-1] <= 125) & (rate <= 4)
    across = unit(head[1:-1][use] + 90)
    ground = speed[1:-1][use, None] * unit(course[1:-1][use])
    response = np.einsum("ij,ij->i", ground, across)
    fit = np.linalg.lstsq(across, response, rcond=None)[0]
    if robust:
        for _ in range(100):
            resid = response - across @ fit
            mad = np.median(abs(resid - np.median(resid)))
            if mad == 0:
                break
            weight = np.sqrt(np.minimum(1, 1.345 * 1.4826 * mad / np.maximum(abs(resid), 1e-14)))
            new = np.linalg.lstsq(weight[:, None] * across, weight * response, rcond=None)[0]
            if np.linalg.norm(new - fit) < 1e-10:
                return new, int(use.sum())
            fit = new
    return fit, int(use.sum())


@dataclass(frozen=True)
class Track:
    time: np.ndarray
    ship: np.ndarray
    array: np.ndarray
    heading: np.ndarray

    def headings(self, t: np.ndarray) -> np.ndarray:
        return np.interp(t, self.time, self.heading) % 360


def water_track(
    minute: np.ndarray,
    speed: np.ndarray,
    course: np.ndarray,
    current: np.ndarray,
    *,
    step: float = 1.0,
    centre: float = 0.5,
) -> Track:
    knots = (minute + centre) * M
    time = np.arange(knots[0], knots[-1] + step / 2, step)
    velocity = interpolate(time, knots, speed[:, None] * unit(course)) - current
    ship = integrate(velocity, step)
    distance = integrate(np.linalg.norm(velocity, axis=1)[:, None], step)[:, 0]
    front = interpolate(distance - 350.31, distance, ship)
    rear = interpolate(distance - 386.87, distance, ship)
    xy = (front + rear) / 2
    heading = np.degrees(np.unwrap(np.radians(compass(front - rear))))
    keep = distance >= 386.87
    return Track(time[keep], ship[keep], xy[keep], heading[keep])


@dataclass(frozen=True)
class Codas:
    ticks: np.ndarray
    angle: np.ndarray
    heading: np.ndarray
    straight: np.ndarray

    @property
    def time(self) -> np.ndarray:
        return self.ticks / TICKS

    def bearing(self, side: int) -> np.ndarray:
        return (self.heading + side * self.angle) % 360


def geometry(codas: list[dict[str, str]], track: Track) -> Codas:
    limit = max(abs(Decimal(r["delay_ms"])) for r in codas) - Decimal("0.4")
    found = sorted(
        (ticks(r["start"]), float(r["delay_ms"]))
        for r in codas
        if r["kind"] in ("coda", "three") and int(r["stray"]) <= 8 and abs(Decimal(r["delay_ms"])) <= limit
    )
    time = np.array([t for t, _ in found], dtype=np.int64)
    lag = np.array([d for _, d in found])
    sec = time / TICKS
    angle = np.degrees(np.arccos(-lag * 1.538 / 36.56))
    straight = abs(delta(track.headings(sec + 0.4 * M), track.headings(sec - 0.4 * M))) < 4.8
    return Codas(time, angle, track.headings(sec), straight)


def membership(codas: Codas) -> tuple[list[dict[str, np.ndarray]], dict[str, list[tuple[float, float]]]]:
    found = []
    anchors: dict[str, list[tuple[float, float]]] = {g: [] for g in GROUPS}
    for _, low, high, side, bands in LEGS:
        b = codas.bearing(side)
        time = codas.time
        leg = (time >= low * M) & (time < high * M)
        measured = {}
        for g, band in zip(GROUPS, bands, strict=True):
            if band is not None:
                indices = np.flatnonzero(leg & (b >= band[0]) & (b <= band[1]))
                measured[g] = indices
                if indices.size:
                    anchors[g].append((float(np.mean(time[indices])), float(np.median(b[indices]))))
        found.append(measured)
    return found, anchors


def fixed_times(
    track: Track, codas: Codas, legs: list[dict[str, np.ndarray]], anchors: dict[str, list[tuple[float, float]]]
) -> tuple[list[dict[str, np.ndarray]], tuple[float, float]]:
    offsets = {}
    mid = (track.time[:-1] + track.time[1:]) / 2
    motion = np.diff(track.array, axis=0)
    for g, marks in anchors.items():
        sec, bearing = np.asarray(marks).T
        direction = unit(np.interp(mid, sec, bearing))
        correction = np.r_[0, np.cumsum(np.einsum("ij,ij->i", direction, motion))] / SOUND
        offsets[g] = correction - np.interp(50 * M, track.time, correction)
    fixed, all_offsets = [], []
    for leg in legs:
        times = {}
        for g, idx in leg.items():
            t = codas.time[idx]
            shifted = np.interp(t, track.time, offsets[g])
            times[g] = t + shifted
            all_offsets.extend(shifted)
        fixed.append(times)
    return fixed, (min(all_offsets), max(all_offsets))


def hist_shift(diff: np.ndarray, shifts: np.ndarray | float = 0) -> np.ndarray:
    return np.diff(np.searchsorted(diff, BINS - np.asarray(shifts)[..., None]), axis=-1)


def answer_counts(
    fixed: list[dict[str, np.ndarray]], *, wrap: bool = False
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    rng = np.random.default_rng(SEED)
    nominal = np.zeros((2, len(ORDERED), len(BINS) - 1), dtype=np.int64)
    null = np.zeros((SHIFTS, *nominal.shape), dtype=np.int64)
    for i, (leg, (_, low, high, _, _)) in enumerate(zip(fixed, LEGS, strict=True)):
        period = int(i >= 4)
        shift = rng.uniform(20, 60, size=(SHIFTS, len(GROUPS))) * rng.choice((-1, 1), size=(SHIFTS, len(GROUPS)))
        shifted = dict(zip(GROUPS, shift.T, strict=True))
        for j, (a, b) in enumerate(ORDERED):
            if a not in leg or b not in leg or not len(leg[a]) or not len(leg[b]):
                continue
            diff = np.sort((leg[b][:, None] - leg[a]).ravel())
            nominal[period, j] += hist_shift(diff)
            if not wrap:
                null[:, period, j] += hist_shift(diff, shifted[b] - shifted[a])
                continue
            start, length = low * M, (high - low) * M
            for k in range(0, SHIFTS, 128):
                idx = slice(k, k + 128)
                aa = (leg[a] - start + shifted[a][idx, None]) % length
                bb = (leg[b] - start + shifted[b][idx, None]) % length
                diff_wrap = bb[:, :, None] - aa[:, None, :]
                for d, (x, y) in enumerate(pairwise(BINS)):
                    null[idx, period, j, d] += ((diff_wrap >= x) & (diff_wrap < y)).sum(axis=(1, 2))
    mean, sd = null.mean(axis=0), np.maximum(null.std(axis=0), 0.5)
    z = (nominal - mean) / sd
    p = float(np.mean(((null - mean) / sd).max(axis=(1, 2, 3)) >= z.max()))
    return nominal, z, mean, p


@dataclass(frozen=True)
class Pairs:
    lag: np.ndarray
    block: np.ndarray
    angle: np.ndarray | None = None
    earlier: np.ndarray | None = None

    def subset(self, keep: np.ndarray) -> "Pairs":
        return Pairs(
            self.lag[keep],
            self.block[keep],
            None if self.angle is None else self.angle[keep],
            None if self.earlier is None else self.earlier[keep],
        )


def array_pairs(c: Codas) -> Pairs:
    first, second = np.triu_indices(len(c.ticks), 1)
    lag = c.ticks[second] - c.ticks[first]
    keep = (lag <= 60 * TICKS) & c.straight[first] & c.straight[second]
    keep &= abs(delta(c.heading[second], c.heading[first])) < 10
    i, j = first[keep], second[keep]
    return Pairs(lag[keep], c.ticks[i] // (120 * TICKS), abs(c.angle[j] - c.angle[i]), c.ticks[i])


def normal_date(value: str) -> str:
    day, month, year = value.replace("/", "-").split("-")
    month = {"מרץ": "03", "מאי": "05"}.get(month, month)
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def tag_pairs(path: Path) -> Pairs:
    groups: dict[tuple[str, str], list[list[int]]] = {}
    for r in rows(path):
        if r["Focal"] in ("0.0", "1.0"):
            key = r["Tag"], normal_date(r["Date"])
            groups.setdefault(key, [[], []])[int(float(r["Focal"]))].append(ticks(r["TsTo"]))
    lag, date = [], []
    for (_, day), (other, wearer) in sorted(groups.items()):
        pair = abs(np.asarray(other, dtype=np.int64)[:, None] - np.asarray(wearer, dtype=np.int64)).ravel()
        pair = pair[pair <= 60 * TICKS]
        if pair.size:
            lag.append(pair)
            date.extend([day] * pair.size)
    return Pairs(np.concatenate(lag), np.asarray(date))


def window(values: np.ndarray, lo: float, hi: float) -> np.ndarray:
    return (values >= ticks(lo)) & (values < ticks(hi))


def ratio(n: int | np.ndarray, d: int | np.ndarray, width: float, reference: float) -> float | np.ndarray:
    return np.divide(np.asarray(n) * (reference / width), d)


def join(pairs: Pairs, *, full_blocks: np.ndarray | None = None) -> tuple[float, float, int, int, int]:
    near = window(pairs.lag, 0.15, 1)
    local = window(pairs.lag, 3, 10)
    blocks = np.unique(pairs.block) if full_blocks is None else full_blocks
    n = np.asarray([np.count_nonzero(near & (pairs.block == b)) for b in blocks])
    d = np.asarray([np.count_nonzero(local & (pairs.block == b)) for b in blocks])
    N, D = int(n.sum()), int(d.sum())
    value = float(ratio(N, D, 0.85, 7))
    deletion = np.log(ratio(N - n, D - d, 0.85, 7))
    se = sqrt((len(blocks) - 1) / len(blocks) * np.sum((deletion - deletion.mean()) ** 2))
    return value, se, N, D, len(blocks)


def ci(value: float, se: float) -> tuple[float, float]:
    return exp(log(value) - 1.96 * se), exp(log(value) + 1.96 * se)


def reading_2(array: tuple[float, float], quotient: tuple[float, float]) -> str:
    if array[0] <= 1 and quotient[0] > 1:
        return "Joining needs whales near enough to react"
    if array[0] > 1:
        return "Partly shared timing" if quotient[0] > 1 else "Joining appears where no reaction is possible"
    return "Undetermined"


def display_profile(name: str, p: Pairs) -> None:
    local = int(window(p.lag, 3, 10).sum())
    long = int(window(p.lag, 20, 60).sum())
    print(f"{name} level 3–10 / 20–60: {float(ratio(local, long, 7, 40)):.6f} ({local}/{long} pairs)")
    for lo, hi in pairwise(PROFILE):
        count = int(window(p.lag, lo, hi).sum())
        print(f"  {lo:g}–{hi:g}s pairs={count} relative_to_3–10={float(ratio(count, local, hi - lo, 7)):.6f}")


def display_join(name: str, p: Pairs, *, detection: bool = False) -> tuple[float, float]:
    value, se, n, d, blocks = join(p)
    low, high = ci(value, se)
    print(f"{name}: near={n} local={d} blocks={blocks} J={value:.6f} log_SE={se:.6f} CI=[{low:.6f}, {high:.6f}]")
    if detection:
        value /= DETECTION
        se = hypot(se, DETECTION_SE / DETECTION)
        low, high = ci(value, se)
        print(
            f"{name} corrected /{DETECTION:.3f} (SE {DETECTION_SE:.3f}): J={value:.6f} "
            f"log_SE={se:.6f} CI=[{low:.6f}, {high:.6f}]"
        )
    return value, se


def self_test() -> None:
    minute = np.arange(10)
    track = water_track(minute, np.full(10, 5.0), np.full(10, 90.0), np.array([1.0, 0.0]))
    assert np.allclose(track.ship[:, 0] - track.array[:, 0], (350.31 + 386.87) / 2)
    assert np.allclose(track.heading, 90)
    assert np.array_equal(hist_shift(np.array([0.149, 0.15, 1.99, 2, 3, 40]))[:2], [2, 2])
    lag = np.array([ticks(v) for v in (0.1499, 0.15, 0.99, 1, 3, 9.99, 10)])
    assert np.array_equal(window(lag, 0.15, 1), [False, True, True, False, False, False, False])
    assert np.array_equal(window(lag, 3, 10), [False, False, False, False, True, True, False])
    print("Self-tests passed: water track, shifted histogram, and lag-window edges.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path, nargs="?")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        self_test()
        return
    if args.data_dir is None:
        parser.error("DATA_DIR is required outside --test")
    ship = rows(HERE / "far-groups-ship.csv")
    minute, speed, course, head = np.asarray(
        [[float(r[k]) for k in ("minute", "speed_ms", "course", "heading")] for r in ship]
    ).T
    current, n = current_fit(minute, speed, course, head)
    track = water_track(minute, speed, course, current)
    codas = geometry(rows(HERE / "far-groups-codas.csv"), track)
    legs, anchors = membership(codas)
    fixed, correction = fixed_times(track, codas, legs, anchors)
    point = interpolate(np.array([50 * M]), track.time, track.array)[0]
    print(f"Current (east,north)={current[0]:+.6f},{current[1]:+.6f} m/s; fit minutes={n}")
    print(
        f"Array at minute 50: east={point[0]:.3f} m north={point[1]:.3f} m relative to first GPS knot; "
        f"heading={track.headings(np.array([50 * M]))[0]:.3f}°"
    )
    print(f"Kept {len(codas.ticks)} codas; straight {int(codas.straight.sum())}")
    for (name, _, _, side, _), groups in zip(LEGS, legs, strict=True):
        bearing = codas.bearing(side)
        fields = [f"{g}={len(j)}@{np.median(bearing[j]):.3f}°" if len(j) else f"{g}=0" for g, j in groups.items()]
        print(f"Leg {name}: {' '.join(fields)}")
    observed, z, mean, p = answer_counts(fixed)
    labels = ("1–4", "5a–5c")
    print(f"Test 1 fixed-point correction={correction[0]:+.6f}…{correction[1]:+.6f}s shifts={SHIFTS} seed={SEED}")
    print("  lag lower edges: " + " ".join(f"{x:g}" for x in BINS[:-1]))
    for i, label in enumerate(labels):
        for j, (a, b) in enumerate(ORDERED):
            print(f"  {label} {a}→{b}: " + " ".join(map(str, observed[i, j])))

    def describe(k: int) -> str:
        i, j, d = np.unravel_index(k, z.shape)
        a, b = ORDERED[j]
        return (
            f"{labels[i]} {a}→{b} {BINS[d]:g}–{BINS[d + 1]:g}s "
            f"count={observed[i, j, d]} null_mean={mean[i, j, d]:.4f} z={z[i, j, d]:+.6f}"
        )

    for ranked, metric in (("standardised", z), ("raw", observed)):
        print(f"  five largest {ranked} counts:")
        for k in np.argsort(-metric.ravel(), kind="stable")[:5]:
            print(f"    {describe(k)}")
    print(f"Test 1 p={p:.4f}; winning bin: {describe(int(z.argmax()))}")
    print("Reading 1: " + ("No answers found" if p > 0.05 else "Significant lag; reading depends on travel time"))
    print("  Comparison with the distance is left to the main script.")

    pairs = array_pairs(codas)
    primary = pairs.subset(pairs.angle >= 15)
    tagged = tag_pairs(args.data_dir / S19A)
    ar, ar_se = display_join("Array ≥15°", primary, detection=True)
    ta, ta_se = display_join("Tags", tagged)
    quotient, qse = ta / ar, hypot(ar_se, ta_se)
    low, high = ci(quotient, qse)
    print(f"Tags / corrected array={quotient:.6f} log_SE={qse:.6f} CI=[{low:.6f}, {high:.6f}]")
    print(f"Reading 2: {reading_2(ci(ar, ar_se), (low, high))}")
    for lo, hi in ((1.5, 4), (4, 8), (8, 15), (30, float("inf"))):
        pband = pairs.subset((pairs.angle >= lo) & (pairs.angle < hi))
        name = f"Array ≥{lo:g}°" if np.isinf(hi) else f"Array {lo:g}–{hi:g}°"
        display_join(name, pband)
    cut = 80 * M * TICKS
    display_join("Array before minute 80", primary.subset(primary.earlier + primary.lag < cut))
    display_join("Array after minute 80", primary.subset(primary.earlier >= cut))
    display_profile("Array ≥15°", primary)
    display_profile("Tags", tagged)


if __name__ == "__main__":
    main()
