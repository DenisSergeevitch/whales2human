"""After the score, no vote: the whole path of the whales' swing through one tide on the compass, beside the current of two models. Writes tide-north.png

python3 after.py 2023:NORTH:SENSE 2024:NORTH:SENSE ..."""

import collections
import csv
import gzip
import json
import pathlib
import sys

import numpy as np
import tide_north as T

HERE = pathlib.Path(__file__).resolve().parent
MODELS = {"model of the plan": "tides.json", "second model, middle water": "tides-necofs.json", "second model, near the floor": "tides-necofs-bottom.json"}
REPS = 2000
LEAN = 10  # degrees


def path(w):
    """A current with cos and sin parts (east, east, north, north) through one tide: direction and hour of the strongest flow in the first half of the period, shortest over longest,
    and which way it turns"""
    p = np.linspace(0, 2 * np.pi, 7200, endpoint=False)
    u, v = w[0] * np.cos(p) + w[1] * np.sin(p), w[2] * np.cos(p) + w[3] * np.sin(p)
    speed = np.hypot(u, v)
    i = speed[:3600].argmax()
    area = (u * np.gradient(v) - v * np.gradient(u)).mean()
    return (
        np.degrees(np.arctan2(u[i], v[i])) % 360,
        p[i] / 2 / np.pi * T.M2,
        speed.min() / speed.max(),
        "anticlockwise" if area > 0 else "clockwise",
        np.stack([u, v], 1),
    )


