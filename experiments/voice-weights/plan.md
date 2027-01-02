# Can unequal voice clarity explain the failed direction check?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory audit of [T-3086](../../theories/current/who-calls-next.md)
on upstream `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

**The closest result.** On the same 286 Hawaiian pairs @Tenischev
reported a 41-point increase in same-direction calls from short to
long pauses, compared with 60 points by acoustic likeness. Their
check allowed a 15-point disagreement. It failed. A possible explanation
is purely arithmetic. The ratio of summed acoustic scores can give a
clear pair more influence than an unclear one. What happens if we
represent the measured directions on exactly the scale of that ratio?

I predict a remaining **positive difference above 15 points** between
the measured voice step and the step predicted by the direction labels
on that scale. A difference of 15 points or less defeats this prediction.
Only absolute differences at most 15 are inside the original tolerance.
This applies the tolerance descriptively to a new contrast, without
replacing their check. Compare to no remaining difference. Also show
if the model can even reach the measured voice score with all pairs
assigned to the upper mark.

I have seen the parent [details](../who-calls-next/details.md),
[outputs](../who-calls-next/known.txt), code, individual source examples
and hashes. The long-pause same-direction likeness of .87 against about
.79 in the passive calibration motivates this. I have not computed the
weighted fractions, calibration contributions or model ceilings.
I checked the [guide](../../theories/current/shared-rhythm.md),
source warnings, current and failed work, open PRs and
[requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
[T-3137 follow-ups](../../theories/current/id-soundaudit.md) rank
earlier bearings. Here both calls have ended and both delays are known.
There is no forecast of the next caller, listener or recipient behavior.
The validation pairs and calibration runs are all reused. No training,
new dates, split or reserve.

## Inputs and events

Use [S08](../../SOURCES.md#s08-hawaiian-array), NOAA PIFSC HICEAS 2017,
DCLDE 2022 through @yesetsissenov's [Hawaii table](../hawaii-codas-card.md)
and @Tenischev's voices. Use [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
through the T-3086 calibration tables. Verify these SHA-256 hashes in
`experiments/` before scoring.

* `hawaii-codas.csv` 04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0
* `hawaii-codas-encounters.csv` 5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66
* `who-calls-next/known-voices.csv` c813b0819ce8e0b4a70fe7096f97b0cede0182a3317c925a1ffe9594ed0c10d8
* `who-calls-next/alone.csv` 28d7ec54318f799876ed7c8f806d50c66a7403da95543322a338db96ccf6f6e7
* `who-calls-next/looks.csv` ca6d150e08596a941ba6c1c07c3049b878e7c931adb826fefbea70547571bb8f
* `deep-callers/samoa/whole-looks.csv` 4d8f5f30f273a884147befab2354e9b4e305d6b52f948fd3f79981f194ec4d3b

Repeat [known.py](../who-calls-next/known.py) and its likely-call
screen. Remove flags containing the token double. Require likely ≥.5,
missing as zero. Within each encounter string, stable sort by start,
before requiring a voice. For consecutive rows take the second start
minus the first end in [.6,2.5) seconds for short, [2.5,10) for long.
Also take **every** ordered earlier-later pair with this gap in [60,300).
Require both voices by encounter and literal start string for each
comparison, leaving holes in adjacency. The parent voices exclude
endfire and turning. Use the parent's float subtraction on published
times and delay_ms. A delay difference in absolute value ≤.3 ms is
close (z=1), ≥1 ms is far (z=0). Abstain in between. Require 25/62
and 182/224 close, plus 273/3751 on the minute comparison. Verify the
direction and voice steps round to 41 and 60 percentage points.
An unexplained discrepancy or a missing/nonpositive scale blocks a
verdict.

## Scores

1. Decode each odd and even voice vector as indices into
   `ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/`
   starting at zero. Multiply by .05, subtract its mean and divide by
   sqrt(sum of centered squares + 1e−9). Per row, clarity is the dot
   product of its two vectors floored at zero. Pair clarity w is the
   geometric mean of both clarities. Likeness L is the mean of the
   odd-even and even-odd dot products across the pair. Keep w=0 pairs.
2. Baseline O is sum L divided by sum w on the resolved minute pairs.
   Calibrate the upper mark K by pause bin [.6,1.5), [1.5,2.5), [2.5,4),
   [4,6), [6,10) from alone.csv. Retain deployments with looks and
   no more than a third of eye values equal to "not". Append the Samoa
   looks as amsam_a_01. For a bin include runs with pairs>0. Divide
   sum(alike/pairs) by sum(halves/pairs) over these runs. Check every
   K>O. Use the arithmetic mean Kbar of individual K values per short
   or long group, matching the parent's check.
3. For each of these two groups let H = (Kbar−O) sum w. The reported
   voice fraction is V = sum(L−wO)/H, the direction fraction D = mean z.
   Under the assumption that close pairs contribute wK and far pairs wO,
   the voice formula would return P = sum[w(K−O)z]/H. The maximum of P
   is attained at all z=1. No clipping.
4. Take the long-minus-short step for each score. **Primary** is the
   step in V−P. Split it additively into contributions from close pairs
   sum(L−wK)/H and far pairs sum(L−wO)/H. Separately show the contribution
   from w=0 pairs, which can still have nonzero likeness. Split P−D into
   the change from D to sum(wz)/sum w and the remaining pause-bin term.
   Check that all pieces add up and use a second implementation.

## Sensitivity

Keep a file-date and field_encounter together through the encounter table.
For the Hawaiian rows delete each component linked by either field or
printed YYYY-MM-DD, transitively, redoing O. Also omit all July recordings
together given front-array concerns. Separately omit each contributing
calibration deployment and rebuild K. Show unsupported deletions.
Repeat the full analysis on the parent's clear screen in place of likely:
exclude double, require sharp_db ≥ the 10th percentile and delay_sd_ms ≤
the 90th percentile, each over all likely rows (linear interpolation).
Evaluate the clear screen before forming adjacent pairs and retain
the published voices. No selection among these checks.

This tests a conditional average as a diagnostic. Real finite samples
can miss that average. A nearby companion can share a bearing and
direction can vary within a caller. Echoes, recorder geometry, missing
calls and selection using later context remain rivals. A fresh test
needs independent caller labels and calibration by delay, pause and
audibility on held-out recordings.
