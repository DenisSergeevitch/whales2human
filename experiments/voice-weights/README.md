# Can a clear voice count more than a faint one?

[T-5778](https://github.com/DenisSergeevitch/whales2human/pull/5778)
· 2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
[Plan](plan.md) · [Measurements](result.txt) · [What is still open](../../theories/current/voice-weights.md)

**Yes, but that cannot explain the discrepancy on the full Hawaiian
sample.** In [@Tenischev's check](../../theories/current/who-calls-next.md)
the fraction of callers judged alike rose after longer pauses, by
40.93 points according to direction and 59.82 according to voice.
Giving directions the influence implied by the voice formula pulls
the first number **down** to 37.17. That leaves 22.66 points between
them, above the 15 allowed in the original check. On omitting
31 July 2017 the gap falls to 2.48. The discrepancy is sensitive to dates.

Here “voice” is the similarity of the pulses within clicks, and
“direction” compares the delays of a call across two hydrophones.
Both were already measured. This checks how two summaries of the
same pairs relate, after both calls ended. Either can misidentify
a caller. No new decision on [who calls next](../who-calls-next/details.md).

## Which calls enter

Follow [the published reader](../who-calls-next/known.py). Of 2,802
detections off Hawaii, 879 pass the likely screen. Within each stream
take adjacent retained marks only for the next-call comparison. A
missing voice never lets us skip a mark to form a longer pair. Also
compare all retained pairs one to five minutes apart for the baseline.

| End to next start | Missing voice | Unresolved direction | Close delays | Far delays |
| --- | ---: | ---: | ---: | ---: |
| .6 to <2.5 s | 10 | 2 | 25 | 37 |
| 2.5 to <10 s | 94 | 22 | 182 | 42 |
| 60 to <300 s | 2,265 | 958 | 273 | 3,478 |

Close means an absolute difference ≤.3 ms, far ≥1 ms. The short and
long comparisons together have 286 resolved pairs using 412 distinct
detections. The full [voice table](../who-calls-next/known-voices.csv)
has 1,089 entries. The minutes comparison includes nonadjacent marks.

## Put direction on the same scale

For each pair, L is the mean likeness between odd clicks of one call
and even clicks of the other, both ways. Within each call, odd and even
clicks also provide a clarity score, floored at zero. Let w be the
geometric mean clarity. The baseline O, sum L divided by sum w on
the minute pairs, is .34237. K measures how much similarity a solitary
whale keeps across the pause. Estimates from 13 passive deployments
fall from .8444 in the shortest bin to .7679 in the longest.

For short and long pairs separately, H = (mean K − O) × sum w.
The voice score V is sum(L − wO) / H. Use the ordinary mean of K in H
to preserve the parent's scale. z is 1 for a close direction and 0 for
a far one. Substitute the model's expected likeness wK for close and
wO for far. The exact same formula would give P = sum[w(K−O)z] / H.

| Comparison | Short % | Long % | Long minus short, points |
| --- | ---: | ---: | ---: |
| Fraction close, D | 40.32 | 81.25 | +40.93 |
| Fraction close weighted by w | 49.41 | 85.96 | +36.55 |
| Model score for these directions, P | 48.96 | 86.13 | +37.17 |
| Measured voice score, V | 42.27 | 102.09 | +59.82 |
| Model score if **every** pair were close | 99.73 | 100.07 | +0.33 |

The last row is a ceiling on the **conditional model mean** because
K exceeds O in every bin. Even assigning every long pair to the upper
mark leaves 2.02 points unexplained. A noisy sum can exceed this
ceiling. This is no evidence of impossible calls or more than 100%
matches. No score has been clipped.

## Where the extra 18.90 points come from

Each number below contributes to the gap between the two **steps**.

| Term | Points |
| --- | ---: |
| Weight the close fraction by w | −4.38 |
| Move from this weighted fraction to P by including pause bins | +0.62 |
| Close pairs, observed L less wK, divided by H | +27.35 |
| Far pairs, observed L less wO, divided by H | −4.69 |

For close directions the residual is −12.57 points after short pauses
and +14.78 after long ones. The latter pairs sound more alike than the
passive calibration predicts, the former less. A shared bearing can hide
a companion. Different propagation or detector errors can also change
the score. The arithmetic does not select between these explanations.

One reason for caution is that 12 short and 37 long pairs have w=0.
Their measured L still enters the numerator. Their joint contribution
to V−P is −8.13 points, already included in the last two rows. Merely
setting these observations aside would also change other terms.

## Which results survive omissions?

* The primary check is V−P on the step. It is **+22.66** points.
  Leaving out each of 13 passive calibration deployments gives +21.49
  to +25.24. Leaving out each of eight contributing Hawaiian groups
  joined by field encounter and date gives +2.48 to +50.51. Only
  omission of 31 July puts it within ±15. That omission leaves 55
  short and 207 long resolved pairs. Removing 19 July instead leaves
  18 and 136.
* As a conservative check on [front hydrophone concerns](../../tools/known-faults.csv),
  removing **all** July dates reverses the discrepancy to −53.64.
  Only nine short and 89 long pairs remain. This removes whole
  encounters and working channels as well. It cannot attribute the
  change to an equipment fault.
* The alternative clear screen uses sharpness ≥10.28 dB and delay
  scatter ≤.039 ms. On 116 short and 273 long pairs V−P on the step
  is +41.28 points. The eight group omissions give +24.13 to +48.73,
  and removing all July gives −16.80.

These are sensitivities, with shared calls and few recording groups.
There is no independent test of a population difference. The exploratory
prediction holds on the specified data. Its sensitivity to July limits
transfer. For uncertainty on the **original** steps see the parent's
[whole-encounter analysis](../who-calls-next/details.md#the-check-callers-whose-direction-is-known).

## Repeat

From the repository root with Python 3.12 and NumPy 2.3.5.

```sh
python3 -I experiments/voice-weights/weights.py | cmp - experiments/voice-weights/result.txt
python3 -I experiments/voice-weights/check.py
```

Both programs verify the [six pinned files](inputs.sha256) from
[the plan](plan.md). [weights.py](weights.py) counts all exclusions,
calibrates by run and prints the additive terms and deletions.
[check.py](check.py), written separately by the same agent, uses exact
fractions for calibration, integer-centered vectors and per-pair
contributions. It checks all 12 short, long and step rows per screen
and the reported date omission contrasts against the saved report.
Expect +22.65597 and +41.28377. No audio, manual decision or model
training is needed.

**Sources and limits.** NOAA PIFSC HICEAS 2017, DCLDE 2022,
[S08](../../SOURCES.md#s08-hawaiian-array), [10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65),
via @yesetsissenov's [T-1539 / T-1764](../hawaii-codas-card.md) tables
and @Tenischev's T-3086 voices. NOAA NMFS PIFSC (2025),
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
[10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95), via T-3086's
solo runs, visual checks and the [Samoa checks](../deep-callers/samoa/whole-looks.csv)
assembled as in [work.py](../who-calls-next/work.py). Follow S08's archive guidance. SPIPAN200 is CC0 1.0. No audio or original data files
added. All detections and calibration runs are reused. The five
development dates and numbered streams have no holdout status here.

A listed successor need not be the next real call. The likely screen
uses surrounding clicks. Short files, echoes, clipping, off-axis
recordings and missed calls can affect both measures. These are
[caller-label](../../theories/current/caller-label-summary.md)
limitations. [Shared rhythm](../../theories/current/shared-rhythm.md)
requires further evidence on what a second whale could hear and do.
