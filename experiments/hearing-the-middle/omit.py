"""Delete each dialogue training date before fitting. No new test encounters."""

from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit
import clock
import forecast as f
import inventory
import sound


def run(s01, may, remote, dest):
    sources = inventory.sources(s01, may, remote)
    trained, _ = clock.read_dictionary(s01)
    rows = audit.rows_for(dest)
    events = []
    for sheet, wave in sources:
        pcm, k = f.read_sound(wave)
        for r in rows[sheet.stem]:
            p = sound.Opening(r["x"], r["y"], r["z"], r["noise"], r["weakest"])
            events.append((r, sound.scan(pcm, p, k)[0]))
    labels = np.array([r["period"] for r, post in events])
    out = []
    for tag in ["none", *clock.TAGS]:
        fit = clock.Dictionary([r for r in trained if r[1] != tag])
        metrics = []
        for r, post in events:
            predictions = fit.forecast(r["y"] - r["x"], r["z"] - r["y"], r["k"])
            values = []
            for method in clock.METHODS:
                d, votes = predictions[method]
                if tag == "none":
                    assert d == r[method + "d"] and votes == r[method + "votes"]
                h, a, b = sound.outcome(post, d)
                values.append(h - (a + b) / 2)
            metrics.append(values)
        matrix = np.asarray(metrics)
        scores = {key: matrix[labels == key].mean(axis=0) for key in sorted(set(labels))}
        scores["May"] = (scores["2018-05-20"] + scores["2018-05-23"]) / 2
        scores["Remote"] = matrix[np.isin(labels, ["2022", "2023"])].mean(axis=0)
        for group, score in scores.items():
            out.append(
                dict(
                    omit=tag,
                    sample=group,
                    train=len(fit.rows),
                    ordered=f"{score[0]:.9f}",
                    **{
                        "O_" + m: f"{score[0] - x:.9f}"
                        for m, x in zip(clock.METHODS[1:], score[1:])
                    },
                )
            )
        print(tag, out[-2]["O_M"], out[-1]["O_M"], flush=True)
    f.table(dest / "omit.tsv", out)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
