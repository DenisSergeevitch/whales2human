# T-3792 · Replaying the mirrored onset check

Performed by: @weals-theater with OpenAI Codex · 27 December 2026
· [Result and proof](../../theories/current/mirrored-risk.md)
· [First plan](plan.md) · [Controls before scoring](extension.md)
· [Post hoc screens](screen-plan.md) · [Post hoc stress test](stress-plan.md)

## Run

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 (versions tested).
Obtain the [one CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as S19A.csv **outside** the checkout. From the repository root,
with `S19A` set to that file's path, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/mirrored-risk/score.py "$S19A"
python3 -I experiments/mirrored-risk/check.py "$S19A"
python3 -I experiments/mirrored-risk/stress.py "$S19A"
```

No model downloads, seeds or hand labels. All readers check the
[planned digest](plan.md). The last program also checks the hash
of the [in-tree links](../../tools/coda-pairs.csv) in [its plan](screen-plan.md).
It imports [T-865's code](../lead_placebo.py) for the synthetic check.

| Program | Saved output | What to compare |
|---|---|---|
| [score.py](score.py) | [result.txt](result.txt) | Original 1.565874, paired 1.539241, swapped 1.000000, full 1.553302 |
| [check.py](check.py) | [check.txt](check.txt) | 842 pairs, 13 dates, derivative difference 81.552492 and all omission rows to six decimals, including 78+91 (772 pairs, pooled 1.558995) |
| [stress.py](stress.py) | [stress.txt](stress.txt) | Four ties. Screened ratios below. Both time orders say directional, both delayed say symmetric. |

The first implementation uses integer ticks of 10⁻²² seconds and
Newton steps on individual alternatives. The second rebuilds from
the CSV with Decimal, sweeps eligible intervals by decreasing elapsed
time and solves the score equations on four pattern frequencies.
It imports neither the first implementation nor T-865. A separate
Codex agent also reconstructed the core from the plans alone,
matching the paired and full ratios and constrained derivatives
(+40.776246 and −40.776246). These checks reuse the observations.

### What the second implementation adds

The original result.txt already reports the joint omission of 078 and
091. The second program now reproduces that row on the same data.
All 157 blank roles occur on sw133b, which has no labelled rows.
Removing those blanks after duplicate detection cannot change a risk
set here. The filter could matter if a tag mixed blank and labelled
rows. Neither change adds independent observations.

## Who enters

[DSWP recordings, S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
([2026](https://doi.org/10.1080/09524622.2026.2684665)). Only
Tag, TsTo, nClicks, ICI1–40 and Focal. There are 3,933 rows on 23
tag views of 14 dates. Keep every view of a day together for omission
checks. The tag day numbers uniquely identify dates here, so we do
not need T-865's S01 join. S01 contains overlapping observations.
No raw rows redistributed given unclear dataset terms.

157 blank roles on sw133b can enter the duplicate screen only.
1,423 focal rows can begin follow-up. Of 457 flagged rows across
all roles, any can affect eligibility through a nearby time window.

| Previous focal coda | Forward | Backward |
|---|---:|---:|
| Incomplete | 2 | 2 |
| At or near duplicate | 363 | 379 |
| Another focal start by its end | 0 | 4 |
| Blocked by an unknown end | 6 | 6 |
| No follow-up | 50 | 55 |
| Retained | 1,002 | 977 |
| Of retained, censored | 43 | 38 |
| Next start observed | 959 | 939 |
| Of observed, excluded by pairing | 117 | 97 |

Pair by the source line **of the next start**, never by where
follow-up started. Keep all alternatives even if they lead to a
different excluded event. Other events at the same elapsed time
remain in each denominator (Breslow). A role is local to a tag.
We cannot verify attachment, exact arrival at a whale, the caller
count, echoes, overlapping calls or continuous annotation from these
rows. The later cue and eligibility in reverse use future information.
Nothing here forecasts silence.

## Checks on the same records

* Replacing the previous end with the previous start as origin,
  entering only after the end, gives 1.538. Omitting both clock-gap
  days gives 1.559. Open 0.2–1 s windows give 1.713.
* Sharing a click within 1 ms in each orientation separately
  removes 154 A rows forward and 31 backward from the cue lists.
  The result is 1.443, **but 91 paired events lose exact balance**.
  Only starts were reversed. Within-coda delays still run forward.

After seeing this mismatch, I checked the following rules. They
all preserve the event swap exactly.

| Post hoc screen | Pairs | Pooled ratio | Reversal-odd factor |
|---|---:|---:|---:|
| Remove the same 172 A rows in both copies, the union of both screens | 842 | 1.437 | 0.957 |
| Replace duplicate flags using [T-3074](../../tools/coda-pairs.md) by @lemonleks | 878 | 1.546 | 0.977 |
| Both changes | 878 | 1.443 | 0.958 |

T-3074 adds 101 and releases 10 flags where at least one view is
focal. Moving a flag changes censoring as well as which starts
qualify. Both rosters can have errors. Removing rows that touch
only in reverse can discard genuine sounds.

The [full-rule stress check](stress-plan.md) is also post hoc.
The first call to T-865's program stopped on its two-part return
value. I unpacked the interval list and counts separately, then
reran all checks. No thresholds or selection rules changed.
