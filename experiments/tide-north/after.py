"""After the score, no vote: the whole path of the whales' swing through one tide on the compass, beside the current of two models. Writes tide-north.png

python3 after.py 2023:NORTH:SENSE 2024:NORTH:SENSE ..."""

import json
import pathlib
import sys

import numpy as np
import tide_north as T

HERE = pathlib.Path(__file__).resolve().parent
MODELS = {"model of the plan": "tides.json", "second model, middle water": "tides-necofs.json", "second model, near the floor": "tides-necofs-bottom.json"}
REPS = 2000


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
    draw(models, found)
