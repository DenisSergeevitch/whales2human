# T-3063 · Can a second recorder confirm two active tracks in the same minute?

[Report](../../theories/current/two-track-minutes.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

[Offline recount of all 570 windows and 166 original file hashes](audit/README.md) · No Parquet files needed for the recount.

Python 3.12.16 with NumPy 2.3.5 and PyArrow 25.0.1. Run from the repository root. Use a temporary directory, as the [source PR](https://github.com/DenisSergeevitch/whales2human/pull/2986) need not be merged. About 122 MB of Parquet data. The programs read passive data only. Both verify the nine [SHA-256 pins](plan.md#immutable-inputs-sha-256) before scoring.

```sh
set -eu
d=$(mktemp -d)
p=experiments/two-track-minutes
base=https://raw.githubusercontent.com/lemonleks/whales2human/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
w=experiments/whale-minutes
mkdir -p "$d/$w" "$d/clicks"
curl -fsSL "$base/$w/days.csv" -o "$d/$w/days.csv"
for id in BLE2018-384 BLE2019-705
do
    for kind in recordings whales minutes
    do
        mkdir -p "$d/$w/$kind"
        curl -fsSL "$base/$w/$kind/$id.csv.gz" -o "$d/$w/$kind/$id.csv.gz"
    done
    curl -fsSL "$release/$id.parquet" -o "$d/clicks/$id.parquet"
done
python3 -I "$p/check.py" "$d" > "$d/primary"
diff -u "$p/result.txt" "$d/primary"
python3 -I "$p/independent.py" "$d" > "$d/second"
diff -u "$p/confirm.txt" "$d/second"
```

Expect no differences on these versions. The [independent implementation](independent.py) also prints joint eligibility, dependence diagnostics and zero counts for duplicate marks and nonfinite bearings on retained tracks. Window alignment uses A minutes. In the primary test the B minute file is pinned for provenance only. B activity is recomputed from its clicks inside A's windows. The denominator covers selected recordings with sufficient fit, not the entire deployment or all recording effort.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. See NCEI for terms. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [v2 presence worksheets](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, via the daily summaries. Credit @lemonleks for the [tables and guide](https://github.com/lemonleks/whales2human/blob/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/tools/whale-minutes.md) and [click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), @abarsegov for separation and [the clock check](https://github.com/DenisSergeevitch/whales2human/pull/2968) and @alitsvin for the coarse 51 s offset in [T-1600](https://github.com/DenisSergeevitch/whales2human/pull/1600). No recording, source tables or click rows redistributed.

## Follow-up on the same minutes

Continue with the [exploratory checks and replay](followup/README.md) in the same shell. The follow-up also uses B minute depths, A ranges, pulse spacing, click elevations, daily flags and the recorder catalogue. The [date counts](followup/result.txt) and [ten review cases](followup/cases.csv) keep the failed checks alongside the priority minutes. The primary plan, both original programs and their outputs are unchanged.
