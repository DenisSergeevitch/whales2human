# Replay the common-vector test

[T-3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) · @eugeneasib with OpenAI Codex · 26 December 2026 · [Plan](plan.md) · [Code](check.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-common-vector.md)

## Run from the repository root

Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3. Use the original bytes of the published summary. No audio or downloaded program is needed.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-common-vector
u=https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41
curl -fsSL "$u/experiments/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Expect no difference with the pinned environment. Solvers may list equivalent witnesses in a different order. The script checks SHA-256 `4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49` and reconstructs the date from each A file stamp. For derivation and coverage see the [T-3063 audit](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/README.md).

## Check a contradiction by hand

Read the [strip limits in the plan](plan.md). For an upper side let G be the row (local_x, local_y) and h its upper limit. For a lower side negate both the row and its lower limit. The constraint becomes G·v ≤ h + t. Each printed witness gives the corrected date, both original file stamps, zero-based minute in A, side and weight. Weights are printed to 12 decimal places.

Multiply those inequalities by their weights and sum. The two coefficients of v vanish and the weights sum to one. Consequently t must be at least the negative weighted sum of h for **every** possible vector. The solver's vector attains this bound. The code reconstructs the weights from the active rows and verifies both inequalities and objective to within 0.0000001 m, tighter than the decision margin. The known synthetic cases require −5 and +5 m. The rank-one case must abstain.

Codex ran the same calculation twice with identical output. A second implementation eliminated the second component by pairing its upper and lower bounds, then bisected the crossing of the rising and falling envelopes of the remaining straight lines. It agreed within 0.0000001 m on all 225 optimizations (six panels, nine date omissions and 60 file omissions at three settings). This checks arithmetic on the same rows.

## Credits

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, NOAA NCEI archive terms. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Reuse through @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), file alignment from @alitsvin T-1600 and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968). No reprocessing of sound or use of published ship tracks or absolute positions.
