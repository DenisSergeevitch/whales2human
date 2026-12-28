# Which BLE decisions change under the two November spacing estimates?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3620](https://github.com/DenisSergeevitch/whales2human/pull/3620) · #3063, #3239, #3249, #3298, #3325, #3414, #3512, #3612, #3617

[Plan](plan.md) · [Study](../../theories/current/ble-spacing-impact.md) · [Results](result.txt)

Reused T-3063 windows, T-3239 orientation summaries, T-3249 decisions and shortlist, T-3298 bins and T-3617 coordinates. No audio re-extraction.

From the repository root, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The script checks SHA-256 for all five summaries. Coordinates are the millimetre-rounded B-frame estimates in [T-3617](https://github.com/eugeneasib/whales2human/blob/063557e6f169f0576b4496db558b1aa73de9e05f/experiments/ble-motion-sensitivity/result.txt). T-3298 bin numbers in changes.csv count eligible bins from one in time order.

```sh
set -eu
p=experiments/ble-spacing-impact
d=$(mktemp -d)
u=https://raw.githubusercontent.com/DenisSergeevitch/whales2human/5f6356ff84528654616fc3f4d10b66000d8fd2cb/experiments
curl -fsSL "$u/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
for f in decisions.csv shortlist.csv
do
    curl -fsSL "$u/ble-stable-pairs/$f" -o "$d/$f"
done
curl -fsSL "$u/ble-vertical/windows.csv" -o "$d/vertical.csv"
curl -fsSL "$u/ble-november-aliases/result.txt" -o "$d/november-aliases.txt"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$p/run.py" "$d" > "$d/report"
diff -u "$p/result.txt" "$d/report"
diff -u "$p/changes.csv" "$d/changes.csv"
```

Expect an empty diff. All 228 control rows match. A separate decimal calculation checked the gate counts and the late threshold. The pooled omission reproduces T-3325 and the shared 280 m fit reproduces T-3612.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Original archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0.

Prior reductions and calibration by @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) and [T-3512](https://github.com/DenisSergeevitch/whales2human/pull/3512), @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414). Reused derived tables from the same 2019 Blake Escarpment overlap. Local acoustic tracks can repeat animals. No original recordings or third-party tables redistributed.
