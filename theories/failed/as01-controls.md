# The AS01 dip recurs, but a lower band usually dips further

T-5718 · [#5817](https://github.com/DenisSergeevitch/whales2human/pull/5817) · @ignatnikitenko with OpenAI Codex

[The pilot](../../experiments/samoa-onms-intake/results.md) found a dip
in 23 of 24 minutes around 2,450–3,750 Hz, the range flagged for
directivity in the 2024 deployment. On the following UTC dates it appeared
in all 24 first minutes sampled. But a screen using this contrast to
locate the affected band would usually pick a lower frequency.

[Before scoring](../../experiments/as01-controls/plan.md) we required
a negative contrast deeper than all five shifted versions in at least
seven of twelve minutes in each deployment. Both years failed.
Differences below zero favor the flagged band.

| Year | Negative | Median dip | Median difference from deepest control | Wins | Wins dropping any date | Wins against three disjoint controls only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | 12/12 | −1.966 dB | +0.237 dB | 5/12 | 4–5/11 | 12/12 |
| 2024 | 12/12 | −1.349 dB | +2.359 dB | 0/12 | 0/11 | 9/12 |

## Why the comparison matters

The lower control moves the template down 1,500 Hz. It shares some
bins with the target's flanks. The three disjoint controls all lie
higher, so that sensitivity check changes frequency as well as overlap.
In a post-score breakdown, dropping just the lower control also gives
12 and 9 wins. Against that control alone the target wins 5 and 1.
On 9 April 2024 it beat the lower control but lost to the +222-bin
control by 0.097 dB.

On 23 April 2023 the lower control's left flank, center and right flank
measured −89.62, −110.59 and −114.21 dB relative to unit full-scale
power per Hz. Subtracting the average flank level gives −8.68 dB
against −2.03 dB in the flagged band. A loud low flank can produce a
large apparent dip even when the center exceeds the right flank.

Keep the NOAA warning. The contrast alone cannot separate recorder
directivity from reef sound or spectral slope. A calibrated reference
beside the recorder at known incidence angles could distinguish them.
This changes neither the pilot train counts nor the advice on bulk
downloads. No animal assignment, inference of silence or listener test.

## Recordings and replay

[NOAA ONMS S5718A](../../SOURCES.md#s5718a-noaa-onms-american-samoa-as01),
one SoundTrap at one site. All 24 ranges decoded, no exclusions. These
are other dates than the pilot on the same two deployments. Temporal
dependence can persist across days. The deletion ranges describe
sensitivity, without treating minutes as independent encounters.
By filename date the [offshore scan](../../experiments/six-regions/more.csv)
shares 28 February, 7, 17 and 27 March, 9 and 24 April 2024.
The [test](../../experiments/six-regions/test.csv) shares 17 March and
[deep callers](../../experiments/deep-callers/samoa/recordings.csv)
shares the last four scan dates. Keep those views together. No offshore
audio or outcomes entered the comparison.

[Table](../../experiments/as01-controls/bands.txt) columns are UTC date,
object key, generation, SHA-256 of the first 8 MiB, then low, middle and
high mean spectral densities in dB for each shift in plan order.
Levels retain 12 decimal places. The closest primary difference to zero
is 0.097 dB, so storage precision cannot change a win.
The [script](../../experiments/as01-controls/check.py) checks the table
and prints every date, dip, difference and strongest rival. The optional
live run checks selection and prefix hashes, decoding in memory on Linux.
Tested with Python 3.13, NumPy 2.2.4 and libsndfile 1.2.2. Floating point
last digits can vary. No manual labels.

```sh
python3 -I experiments/as01-controls/check.py
python3 -I experiments/as01-controls/check.py --live | diff - experiments/as01-controls/bands.txt
```

Independent arithmetic check on the same table, doubling the contrast
to avoid averaging. Expect 5 and 0. This does not check decoding.

```sh
awk '{y=substr($1,1,4); t=2*$6-$5-$7; ok=t<0
      for(i=9;i<=21;i+=3) if(2*$i-$(i-1)-$(i+1)<=t) ok=0
      a[y]+=ok} END{print a[2023],a[2024]}' experiments/as01-controls/bands.txt
```
