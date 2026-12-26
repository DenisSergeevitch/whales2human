#!/usr/bin/env python3
"""How alike must two beats be before whales that never met look coupled? Made after the score. No two whales of one recording are compared.

  bands.py FOLDER [--seeds N ...] [--sets N]    FOLDER is the one of heard.py fetch; 12 seeds with 4 sets each take 7 minutes

Prints one line for each set and band of beats, then the mean of every band.
"""
import argparse, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import heard

BANDS = (0, .02, .05, .08, .10, .15, .25, np.inf)      # how much longer the longer of the two beats is


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("folder"); p.add_argument("--seeds", type=int, nargs="+", default=list(range(901, 913))); p.add_argument("--sets", type=int, default=4)
    a = p.parse_args(); R = heard.load(a.folder); out = []; print("seed\tset\tfrom\tto\tpair_minutes\testimate_ms2\tsd_by_chance\tp\tshare_of_weight", flush=True)
    for seed in a.seeds:
        for k in range(a.sets):
            rng = np.random.default_rng([seed, k]); rows = heard.table(R, heard.strangers(R, rng)); more = np.array([np.exp(r[7]) - 1 for r in rows]); weight = sum(r[6][0] for r in rows)
            for lo, hi in zip(BANDS, BANDS[1:]):
                x = [r for r, v in zip(rows, more) if lo <= v < hi]; e, sd, q, n, _ = heard.total(x, rng, 2000); out.append((lo, hi, n, e, sd, q, sum(r[6][0] for r in x) / weight)); print(seed, k, lo, hi, n, f"{e:.3f}", f"{sd:.3f}", f"{q:.4f}", f"{out[-1][-1]:.4f}", sep="\t", flush=True)
    out = np.array(out, float); print("\nlonger by\tpair_minutes\tmean_estimate_ms2\tits_error\tmean_sd_by_chance\tsets_with_p_at_most_.05\tsets\tshare_of_weight")
    for lo, hi in zip(BANDS, BANDS[1:]):
        x = out[out[:, 0] == lo]; print(f"{100 * lo:.0f} to {100 * hi:.0f}%" if np.isfinite(hi) else f"{100 * lo:.0f}% or more", f"{x[:, 2].mean():.0f}", f"{x[:, 3].mean():+.2f}", f"{x[:, 3].std(ddof=1) / len(x) ** .5:.2f}", f"{x[:, 4].mean():.2f}", int((x[:, 5] <= .05).sum()), len(x), f"{x[:, 6].mean():.3f}", sep="\t")


if __name__ == "__main__": main()
