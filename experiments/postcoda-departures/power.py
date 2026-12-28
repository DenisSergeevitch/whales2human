#!/usr/bin/env python3
"""Encounter-clustered Monte Carlo power & Type-I error simulation for the pre-registered
primary endpoint: surface departures 6 to 12 minutes after a coda.

Calibrated strictly to prior published baseline rates:
  - Pacific T-2994 (mended, 35 whole encounters): 0.0505 departures/enc in 6-12 min
  - Gulf T-2886 (87 whole encounters): 0.0721 departures/enc in 6-12 min
  - Active-encounter regime: 0.1000 departures/enc in 6-12 min

Primary decision rule simulated:
  HELD:      N >= 40, p_all <= 0.025, p_pre <= 0.05, obs/exp >= 1.5
             (real test also requires p_since <= 0.05, p_eye <= 0.05, and recount parity)
  NOT HELD:  N >= 40, upper 97.5% encounter-bootstrap CI of obs/exp < 2.0
             (excludes Gulf 2.55x and Pacific 3.19-3.40x)
  UNDECIDED: otherwise
"""
import numpy as np

def simulate(n_trials=5000, seed=20261226):
    rng = np.random.default_rng(seed)
    regimes = [
        ("Pacific T-2994 baseline (0.0505/enc)", 0.0505),
        ("Gulf T-2886 baseline (0.0721/enc)", 0.0721),
        ("Active-encounter baseline (0.100/enc)", 0.1000),
    ]
    ns = (40, 50, 60, 75, 90, 110)
    mults = (1.0, 2.0, 2.5, 3.0, 3.5)

    for label, base in regimes:
        print(f"\n=== {label} ({n_trials} encounter-clustered trials) ===")
        print(f"{'N':>4s} {'null_FP':>8s} {'2.0x':>8s} {'2.5x':>8s} {'3.0x':>8s} {'3.5x':>8s} {'not_held@1.0x':>14s}")
        for N in ns:
            out = {}
            nh = 0
            for mult in mults:
                passes = 0
                for _ in range(n_trials):
                    lam = rng.gamma(shape=0.7, scale=base / 0.7, size=N)
                    ctrl = rng.poisson(lam[:, None], size=(N, 12))
                    call = rng.poisson(lam * mult)
                    obs = call.sum()
                    exp = ctrl.mean(axis=1).sum()
                    pool = np.column_stack([call, ctrl])
                    idx = rng.integers(0, 13, size=(500, N))
                    p_all = (pool[np.arange(N)[None, :], idx].sum(axis=1) >= obs).mean()
                    pool_pre = np.column_stack([call, ctrl[:, :4]])
                    idx_pre = rng.integers(0, 5, size=(500, N))
                    p_pre = (pool_pre[np.arange(N)[None, :], idx_pre].sum(axis=1) >= obs).mean()
                    if p_all <= 0.025 and p_pre <= 0.05 and (obs / max(exp, 1e-9)) >= 1.5:
                        passes += 1
                    if mult == 1.0:
                        bi = rng.integers(0, N, size=(500, N))
                        br = call[bi].sum(1) / np.maximum(ctrl.mean(1)[bi].sum(1), 1e-6)
                        if np.percentile(br, 97.5) < 2.0:
                            nh += 1
                out[mult] = passes / n_trials
            print(f"{N:4d} {out[1.0]:8.3f} {out[2.0]:8.3f} {out[2.5]:8.3f} {out[3.0]:8.3f} {out[3.5]:8.3f} {nh/n_trials:14.3f}", flush=True)

if __name__ == "__main__":
    simulate()
