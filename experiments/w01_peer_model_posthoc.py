"""Post hoc, after blind review: split the peer-model residual into calibration terms.

O - E = sum(hit - p_forecast) - sum(peer_hit_mean - p_peer_mean). This prints both
terms, and R2 - R1, for split B (S02 leave one year out) and split D (S02 -> S01).
Not part of the frozen plan. Reuses w01_peer_model.py unchanged.

python3 -I experiments/w01_peer_model_posthoc.py --dominica S01.csv --pacific S02.csv --out FILE
"""
import argparse
from pathlib import Path
from runpy import run_path
from statistics import mean

PM = run_path(str(Path(__file__).resolve().with_name("w01_peer_model.py")))


def terms(cases, label, log):
    n = len(cases)
    log(f"== {label}: {n} matched forecasts")
    for M in ("R1", "R2", "W"):
        f_gap = sum(m["hit"] - m["p"][M] for m in cases)
        p_gap = sum(mean(m["peer_hits"]) - m["pp"][M] for m in cases)
        log(f"   {M}: forecasts hit {sum(m['hit'] for m in cases) / n:.3f} vs mean p "
            f"{mean(m['p'][M] for m in cases):.3f} (sum {f_gap:+.2f}); peers hit "
            f"{mean(mean(m['peer_hits']) for m in cases):.3f} vs mean p {mean(m['pp'][M] for m in cases):.3f} "
            f"(sum {p_gap:+.2f}); O - E = {f_gap - p_gap:+.2f}")
    d = sum((m["p"]["R2"] - m["pp"]["R2"]) - (m["p"]["R1"] - m["pp"]["R1"]) for m in cases)
    log(f"   E(R2) - E(R1), the part added by the current gap: {d:+.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    lines = []

    def log(s):
        print(s)
        lines.append(s)

    hz = PM["HZ"]
    dom, pac = hz["load"]("dominica", a.dominica), hz["load"]("pacific", a.pacific)
    mp, md = PM["matched"](pac), PM["matched"](dom)
    for yr in sorted({c["year"] for c in pac}):
        held = [m for m in mp if m["c"]["year"] == yr]
        if held:
            train = [c for c in pac if c["year"] != yr]
            for M in PM["MODELS"]:
                PM["add_model_excess"](held, train, M, M)
    terms(mp, "B. S02 leave one year out", log)
    for M in PM["MODELS"]:
        PM["add_model_excess"](md, pac, M, M)
    terms(md, "D. S02 -> S01 development dates", log)
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
