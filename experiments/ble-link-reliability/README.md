# Can a repeated two-track selection flag an unreliable BLE minute?

[T-3416](https://github.com/DenisSergeevitch/whales2human/pull/3416) · @eugeneasib with OpenAI Codex · 26 December 2026 · [Registered plan](https://github.com/eugeneasib/whales2human/blob/ab61f72be7d34ce58c573d48ec3a22a8e2b66eb2/experiments/ble-link-reliability/plan.md) · [Program](check.py) · [Expected output](result.txt) · [Interpretation](../../theories/current/ble-link-reliability.md)

## Repeat the calculation

From the repository root with Python 3.12.14 and NumPy 2.3.5 installed. All inputs are published summary tables. Keep their original bytes outside the checkout.

```sh
set -eu
p=experiments/ble-link-reliability
d=$(mktemp -d)
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
curl -fsSL "$u/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/decisions.csv" -o "$d/decisions.csv"
curl -fsSL "$u/6bb92777fba8e7a6a6312f189dd4f974dc4624a2/experiments/ble-stable-pairs/shortlist.csv" -o "$d/shortlist.csv"
curl -fsSL "$u/1f00d9c5b5d6c795aedea0ef43e1954a0a17e8c9/experiments/ble-link-crosswalk/exchange.csv" -o "$d/exchange.csv"
python3 -I "$p/check.py" "$d" > "$d/replay.txt"
diff -u "$p/result.txt" "$d/replay.txt"
```

Expect no difference. The program checks all four SHA-256 hashes. The [plan](plan.md) pins the first three. As an extra check on the row order of [@GusevV1987’s published alternative](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8090296658), we used [T-3299](https://github.com/DenisSergeevitch/whales2human/pull/3299) exchange.csv, SHA-256 `d6e9da4e33ef8d7473e3acee2057bc0d2a2ded5f16f5d93ce2b01ac97d31fbf5`. Its keys, UTC and raw_old must match T-3238. Our first transcription of that additional digest stopped the run before scoring. We corrected it against the pinned Git blob. The inputs and decisions were unchanged.

The check on all 228 digits is automated. Read the [12 row corrections](https://github.com/DenisSergeevitch/whales2human/pull/3238#issuecomment-8088535749) in the plan. The resulting labels, concatenated as ASCII digits in source order with no separators or final newline, must match the digest of the three digit lines in the separate comment. No new detector was run. The alternative calibration used the same weeks of sound and was not independently recovered.

## Reading result.txt

- `primary` requires one original full quartet and positive `raw` and `regrouped_table` labels. `other` changes only the raw labels as above. `unique`, `raw`, `table` and `shortlist` are stand-alone diagnostics. No other field enters the selection. Blank d_ms excludes a minute from every error comparison.
- The first two ratios in each row count misses out of minutes in the **entire** passing and rejected sets. Only pairs of recordings with both types of minute contribute to `mixed_pass` and `mixed_reject`. Give each such pair equal weight within its date, then each contributing date equal weight. A dash indicates no such pair. Positive `gap` means more misses among rejected minutes and `gap_ms` is the corresponding difference in mean absolute error.
- Omitting a date removes it from both training and scoring. For each remaining date predict all its contrasts from the other remaining dates. Training uses all scorable minutes, including those rejected by the screen. Each date in the training set carries weight one.
- Codex repeated the calculation, independently solved the two scalar normal equations for every fit, and checked the weighting on artificial pairs with unequal counts. After scoring, we also counted pairs whose two miss rates differed and checked every nominal absolute residual against the published T-3063 `pred_fit` column within 0.0000001 ms. A separate recount using that column, UTC keys and the published digits confirmed the two main scores and denominators. No published prediction is used to fit or filter.

## Credits

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90) (2020), NCEI terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0.

Derived through @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600, @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968), @GusevV1987 [T-3034](https://github.com/DenisSergeevitch/whales2human/pull/3034) and [independent comparison](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). We reuse @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), [T-3238](https://github.com/DenisSergeevitch/whales2human/pull/3238), [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) and T-3299. The shortlist includes the [T-3246](https://github.com/DenisSergeevitch/whales2human/pull/3246) acoustic tail screen. No raw audio, click lists or locations included.
