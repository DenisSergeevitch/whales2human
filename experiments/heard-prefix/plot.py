"""Plot the conditional upper bounds in the three matched 2.2 ms simulations."""
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
from matplotlib.figure import Figure


def draw(data, path):
    fig = Figure(figsize=(9.6, 4.5))
    ax = fig.add_axes([.25, .18, .71, .60])
    ink, teal, red = "#173748", "#04786f", "#b3442d"
    fig.text(.04, .91, "Does the upper limit cover a known 2.2 ms shift?",
             color=ink, weight="bold", fontsize=15)
    fig.text(.04, .83, "One dot per simulation. The same 64 sets of tracks were used in each row.",
             color=ink, fontsize=10)
    for y, key in enumerate(("past", "divisor", "completed")):
        values = np.array([float(row["limit"]) for (_, name, size), row in sorted(data.items())
                           if size == 2.2 and name == key])
        # Stack nearby values without moving the measured x coordinates.
        stacks = {}
        for value in sorted(values):
            for k in range(100):
                if value - stacks.get(k, -1) >= .025:
                    break
            stacks[k] = value
            offset = ((k+1)//2) * (-1 if k % 2 else 1) * .085
            ax.scatter(value, y + offset, color=red if value < 2.2 else teal,
                       s=16, edgecolors="white", linewidths=.4, zorder=3)
    ax.set_xlim(1.1, 3.1)
    ax.set_ylim(-.55, 2.65)
    ax.set_xticks([1.2, 1.4, 1.6, 1.8, 2, 2.2, 2.4, 2.6, 2.8, 3])
    ax.set_yticks(range(3), ["Past assigned clicks", "Earlier period only¹", "Completed cycle"])
    ax.axvline(2.2, color=ink, ls="--", lw=1.1)
    ax.text(2.16, 2.42, "Too low", color=red, ha="right", weight="bold")
    ax.text(2.24, 2.42, "Covers 2.2 ms", color=teal, weight="bold")
    ax.set_xlabel("Calculated upper limit (ms)", color=ink, labelpad=6)
    ax.tick_params(length=0, colors=ink, pad=7)
    ax.grid(axis="x", color="#e4ebed", lw=.8)
    ax.spines[:].set_visible(False)
    fig.text(.04, .035, "¹ Post hoc. Retain the reconstructed beats and change only the period used for phase.",
             color=ink, fontsize=9)
    fig.savefig(path, format="png", dpi=150)


if __name__ == "__main__":
    read = run_path(str(Path(__file__).with_name("summary.py")))["read"]
    draw(read(), sys.argv[1])