def swing(season, north, sense):
    """The four parts of any motion with the period of the tide, in the units of a drift, and the same with weeks drawn anew"""
    h, b, z, _ = T.whales(season)
    if sense == -1:
        b, z = 90 - b, -z
    a, p = np.radians(b - north), 2 * np.pi * h / T.M2
    X = np.stack(
        [
            np.ones(len(h)),
            np.cos(a),
            np.sin(a),
            np.cos(p),
            np.sin(p),
            np.cos(a) * np.cos(p),
            np.cos(a) * np.sin(p),
            -np.sin(a) * np.cos(p),
            -np.sin(a) * np.sin(p),
        ],
        1,
    )
    week, rng = np.unique(h // 168, return_inverse=True)[1], np.random.default_rng(0)
    G = np.stack([(Z := np.column_stack([X[week == k], z[week == k]])).T @ Z for k in range(week.max() + 1)])
    solve = lambda g: np.linalg.solve(g[:9, :9], g[:9, 9])[5:]
    return solve(G.sum(0)), [solve(G[rng.integers(len(G), size=len(G))].sum(0)) for _ in range(REPS)]


def rock(season, north, sense, tide):
    """The swing in degrees a minute, and how much of it a rocking recorder could make up: one that leans to and fro by LEAN degrees with the tide, at its strongest with the current or a
    quarter or half of a tide earlier or later, on top of LEAN degrees that stay, in 24 directions. Every minute of every track is turned with its own height"""
    h, b, z, e = T.whales(season)
    if sense == -1:
        b, z = 90 - b, -z
    top = np.hypot(*path([*tide["u"]["M2"], *tide["v"]["M2"]])[4].T).max()
    X, week = T.columns(tide, h, b - north)[:, :-1] / e[:, None], np.unique(h // 168, return_inverse=True)[1]
    G, rng = np.stack([(Z := np.column_stack([X[week == k], z[week == k]])).T @ Z for k in range(week.max() + 1)]), np.random.default_rng(0)
    size = lambda g: np.linalg.solve(g[:-1, :-1], g[:-1, -1])[-1] * top
    low, high = np.percentile([size(G[rng.integers(len(G), size=len(G))].sum(0)) for _ in range(REPS)], [2.5, 97.5])
    tracks = collections.defaultdict(list)
    with gzip.open(HERE.parent / "whale-minutes" / "minutes" / f"{season}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["bearing"]:
                tracks[r["recording"], r["whale"]].append((float(r["minute"]), float(r["bearing"]), float(r["height"] or "nan")))
    tracks = [np.array(sorted(v)).T for v in tracks.values() if len(v) >= T.FEWEST]
    which = np.repeat(np.arange(len(h)), [v.shape[1] for v in tracks])
    minute = np.concatenate([v[0] - v[0].mean() for v in tracks])
    bearing = np.radians((np.concatenate([v[1] for v in tracks]) if sense == 1 else 90 - np.concatenate([v[1] for v in tracks])) - north)
    up = np.tan(np.radians(np.concatenate([np.interp(v[0], v[0][~np.isnan(v[2])], v[2][~np.isnan(v[2])]) for v in tracks])))
    east, to_north, made = np.sin(bearing), np.cos(bearing), []
    for shift in np.arange(4) * T.M2 / 4:
        flow = np.array(T.flow(tide, h[which] + minute / 60 + shift)) / top
        for a in np.radians(np.arange(0, 360, 15)):
            x, y = np.radians(LEAN) * (flow + [[np.sin(a)], [np.cos(a)]])
            lean = np.maximum(np.hypot(x, y), 1e-9)
            along = (x * east + y * to_north) / lean
            # the part along the lean, as the leaning recorder has it, over the level part of the direction
            moved = (np.cos(lean) - 1) * along - np.sin(lean) * up
            wrong = T.turn(np.degrees(np.arctan2(east + moved * x / lean, to_north + moved * y / lean) - bearing))
            slope = np.bincount(which, wrong * minute) / np.bincount(which, minute**2)
            made.append(np.linalg.lstsq(X, np.clip(slope / e, -T.CUT, T.CUT), rcond=None)[0][-1] * top)
    print(f"{season}: at the strongest current bearings turn by up to {size(G.sum(0)):.3f} degrees a minute ({low:.3f} to {high:.3f}).", end=" ")
    print(f"A rocking recorder would make {min(made):.3f} to {max(made):.3f}")


def like(w, m):
    return w @ m / np.linalg.norm(w) / np.linalg.norm(m)


def draw(models, found):
    """One compass for each recorder. All paths are drawn equally large, because the distance of the whales is unknown"""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _, axes = plt.subplots(1, len(found), figsize=(3.9 * len(found), 4.9), squeeze=False)
    at = round(path(models["model of the plan"])[1] / T.M2 * 7200)
    colours = {"model of the plan": "#1f77b4", "second model, near the floor": "#8fbfe0"}
    for ax, (season, w) in zip(axes[0], found.items(), strict=True):
        for name, m, colour, wide in [
            *((f"tidal current, {k}", models[k], c, 2) for k, c in colours.items()),
            ("swing of the whales' bearings", w, "#d95f02", 3),
        ]:
            xy = path(m)[4]
            xy = xy / np.hypot(*xy.T).max()
            ax.plot(*xy.T, color=colour, lw=wide, label=name)
            ax.plot(*xy[at], "o", color=colour, ms=8)
        ax.add_patch(plt.Circle((0, 0), 1.08, fill=False, color="#c5cbd3"))
        for word, x, y in (("N", 0, 1.2), ("E", 1.2, 0), ("S", 0, -1.2), ("W", -1.2, 0)):
            ax.text(x, y, word, ha="center", va="center", color="#555")
        ax.set(xlim=(-1.35, 1.35), ylim=(-1.35, 1.35), aspect="equal", title=f"recorder {season}")
        ax.axis("off")
    axes[0][0].figure.legend(*axes[0][0].get_legend_handles_labels(), loc="lower center", frameon=False, fontsize=9)
    plt.tight_layout(rect=(0, 0.13, 1, 1))
    plt.savefig(HERE / "tide-north.png", dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    load = lambda f: np.array([*(t := json.loads((HERE.parent / "tide" / f).read_text()))["u"]["M2"], *t["v"]["M2"]])
    models, found = {k: load(f) for k, f in MODELS.items()}, {}
    for name, m in models.items():
        to, hour, ratio, way, _ = path(m)
        print(f"{name}: strongest towards {to:.0f} degrees from north at hour {hour:.1f}, shortest over longest {ratio:.2f}, {way}")
    for word in sys.argv[1:]:
        season, north, sense = word.split(":")
        w, drawn = swing(season, float(north), int(sense))
        to, hour, ratio, way, _ = path(w)
        print(f"{season}, whales: strongest towards {to:.0f} degrees from north at hour {hour:.1f}, shortest over longest {ratio:.2f}, {way}")
        for name, m in models.items():
            r, low = like(w, m), np.percentile([like(d, m) for d in drawn], 5)
            print(
                f"    likeness with the {name} {r:.2f} (95% above {low:.2f}). A path at random is as alike in {(np.arccos(r) - r * np.sqrt(1 - r * r)) / np.pi:.1%}"
            )
        found[season] = w
    tide = json.loads((HERE.parent / "tide" / "tides.json").read_text())
    for word in sys.argv[1:]:
        season, north, sense = word.split(":")
        rock(season, float(north), int(sense), tide)
    draw(models, found)
