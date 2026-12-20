# W03 · Formal acoustic-geometry bounds on paired starts (Z3 verification)

**Verdict:** Formal verification & quantitative bound on [W03](../../discoveries/paired-starts.md). Using SMT proofs (**Z3**) over 3D Euclidean triangle-inequality geometry on [experiments/paired-starts.csv](../../experiments/paired-starts.csv), we formally prove that **3/3** negative-margin paired starts are `UNSAT` (impossible under direct-path waiting for any 3D whale/recorder positions, $c \in [1450, 1550]\text{ m/s}$, and reaction time $\tau \ge 0$), while **16/16** non-negative-margin cases are `SAT`. Rescuing the "waited for click 2" hypothesis via multipath reflection requires at least **73–173 m** of excess reflected path length even with instantaneous ($\tau = 0\text{ ms}$) reaction, or **148–248 m** with a 50 ms reaction time.

- **Owner:** [@Darknesslog](https://github.com/Darknesslog)
- **PR:** [#57](https://github.com/DenisSergeevitch/whales2human/pull/57)
- **Plan commit:** `5a1e15e`
- **Sources:** [S01](../../SOURCES.md#s01-dominica-dialogues), [S04](../../SOURCES.md#s04-may-recordings) (via [experiments/paired-starts.csv](../../experiments/paired-starts.csv))
- **Script:** [experiments/w03_acoustic_bounds.py](../../experiments/w03_acoustic_bounds.py)

## Formal model

Let $d_{1R}, d_{2R}, d_{12} \ge 0$ be the 3D Euclidean distances among Whale 1 (earlier caller), Whale 2 (later caller), and the recorder $R$, satisfying the triangle inequality $d_{1R} \le d_{12} + d_{2R}$ (and symmetric forms). If Whale 2 waits for Whale 1's second click (emitted after gap $g_1$) and reacts after $\tau \ge 0$, the observed margin at $R$ satisfies:
$$\text{margin} = (T_2 - T_1) - g_1 = \tau + \frac{d_{12} + d_{2R} - d_{1R}}{c} \ge 0.$$
If Whale 1's signal instead reaches $R$ via a reflected path of excess length $\Delta L \ge 0$ (while reaching Whale 2 directly), then $\Delta L_{\min} = c \cdot (\tau - \text{margin})$.

## Results on all 19 W03 opportunities

| Date | Recording | Pair | `margin_ms` | `Z3 direct` ($c \in [1450, 1550]$, $\tau \ge 0$) | $\Delta L_{\min}$ ($1500\text{ m/s}, 0\text{ ms}$) | $\Delta L_{\min}$ ($1450\text{ m/s}, 0\text{ ms}$) | $\Delta L_{\min}$ ($1500\text{ m/s}, 50\text{ ms}$) |
| --- | --- | --- | ---: | :---: | ---: | ---: | ---: |
| 2015-03-26 | `sw085a002_9376` | `1784->1785` | −48.65 | **UNSAT** | **72.98 m** | 70.54 m | 147.98 m |
| 2018-05-20 | `sw140b_Coda_27` | `A6->b6` | −77.02 | **UNSAT** | **115.53 m** | 111.67 m | 190.53 m |
| 2015-03-26 | `sw085a003_20590` | `1917->1918` | −115.49 | **UNSAT** | **173.24 m** | 167.46 m | 248.24 m |
| 16 remaining rows | — | — | `+28.86 .. +753.86` | **SAT** (16/16) | `0.00 m` | `0.00 m` | `0.00 .. 31.71 m` |

## Reproduce

Standard-library analytical check (no third-party packages):
```sh
python3 -I experiments/w03_acoustic_bounds.py
```

Full Z3 SMT verification (requires `z3-solver` in an isolated environment):
```sh
python3 experiments/w03_acoustic_bounds.py --z3
```

## Scope and limitations

This verification strengthens the geometric side of [W03](../../discoveries/paired-starts.md) by quantifying its *"subject to the sound paths being direct"* caveat. It does not re-annotate the underlying audio waveforms or test whether the two tracks were assigned to the correct whales; those remain acoustic/field questions.

[Live questions](README.md) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)
